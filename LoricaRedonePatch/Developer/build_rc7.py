from pathlib import Path
import sys, shutil
W=Path(__file__).resolve().parent; L=W/'rc5/Developer/Lorica';sys.path.insert(0,str(L))
ROOT=W/'input';OUT=W/'output';ROOT.mkdir(exist_ok=True);OUT.mkdir(exist_ok=True)
sys.argv=[__file__,str(ROOT),str(OUT)]
code=(L/'build_patch.py').read_text().split('def helpers(')[0]
exec(code)
for name in ['AIX_UpkeepPlayerScript','AIX_UpkeepCompatibilityScript']:
 shutil.copy2(W/'rc6/Data/Scripts'/f'{name}.pex',ROOT/f'{name}.pex');shutil.copy2(L/f'{name}.psc',ROOT/f'{name}.psc')
# Build from RC6, preserving its explicit manual sweep and compact format.
p=Patch('AIX_UpkeepPlayerScript');a=p.asm('OnUpdate')
assert a.fn['ins'][51][1][1]==R('GetPluginVersion') and a.fn['ins'][160][0]==14
assert a.fn['ins'][204][1][0]==R('DispelSpell')
# Use the surviving source-specific helpers, never infer ownership solely from registration.
b=a.local('::rc7b','Bool');i=a.local('::rc7i','Int');j=a.local('::rc7j','Int');source=a.local('::rc7source','Form');sp=a.local('::rc7spell','Spell');helper=a.local('::rc7helper','MagicEffect');fxs=a.local('::rc7effects','ActiveMagicEffect[]');fx=a.local('::rc7effect','ActiveMagicEffect');caster=a.local('::rc7caster','Actor');key=a.local('::rc7key','String');cost=a.local('::rc7cost','Float');n=a.local('::rc7n','Int');restored=a.local('::rc7restored','Int');msg=a.local('::rc7msg','String')
def adopt(a,op,args):
 a.assign(restored,I(0))
 for idx,name in enumerate(['togglespellDamageMagickaDummy','togglespellDamageMagickaDummyAimed','togglespellDamageMagickaDummyTargetLocation']):
  a.prop(Q,name,helper);a.cast(b,helper);a.jf(b,f'rc7next{idx}')
  a.static(PO,'GetActiveMagicEffects',fxs,P,helper);a.arrlen(j,fxs)
  a.label(f'rc7loop{idx}');a.le(b,j,I(0));a.jt(b,f'rc7next{idx}');a.sub(j,j,I(1));a.arrget(fx,fxs,j);a.cast(b,fx);a.jf(b,f'rc7loop{idx}')
  a.static(PO,'GetActiveEffectSpell',source,fx);a.cast(sp,source);a.cast(b,sp);a.jf(b,f'rc7loop{idx}')
  a.call(fx,'GetCasterActor',caster);a.eq(b,caster,P);a.jf(b,f'rc7loop{idx}')
  a.static(PO,'HasActiveSpell',b,P,sp);a.jf(b,f'rc7loop{idx}')
  a.static(JU,'FormListHas',b,FILE,WHITE,source);a.jf(b,f'rc7loop{idx}')
  a.static(JU,'FormListHas',b,FILE,BLACK,source);a.jt(b,f'rc7loop{idx}')
  a.call(Q,'FormToString',key,source);a.static(SU,'GetFloatValue',cost,N,key,F(-1));a.ge(b,cost,F(0));a.jt(b,f'rc7cost{idx}')
  # Use the live helper's magnitude only when the saved price is missing.
  a.call(fx,'GetMagnitude',cost);a.ge(b,cost,F(0));a.jf(b,f'rc7loop{idx}');a.static(SU,'SetFloatValue',cost,N,key,cost)
  a.label(f'rc7cost{idx}');a.static(SU,'FormListHas',b,N,AP,source);a.jt(b,f'rc7loop{idx}')
  a.static(SU,'FormListAdd',n,N,AP,source,B(False));a.lt(b,n,I(0));a.jt(b,f'rc7loop{idx}');a.add(restored,restored,I(1));a.jump(f'rc7loop{idx}');a.label(f'rc7next{idx}')
 a.gt(b,restored,I(0));a.jf(b,'rc7adoptdone');a.cast(msg,restored);a.emit(27,msg,S('Lorica: restored upkeep for active spells: '),msg);a.static('Debug','Notification',NIL,msg);a.label('rc7adoptdone')
 # Existing stale record pruning follows, but never dispels active effects.
# Remove all old sweep instructions, not merely skip them. Replace tracked-active branch with preserve.
ed={51:adopt,**{ix:lambda a,o,v:None for ix in range(52,160)},183:lambda a,o,v:(a.jt(R('::rc4b'),'old164'),a.jump('old207')),**{ix:lambda a,o,v:None for ix in range(184,207)}}
# RC7 version strings; preserve original warning and diagnostics.
for ix,(op,args,*_) in enumerate(a.fn['ins']):
 if ix not in ed and any(t==2 and isinstance(v,str) and 'Lorica RC6:' in v for t,v in args):
  ed[ix]=lambda a,o,v:a.emit(o,*[(t,x.replace('Lorica RC6:','Lorica RC7:') if t==2 and isinstance(x,str) else x) for t,x in v])
a.old(edits=ed);p.replace('OnUpdate',a);q=p.finish()
# No direct spell/effect dispel on enabled startup. Explicit manual action remains byte-identical.
ins=q.functions[(p.name,'','OnUpdate',0)]['ins'];assert not any(op==23 and args[0][1] in ('DispelSpell','Dispel') for op,args,*_ in ins)
# Remove original version migration's full dispel too; upgrade still maintains version and settings.
p=Patch('AIX_UpkeepCompatibilityScript');a=p.asm('Maintenance');assert a.fn['ins'][48][1][0]==R('DispelAllToggledSpells');a.old(edits={48:lambda a,o,v:None});p.replace('Maintenance',a);p.finish()
# Other RC5 scripts required only for local tests; not part of the hotfix.
for f in (W/'rc5/Data/Scripts').glob('*.pex'):
 if not (OUT/f.name).exists():shutil.copy2(f,OUT/f.name)
