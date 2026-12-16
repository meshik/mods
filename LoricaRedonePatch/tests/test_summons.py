"""Run the RC10 alias against simulated actors and spell state."""
import argparse
import json
from pathlib import Path
import subprocess
import unittest

import test_registration as vm


class Summons(vm.MockEngine):
    def __init__(self):
        super().__init__()
        self.fields = {"self": "alias", "::PlayerREF_var": "player",
                       "::AIX_UpkeepQuest_var": "quest", "pAppliedSpells": "list"}
        self.properties["alias", "AIX_UpkeepAppliedList"] = "mirror"
        self.listeners = set()
        self.applied = ["buff", "active", "summon", "zombie"]
        self.refreshes = 0

    def call(self, target, name, *args):
        name = name.lower()
        if target.lower() == "po3_events_alias":
            self.listeners.add((name, args[0]))
        elif name == "getcommandingactor":
            assert args[0]
            return {"pet": "player", "enemy": "npc"}.get(args[0])
        elif name == "lrreconcilesummons":
            return self.run(name)
        elif name == "formlisttoarray":
            assert args == (None, "list")
            return self.applied.copy()
        elif name == "hasactivespell":
            assert args[0] == "player"
            return args[1] == "active"
        elif name == "getntheffectmagiceffect":
            return target
        elif name == "geteffectarchetypeasint":
            return {"buff": 0, "summon": 18, "zombie": 22}[args[0]]
        elif name == "formlistremove":
            self.applied.remove(args[2])
            return 1
        elif name == "adjustdebuffpenalties":
            self.refreshes += 1
        elif name == "getintvalue":
            return 0
        elif name == "addforms":
            assert args[0] == self.applied
        elif name not in {"wait", "papyrusutilstringjoin", "unsetintvalue", "uiupdatedebuffmeter",
                          "revert", "registerforsingleupdate", "setintvalue"}:
            raise AssertionError((target, name, args))


class ListenerTests(unittest.TestCase):
    def test_load(self):
        engine = Summons()
        for event in ("OnInit", "OnPlayerLoadGame", "OnPlayerLoadGame"):
            engine.run(event)
        self.assertEqual(engine.listeners, {("registerforactorkilled", "alias"),
                                            ("registerforactorreanimatestop", "alias")})

    def test_unrelated(self):
        engine = Summons()
        for actor in ("enemy", "unowned", None):
            engine.run("OnActorKilled", actor, "player")
            engine.run("OnActorReanimateStop", "corpse", actor)
        self.assertEqual(len(engine.applied), 4)
        self.assertEqual(engine.refreshes, 0)

    def test_reconcile(self):
        for event, args in [("OnActorKilled", ("pet", None)),
                            ("OnActorReanimateStop", ("corpse", "player"))]:
            engine = Summons()
            engine.run(event, *args)
            engine.run(event, *args)
            self.assertEqual(engine.applied, ["buff", "active"])
            self.assertEqual(engine.refreshes, 1)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("pex", type=Path)
    parser.add_argument("script", type=Path)
    args = parser.parse_args()
    doc = json.loads(subprocess.check_output([args.pex, "json", args.script], encoding="utf-8"))
    vm.FUNCTIONS = {f["name"].lower(): f["body"] for f in doc["objects"][0]["states"][0]["functions"]}
    unittest.main(argv=[__file__])
