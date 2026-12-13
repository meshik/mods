from pathlib import Path
import sys
W=Path(__file__).resolve().parent; L=W/'rc5/Developer/Lorica';sys.path.insert(0,str(L));sys.argv=[__file__,str(W/'output')]
ns={'__file__':str(L/'test_bound_hotfix.py')};exec((L/'test_bound_hotfix.py').read_text().split('\nw=World();')[0],ns);exec((L/'test_rc5.py').read_text().split('# Empty registry reconstructed')[0],ns)
# Load RC6 mock native extensions but not its assertions, which deliberately expected auto-dispel.
code=(W/'rc6/Developer/test_new.py').read_text();exec(code[code.index('class World(RecoveryWorld):'):code.index('# Normal startup clears')],ns)
World0=ns['World'];ActiveEffect=ns['ActiveEffect'];Actor=ns['Actor'];Spell=ns['Spell'];Weapon=ns['Weapon'];FormList=ns['FormList']
class World(World0):
 def __init__(self):super().__init__();self.no_live_helpers=set();self.effect_casters={}
 def static(self,cls,n,*a):
  if cls.lower()=='po3_sksefunctions' and n.lower()=='getactivemagiceffects':
   return [ActiveEffect(s) for s in a[0].active if s not in self.no_live_helpers and any(e[0] is a[1] for e in s.effects)]
  return super().static(cls,n,*a)
 def call(self,obj,n,*a):
  if isinstance(obj,ActiveEffect):
   if n.lower()=='getmagnitude':return next(e[1] for e in obj.spell.effects if e[0] in self.dummies)
   if n.lower()=='getcasteractor':return self.effect_casters.get(obj.spell,self.player)
  return super().call(obj,n,*a)
 def prepare(self,s,mag=15.):s.effects.append((self.dummies[0],mag,0,84600,0.))
# Healthy tracked buffs and bound weapon survive ordinary load, including repeated reloads.
w=World();a,b,c,u=[w.spell(n,arc=17 if n=='sword' else 0) for n in ['shield','life','sword','armor']];w.json[w.white]=[a,b,c];[w.prepare(s) for s in [a,b,c]];w.track(a,b,c);w.player.bound_counts[c]=1;w.player.active.add(u)
for _ in range(25):
 w.load();assert w.player.active=={a,b,c,u};assert w.lists[w.ap]==[a,b,c];assert w.totals()==(45,9);assert not w.player.dispelled
print('PASS 25 consecutive loads preserve tracked buffs, bound sword, unrelated effect and exact upkeep')
# Lost ledger, live Lorica helpers: reconstruct upkeep without dispelling or recasting.
w=World();a,b,u=[w.spell(n) for n in ['shield','life','armor']];w.json[w.white]=[a,b];w.prepare(a,12.);w.prepare(b,21.);del w.float['shield'];del w.float['life'];w.player.active.update([a,b,u]);w.load();assert set(w.lists[w.ap])=={a,b} and len(w.lists[w.ap])==2;assert w.totals()==(33,6);assert w.player.active=={a,b,u};assert w.msg('restored upkeep');w.load();assert w.totals()==(33,6) and len(w.lists[w.ap])==2 and not w.player.dispelled
print('PASS lost ledger reconstructed from live self-cast helpers, missing costs restored, repeat idempotent')
# Tracked spell with missing helper definition: preserve effect and existing price, do not force refresh.
w=World();a,b,u=[w.spell(n) for n in ['shield','life','armor']];w.json[w.white]=[a,b];w.track(a);w.player.active.update([b,u]);w.load();assert w.player.active=={a,b,u};assert w.lists[w.ap]==[a] and w.totals()==(15,3);assert w.prepared(a)==w.prepared(b)==0;assert not w.player.dispelled
# Explicit manual repair still clears both tracked and untracked registered spells.
w.run(w.ps,'DispelAllToggledSpells','all');assert w.player.active=={u};assert w.totals()==(0,0);w.load();assert w.prepared(a)==w.prepared(b)==1;assert w.player.active=={u}
print('PASS missing-helper active buffs preserved on load; explicit repair still clears and prepares them')
# Source evidence required; registry alone, blacklist, foreign caster and missing active helper never create charges.
w=World();a,b,c,d,e=[w.spell(n) for n in ['ordinary','blacklist','foreign','unregistered','no-live-helper']];w.json[w.white]=[a,b,c,e];w.json[w.black]=[b];[w.prepare(s) for s in [b,c,d,e]];w.effect_casters[c]=Actor();w.no_live_helpers.add(e);w.player.active.update([a,b,c,d,e]);w.load();assert not w.lists[w.ap] and w.totals()==(0,0);assert w.player.active=={a,b,c,d,e};assert not w.player.dispelled
print('PASS no adoption of ordinary, blacklisted, foreign, unregistered or definition-only effects')
# Stale records still clear, missing dependency fails closed.
w=World();a,b=[w.spell(n) for n in ['stale','active']];w.json[w.white]=[a,b];w.prepare(b);w.track(a,b);w.player.active.remove(a);w.load();assert w.lists[w.ap]==[b] and w.totals()==(15,3);assert not w.player.dispelled;w.extender=False;w.load();assert w.lists[w.ap]==[b] and w.player.active=={b}
print('PASS stale records cleared without effect removal; dependency guard intact')
# Missing registry mirror restored, active spell adopted.
w=World();a=w.spell('shield');w.prepare(a);w.whitelist.append(a);w.player.active.add(a);w.load();assert w.json[w.white]==[a] and w.lists[w.ap]==[a] and w.totals()==(15,3)
print('PASS recovered registry and active upkeep together')
