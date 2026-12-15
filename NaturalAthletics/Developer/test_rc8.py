"""Execute actual RC8.5 bytecode with asynchronous engine-state simulation.
The native engine itself is not available; training/breath bodies are checked
byte-for-byte by the builder and are not claimed tested in-game.
"""
from pathlib import Path
from collections import Counter
import math,sys
from inspect_pex import Pex
ROOT=Path(__file__).parent
p=Pex(Path(sys.argv[1]).read_bytes())
# Reuse original instruction interpreter, extending it to support new locals,
# native effects, true inactive records, and a one-shot registration model.
source=(ROOT/'test.py').read_text().split('v=VM();v.tick();')[0]
source=source.replace('elif op==20:nxt=ip+a[0][1]','elif op==31:put(a[0],len(get(a[1]) or []))\n   elif op==32:put(a[0],get(a[1])[get(a[2])])\n   elif op==20:nxt=ip+a[0][1]')
ns={'__name__':'base_test','__file__':str(ROOT/'test.py')};exec(source,ns)
VM0=ns['VM']
class VM(VM0):
 def __init__(self):
  super().__init__();self.loaded=True;self.source_valid=True;self.invalid_reads=0;self.delay=0;self.pending=None;self.failcast=False;self.game_timer=None;self.traces=[];self.pending_count=0;self.engine_allow_clear=True;self.reset_count=0;self.aux_force=[];self.form_valid=True;self.gl['jump']=.2
 def call(self,o,n,args):
  if o=='self':
   if n=='UnregisterForUpdate':self.timer=None;self.calls[(o,n)]+=1;return None
   if n=='RegisterForSingleUpdate':assert self.timer is None,'multiple real timer registration';self.timer=args[0];self.calls[(o,n)]+=1;return None
   if n=='UnregisterForUpdateGameTime':self.game_timer=None;return None
   if n=='RegisterForSingleUpdateGameTime':assert self.game_timer is None,'multiple game timer registration';self.game_timer=args[0];return None
   if n=='ResetTrainingSample':self.f['sampleValid']=False;self.f['trainingApplied']=-1.;self.reset_count+=1;return None
   if n=='RefreshBreath':self.aux_force.append((self.f['forceRefresh'],self.f['breathLastRequest']));return None
  if o=='Game' and n=='GetFormFromFile':
   return {0x805:0 if self.form_valid else 2,0x806:1,0x807:'ability',0x808:'rate',0x813:'jump'}[args[0]]
  if o=='Debug' and n=='Trace':self.traces.append(args[0]);return None
  if o=='player' and n=='Is3DLoaded':return self.loaded
  if o=='PO3_SKSEFunctions':
   if n=='HasActiveSpell':
    assert args==['player','ability']
    return self.source_valid and any(x is not None for x in self.live)
   # The real log reached GetActiveEffectSpell with an apparently non-null
   # array element, then the native resolved it to None. Model both stages.
   if n=='GetActiveMagicEffects':
    self.calls[(o,n)]+=1
    return [('unresolvable',args[1])]
   if n=='GetActiveEffectSpell':
    self.invalid_reads+=1
    return None
  if o=='player' and n=='AddSpell':
   self.calls[(o,n)]+=1
   if self.failadd:return False
   assert not self.has and self.live==[None,None], 'attempt to stack'
   self.has=True
   if not self.failcast:
    values=[v if v>0 else None for v in self.defs]
    if self.delay:self.pending=(self.clock+self.delay,values[:]);self.pending_count+=1
    else:self.live=values[:]
   return True
  if o=='player' and n=='RemoveSpell':
   self.calls[(o,n)]+=1
   if self.failremove:return False
   self.has=False;self.pending=None
   if not self.linger:self.live=[None,None]
   return True
  if o=='player' and n=='DispelSpell' and not self.engine_allow_clear:self.calls[(o,n)]+=1;return False
  return super().call(o,n,args)
 def tick(self,n=1):
  for _ in range(n):
   self.clock+=2
   if self.pending and self.pending[0]<=self.clock:
    self.live=self.pending[1];self.pending=None
   if self.timer is not None:
    self.timer=None;self.run('OnUpdate');assert self.timer==2
 def start(self):self.run('OnPlayerLoadGame');assert self.timer==1 and self.game_timer==1
 def advance_game(self):self.game_timer=None;self.run('OnUpdateGameTime');assert self.game_timer==1
 def settle(self,n=60):self.tick(n);self.healthy()
 def status(self):return self.f['naWatchStatus']
 def health(self,s=4,j=4):self.healthy(s,j);assert self.status() in ('Active','Extender unavailable'),self.status()
# Prove RC6 reproduces the exact overlooked combination. Do not assume this
# was the user's live failure; it establishes an actual false-healthy path.
rc6=Pex((ROOT/'Input/NA_PlayerAlias_RC6.pex').read_bytes());ns['p']=rc6
v=VM0();v.has=True;v.live=[None,None];v.stale=[True,True];v.gl['bonus']=4;v.f['appliedSpeed']=4;v.f['forceRefresh']=False;v.tick(100);assert v.live==[None,None] and v.writes()==0
print('REPRODUCED RC6 bug: owned spell + two inactive retained effects => 100 ticks with no repair.')
if len(sys.argv)>2:
 ns['p']=Pex(Path(sys.argv[2]).read_bytes())
 v=VM();v.start();v.tick(12);v.health()
 reads=v.invalid_reads
 assert reads>0 and [v.run('DashboardStat',[i]) for i in (2,14)]==['Unavailable']*2
 assert v.invalid_reads==reads+2
 print('REPRODUCED RC8.4 log failure on both dashboard rows and in background verification.')
 assert ns['p'].fields==p.fields
 ns['p']=p
 w=v.writes()
 v.start();v.tick(12);v.health()
 assert v.writes()==w and v.invalid_reads==reads+2
 assert [v.run('DashboardStat',[i]) for i in (2,14)]==['4%','4%']
 print('PASS RC8.4 state reused without a spell rewrite or new persisted fields.')
ns['p']=p
for name,fn in p.functions.items():
 for op,args in fn['ins']:
  if op in (23,25):
   assert args[0 if op==23 else 1][1] not in ('GetActiveEffectSpell','GetActiveMagicEffects','GetMagnitude','NAReadMagnitude','NAClearOwnOrphans'),name
print('PASS no active-effect handle calls anywhere in shipped bytecode.')
v=VM();v.start();v.tick(6);v.health();assert v.run('DashboardStat',[2])=='4%'
# Native AddSpell returns ownership immediately, effects are produced asynchronously.
v=VM();v.delay=3;v.start();v.tick(1);assert v.has and v.live==[None,None] and v.gl['bonus']==0 and v.f['naWatchPhase']==2;v.tick(1);assert v.gl['bonus']==0;v.tick(1);v.health();assert v.calls[('player','RemoveSpell')]==0
print('PASS delayed native creation: no premature success, no unnecessary removal while effects settle.')
# Exact RC6 failure state, including stale records after removal.
v=VM();v.start();v.tick(10);v.live=[None,None];v.stale=[True,True];assert v.run('DashboardStat',[2])=='0%' and v.run('DashboardStat',[14])=='0%';v.tick(12);v.health();print('PASS owned inactive effects repaired even when vanilla HasMagicEffect remains true.')
# Stable gameplay and load. Presence and committed values suffice.
w=v.writes();arrays=v.calls[('PO3_SKSEFunctions','GetActiveMagicEffects')];checks=v.calls[('PO3_SKSEFunctions','HasActiveMagicEffect')];v.tick(1000);assert v.writes()==w and v.calls[('PO3_SKSEFunctions','GetActiveMagicEffects')]-arrays==0;assert v.calls[('PO3_SKSEFunctions','HasActiveMagicEffect')]-checks==400
for _ in range(25):v.start();v.tick(1);v.health()
assert v.writes()==w;print('PASS 1000 stable ticks, 400 active checks, zero mutations, zero audit array reads; 25 healthy reloads preserved.')
# Without a trustworthy live magnitude a definition reset requires one reapplication.
v.defs=[0.,0.];n=v.calls[('player','RemoveSpell')];v.start();v.tick(12);v.health()
assert v.defs==[4.,4.] and v.calls[('player','RemoveSpell')]==n+1
print('PASS runtime definition reset on load reconciled once.')
# One missing effect; externally removed; changed target; swim and zero targets.
v.live[1]=None;v.tick(12);v.health();v.has=False;v.live=[None,None];v.tick(12);v.health();v.maxsta=120;v.tick(12);v.health(6,6);v.gl['swim']=.1;v.swimming=True;v.tick(12);v.health(3,6);v.gl['rate']=0;v.gl['jump']=0;v.tick(12);v.health(3,0);v.swimming=False;v.tick(12);assert not v.has and v.live==[None,None];v.gl['rate']=.2;v.gl['jump']=.2;v.tick(12);v.health(6,6);print('PASS individual loss, external removal, Stamina scaling, swim, zero target.')
# Failure to change definitions must not destroy healthy existing buffs.
v.maxsta=130;v.faildef=True;n=v.calls[('player','RemoveSpell')];v.tick(100);assert v.has and v.live==[6,6] and v.calls[('player','RemoveSpell')]==n and v.status()=='Definition write failed';v.faildef=False;v.tick(65);v.health(8,8);print('PASS definition failure preserves old healthy ability, later recovery.')
# Failure modes: ownership true but effect never appears; delayed and failed adds.
v=VM();v.failcast=True;v.start();v.tick(300);assert v.has or v.f['naWatchPhase']==1;assert v.calls[('player','AddSpell')]<20;assert v.status() in ('Effects not applied','Replacing','Applying');v.failcast=False;v.tick(65);v.health();print('PASS AddSpell true but no active effects; bounded retries and automatic recovery.')
v=VM();v.failadd=True;v.start();v.tick(300);assert not v.has and v.gl['bonus']==0 and v.calls[('player','AddSpell')]<20;v.failadd=False;v.tick(65);v.health();print('PASS failed AddSpell with exponential-like bounded retry, eventual recovery.')
# Simulate an external edit in the four-second window before verification.
v=VM();v.start();v.tick();v.defs=[2.,2.];v.tick(2)
assert v.status()=='Replacing' and not v.has
v.tick();v.defs=[2.,2.];v.tick(2)
assert v.status()=='Magnitude mismatch' and v.gl['bonus']==0 and not v.f['effectRecordsRefreshed']
v.tick(65);v.health()
print('PASS failed verification never commits an altered definition.')
# An orphan must never cause stacking or a broad dispel.
v=VM();v.live=[2,2];v.engine_allow_clear=False;v.source_valid=False;v.start();v.tick(100)
assert not v.has and v.live==[2,2] and v.calls[('player','DispelSpell')]<12
assert v.run('DashboardStat',[2])=='0%'
v.engine_allow_clear=True;v.source_valid=True;v.tick(65);v.health()
assert v.unrelated=={'armor':25}
print('PASS lingering effect blocks stacking until targeted DispelSpell succeeds.')
# Master disable, invalid binding, menu/3D deferral, dependency absent.
v=VM();v.start();v.tick(12);v.gl['enabled']=0;v.tick(12);assert not v.has and v.live==[None,None] and v.gl['bonus']==0;w=v.writes();v.tick(100);assert v.writes()==w;v.gl['enabled']=1;v.tick(12);v.health();v.extender=False;v.tick(10);assert v.status()=='Extender unavailable' and v.run('DashboardStat',[2])=='Unavailable';v.extender=True;v.tick(10);v.health();print('PASS disabled state and explicit missing-native diagnostic.')
v=VM();v.form_valid=False;v.start();v.tick(60);assert not v.has and v.writes()==0 and v.status()=='Binding invalid';v.form_valid=True;v.tick(65);v.health();print('PASS incorrect effect mapping fails closed.')
v=VM();v.loaded=False;v.start();v.tick(100);assert v.writes()==0;v.loaded=True;v.menu=True;v.tick(50);assert v.writes()==0;v.menu=False;v.tick(12);v.health();print('PASS no repair during menus or unloaded player.')
# One-shot chains: simulate real timer lost entirely, no direct Refresh from wake-up.
v=VM();v.start();v.tick(12);v.health();v.timer=None;v.live=[None,None];v.tick(25);assert v.timer is None;v.advance_game();assert v.timer==1;v.tick(12);v.health();v.timer=None;v.live=[None,None];v.tick(25);v.run('OnMenuClose',['Journal Menu']);assert v.timer==1;v.tick(12);v.health();print('PASS lost timer restored independently by game-time heartbeat or existing menu-close event.')
v=VM();v.start();v.tick(12);w=v.writes();v.f['naWatchBusy']=True;v.timer=None;v.tick(100);v.advance_game();v.run('OnMenuClose',['Loading Menu']);assert v.timer is None and v.writes()==w;v.start();v.tick(12);v.health();print('PASS no unsafe concurrent mutations from stalled-worker wake-up; load recovers lock.')

# A pure change to an instance magnitude is invisible to the presence API.
# Do not pretend to measure it. A definition change triggers real reconciliation.
v=VM();v.start();v.tick(12);v.live=[2,2];v.tick(45)
assert v.run('DashboardStat',[2])=='4%' and v.live==[2,2]
v.defs=[0,0];v.tick(45);v.health();w=v.writes();v.tick(1000);assert v.writes()==w
print('PASS dashboard reports committed value, definition drift repaired once without churn.')

# Save/load during clear or verification: recover from current engine state.
v=VM();v.start();v.tick(12);v.maxsta=120
for _ in range(8):
 v.tick()
 if v.f['naWatchPhase']==1:break
assert not v.has and v.f['naWatchPhase']==1;v.start();v.tick(12);v.health(6,6)
v=VM();v.delay=3;v.start();v.tick(1);v.start();v.tick(20);v.health();print('PASS save/reload mid-removal and mid-application; no duplicated effects.')
# A rate changes while awaiting active creation: next reconciliation uses updated target.
v=VM();v.delay=3;v.start();v.tick(1);v.maxsta=120;v.tick(6);v.health(6,6);print('PASS target change during asynchronous application is reconciled.')
v=VM();v.gl['swim']=0.;v.swimming=True;v.start();v.tick(12);v.health(0,4)
v.live[0]=0.;assert v.run('DashboardStat',[2])=='0%'
# New default and independent scaling. Use actual new PEX, not a mocked jump getter.
v=VM();v.gl['jump']=.1;v.start();v.tick(12);v.health(4,2);assert v.run('DashboardStat',[2])=='4%';assert v.run('DashboardStat',[14])=='2%';print('PASS new default: 20 extra Stamina -> 4% movement, 2% jump; separate dashboard.')
v.gl['rate']=.3;v.tick(12);v.health(6,2);v.gl['jump']=.05;v.tick(12);v.health(6,1);assert v.run('DashboardStat',[14])=='1%';print('PASS movement and jump sliders independent in both directions.')
v.gl['swim']=.15;v.swimming=True;v.tick(12);v.health(3,1);assert v.run('DashboardStat',[3])=='3%';v.swimming=False;v.tick(12);v.health(6,1);print('PASS swimming stays independent; land return preserves jump.')
v.gl['rate']=0;v.tick(12);v.health(0,1);v.gl['rate']=.3;v.gl['jump']=0;v.tick(12);v.health(6,0);assert v.run('DashboardStat',[14])=='0%';v.gl['rate']=0;v.tick(12);assert not v.has and v.live==[None,None];print('PASS zero independently disables movement or jump, both zero removes ability.')
v.gl['rate']=.2;v.gl['jump']=.1;v.tick(12);v.health(4,2);v.maxsta=120;v.tick(12);v.health(6,3);v.gl['enabled']=0;v.tick(12);assert v.run('DashboardStat',[14])=='0%' and not v.has;v.gl['enabled']=1;v.tick(12);v.health(6,3);print('PASS scaled Stamina and master toggle.')
# Migration: existing RC7 save has both live magnitudes 4, preserve Stamina and training fields.
v=VM();v.has=True;v.live=[4,4];v.defs=[4,4];v.gl['bonus']=4;v.f['appliedSpeed']=4;v.gl['jump']=.1;v.f.update(earnedStamina=20.,trainingTotal=34000.,trainingBaseApplied=20.,milestones=20);v.start();v.tick(12);v.health(4,2);assert (v.f['earnedStamina'],v.f['trainingTotal'],v.f['trainingBaseApplied'],v.f['milestones'])==(20.,34000.,20.,20);w=v.writes()
for _ in range(25):v.start();v.tick(1);v.health(4,2)
v.tick(1000);assert v.writes()==w;print('PASS RC7 migration, training fields unchanged, 25 healthy reloads and 1000 stable ticks.')
# New form missing only: .1 fallback, no unbound global read.
class MissingJump(VM):
 def call(self,o,n,args):
  if o=='Game' and n=='GetFormFromFile' and args[0]==0x813:return None
  return super().call(o,n,args)
v=MissingJump();v.start();v.tick(12);v.health(4,2);assert v.run('DashboardStat',[14])=='2%';print('PASS missing jump record fallback, no failed global read.')

# Older saves can have matching magnitudes on effects created with the old actor-value fields.
v=VM();v.has=True;v.live=[4,2];v.defs=[4,2];v.gl.update(jump=.1,bonus=2);v.f['appliedSpeed']=4
v.start();v.tick(12);v.health(4,2)
assert v.calls[('player','RemoveSpell')]==1 and v.f['effectRecordsRefreshed']
v.start();v.tick(12);v.health(4,2);assert v.calls[('player','RemoveSpell')]==1
print('PASS existing effects with matching magnitudes are reapplied once for the corrected records.')

def rows(v):
 return [v.run('DashboardStat',[i]) for i in (2,14)]

v=VM();v.gl.update(rate=.35,jump=.175);v.start();v.tick()
assert rows(v)==['Updating']*2
v.tick(10);v.health(7,3.5)
v.menu=True;v.maxsta=131;v.gl.update(rate=.2,jump=.1);v.tick(12)
w=v.writes()
for _ in range(50):assert rows(v)==['7%','3.5%']
assert v.writes()==w and not v.invalid_reads
v.menu=False;v.tick(12);v.health(8.2,4.1)
assert rows(v)==['8.2%','4.1%']
v.source_valid=False;assert rows(v)==['0%','0%']
v.source_valid=True;v.live[1]=None;assert rows(v)==['8.2%','0%']
v.form_valid=False;assert rows(v)==['Unavailable','0%']
print('PASS unresolvable handles, pending cast, repeated menu reads, fractional bonuses, inactive effects and invalid binding.')

for name, function in p.functions.items():
 types={field:info[0] for field,info in p.fields.items()}
 types.update(function['args']+function['locals'])
 for opcode, operands in function['ins']:
  values=operands[1:] if opcode in (23,24) else operands[2:] if opcode==25 else operands
  for tag,value in values:
   if tag==1:assert value in types or value=='self',(name,value)
  if opcode in range(15,20) and all(operand[0]==1 for operand in operands[1:]):
   left,right=(types[operand[1]] for operand in operands[1:])
   assert left==right,(name,operands,left,right)
print('PASS every variable-to-variable comparison uses matching Papyrus types.')

# The mock represents forms as values and will accept subclass arguments that
# the actual native Papyrus dispatcher rejects. Check the bytecode types here.
from patch import R
native_signatures={
 (23,'HasSpell'):'Form',
 (25,'GetFormEditorID'):'Form',
 (25,'GetFormModName'):'Form',
}
checked=0
for name, function in p.functions.items():
 types={field:info[0] for field,info in p.fields.items()}
 types.update(function['args']+function['locals'])
 for index, (opcode, operands) in enumerate(function['ins']):
  if opcode not in (23,25):
   continue
  method=operands[0 if opcode==23 else 1][1]
  expected=native_signatures.get((opcode,method))
  if expected is None:
   continue
  argument=operands[4]
  assert argument[0]==1 and types[argument[1]]==expected,(name,method,operands)
  cast, cast_operands=function['ins'][index-1]
  assert cast==14 and cast_operands[0]==R(argument[1]),(name,method)
  checked+=1
assert checked==7
print('PASS all seven affected native calls receive the exact declared Papyrus argument types.')
