from pathlib import Path
import struct as s
class Pex:
 def __init__(self,b):
  self.b=b;self.i=16;self.functions={};self.fields={};self.objects=[]
  self.header=[self.string() for _ in range(3)];self.sp=self.i;self.strings=[self.string() for _ in range(self.u16())];self.se=self.i
  debug=self.u8();assert debug==0,debug
  for _ in range(self.u16()):self.ref();self.u8()
  for _ in range(self.u16()):
   name=self.ref();szpos=self.i;size=self.u32();end=szpos+size;self.objects.append((name,szpos,size));parent=self.ref();doc=self.ref();flags=self.u32();state=self.ref();self.fieldpos=self.i
   for _ in range(self.u16()):
    n=self.ref();t=self.ref();fl=self.u32();self.fields[n]=(t,fl,self.val())
   self.fieldend=self.i
   for _ in range(self.u16()):
    n=self.ref();t=self.ref();doc=self.ref();fl=self.u32();p=self.u8()
    if p&4:self.ref()
    else:
     if p&1:self.fn(name,'property',n+'get')
     if p&2:self.fn(name,'property',n+'set')
   for _ in range(self.u16()):
    st=self.ref();self.fncountpos=self.i
    for _ in range(self.u16()):self.fn(name,st,self.ref())
   assert self.i==end,(self.i,end)
  assert self.i==len(b),(self.i,len(b))
 def take(self,n):r=self.b[self.i:self.i+n];assert len(r)==n;self.i+=n;return r
 def u8(self):return self.take(1)[0]
 def u16(self):return s.unpack('>H',self.take(2))[0]
 def u32(self):return s.unpack('>I',self.take(4))[0]
 def string(self):return self.take(self.u16()).decode()
 def ref(self):return self.strings[self.u16()]
 def val(self):
  t=self.u8();return (t,None if t==0 else self.ref() if t in (1,2) else s.unpack('>i',self.take(4))[0] if t==3 else s.unpack('>f',self.take(4))[0] if t==4 else self.u8() if t==5 else (_ for _ in ()).throw(ValueError(t)))
 def fn(self,obj,state,name):
  start=self.i;ret=self.ref();doc=self.ref();flags=self.u32();fl=self.u8();args=[(self.ref(),self.ref()) for _ in range(self.u16())];localpos=self.i;loc=[(self.ref(),self.ref()) for _ in range(self.u16())];ins=[]
  counts=[0,3,3,3,3,3,3,3,3,3,2,2,2,2,2,3,3,3,3,3,1,2,2,4,3,4,1,3,3,3,2,2,3,3,4,4]
  for _ in range(self.u16()):
   op=self.u8();v=[self.val() for _ in range(counts[op])]
   if op in (23,24,25):v += [self.val() for _ in range(v[-1][1])]
   ins.append((op,v))
  self.functions[name]=dict(start=start,end=self.i,localpos=localpos,args=args,locals=loc,ins=ins,ret=ret,state=state)
if __name__=='__main__':
 import sys
 p=Pex(Path(sys.argv[1]).read_bytes());print(p.header,p.objects,p.fields);print(p.functions.keys())
 for name in sys.argv[2:]:
  f=p.functions[name];print(name,f['args'],f['locals']);print(*[(i,op,v) for i,(op,v) in enumerate(f['ins'])],sep='\n')
