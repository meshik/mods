"""Offline execution of the generated PEX. This does not emulate Skyrim's VM scheduler."""
from pathlib import Path
from pexinspect import Pex
import struct, math, copy
ROOT=Path(__file__).parent; D=ROOT.parent/'Data'
p=Pex((D/'Scripts'/'NAR_PlayerAlias.pex').read_bytes());fns={k[2]:f for k,f in p.functions.items()}
class VM:
 def __init__(self):
  self.f={'::State':'','memory':None,'blessing':None,'suppressed':False,'lastDay':-1.,'busy':False,'attempted':False,'lastPoll':-1.,'announced':False,'verifiedMemory':False,'lastGain':0.,'reportDays':0.,'reportGain':0.,'eligibility':'Unknown','::Enabled_var':'enabled','::Status_var':'status'}
  self.globs={'enabled':1.,'status':0.,**{f'g{k:x}':v for k,v in {0x803:15.,0x804:100.,0x805:.1,0x806:.2,0x807:.2,0x808:0.,0x809:1.,0x80a:15.,0x80b:15.}.items()}};self.base={'Magicka':100.,'Alteration':15.,'Restoration':15.};self.current=dict(self.base);self.attrReads=0;self.clock=100.;self.fever=-40.;self.has=True;self.perk=True;self.dead=False;self.controls=True;self.failWrite=False;self.failRemove=False;self.failAdd=False;self.real=None;self.game=None;self.notifications=[];self.writes=0;self.statusWrites=0;self.scans=0;self.spellWrites=0;self.names={'perk':'Arcane Interference','power':'Blessing of Discipline','other':'Unrelated spell','perk2':'Arcane Interference'};self.direct={'Skyrim.esm':'power'};self.directPerk={'Skyrim.esm':'perk'};self.forms={('Skyrim.esm',92):['perk'],('Enderal - Forgotten Stories.esm',92):[],('Skyrim.esm',22):['power'],('Enderal - Forgotten Stories.esm',22):[]}
  self.trace=[]
 def call(self,o,n,args):
  if o=='self':
   if n in ('RegisterForUpdate','RegisterForSingleUpdate'):self.real=args[0];return
   if n=='RegisterForSleep':self.sleep=True;return
   if n=='UnregisterForSleep':self.sleep=False;return
   if n=='UnregisterForUpdate':self.real=None;return
   if n in ('RegisterForUpdateGameTime','RegisterForSingleUpdateGameTime'):self.game=args[0];return
   if n=='UnregisterForUpdateGameTime':self.game=None;return
   return self.run(n,args)
  if o=='Game' and n=='GetPlayer':return 'player'
  if o=='Game' and n=='IsMovementControlsEnabled':return self.controls
  if o=='Game' and n=='GetFormFromFile':
   if args[1]=='NaturalArcaneRecovery.esp':
    k={0x801:'enabled',0x802:'status'}.get(args[0],f'g{args[0]:x}');return k if k in self.globs else None
   assert args[0] in (0x141d97,0xbedcf);return self.direct.get(args[1]) if args[0]==0x141d97 else self.directPerk.get(args[1])
  if o=='Utility' and n=='GetCurrentGameTime':return self.clock
  if o=='PO3_SKSEFunctions' and n=='GetAllFormsInMod':self.scans+=1;return self.forms.get(tuple(args[:2]))
  if o=='Debug' and n=='Notification':self.notifications.append(args[0]);return
  if o=='Debug' and n=='Trace':self.trace.append(args[0]);return
  if o in self.names and n=='GetName':return self.names[o]
  if o=='player':
   if n=='IsDead':return self.dead
   if n=='GetSpellCount':return int(self.has)
   if n=='GetNthSpell':return 'power' if self.has else None
   if n=='HasPerk':assert args==['perk'];return self.perk
   if n=='HasSpell':assert args==['power'];return self.has
   if n=='RemoveSpell':
    assert args==['power'];self.spellWrites+=1
    if self.failRemove:return False
    self.has=False;return True
   if n=='AddSpell':
    assert args==['power',False];self.spellWrites+=1
    if self.failAdd:return False
    self.has=True;return True
   if n=='GetBaseActorValue':self.attrReads+=1;return self.base[args[0]]
   if n=='GetActorValueMax':self.attrReads+=1;return self.current[args[0]]
   if n=='GetActorValue':
    if args==['LastFlattered']:return self.fever
    self.attrReads+=1;return self.current[args[0]]
   if n=='ModActorValue':assert args[0]=='LastFlattered';self.fever+=0 if self.failWrite else args[1];self.writes+=1;return
  if o in self.globs:
   if n=='GetValue':return self.globs[o]
   if n=='SetValue':self.globs[o]=args[0];self.statusWrites+=1;return
  raise AssertionError((o,n,args))
 def run(self,n,args=()):
  f=fns[n];loc={k:None for k,t in f['locals']};loc.update(zip([k for k,t in f['args']],args));loc['self']='self';types=dict(f['locals']+f['args'])
  def get(a):return loc[a[1]] if a[0]==1 and a[1] in loc else self.f[a[1]] if a[0]==1 else a[1]
  def put(a,v):
   if a[1] in loc:loc[a[1]]=v
   else:assert a[1] in self.f,a;self.f[a[1]]=v
  pc=0;steps=0
  while pc<len(f['ins']):
   steps+=1;assert steps<1000000
   op,a,*_=f['ins'][pc]
   if op==0:pass
   elif op in [1,2,4,6,7,8,9,15,16,17,18,19,27]:
    x,y=get(a[1]),get(a[2]);v={1:lambda:x+y,2:lambda:x+y,4:lambda:x-y,6:lambda:x*y,7:lambda:int(x/y),8:lambda:x/y,9:lambda:x%y,15:lambda:x==y,16:lambda:x<y,17:lambda:x<=y,18:lambda:x>y,19:lambda:x>=y,27:lambda:x+y}[op]();put(a[0],v)
   elif op==12:put(a[0],-get(a[1]))
   elif op in (13,14):
    v=get(a[1]);t=types.get(a[0][1],{'memory':'Perk','blessing':'Spell'}.get(a[0][1]))
    if op==14 and t=='String':v=str(v)
    if op==14 and t=='Int':v=int(v)
    if op==14 and t=='Spell' and v not in ('power','other',None):v=None
    if op==14 and t=='Perk' and v not in ('perk','perk2',None):v=None
    put(a[0],v)
   elif op==20:pc+=get(a[0]);continue
   elif op in [21,22]:
    if bool(get(a[0]))==(op==21):pc+=get(a[1]);continue
   elif op in [23,25]:
    o=get(a[1]) if op==23 else a[0][1];name=a[0][1] if op==23 else a[1][1];put(a[2],self.call(o,name,[get(x) for x in a[4:]]))
   elif op==26:return get(a[0])
   elif op==31:put(a[0],len(get(a[1])))
   elif op==32:put(a[0],get(a[1])[get(a[2])])
   else:raise AssertionError(op)
   pc+=1
 def start(self):
  self.run('OnInit');assert (self.real,self.game,self.sleep)==(10,1,True);self.run('OnUpdate')
 def hour(self,h=1.,event='OnUpdate'):
  self.clock+=h/24.;self.run(event,[False] if event=='OnSleepStop' else []);assert (self.real,self.game,self.sleep)==(10,1,True)
 def reload(self):
  self.run('OnPlayerLoadGame');assert (self.real,self.game,self.sleep)==(10,1,True);self.run('OnUpdate')
 def check(self,value):assert math.isclose(self.fever,value,abs_tol=1e-7),(self.fever,value)

def reports(v):return [x for x in v.trace if 'fever reduced' in x]
v=VM();v.start();assert not v.has and v.globs['status']==1 and not v.notifications and not v.trace
for i in range(5):v.hour();v.check(-40+.625*(i+1));assert not reports(v)
v.hour();v.check(-36.25);assert reports(v)==['Passive Fever Recovery: fever reduced by 3.75 points (combined).'];assert v.f['reportGain']==0;assert not v.notifications
for _ in range(6):v.hour(1,'OnUpdateGameTime')
v.check(-32.5);assert len(reports(v))==2;print('PASS: hourly writes, one report per six hourly updates.')
v=VM();v.start();v.hour(2);v.reload();assert not v.notifications and not v.trace;v.hour(4,'OnSleepStop');v.check(-36.25);assert len(reports(v))==1 and '3.75' in reports(v)[0];print('PASS: reload is silent and unreported gains and time survive.')
v=VM();v.start();v.hour(24,'OnSleepStop');v.check(-25);assert len(reports(v))==1 and '15 points' in reports(v)[0];w=v.writes;v.run('OnUpdate');v.run('OnUpdateGameTime');v.run('OnSleepStop',[False]);assert v.writes==w and len(reports(v))==1;print('PASS: 24-hour sleep gives one summary, overlapping callbacks do not duplicate.')
v=VM();v.start();v.fever=-.5;v.hour();v.check(0);assert not reports(v)
for _ in range(5):v.hour()
assert len(reports(v))==1 and '0.5 points' in reports(v)[0];w=v.writes
for _ in range(1000):v.hour()
assert v.writes==w and len(reports(v))==1;print('PASS: partial recovery reports actual gain, no zero-fever spam.')
v=VM();v.start();v.failWrite=True;v.hour();assert v.globs['status']==-4 and not reports(v);assert not v.notifications and v.trace==['Passive Fever Recovery: fever write not confirmed.'];v.failWrite=False
for _ in range(5):v.hour()
v.check(-36.875);assert len(reports(v))==1 and '3.13 points' in reports(v)[0];print('PASS: failed writes excluded from report, warnings preserved.')
v=VM();v.start();v.base.update(Magicka=200,Alteration=50,Restoration=50);v.hour(24,'OnSleepStop');v.check(-21.4);assert '18.6 points' in reports(v)[0];assert v.run('DashboardStat',[9])=='18.6';print('PASS: scaling and dashboard unchanged.')
v=VM();v.start();v.hour(3);v.globs['enabled']=0;v.hour(24);assert v.has and not reports(v);v.globs['enabled']=1;v.hour();assert not v.has;v.hour(3);v.check(-36.25);assert '3.75' in reports(v)[0];print('PASS: disabled time not credited; pending verified recovery retained.')
