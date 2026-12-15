"""Build Natural Athletics RC8.5 from the RC7 inputs."""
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


def check_magnitude(asm, value, target, failure):
    delta = R('::retryDelta')
    asm.emit(4, delta, value, target)
    asm.lt(b, delta, F(-.001))
    asm.jt(b, failure)
    asm.gt(b, delta, F(.001))
    asm.jt(b, failure)


def applied_effects(data: bytes) -> bytes:
    editor = Editor(data)
    functions = editor.p.functions
    migrated = R('effectRecordsRefreshed')
    field(editor, migrated[1], 'Bool', B(False))

    refresh = functions['Refresh']
    instructions = refresh['ins']
    ability = R('::AthleticsAbility_var')
    expected_effect = R('::verbase')
    effect_checks = {
        i: args[1]
        for i, (op, args) in enumerate(instructions)
        if op == 15 and args[-1] == R('form')
    }
    assert len(effect_checks) == 2
    replace = next(i for i, instruction in enumerate(instructions)
                   if instruction == (13, [R('naWatchPhase'), I(1)])) - 3
    assert instructions[replace][1][0] == R('NASetDefinition')
    audit = instructions.index((4, [R('::retryDelta'), R('appliedSpeed'), R('speed')]))
    applied = instructions.index((13, [R('appliedSpeed'), R('::ver0mag')]))
    off = instructions.index((13, [R('appliedSpeed'), F(0)]))
    asm = Asm(instructions)
    for i, (op, args) in enumerate(instructions):
        # RC7 offsets refer to the fixed input after player(). Do not pass
        # ActiveMagicEffect objects through Papyrus, even for periodic audits.
        if i == 144:
            assert instructions[148][1][0] == R('NAReadMagnitude')
            # Compare both definitions on load / sparse audit. Rebuild only
            # on drift, never just because an instance cannot be inspected.
            for index, desired in enumerate(('speed', 'target')):
                asm.call(ability, 'GetNthEffectMagnitude', R('::defmag'), I(index))
                check_magnitude(asm, R('::defmag'), R(desired), f'old{replace}')
            asm.j('old266')
        elif 145 <= i < 188 or 213 <= i < 219:
            # Retain DispelSpell(our ability) and bounded retries for orphans.
            continue
        elif i == 223:
            assert args == [R('naWatchPhase'), I(2)]
            asm.assign(migrated, B(False))
            asm.copy(i, i + 1)
        elif i == 231:
            assert args == [R('::uncertain'), B(False)]
            continue
        elif i == 321:
            # Changes to Stamina or swimming during the four-second window
            # get one immediate retry. Repeated drift uses normal backoff.
            asm.label('old321')
            asm.eq(b, R('naWatchFailures'), I(0))
            asm.jf(b, 'backoff')
            asm.assign(R('naWatchFailures'), I(1))
            asm.j(f'old{replace}')
            asm.label('backoff')
            asm.emit(op, *args)
        elif i in (236, 251):
            # A definition edit or slider change between AddSpell and the
            # verification tick must never be recorded as a successful add.
            assert instructions[i+3][1][0] == R('NAReadMagnitude')
            asm.label(f'old{i}')
            mag, desired = ('::ver0mag', 'speed') if i == 236 else ('::ver1mag', 'target')
            check_magnitude(asm, R(mag), R(desired), 'old321')
        elif 236 < i < 247 or 251 < i < 262:
            continue
        elif i in effect_checks:
            asm.label(f'old{i}')
            asm.emit(14, expected_effect, R('form'))
            asm.eq(b, effect_checks[i], expected_effect)
        elif i in (audit, applied, off):
            asm.label(f'old{i}')
            if i == audit:
                # Reapply once on an existing save so old effects use the corrected records.
                asm.jf(migrated, f'old{replace}')
            else:
                asm.assign(migrated, B(True))
            asm.emit(op, *args)
        else:
            asm.copy(i, i + 1)
    refresh['locals'] = [pair for pair in refresh['locals'] if pair[0] != '::uncertain']
    editor.replace('Refresh', asm.finish())

    # Preserve old entry points for save compatibility, with no native calls.
    for name, result in (('NAReadMagnitude', F(-1)), ('NAClearOwnOrphans', N)):
        functions[name]['locals'] = []
        editor.replace(name, [(26, [result])])

    dashboard = functions['DashboardStat']
    instructions = dashboard['ins']
    # Keep the existing formatter and all non-athletics dashboard IDs.
    dashboard['locals'] = [
        (name, kind) for name, kind in dashboard['locals']
        if not name.startswith(('::display', 'display'))
    ] + [('effectIndex', 'Int'), ('effect', 'MagicEffect'), ('version', 'Int'), ('expected', 'MagicEffect')]
    asm = Asm(instructions)
    asm.copy(0, 46)
    asm.label('old46')
    asm.assign(R('effectIndex'), I(0))
    asm.j('liveEffect')
    asm.copy(66, 197)
    asm.emit(26, R('s'))
    asm.copy(249, 281)
    asm.label('old281')
    asm.assign(R('effectIndex'), I(1))
    asm.label('liveEffect')
    asm.eq(b, ability, N)
    asm.jt(b, 'old280')
    asm.call(ability, 'GetNumEffects', R('count'))
    asm.eq(b, R('count'), I(2))
    asm.jf(b, 'old280')
    asm.emit(1, R('count'), R('effectIndex'), I(0x805))
    asm.static('Game', 'GetFormFromFile', R('form'), R('count'), S('NaturalAthletics.esp'))
    asm.emit(14, R('expected'), R('form'))
    asm.call(ability, 'GetNthEffectMagicEffect', R('effect'), R('effectIndex'))
    asm.eq(b, R('effect'), N)
    asm.jt(b, 'old280')
    asm.eq(b, R('effect'), R('expected'))
    asm.jf(b, 'old280')
    asm.static('SKSE', 'GetPluginVersion', R('version'), S("powerofthree's Papyrus Extender"))
    asm.lt(b, R('version'), I(0))
    asm.jt(b, 'old280')
    asm.call(SELF, 'NAEffectActive', b, R('p'), R('effect'), R('version'))
    asm.jf(b, 'old86')  # No active effect contributes zero.
    # A menu can open between removal, addition and verification. Never
    # show the next target or the previous bonus for an unverified cast.
    asm.static('PO3_SKSEFunctions', 'HasActiveSpell', b, R('p'), ability)
    asm.jf(b, 'old86')
    asm.jf(migrated, 'pending')
    asm.eq(b, R('naWatchPhase'), I(0))
    asm.jf(b, 'pending')
    asm.eq(b, R('effectIndex'), I(0))
    asm.jf(b, 'jumpValue')
    asm.assign(R('v'), R('appliedSpeed'))
    asm.j('formatBonus')
    asm.label('jumpValue')
    asm.eq(b, R('::CurrentBonus_var'), N)
    asm.jt(b, 'old280')
    asm.call(R('::CurrentBonus_var'), 'GetValue', R('v'))
    asm.label('formatBonus')
    asm.lt(b, R('v'), F(0))
    asm.jt(b, 'old280')
    asm.j('old166')
    asm.label('pending')
    asm.emit(26, S('Updating'))
    editor.replace('DashboardStat', asm.finish())
    result = editor.finish()
    verify(editor, result, {'Refresh', 'NAReadMagnitude', 'NAClearOwnOrphans', 'DashboardStat'})
    return result


def fix_native_argument_types(data: bytes) -> bytes:
    editor = Editor(data)
    # Papyrus bytecode must upcast object arguments to the native parameter type.
    # A compiled PSC inserts these casts automatically.
    functions = {
        'Refresh': (('HasSpell',), '::AthleticsAbility_var', 'Form', 3),
        'SyncTrainingAbility': (('HasSpell',), 'trainAbility', 'Form', 2),
        'ReadBaseline': (('GetFormEditorID', 'GetFormModName'), 'race', 'Form', 2),
    }
    for name, (callees, value, param_type, count) in functions.items():
        function = editor.p.functions[name]
        instructions = function['ins']
        native_arg = R('::nativeArg')
        function['locals'].append((native_arg[1], param_type))
        asm = Asm(instructions)
        patched = 0
        for i, (op, args) in enumerate(instructions):
            method = args[0][1] if op == 23 else args[1][1] if op == 25 else None
            if method not in callees:
                asm.copy(i, i + 1)
                continue
            assert args[4] == R(value), (name, method, args)
            asm.label(f'old{i}')
            asm.emit(14, native_arg, R(value))
            asm.emit(op, *args[:4], native_arg, *args[5:])
            patched += 1
        assert patched == count, (name, patched)
        editor.replace(name, asm.finish())
    result = editor.finish()
    verify(editor, result, functions)
    return result


def repair_effect_actor_values(data: bytes) -> bytes:
    """Correct the actor values and label each athletics effect in Active Effects."""
    expected = {0x01000805: 30, 0x01000806: 62, 0x01000810: 26}
    display = {
        0x01000805: {b'FULL': b'Athletics Movement Speed\0', b'DNAM': b'Natural Athletics increases movement speed by <mag>%.\0'},
        0x01000806: {b'FULL': b'Athletics Jump Height\0', b'DNAM': b'Natural Athletics increases jump height by <mag>%.\0'},
    }
    repaired = bytearray(data)
    changed = set()
    strings = {}
    group = 24 + st.unpack_from("<I", data, 4)[0]
    while group < len(data):
        tag, size, signature = st.unpack_from("<4sI4s", data, group)
        assert tag == b"GRUP" and size >= 24
        if signature == b"MGEF":
            record = group + 24
            group_growth = 0
            while record < group + size:
                signature, length, flags, form_id = st.unpack_from("<4sIII", data, record)
                assert signature == b"MGEF" and not flags & 0x40000
                start = record + 24
                end = start + length
                if form_id in expected:
                    record_growth = 0
                    labels = display.get(form_id, {})
                    while start < end:
                        field, field_length = st.unpack_from("<4sH", data, start)
                        start += 6
                        if field == b"DATA":
                            value, projectile, explosion, casting, delivery = st.unpack_from("<5I", data, start + 68)
                            assert field_length >= 88
                            assert (value, projectile, explosion, casting, delivery) == (0, expected[form_id], 0, 0, 0)
                            st.pack_into("<II", repaired, start + 68, projectile, 0)
                            changed.add(form_id)
                        if field in labels:
                            replacement = labels[field]
                            strings[start - 2] = (start + field_length, st.pack('<H', len(replacement)) + replacement)
                            record_growth += len(replacement) - field_length
                        start += field_length
                    st.pack_into('<I', repaired, record + 4, length + record_growth)
                    group_growth += record_growth
                record = end
            st.pack_into('<I', repaired, group + 4, size + group_growth)
        group += size
    assert changed == set(expected)
    assert len(strings) == 4
    for start, (end, replacement) in sorted(strings.items(), reverse=True):
        repaired[start:end] = replacement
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
 def stat(prop,label,help_text=None):
  control={'type':'text','id':'stat'+prop,'text':label,'valueOptions':{'propertyName':prop,'sourceForm':'NaturalAthletics.esp|809','scriptName':'NA_ConfigMenu'}}
  if help_text:
   control['help']=help_text
  return control
 def toggle(label,fid,default,help):return {'type':'toggle','id':'setting'+format(fid,'x'),'text':label,'help':help,'valueOptions':{'sourceType':'GlobalValue','sourceForm':f'NaturalAthletics.esp|{fid:x}','defaultValue':default}}
 def slider(label,fid,default,lo,hi,step,decimals,help):return {'type':'slider','id':'setting'+format(fid,'x'),'text':label,'help':help,'valueOptions':{'sourceType':'GlobalValue','sourceForm':f'NaturalAthletics.esp|{fid:x}','defaultValue':default,'min':lo,'max':hi,'step':step,'formatString':'{'+str(decimals)+'}'}}
 def rate(label,fid,default):return slider(label,fid,default,0,1,.01,2,'Percent bonus per point of maximum Stamina above the baseline. Zero disables this bonus independently.')
 main=[header('Athletics settings'),toggle('Mod enabled',0x802,1,'Enable or disable Natural Athletics.'),slider('Starting Stamina',0x801,-1,-1,500,1,0,'Baseline maximum Stamina. -1 requests automatic baseline detection.'),rate('Move speed per Stamina',0x808,.2),rate('Jump height per Stamina',0x813,.1),rate('Swim speed per Stamina',0x80a,.2),rate('Breath time per Stamina',0x80b,.2),header('Current statistics'),stat('Baseline','Starting Stamina'),stat('Maximum','Maximum Stamina'),stat('BaseStamina','Base Stamina'),stat('Land','Movement speed','Last confirmed movement bonus while the effect is active. Uses the swimming rate in water.'),stat('Jump','Jump height','Last confirmed jump bonus while the effect is active. The game needs Jumping Bonus support to change jump height.'),stat('Swim','Swim speed target'),stat('Breath','Breath time target')]
 training=[header('Endurance training'),toggle('Endurance training enabled',0x80c,1,'Earn permanent base Stamina through distance travelled.'),slider('Initial distance (m)',0x80d,1000,100,10000,50,0,'Distance required for the first milestone.'),slider('Distance increase per milestone (m)',0x812,50,0,1000,10,0,'Add this distance to each successive milestone requirement.'),slider('Stamina reward',0x80e,1,1,10,1,0,'Permanent base Stamina gained per milestone.'),toggle('Training notifications',0x80f,1,'Notify when a Stamina reward is verified.'),header('Training statistics'),stat('Earned','Stamina earned'),stat('AppliedTraining','Stamina applied'),stat('Milestones','Milestones'),stat('Distance','Total distance'),stat('Next','Next milestone distance'),stat('Remaining','Distance remaining'),stat('Progress','Milestone progress'),stat('TrainingStatus','Training status'),{'type':'text','text':'Refresh statistics','valueOptions':{'value':'Refresh'},'action':{'type':'CallFunction','function':'ShowTrainingStats','form':'NaturalAthletics.esp|809','scriptName':'NA_ConfigMenu'}}]
 refresh=training.pop()
 training.insert(6,refresh)
 # SkyUI positions use even slots for the left column and odd slots for the right.
 for controls, first_stat in ((main,7),(training,7)):
  for row, control in enumerate(controls[:first_stat]):
   control['position']=2*row
  for row, control in enumerate(controls[first_stat:]):
   control['position']=2*row+1
 # MCM Helper uses top-level content on open. The named page lets players return to Athletics.
 return {'modName':'NaturalAthletics','displayName':'Natural Athletics','content':main,'pages':[{'pageDisplayName':'Athletics','content':main},{'pageDisplayName':'Endurance Training','content':training}]}
if __name__=='__main__':
 (OUT/'Scripts').mkdir(parents=True,exist_ok=True);(OUT/'Scripts/NA_PlayerAlias.pex').write_bytes(fix_native_argument_types(applied_effects(player((INPUT/'NA_PlayerAlias_RC7.pex').read_bytes()))));(OUT/'Scripts/NA_ConfigMenu.pex').write_bytes(menu((INPUT/'NA_ConfigMenu.pex').read_bytes()));(OUT/'NaturalAthletics.esp').write_bytes(esp((INPUT/'NaturalAthletics.esp').read_bytes()));dest=OUT/'MCM/Config/NaturalAthletics/config.json';dest.parent.mkdir(parents=True,exist_ok=True);dest.write_text(json.dumps(config(),indent=2)+'\n');print('Built RC8.5.')
