"""Execute the patched Refresh and DashboardStat PEX with mocked native calls.
Training and breath routines are not mocked as proof of behavior: their original
binary bodies and invocation sequence are checked separately by the builder.
"""
from pathlib import Path
from collections import Counter
import sys, math
from inspect_pex import Pex
p=Pex(Path(sys.argv[1]).read_bytes())
class VM:
 def __init__(self):
  self.f={n:v[1] for n,(t,fl,v) in p.fields.items()};self.f.update({'::Enabled_var':'enabled','::StartingStamina_var':'baseline','::ResolvedBaseline_var':'resolved','::CurrentBonus_var':'bonus','::AthleticsAbility_var':'ability','rateSetting':'rate'})
  self.gl={'enabled':1.,'baseline':90.,'resolved':90.,'bonus':0.,'rate':.2,'swim':.2,'breath':.2};self.maxsta=110.;self.clock=0.;self.has=False;self.live=[None,None];self.defs=[0.,0.];self.stale=[False,False];self.calls=Counter();self.menu=False;self.dead=False;self.swimming=False;self.extender=True;self.failadd=False;self.failremove=False;self.faildef=False;self.linger=False;self.faildispel=False;self.unrelated={'armor':25};self.timer=None
 def call(self,o,n,args):
  self.calls[(o,n)]+=1
  if o=='self':
   if n in ('RefreshTraining','RefreshBreath','ResetTrainingSample','UnregisterForUpdate'):return None
   if n=='RegisterForSingleUpdate':self.timer=args[0];return None
   if n=='ReadRate':return self.gl[{2058:'swim',2059:'breath'}[args[0]]]
   return self.run(n,args)
  if o=='Game':
   if n=='GetPlayer':return 'player'
   if n=='GetFormFromFile':return {0x807:'ability',0x808:'rate'}[args[0]]
  if o=='Utility':return {'IsInMenuMode':self.menu,'GetCurrentRealTime':self.clock}[n]
  if o=='SKSE' and n=='GetPluginVersion':return 1 if self.extender else -1
  if o=='PO3_SKSEFunctions' and n=='HasActiveMagicEffect':return self.live[args[1]] is not None
  if o in self.gl:
   if n=='GetValue':return self.gl[o]
   if n=='SetValue':self.gl[o]=args[0];return None
  if o=='ability':
   if n=='GetNumEffects':return 2
   if n=='GetNthEffectMagicEffect':return args[0]
   if n=='SetNthEffectMagnitude':
    if not self.faildef:self.defs[args[0]]=args[1]
    return None
   if n=='GetNthEffectMagnitude':return self.defs[args[0]]
  if o=='player':
   if n=='GetActorValueMax':return self.maxsta
   if n=='IsSwimming':return self.swimming
   if n=='IsDead':return self.dead
   if n=='HasSpell':return self.has
   if n=='HasMagicEffect':return self.live[args[0]] is not None or self.stale[args[0]]
   if n=='RemoveSpell':
    if self.failremove:return False
    self.has=False
    if not self.linger:self.live=[None,None]
    return True
   if n=='DispelSpell':
    if self.faildispel:return False
    self.live=[None,None];return True
   if n=='AddSpell':
    if self.failadd:return False
    assert not self.has and self.live==[None,None], 'attempt to stack'
    self.has=True;self.live=[v if v>0 else None for v in self.defs];return True
  raise AssertionError((o,n,args))
 def run(self,name,args=()):
  f=p.functions[name];loc={n:None for n,t in f['locals']};loc.update(zip((n for n,t in f['args']),args));loc['self']='self';types=dict(f['locals']+f['args']);ip=0
  def get(v):return (loc[v[1]] if v[1] in loc else self.f[v[1]]) if v[0]==1 else v[1]
  def put(a,v):
   if a[1] in loc:loc[a[1]]=v
   else:self.f[a[1]]=v
  for _ in range(1000):
   op,a=f['ins'][ip];nxt=ip+1
   if op in (1,2,3,4,5,6,7,8,9,15,16,17,18,19,27):
    x,y=get(a[1]),get(a[2]);v={1:lambda:x+y,2:lambda:x+y,3:lambda:x-y,4:lambda:x-y,5:lambda:x*y,6:lambda:x*y,7:lambda:int(x/y),8:lambda:x/y,9:lambda:x%y,15:lambda:x==y,16:lambda:x<y,17:lambda:x<=y,18:lambda:x>y,19:lambda:x>=y,27:lambda:x+y}[op]();put(a[0],v)
   elif op in (13,14):
    v=get(a[1]);t=types.get(a[0][1],p.fields.get(a[0][1],('',))[0]);v=(int(v) if t=='Int' else str(v) if t=='String' else float(v) if t=='Float' else v) if op==14 else v;put(a[0],v)
   elif op==20:nxt=ip+a[0][1]
   elif op in (21,22):
    if bool(get(a[0]))==(op==21):nxt=ip+a[1][1]
   elif op==23:put(a[2],self.call(get(a[1]),a[0][1],[get(x) for x in a[4:]]))
   elif op==25:put(a[2],self.call(a[0][1],a[1][1],[get(x) for x in a[4:]]))
   elif op==26:return get(a[0])
   else:raise AssertionError((name,ip,op))
   ip=nxt
  raise AssertionError('loop')
 def tick(self,n=1):
  for _ in range(n):self.clock+=2;self.run('OnUpdate');assert self.timer==2
 def healthy(self,s=4,j=4):
  assert self.has and all(math.isclose(x,y,abs_tol=.0001) if y else x is None for x,y in zip(self.live,(s,j))),(self.has,self.live,s,j)
  assert math.isclose(self.gl['bonus'],j,abs_tol=.0001)
 def writes(self):return sum(self.calls[('player',k)] for k in ('AddSpell','RemoveSpell','DispelSpell'))+self.calls[('ability','SetNthEffectMagnitude')]
v=VM();v.tick();v.healthy();assert v.run('DashboardStat',[2])=='4% / present / present';w=v.writes();v.tick(1000);assert v.writes()==w and v.calls[('player','HasMagicEffect')]==404 and v.calls[('PO3_SKSEFunctions','HasActiveMagicEffect')]==0;print('PASS missing ability restored; 1000 stable ticks: two presence checks per 10 seconds, no mutations or Extender queries.')
v.live=[None,None];v.tick(5);assert not v.has;v.tick();v.healthy();print('PASS stale spell ownership with missing effects: remove then automatically restore next tick.')
v.live[1]=None;v.tick(6);v.healthy();print('PASS missing one of two effects repaired.')
v.has=False;v.live=[None,None];v.tick(6);v.healthy();print('PASS externally removed spell returns automatically.')
v.maxsta=120;v.tick(6);v.healthy(6,6);v.gl['swim']=.1;v.swimming=True;v.tick(6);v.healthy(3,6);v.swimming=False;v.tick(6);v.healthy(6,6);print('PASS target changes and swimming rates preserved.')
v.gl['enabled']=0;v.tick(6);assert not v.has and v.live==[None,None];w=v.writes();v.tick(50);assert v.writes()==w;v.gl['enabled']=1;v.tick(6);v.healthy(6,6);print('PASS disabling does not resurrect ability; enabling automatically restores.')
v=VM();v.has=True;v.live=[2,2];v.defs=[0,0];v.gl['bonus']=4;v.f['appliedSpeed']=4;v.run('OnPlayerLoadGame');v.tick(2);v.healthy();print('PASS prior stale 2% magnitudes replaced on initial load.')
v=VM();v.has=False;v.stale=[True,True];v.tick();v.healthy();print('PASS inactive stale records do not block restoration when Extender confirms inactivity.')
v=VM();v.has=False;v.live=[2,2];v.faildispel=True;v.tick(50);assert not v.has and v.calls[('player','AddSpell')]==0;v.faildispel=False;v.tick(12);v.healthy();print('PASS genuine orphan does not stack; targeted cleanup then restoration.')
v=VM();v.failadd=True;v.tick(100);assert v.calls[('player','AddSpell')]==20;v.failadd=False;v.tick(5);v.healthy();print('PASS failed additions retry only every 10 seconds, recover when engine accepts.')
v=VM();v.faildef=True;v.tick(100);assert v.calls[('player','AddSpell')]==0;v.faildef=False;v.tick(5);v.healthy();print('PASS bad spell-definition writes never apply incorrect definition; later recovery.')
v=VM();v.has=True;v.live=[2,2];v.gl['bonus']=4;v.f['appliedSpeed']=4;v.failremove=True;v.tick();v.tick(10);assert v.has and v.calls[('player','AddSpell')]==0;v.failremove=False;v.tick(6);v.healthy();print('PASS failed removal is retried without stacking or broad dispel.')
v=VM();v.menu=True;v.tick(100);assert not v.has and v.writes()==0;v.menu=False;v.tick();v.healthy();v.extender=False;v.has=False;v.live=[None,None];v.tick(5);v.healthy();assert v.unrelated=={'armor':25};print('PASS menu deferral, normal recovery independent of Extender, unrelated state untouched.')
