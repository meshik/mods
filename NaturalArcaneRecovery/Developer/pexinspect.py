import struct
from pathlib import Path
class Pex:
 def __init__(self,b):
  self.b=b; self.p=0; self.functions={}; self.debug={}; self.objects=[]
  assert self.take(4)==bytes.fromhex('fa57c0de'); self.take(12)
  for _ in range(3): self.string()
  self.strings=[self.string() for _ in range(self.u16())]
  if self.u8():
   self.take(8)
   for _ in range(self.u16()):
    obj,state,name=self.ref(),self.ref(),self.ref(); typ=self.u8(); offset=self.p; n=self.u16(); lines=[self.u16() for _ in range(n)]; self.debug[(obj,state,name,typ)]=(offset,self.p,lines)
  for _ in range(self.u16()): self.take(3)
  for _ in range(self.u16()):
   obj=self.ref(); sizepos=self.p; size=self.u32(); start=self.p; self.ref(); self.ref(); self.take(4); self.ref()
   for _ in range(self.u16()): self.ref(); self.ref(); self.take(4); self.val()
   for _ in range(self.u16()):
    name=self.ref(); self.ref(); self.ref(); self.take(4); flag=self.u8()
    if flag&4: self.ref()
    else:
     if flag&1: self.fn(obj,'',name,1)
     if flag&2: self.fn(obj,'',name,2)
   for _ in range(self.u16()):
    state=self.ref()
    for _ in range(self.u16()): self.fn(obj,state,self.ref(),0)
   assert self.p==start+size-4,(self.p,start,size); self.objects.append((obj,sizepos,size))
  assert self.p==len(b),(self.p,len(b))
 def take(self,n):
  v=self.b[self.p:self.p+n]; assert len(v)==n; self.p+=n; return v
 def u8(self): return self.take(1)[0]
 def u16(self): return struct.unpack('>H',self.take(2))[0]
 def u32(self): return struct.unpack('>I',self.take(4))[0]
 def string(self): return self.take(self.u16()).decode('utf8','replace')
 def ref(self): return self.strings[self.u16()]
 def val(self):
  t=self.u8()
  if t==0: return (t,None)
  if t in (1,2): return (t,self.ref())
  if t==3: return (t,struct.unpack('>i',self.take(4))[0])
  if t==4: return (t,struct.unpack('>f',self.take(4))[0])
  if t==5: return (t,self.u8())
  raise ValueError(t)
 def fn(self,obj,state,name,typ):
  start=self.p; ret=self.ref(); self.ref(); self.take(5)
  args=[(self.ref(),self.ref()) for _ in range(self.u16())]; localpos=self.p; locals=[(self.ref(),self.ref()) for _ in range(self.u16())]; inspos=self.p; n=self.u16(); ins=[]
  counts=[0,3,3,3,3,3,3,3,3,3,2,2,2,2,2,3,3,3,3,3,1,2,2,3,2,3,1,3,3,3,2,2,3,3,4,4]
  for _ in range(n):
   p=self.p; op=self.u8(); vals=[self.val() for _ in range(counts[op])]
   if op in (23,24,25):
    count=self.val(); assert count[0]==3; vals.append(count); vals += [self.val() for _ in range(count[1])]
   ins.append((op,vals,p,self.p))
  self.functions[(obj,state,name,typ)]={'start':start,'end':self.p,'args':args,'locals':locals,'localpos':localpos,'inspos':inspos,'ins':ins,'ret':ret}
if __name__=='__main__':
 import sys
 p=Pex(Path(sys.argv[1]).read_bytes())
 for k,f in p.functions.items():
  if k[2].lower() in [x.lower() for x in sys.argv[2:]]:
   print(k, f['locals']); print('debug',p.debug.get(k));
   for i,(op,vals,a,b) in enumerate(f['ins']): print(i,hex(op),vals,a,b)
