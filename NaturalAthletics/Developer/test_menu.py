"""Validate installed menu bindings and the new dashboard property wiring."""
from pathlib import Path
import json,struct
from inspect_pex import Pex
ROOT=Path(__file__).resolve().parent.parent
p=Pex((ROOT/'Data/Scripts/NA_ConfigMenu.pex').read_bytes());p.i=p.fieldend;props={}
for _ in range(p.u16()):
 name=p.ref();typ=p.ref();p.ref();p.u32();flag=p.u8();assert flag==7;props[name]=p.ref();assert p.fields[props[name]][0]==typ
assert props['Jump']=='::Jump_var' and len(props)==15
# All properties are bound to unique dashboard IDs, including new ID 14.
f=p.functions['RefreshStats']['ins'];bound={}
for i,(op,args) in enumerate(f):
 if op==23 and args[0][1]=='DashboardStat':
  assert f[i+1][0]==13;bound[f[i+1][1][0][1]]=args[-1][1]
assert set(bound)==set(props.values()) and set(bound.values())==set(range(15)) and bound['::Jump_var']==14
# Failed quest/controller resolutions land at return and leave all values unavailable.
for i,(op,args) in enumerate(f):
 if op==21:assert f[i+args[-1][1]][0]==26
# Validate each control against actual plugin record IDs and auto properties.
c=json.loads((ROOT/'Data/MCM/Config/NaturalAthletics/config.json').read_text());controls=[x for page in c['pages'] for x in page['content']];ids=[x['id'] for x in controls if 'id' in x];assert len(ids)==len(set(ids))
raw=(ROOT/'Data/NaturalAthletics.esp').read_bytes();records={}
def read(lo,hi):
 while lo<hi:
  t,n=struct.unpack_from('<4sI',raw,lo)
  if t==b'GRUP':read(lo+24,lo+n);lo+=n;continue
  fid=struct.unpack_from('<I',raw,lo+12)[0];records[fid&0xffffff]=(t,raw[lo+24:lo+24+n]);lo+=24+n
 assert lo==hi
read(0,len(raw));assert records[0x813][0]==b'GLOB' and records[0x809][0]==b'QUST'
for x in controls:
 v=x.get('valueOptions',{});form=v.get('sourceForm')
 if v.get('sourceType')=='GlobalValue':assert records[int(form.split('|')[1],16)][0]==b'GLOB'
 if 'propertyName' in v:assert v['propertyName'] in props and form=='NaturalAthletics.esp|809'
 if 'action' in x:assert x['action']['function'] in p.functions
assert {v['valueOptions']['propertyName'] for v in controls if 'propertyName' in v.get('valueOptions',{})}==set(props)
assert sum(x.get('valueOptions',{}).get('sourceForm')=='NaturalAthletics.esp|813' for x in controls)==1
print('PASS 15 dashboard property/ID bindings, absent-controller branches, all MCM controls and source forms, new jump slider, and plugin record boundaries.')
