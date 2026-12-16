"""Execute the compiled registration PEX against mocked Skyrim natives."""

import argparse
import json
import math
import operator
from pathlib import Path
import subprocess
import unittest

FUNCTIONS = {}
OPS = {
    "COMPAREEQ": operator.eq, "COMPAREGT": operator.gt, "COMPAREGTE": operator.ge,
    "COMPARELT": operator.lt, "COMPARELTE": operator.le, "IADD": operator.add,
    "ISUBTRACT": operator.sub, "FDIVIDE": operator.truediv, "FMULTIPLY": operator.mul,
    "STRCAT": operator.add,
}


class MockEngine:
    def __init__(self):
        self.spells = {"rank1": [("self", 0, 0, 30)], "rank2": [("self", 0, 0, 80)]}
        self.active = {"rank1"}
        self.casting = set()
        self.hands = ("rank2", "rank2")
        self.trace = []
        self.notices = []
        self.saved = 0
        self.pending_save = False
        self.fail_save = self.fail_append = self.fail_list = False
        self.settings = {"AddDebuffsFlag": 1, "Minimum Debuff Cost": 10}
        self.mcm = {}
        self.storage = {
            (None, "Spells Currently Applied"): ["rank1"],
            (None, "rank1"): 11.0,
            (None, "upkeep total"): 11,
        }
        self.registry = {"Upkeep Spells": ["rank1"], "Spells Blacklisted from Lorica": []}
        self.forms = {"registered": {"rank1"}, "free": {"rank1"}}
        self.spells["rank1"].append(("self helper", 11.0, 0, 84600))
        self.properties = {
            ("lorica", "PlayerREF"): "player",
            ("lorica", "UpkeepScript"): "upkeep",
            ("upkeep", "AIX_UpkeepOn"): "enabled",
            ("lorica", "AIX_UpkeepSpellList"): "registered",
            ("lorica", "AIX_UpkeepAppliedList"): "free",
            ("lorica", "togglespellDamageMagickaDummy"): "self helper",
            ("lorica", "togglespellDamageMagickaDummyAimed"): "aimed helper",
            ("lorica", "togglespellDamageMagickaDummyTargetLocation"): "location helper",
            ("lorica", "RitualSpellEffect"): "ritual",
        }
        self.ritual = set()
        self.waits = 0

    def run(self, name, *args):
        body = FUNCTIONS[name.casefold()]
        params = [p["name"] for p in body["params"]]
        values = {**getattr(self, "fields", {}), **dict(zip(params, args, strict=True))}
        types = {local["name"]: local["type"].casefold() for local in body["locals"]}

        def resolve(a):
            if isinstance(a, dict):
                return a["str"] if "str" in a else values.get(a["id"])
            return a

        pc = 0
        code = body["code"]
        for _ in range(4000):
            if pc == len(code):
                return
            ins = code[pc]
            op, a = ins["op"], ins["args"]
            v = list(map(resolve, a))
            if op in OPS:
                values[a[0]["id"]] = OPS[op](v[1], v[2])
            elif op == "ASSIGN":
                values[a[0]["id"]] = v[1]
            elif op == "CAST":
                kind = types[a[0]["id"]]
                cast = {"bool": bool, "int": int, "float": float, "string": str}.get(kind, lambda x: x)
                values[a[0]["id"]] = cast(v[1])
            elif op == "NOT":
                values[a[0]["id"]] = not v[1]
            elif op == "JUMP":
                pc += a[0]
                continue
            elif op in {"JUMPT", "JUMPF"}:
                if bool(v[0]) == (op == "JUMPT"):
                    pc += a[1]
                    continue
            elif op == "RETURN":
                return v[0]
            elif op == "ARRAYCREATE":
                values[a[0]["id"]] = [""] * v[1]
            elif op == "ARRAYLENGTH":
                values[a[0]["id"]] = len(v[1] or [])
            elif op == "ARRAYGETELEMENT":
                values[a[0]["id"]] = v[1][v[2]]
            elif op == "PROPGET":
                values[a[2]["id"]] = self.properties[(v[1], a[0]["id"])]
            elif op == "CALLSTATIC":
                values[a[2]["id"]] = self.call(a[0]["id"], a[1]["id"], *v[3:])
            elif op == "CALLMETHOD":
                values[a[2]["id"]] = self.call(v[1], a[0]["id"], *v[3:])
            else:
                raise AssertionError(ins)
            pc += 1
        raise AssertionError(f"{name} exceeded the instruction budget")

    def call(self, target, name, *args):
        name = name.casefold()
        if target.casefold() == "lr_spellregistration":
            return self.run(name, *args)
        if target.casefold() == "storageutil":
            owner, key, *items = args
            pair = (owner, key)
            if name == "getintvalue":
                return self.settings.get(key, items[0])
            if name == "getfloatvalue":
                return self.storage.get(pair, items[0])
            if name == "setfloatvalue":
                self.storage[pair] = items[0]
                return items[0]
            if name == "unsetfloatvalue":
                return self.storage.pop(pair, None) is not None
            if name == "formlisthas":
                return items[0] in self.storage.get(pair, [])
            if name == "formlistadd":
                values = self.storage.setdefault(pair, [])
                if items[0] in values:
                    return -1
                values.append(items[0])
                return len(values) - 1
            if name == "formlistremove":
                self.storage.pop(pair)
                return 1
        if target.casefold() == "jsonutil":
            assert args[0] == "../Lorica Redone/SpellList"
            if name == "save":
                self.saved += 1
                if self.fail_save:
                    return False
                self.pending_save = False
                return True
            if name == "ispendingsave":
                return self.pending_save
            key, candidate = args[1:3]
            if name == "formlisthas":
                return candidate in self.registry[key]
            if name == "formlistadd":
                if self.fail_list:
                    return -1
                self.registry[key].append(candidate)
                self.pending_save = True
                return len(self.registry[key]) - 1
        if target.casefold() == "po3_sksefunctions":
            if name == "hasactivespell":
                return args[1] in self.active
            if name == "iscasting":
                return args[1] in self.casting
            if name == "addmagiceffecttospell":
                candidate, helper, magnitude, area, duration, cost, conditions = args
                assert cost == 0 and conditions == [""]
                if not self.fail_append:
                    self.spells[candidate].append((helper, magnitude, area, duration))
                return
        if target in self.spells:
            if name == "getnumeffects":
                return len(self.spells[target])
            effect_fields = {"getntheffectmagiceffect": 0, "getntheffectmagnitude": 1,
                             "getntheffectarea": 2, "getntheffectduration": 3}
            if name in effect_fields:
                return self.spells[target][args[0]][effect_fields[name]]
            if name == "geteffectivemagickacost":
                return 60
            if name == "haskeyword":
                return target in self.ritual
            if name == "getname":
                return target
        if target in {"self", "aimed", "location", "touch"}:
            if name == "getcastingtype":
                return 1
            if name == "getdeliverytype":
                return {"self": 0, "aimed": 2, "location": 4, "touch": 1}[target]
        if (target, name) == ("player", "hasspell"):
            return args[0] in self.spells
        if (target, name) == ("player", "getequippedspell"):
            return self.hands[args[0]]
        if target in self.forms and name == "addform":
            self.forms[target].add(args[0])
            return
        if target.casefold() == "debug":
            (self.notices if name == "notification" else self.trace).append(args[0])
            return
        if (target.casefold(), name) == ("utility", "waitmenumode"):
            self.waits += 1
            return
        implementations = {
            ("game", "getplayer"): lambda: "player",
            ("skse", "getpluginversion"): lambda _: 1,
            ("mcm", "getmodsettingfloat"): lambda _, key: self.mcm.get(key, 0.0),
            ("lorica", "formtostring"): lambda form: form,
            ("enabled", "getvalue"): lambda: 1.0,
            ("math", "floor"): math.floor,
            ("math", "pow"): math.pow,
        }
        return implementations[(target.casefold(), name)](*args)

    def add(self):
        self.run("AddEquipped", "player", "lorica")


class RegistrationTests(unittest.TestCase):
    def test_new_rank_while_another_is_active(self):
        vm = MockEngine()
        original = vm.spells["rank1"][:]
        vm.add()
        vm.add()
        self.assertEqual(vm.spells["rank1"], original)
        self.assertEqual(vm.storage[(None, "Spells Currently Applied")], ["rank1"])
        self.assertEqual(vm.storage[(None, "upkeep total")], 11)
        self.assertEqual(vm.storage[(None, "rank1")], 11.0)
        self.assertEqual(vm.spells["rank2"][1:], [("self helper", 30.0, 0, 84600)])
        self.assertEqual(vm.registry["Upkeep Spells"], ["rank1", "rank2"])
        self.assertEqual(vm.saved, 1)

    def test_two_hands_and_stock_ritual_and_duration_cost(self):
        vm = MockEngine()
        vm.hands = ("rank2", "summon")
        vm.spells["summon"] = [("location", 0, 0, 30)]
        vm.ritual.add("summon")
        vm.storage[(None, "Ritual Spell Debuff Cost Multiplier")] = 2.0
        vm.mcm.update({"fDurationStrength:Optional": 1.0, "fDurationReference:Optional": 40.0})
        vm.settings["Sustained Magic Mode Toggle"] = 1
        vm.add()
        self.assertEqual(vm.storage[(None, "rank2")], 15)
        self.assertEqual(vm.storage[(None, "summon")], 120)
        self.assertEqual(vm.spells["summon"][-1][0], "location helper")
        self.assertEqual(vm.forms["free"], {"rank1", "rank2", "summon"})
        self.assertEqual(vm.saved, 1)

    def test_unsupported_and_unavailable_spells_do_not_commit(self):
        for rejected in ("active", "casting", "blacklist", "setup", "touch", "missing", "no dependency"):
            with self.subTest(rejected=rejected):
                vm = MockEngine()
                if rejected == "active":
                    vm.active.add("rank2")
                if rejected == "casting":
                    vm.casting.add("rank2")
                if rejected == "blacklist":
                    vm.registry["Spells Blacklisted from Lorica"].append("rank2")
                if rejected == "setup":
                    vm.settings["AddDebuffsFlag"] = 0
                if rejected == "touch":
                    vm.spells["rank2"] = [("touch", 0, 0, 40)]
                if rejected == "missing":
                    vm.properties[("lorica", "togglespellDamageMagickaDummy")] = None
                if rejected == "no dependency":
                    vm.call = lambda *args: -1 if args[:2] == ("skse", "GetPluginVersion") else MockEngine.call(vm, *args)
                vm.add()
                self.assertEqual(len(vm.spells["rank2"]), 1)
                self.assertNotIn((None, "rank2"), vm.storage)
                self.assertNotIn("rank2", vm.registry["Upkeep Spells"])
                self.assertEqual(vm.saved, 0)

    def test_failed_native_add_rolls_back_price(self):
        vm = MockEngine()
        vm.fail_append = True
        vm.storage[(None, "rank2")] = 17.0
        vm.add()
        self.assertEqual(vm.storage[(None, "rank2")], 17.0)
        self.assertNotIn("rank2", vm.registry["Upkeep Spells"])
        self.assertNotIn("rank2", vm.forms["registered"])
        vm.fail_append = False
        vm.add()
        self.assertIn("rank2", vm.registry["Upkeep Spells"])

    def test_failed_registry_and_save_retry_without_duplicate_helpers(self):
        vm = MockEngine()
        vm.fail_list = True
        vm.add()
        self.assertNotIn("rank2", vm.registry["Upkeep Spells"])
        self.assertEqual(len(vm.spells["rank2"]), 2)
        vm.fail_list = False
        vm.fail_save = True
        vm.add()
        self.assertTrue(vm.pending_save)
        vm.fail_save = False
        vm.add()
        self.assertFalse(vm.pending_save)
        self.assertEqual(vm.saved, 2)
        self.assertEqual(len(vm.spells["rank2"]), 2)

    def test_registered_missing_helper_reuses_saved_price(self):
        vm = MockEngine()
        vm.registry["Upkeep Spells"].append("rank2")
        vm.storage[(None, "rank2")] = 17.0
        vm.add()
        self.assertEqual(vm.spells["rank2"][-1], ("self helper", 17, 0, 84600))
        self.assertEqual(vm.registry["Upkeep Spells"].count("rank2"), 1)

    def test_ambiguous_existing_helpers_are_left_alone(self):
        vm = MockEngine()
        vm.spells["rank2"].extend([("self helper", 30, 0, 84600)] * 2)
        before = vm.spells["rank2"][:]
        vm.add()
        self.assertEqual(vm.spells["rank2"], before)
        self.assertNotIn("rank2", vm.registry["Upkeep Spells"])
        self.assertEqual(vm.saved, 0)

    def test_bulk_lock_serializes_registration_and_is_bounded(self):
        vm = MockEngine()
        self.assertTrue(vm.run("TryLock", "lorica"))
        vm.add()
        self.assertNotIn("rank2", vm.registry["Upkeep Spells"])
        self.assertFalse(vm.run("BeginDefinitionEdit", "lorica"))
        self.assertEqual(vm.waits, 20)
        vm.run("Unlock", "lorica")
        vm.add()
        self.assertIn("rank2", vm.registry["Upkeep Spells"])


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("pex_tool", type=Path)
    parser.add_argument("script", type=Path)
    args = parser.parse_args()
    document = json.loads(subprocess.check_output([args.pex_tool, "json", args.script], encoding="utf-8"))
    FUNCTIONS = {f["name"].casefold(): f["body"] for f in document["objects"][0]["states"][0]["functions"]}
    unittest.main(argv=[__file__], verbosity=2)
