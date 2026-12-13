from pathlib import Path
import struct as s, zipfile, re
from pexinspect import Pex
R=lambda x:(1,x); S=lambda x:(2,x); I=lambda x:(3,x); F=lambda x:(4,float(x)); B=lambda x:(5,int(x)); N=(0,None)
SELF=R('self'); NIL=R('::NoneVar')
def call(name,*args):return (23,[R(name),SELF,NIL,I(len(args)),*args])
def assign(name,val):return (13,[R(name),val])
class Editor:
 def __init__(self,data):
  self.data=data;self.p=Pex(data);self.strings=list(self.p.strings);self.edits=[];self.changed=set();self.added=[]
  p=Pex.__new__(Pex);p.b=data;p.p=16
  for _ in range(3):p.string()
  self.sp=p.p
  for _ in range(p.u16()):p.string()
  self.se=p.p
 def ref(self,x):
  if x not in self.strings:self.strings.append(x)
  return s.pack('>H',self.strings.index(x))
 def enc(self,a):
  t,v=a;return bytes([t])+(b'' if t==0 else self.ref(v) if t in (1,2) else s.pack('>i',v) if t==3 else s.pack('>f',v) if t==4 else bytes([v]))
 def f(self,name):return next(v for k,v in self.p.functions.items() if k[2]==name)
 def body(self,loc,ins):return s.pack('>H',len(loc))+b''.join(self.ref(n)+self.ref(t) for n,t in loc)+s.pack('>H',len(ins))+b''.join(bytes([op])+b''.join(self.enc(a) for a in args) for op,args in ins)
 def patch(self,name,changes):
  f=self.f(name);old=f['ins'];out=[];positions={}
  # Existing branches retain their original destinations after insertions/deletions.
  for j,(op,args,*_) in enumerate(old):
   positions[j]=len(out)
   new=changes.get(j,[(op,list(args))]);out.extend(new)
  positions[len(old)]=len(out)
  for j,(op,args,*_) in enumerate(old):
   if op in (20,21,22) and j not in changes:
    ix=positions[j];out[ix]=(op,args[:-1]+[I(positions[j+args[-1][1]]-ix)])
  # New branches use ('old', index) symbolic targets.
  for ix,(op,args) in enumerate(out):
   if op in (20,21,22) and args[-1][0]=='old':out[ix]=(op,args[:-1]+[I(positions[args[-1][1]]-ix)])
  self.edits.append((f['localpos'],f['end'],self.body(f['locals'],out)));self.changed.add(name)
 def add_event(self,name,args,ins):
  u=lambda n:s.pack('>H',n)
  self.added.append(self.ref(name)+self.ref('None')+self.ref('')+b'\0'*5+u(len(args))+b''.join(self.ref(n)+self.ref(t) for n,t in args)+self.body([('::NoneVar','None')],ins))
 def finish(self):
  obj,pos,size=self.p.objects[0]
  if self.added:
   first=min(f['start'] for f in self.p.functions.values()); countpos=first-4
   n=s.unpack_from('>H',self.data,countpos)[0];assert n==len(self.p.functions)
   self.edits.extend([(countpos,countpos+2,s.pack('>H',n+len(self.added))),(len(self.data),len(self.data),b''.join(self.added))])
  delta=sum(len(v)-(b-a) for a,b,v in self.edits if a>pos)
  self.edits.append((pos,pos+4,s.pack('>I',size+delta)))
  tail=b''.join(s.pack('>H',len(x.encode()))+x.encode() for x in self.strings[len(self.p.strings):]);self.edits.extend([(self.sp,self.sp+2,s.pack('>H',len(self.strings))),(self.se,self.se,tail)])
  data=self.data
  for a,b,v in sorted(self.edits,reverse=True):data=data[:a]+v+data[b:]
  q=Pex(data)
  for k,f in q.functions.items():
   for ix,(op,args,*_) in enumerate(f['ins']):
    if op in (20,21,22):assert 0<=ix+args[-1][1]<len(f['ins']),(k,ix,args)
   if k in self.p.functions and k[2] not in self.changed:
    old=self.p.functions[k];assert data[f['start']:f['end']]==self.data[old['start']:old['end']],k
  return data
# Persist only the reporting counters; the recovery ledger is unchanged.
root=Path(__file__).parent
path='Data/Scripts/NAR_PlayerAlias.pex'
e=Editor((root/'Input'/'NAR_PlayerAlias.pex').read_bytes())
p=Pex.__new__(Pex);p.b=e.data;p.strings=e.strings;p.p=e.p.objects[0][1]+4
p.ref();p.ref();p.take(4);p.ref();countpos=p.p;n=p.u16()
for _ in range(n):p.ref();p.ref();p.take(4);p.val()
fields=b''.join(e.ref(name)+e.ref('Float')+b'\0'*4+e.enc(F(0)) for name in ('reportDays','reportGain'))
e.edits.extend([(countpos,countpos+2,s.pack('>H',n+2)),(p.p,p.p,fields)])
# Accumulate only elapsed intervals already accepted by the existing recovery ledger.
# The amount is credited only after the actual actor-value write is verified.
refresh=e.f('Refresh')['ins']
assert refresh[69][1]==[R('lastDay'),R('now')]
assert refresh[88][1]==[R('lastGain'),R('value')]
changes={69:[(2,[R('reportDays'),R('reportDays'),R('elapsed')]),(13,[R('lastDay'),R('now')])],88:[(13,[R('lastGain'),R('value')]),(2,[R('reportGain'),R('reportGain'),R('value')])]}
changes.update({i:[] for i in range(89,122)})
e.patch('Refresh',changes)
# Report after Refresh, while the existing busy guard is still held.
pulse=e.f('Pulse')['ins'];assert pulse[25][1][0]==R('Refresh')
e.patch('Pulse',{24:[(25,[R('Debug'),R('Notification'),NIL,I(1),S('Natural Arcane Recovery v0.8: controller started.')])],25:[call('Refresh'),call('ReportBatch')]})
# Reuse v0.7's tested compact numeric formatter, with relative branches unchanged.
fmt=[(op,list(args)) for op,args,*_ in refresh[89:122]]
assert fmt[0][1]==[R('::fmt87v'),R('value')]
fmt[-2]=(27,[R('msg'),R('msg'),S(' points (combined).')])
# 0: check reporting interval; 1: early return; 2-4: snapshot and clear counters;
# 5-6: suppress zero-gain reports. Existing formatter follows at 7.
ins=[(16,[R('b'),R('reportDays'),F(.249)]),(21,[R('b'),I(7+len(fmt)-1)]),(13,[R('value'),R('reportGain')]),assign('reportDays',F(0)),assign('reportGain',F(0)),(17,[R('b'),R('value'),F(0)]),(21,[R('b'),I(len(fmt)+1)]),*fmt,(26,[N])]
loc=[(name,typ) for name,typ in e.f('Refresh')['locals'] if name in ('::NoneVar','b','value','msg') or name.startswith('::fmt87')]
e.added.append(e.ref('ReportBatch')+e.ref('None')+e.ref('')+b'\0'*5+s.pack('>H',0)+e.body(loc,ins))
result=e.finish();out=root/'package'/path;out.parent.mkdir(parents=True,exist_ok=True);out.write_bytes(result)
source=(root/'Input'/'NAR_PlayerAlias.psc').read_text().replace('String eligibility = "Unknown"','String eligibility = "Unknown"\nFloat reportDays = 0.0\nFloat reportGain = 0.0')
source=source.replace('v0.7: controller started.','v0.8: controller started.').replace('            Refresh()\n','            Refresh()\n            ReportBatch()\n')
source=source.replace('    lastDay = now\n    Float fever','    reportDays += elapsed\n    lastDay = now\n    Float fever')
source=source.replace('        Debug.Notification("Natural Arcane Recovery: fever reduced by " + (CompactNumber(actual)) + " points.")','        reportGain += actual')
source+='''\n; Reporting only: no changes to actor values or recovery timing.\nFunction ReportBatch()\n    If reportDays < 0.249\n        Return\n    EndIf\n    Float value = reportGain\n    reportDays = 0.0\n    reportGain = 0.0\n    If value > 0.0\n        Debug.Notification("Natural Arcane Recovery: fever reduced by " + CompactNumber(value) + " points (combined).")\n    EndIf\nEndFunction\n'''
src=out.parent/'Source'/'NAR_PlayerAlias.psc';src.parent.mkdir(exist_ok=True);src.write_text(source)
print('Built',len(result),'bytes; preserved all unmodified functions and prior field definitions.')
