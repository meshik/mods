"""Add a per-save jump-rate global and separate dashboard stat to RC7."""
from pathlib import Path
import struct as st
import json
from patch import Editor, Asm, R, S, I, F, B, N
from inspect_pex import Pex
ROOT=Path(__file__).resolve().parent
OUT=ROOT.parent/'local'/'rebuild'/'Data'
INPUT=ROOT/'Input'
JUMP_ID=0x813
SELF=R('self'); NIL=R('::NoneVar'); b=R('b')
def field(e,name,typ,value):
 p=e.p;e.edits.extend([(p.fieldpos,p.fieldpos+2,st.pack('>H',len(p.fields)+1)),(p.fieldend,p.fieldend,e.ref(name)+e.ref(typ)+b'\0'*4+e.enc(value))])
def add_fn(e,name,args,locals,ret,ins):
 u=lambda n:st.pack('>H',n)
 data=e.ref(name)+e.ref(ret)+e.ref('')+b'\0'*5+u(len(args))+b''.join(e.ref(n)+e.ref(t) for n,t in args)+u(len(locals))+b''.join(e.ref(n)+e.ref(t) for n,t in locals)+u(len(ins))+b''.join(bytes([op])+b''.join(e.enc(v) for v in vs) for op,vs in ins)
 e.edits.extend([(e.p.fncountpos,e.p.fncountpos+2,u(len(e.p.functions)+1)),(len(e.b),len(e.b),data)])
def verify(e,data,changed):
 q=Pex(data)
 for n,v in e.p.fields.items():assert q.fields[n]==v
 for n,f in e.p.functions.items():
  g=q.functions[n]
  if n not in changed:assert e.b[f['start']:f['end']]==data[g['start']:g['end']],n
  assert f['args']==g['args'] and f['ret']==g['ret']
 for n,f in q.functions.items():
  for i,(op,vs) in enumerate(f['ins']):
   if op in (20,21,22):assert 0<=i+vs[-1][1]<len(f['ins']),(n,i,vs)
 return q

def player(data:bytes)->bytes:
 e=Editor(data);p=e.p;field(e,'jumpRateSetting','GlobalVariable',N)
 # Cached form, as for the existing speed/swim/breath settings. Zero is valid.
 a=Asm([]);g=R('jumpRateSetting');r=R('r');a.eq(b,g,N);a.jf(b,'bound');a.static('Game','GetFormFromFile',R('form'),I(JUMP_ID),S('NaturalAthletics.esp'));a.emit(14,g,R('form'));a.label('bound');a.eq(b,g,N);a.jf(b,'read');a.emit(26,F(.1));a.label('read');a.call(g,'GetValue',r);a.lt(b,r,F(0));a.jf(b,'max');a.emit(26,F(0));a.label('max');a.gt(b,r,F(1));a.jf(b,'done');a.emit(26,F(1));a.label('done');a.emit(26,r)
 add_fn(e,'NAJumpRate',[],[('b','Bool'),('form','Form'),('r','Float')],'Float',a.finish())
 f=p.functions['Refresh'];assert f['ins'][44]==(6,[R('target'),R('extra'),R('rate')]);assert f['ins'][45]==(13,[R('speed'),R('target')])
 a=Asm(f['ins']);a.copy(0,44);a.label('old44');a.emit(6,R('speed'),R('extra'),R('rate'));a.label('old45');a.call(SELF,'NAJumpRate',R('rate'));a.emit(6,R('target'),R('extra'),R('rate'))
 # Existing swim optimisation compares swim rate to land rate, not jump rate!
 # Keep original land rate in `rate` by using a separate temporary instead.
 a.ins[-2][1][2]=R('::jumpRate');a.ins[-1][1][2]=R('::jumpRate');f['locals'].append(('::jumpRate','Float'))
 a.copy(46,len(f['ins']));e.replace('Refresh',a.finish())
 # Existing dashboard IDs and diagnostic row unchanged. ID 14 is jump target.
 f=p.functions['DashboardStat'];a=Asm(f['ins']);a.copy(0,38);a.label('old38');a.eq(b,R('id'),I(14));a.jt(b,'jump');a.j('old278');a.copy(39,len(f['ins']));a.label('jump');a.call(R('::Enabled_var'),'GetValue',R('v'));a.emit(17,b,R('v'),F(0));a.jt(b,'old84');a.call(R('p'),'GetActorValueMax',R('v'),S('Stamina'));a.emit(4,R('extra'),R('v'),R('base'));a.emit(17,b,R('extra'),F(0));a.jt(b,'old84');a.call(SELF,'NAJumpRate',R('rate'));a.emit(6,R('v'),R('extra'),R('rate'));a.j('old164');e.replace('DashboardStat',a.finish())
 result=e.finish();q=verify(e,result,{'Refresh','DashboardStat'});assert len(q.fields)==len(p.fields)+1;print('PASS all RC7 watchdog, training, breath and timer functions except target calculation/dashboard remain byte-identical.')
 return result

def menu(data:bytes)->bytes:
 e=Editor(data);p=e.p;field(e,'::Jump_var','String',S('Unavailable'));p.i=p.fieldend;count=p.u16();assert count==14
 for _ in range(count):p.ref();p.ref();p.ref();p.u32();assert p.u8()==7;p.ref()
 prop=e.ref('Jump')+e.ref('String')+e.ref('')+b'\0'*4+b'\x07'+e.ref('::Jump_var');e.edits.extend([(p.fieldend,p.fieldend+2,st.pack('>H',count+1)),(p.i,p.i,prop)])
 f=p.functions['RefreshStats'];a=Asm(f['ins']);a.assign(R('::Jump_var'),S('Unavailable'));a.copy(0,50);a.call(R('controller'),'DashboardStat',R('v'),I(14));a.assign(R('::Jump_var'),R('v'));a.copy(50,len(f['ins']))
 # Existing missing quest/controller branches jump directly to old50, skipping new read.
 e.replace('RefreshStats',a.finish());result=e.finish();verify(e,result,{'RefreshStats'});return result


def repair_effect_actor_values(data: bytes) -> bytes:
    """Move existing actor-value IDs out of the projectile field on three self effects."""
    expected = {0x01000805: 30, 0x01000806: 62, 0x01000810: 26}
    repaired = bytearray(data)
    changed = set()
    group = 24 + st.unpack_from("<I", data, 4)[0]
    while group < len(data):
        tag, size, signature = st.unpack_from("<4sI4s", data, group)
        assert tag == b"GRUP" and size >= 24
        if signature == b"MGEF":
            record = group + 24
            while record < group + size:
                signature, length, flags, form_id = st.unpack_from("<4sIII", data, record)
                assert signature == b"MGEF" and not flags & 0x40000
                start = record + 24
                end = start + length
                if form_id in expected:
                    while start < end:
                        field, field_length = st.unpack_from("<4sH", data, start)
                        start += 6
                        if field == b"DATA":
                            value, projectile, explosion, casting, delivery = st.unpack_from("<5I", data, start + 68)
                            assert field_length >= 88
                            assert (value, projectile, explosion, casting, delivery) == (0, expected[form_id], 0, 0, 0)
                            st.pack_into("<II", repaired, start + 68, projectile, 0)
                            changed.add(form_id)
                            break
                        start += field_length
                record = end
        group += size
    assert changed == set(expected)
    print("PASS corrected primary actor values and null projectiles for movement, jump, and endurance.")
    return bytes(repaired)

def esp(data:bytes)->bytes:
 # Append one GLOB to the existing group, retaining every existing record byte.
 def sub(t,v):return struct.pack('<4sH',t,len(v))+v
 import struct
 ts=struct.unpack_from('<I',data,4)[0];first=24+ts;assert data[first:first+4]==b'GRUP' and data[first+8:first+12]==b'GLOB'
 size=struct.unpack_from('<I',data,first+4)[0];end=first+size
 payload=sub(b'EDID',b'NA_JumpPerPoint\0')+sub(b'FNAM',b'f')+sub(b'FLTV',struct.pack('<f',.1))
 rec=struct.pack('<4sIIIIHH',b'GLOB',len(payload),0,0x01000813,0,44,0)+payload
 assert data[24:28]==b'HEDR';assert struct.unpack_from('<I',data,24+6+8)[0]==JUMP_ID
 b=bytearray(data);n=struct.unpack_from('<I',b,34)[0];struct.pack_into('<I',b,34,n+1);struct.pack_into('<I',b,38,JUMP_ID+1);struct.pack_into('<I',b,first+4,size+len(rec));b[end:end]=rec
 # Reverse the only changes and compare exact original bytes.
 rev=bytearray(b);del rev[end:end+len(rec)];struct.pack_into('<I',rev,34,n);struct.pack_into('<I',rev,38,JUMP_ID);struct.pack_into('<I',rev,first+4,size);assert bytes(rev)==data
 print('PASS ESP adds only NA_JumpPerPoint (0x813), default 0.1; every original record unchanged.')
 return repair_effect_actor_values(bytes(b))

def config():
 def header(text):return {'type':'header','text':text}
 def stat(prop,label,help=''):
  return {'type':'text','id':'stat'+prop,'text':label,'help':help,'valueOptions':{'propertyName':prop,'sourceForm':'NaturalAthletics.esp|809','scriptName':'NA_ConfigMenu'}}
 def toggle(label,fid,default,help):return {'type':'toggle','id':'setting'+format(fid,'x'),'text':label,'help':help,'valueOptions':{'sourceType':'GlobalValue','sourceForm':f'NaturalAthletics.esp|{fid:x}','defaultValue':default}}
 def slider(label,fid,default,lo,hi,step,decimals,help):return {'type':'slider','id':'setting'+format(fid,'x'),'text':label,'help':help,'valueOptions':{'sourceType':'GlobalValue','sourceForm':f'NaturalAthletics.esp|{fid:x}','defaultValue':default,'min':lo,'max':hi,'step':step,'formatString':'{'+str(decimals)+'}'}}
 def rate(label,fid,default):return slider(label,fid,default,0,1,.01,2,'Percent bonus per point of maximum Stamina above the baseline. Zero disables this bonus independently.')
 main=[header('Athletics settings'),toggle('Mod enabled',0x802,1,'Enable or disable Natural Athletics.'),slider('Starting Stamina',0x801,-1,-1,500,1,0,'Baseline maximum Stamina. -1 requests automatic baseline detection.'),rate('Movement speed per Stamina',0x808,.2),rate('Jump height per Stamina',0x813,.1),rate('Swimming speed per Stamina',0x80a,.2),rate('Breath duration per Stamina',0x80b,.2),header('Current statistics'),stat('Baseline','Starting Stamina'),stat('Maximum','Maximum Stamina'),stat('BaseStamina','Base Stamina'),stat('Land','Land target / speed / jump state','Land movement target and actual effect presence. Bracketed text indicates the last repair state.'),stat('Jump','Jump height target'),stat('Swim','Swimming speed target'),stat('Breath','Breath duration target')]
 training=[header('Endurance training'),toggle('Endurance training enabled',0x80c,1,'Earn permanent base Stamina through distance travelled.'),slider('Initial distance (m)',0x80d,1000,100,10000,50,0,'Distance required for the first milestone.'),slider('Distance increase per milestone (m)',0x812,50,0,1000,10,0,'Add this distance to each successive milestone requirement.'),slider('Stamina reward',0x80e,1,1,10,1,0,'Permanent base Stamina gained per milestone.'),toggle('Training notifications',0x80f,1,'Notify when a Stamina reward is verified.'),header('Training statistics'),stat('Earned','Stamina earned'),stat('AppliedTraining','Stamina applied'),stat('Milestones','Milestones'),stat('Distance','Total distance'),stat('Next','Next milestone distance'),stat('Remaining','Distance remaining'),stat('Progress','Milestone progress'),stat('TrainingStatus','Training status'),{'type':'text','text':'Refresh statistics','valueOptions':{'value':'click'},'action':{'type':'CallFunction','function':'ShowTrainingStats','sourceForm':'NaturalAthletics.esp|809','scriptName':'NA_ConfigMenu'}}]
 main[7]['position']=1
 training[6]['position']=1
 refresh=training.pop()
 training.insert(6,refresh)
 return {'modName':'NaturalAthletics','displayName':'Natural Athletics','pages':[{'pageDisplayName':'Athletics','cursorFillMode':'topToBottom','content':main},{'pageDisplayName':'Endurance Training','cursorFillMode':'topToBottom','content':training}]}
if __name__=='__main__':
 (OUT/'Scripts').mkdir(parents=True,exist_ok=True);(OUT/'Scripts/NA_PlayerAlias.pex').write_bytes(player((INPUT/'NA_PlayerAlias_RC7.pex').read_bytes()));(OUT/'Scripts/NA_ConfigMenu.pex').write_bytes(menu((INPUT/'NA_ConfigMenu.pex').read_bytes()));(OUT/'NaturalAthletics.esp').write_bytes(esp((INPUT/'NaturalAthletics.esp').read_bytes()));dest=OUT/'MCM/Config/NaturalAthletics/config.json';dest.parent.mkdir(parents=True,exist_ok=True);dest.write_text(json.dumps(config(),indent=2)+'\n');print('Built RC8.')
