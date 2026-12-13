"""Targeted RC6 watchdog patch for the uploaded RC5 PEX. Python 3 only."""
from pathlib import Path
import struct as st
from inspect_pex import Pex
R=lambda x:(1,x); S=lambda x:(2,x); I=lambda x:(3,x); F=lambda x:(4,float(x)); B=lambda x:(5,int(x)); N=(0,None)
class Editor:
 def __init__(self,b):self.b=b;self.p=Pex(b);self.strings=list(self.p.strings);self.edits=[]
 def ref(self,x):
  if x not in self.strings:self.strings.append(x)
  return st.pack('>H',self.strings.index(x))
 def enc(self,a):
  t,v=a;return bytes([t])+(b'' if t==0 else self.ref(v) if t in (1,2) else st.pack('>i',v) if t==3 else st.pack('>f',v) if t==4 else bytes([v]))
 def replace(self,name,ins):
  f=self.p.functions[name];body=st.pack('>H',len(f['locals']))+b''.join(self.ref(n)+self.ref(t) for n,t in f['locals'])+st.pack('>H',len(ins))+b''.join(bytes([op])+b''.join(self.enc(x) for x in args) for op,args in ins)
  self.edits.append((f['localpos'],f['end'],body))
 def finish(self):
  pos=self.p.objects[0][1];size=self.p.objects[0][2]+sum(len(v)-(z-a) for a,z,v in self.edits)
  self.edits.append((pos,pos+4,st.pack('>I',size)))
  tail=b''.join(st.pack('>H',len(x.encode()))+x.encode() for x in self.strings[len(self.p.strings):]);self.edits.extend([(self.p.sp,self.p.sp+2,st.pack('>H',len(self.strings))),(self.p.se,self.p.se,tail)])
  b=self.b
  for a,z,v in sorted(self.edits,reverse=True):b=b[:a]+v+b[z:]
  return b
class Asm:
 def __init__(self,old):self.ins=[];self.labels={};self.old=old
 def emit(self,op,*args):self.ins.append((op,list(args)))
 def label(self,k):assert k not in self.labels,k;self.labels[k]=len(self.ins)
 def j(self,k):self.emit(20,('label',k))
 def jt(self,b,k):self.emit(21,b,('label',k))
 def jf(self,b,k):self.emit(22,b,('label',k))
 def assign(self,d,v):self.emit(13,d,v)
 def eq(self,d,x,y):self.emit(15,d,x,y)
 def gt(self,d,x,y):self.emit(18,d,x,y)
 def lt(self,d,x,y):self.emit(16,d,x,y)
 def call(self,obj,name,d,*args):self.emit(23,R(name),obj,d,I(len(args)),*args)
 def static(self,cls,name,d,*args):self.emit(25,R(cls),R(name),d,I(len(args)),*args)
 def copy(self,start,end):
  for i in range(start,end):
   self.label('old'+str(i));op,args=self.old[i];args=list(args)
   if op in (20,21,22):args[-1]=('label','old'+str(i+args[-1][1]))
   self.emit(op,*args)
 def finish(self):
  for i,(op,args) in enumerate(self.ins):
   if op in (20,21,22) and args[-1][0]=='label':args[-1]=I(self.labels[args[-1][1]]-i)
  return self.ins

def build(data):
 e=Editor(data);p=e.p;f=p.functions['Refresh'];a=Asm(f['ins']);assert f['ins'][54][1][0]==R('RefreshBreath') and f['ins'][236][0]==26
 # Preserve every progression, baseline, swim and breath instruction exactly.
 a.copy(0,55)
 b=R('b');player=R('p');ability=R('::AthleticsAbility_var');nil=R('::NoneVar');speed=R('speed');target=R('target');old=R('old');has=R('has');force=R('forceRefresh');stamp=R('trainingApplied');installed=R('appliedSpeed');now=R('::retryNow');delta=R('::retryDelta');wanted=R('::wanted');sp=R('::ver0present');jp=R('::ver1present');m=R('::verbase');n=R('::vern');x=R('::defmag');version=R('::verversion');bonus=R('::CurrentBonus_var')
 a.static('Utility','IsInMenuMode',b);a.jt(b,'old236');a.call(player,'IsDead',b);a.jt(b,'old236')
 # Existing two-second update keeps progression responsive. Only once per ten
 # real seconds does it check ability ownership/effects, except on load or
 # the next tick of a successful removal. Negative elapsed handles clock reset.
 a.static('Utility','GetCurrentRealTime',now);a.jt(force,'check');a.lt(b,stamp,F(0));a.jt(b,'check');a.eq(b,installed,F(-2));a.jt(b,'check');a.emit(4,delta,now,stamp);a.lt(b,delta,F(0));a.jt(b,'check');a.lt(b,delta,F(10));a.jt(b,'old236')
 a.label('check');a.eq(b,ability,N);a.jf(b,'bound');a.static('Game','GetFormFromFile',R('form'),I(0x807),S('NaturalAthletics.esp'));a.emit(14,ability,R('form'));a.label('bound');a.eq(b,ability,N);a.jt(b,'retry');a.call(ability,'GetNumEffects',n);a.eq(b,n,I(2));a.jf(b,'retry')
 a.call(player,'HasSpell',has,ability)
 for i,pres in enumerate((sp,jp)):
  a.call(ability,'GetNthEffectMagicEffect',m,I(i));a.eq(b,m,N);a.jt(b,'retry');a.call(player,'HasMagicEffect',pres,m)
 a.gt(wanted,target,F(0));a.jt(wanted,'decide');a.gt(wanted,speed,F(0));a.label('decide');a.call(bonus,'GetValue',old)
 a.jf(has,'notOwned');a.jf(wanted,'remove')
 # Healthy stable path: no magnitude arrays, no spell mutations. On load,
 # refresh once to migrate stale RC5 magnitudes / runtime definition resets.
 a.jt(force,'remove');a.gt(b,speed,F(0));a.jf(b,'checkJump');a.jf(sp,'remove');a.label('checkJump');a.gt(b,target,F(0));a.jf(b,'checkTargets');a.jf(jp,'remove');a.label('checkTargets')
 for cached,desired in ((old,target),(installed,speed)):
  a.emit(4,delta,cached,desired);a.lt(b,delta,F(-.001));a.jt(b,'remove');a.gt(b,delta,F(.001));a.jt(b,'remove')
 a.j('retry')
 a.label('remove');a.assign(stamp,now);a.assign(force,B(False));a.call(player,'RemoveSpell',R('removed'),ability);a.call(player,'HasSpell',has,ability);a.jf(has,'removedOK');a.assign(installed,F(-1));a.j('old236');a.label('removedOK');a.assign(installed,F(-2));a.j('old236')
 a.label('notOwned');a.jt(sp,'maybeOrphan');a.jt(jp,'maybeOrphan');a.j('clear')
 # HasMagicEffect may see a dispelled/inactive instance. Only on the orphan
 # path use the Extender's non-array active check to distinguish it. Never
 # treat an absent reader as proof that effects are gone.
 a.label('maybeOrphan');a.static('SKSE','GetPluginVersion',version,S("powerofthree's Papyrus Extender"));a.lt(b,version,I(0));a.jt(b,'orphan')
 for i,pres in enumerate((sp,jp)):
  a.call(ability,'GetNthEffectMagicEffect',m,I(i));a.static('PO3_SKSEFunctions','HasActiveMagicEffect',pres,player,m)
 a.jt(sp,'orphan');a.jt(jp,'orphan');a.j('clear')
 a.label('orphan');a.assign(stamp,now);a.assign(force,B(False));a.assign(installed,F(-1));a.call(player,'DispelSpell',R('removed'),ability);a.j('old236')
 a.label('clear');a.assign(stamp,now);a.assign(force,B(False));a.assign(installed,F(-1));a.eq(b,old,F(0));a.jt(b,'zeroed');a.call(bonus,'SetValue',nil,F(0));a.label('zeroed');a.jt(wanted,'add');a.assign(installed,F(0));a.j('old236')
 a.label('add');a.call(ability,'SetNthEffectMagnitude',nil,I(0),speed);a.call(ability,'SetNthEffectMagnitude',nil,I(1),target)
 for i,desired in ((0,speed),(1,target)):
  a.call(ability,'GetNthEffectMagnitude',x,I(i));a.emit(4,delta,x,desired);a.lt(b,delta,F(-.001));a.jt(b,'old236');a.gt(b,delta,F(.001));a.jt(b,'old236')
 a.call(player,'AddSpell',R('added'),ability,B(False));a.call(player,'HasSpell',has,ability);a.jf(has,'old236');a.call(bonus,'SetValue',nil,target);a.assign(installed,speed);a.j('old236')
 a.label('retry');a.assign(stamp,now);a.assign(force,B(False));a.label('old235');a.label('old236');a.emit(26,N)
 e.replace('Refresh',a.finish())
 # Replace optional handle-based MCM readout with independent effect presence.
 f=p.functions['DashboardStat'];a=Asm(f['ins']);a.copy(0,198);a.eq(R('::displayb'),ability,N);a.jt(R('::displayb'),'old342');a.call(ability,'GetNumEffects',R('::displayn'));a.eq(R('::displayb'),R('::displayn'),I(2));a.jf(R('::displayb'),'old342')
 for i,pres in enumerate((R('::display0present'),R('::display1present'))):
  a.call(ability,'GetNthEffectMagicEffect',R('::displaybase'),I(i));a.eq(R('::displayb'),R('::displaybase'),N);a.jt(R('::displayb'),'old342');a.call(player,'HasMagicEffect',pres,R('::displaybase'));a.jt(pres,'present'+str(i));a.assign(R('::displayPart'),S('absent'));a.j('append'+str(i));a.label('present'+str(i));a.assign(R('::displayPart'),S('present'));a.label('append'+str(i));a.emit(27,R('s'),R('s'),R('::displayPart'))
  if i==0:a.emit(27,R('s'),R('s'),S(' / '))
 a.j('old343');a.copy(342,len(f['ins']));e.replace('DashboardStat',a.finish())
 out=e.finish();q=Pex(out);assert q.fields==p.fields and q.functions.keys()==p.functions.keys()
 for name,f in p.functions.items():
  g=q.functions[name];assert f['args']==g['args'] and f['locals']==g['locals'] and f['ret']==g['ret']
  if name not in ('Refresh','DashboardStat'):assert data[f['start']:f['end']]==out[g['start']:g['end']],name
  for i,(op,v) in enumerate(g['ins']):
   if op in (20,21,22):assert 0<=i+v[-1][1]<len(g['ins']),(name,i,v)
 return out
if __name__=='__main__':
 import sys
 src=Path(sys.argv[1]);dst=Path(sys.argv[2]);dst.parent.mkdir(parents=True,exist_ok=True);dst.write_bytes(build(src.read_bytes()));print('Patched',dst,'; all other functions and fields preserved.')
