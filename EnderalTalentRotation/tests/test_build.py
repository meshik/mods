"""Verify release bindings and ESP/SEQ data without starting the game."""

from pathlib import Path
import struct
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tools"))
import build
from records import fields, records


class PluginTests(unittest.TestCase):
    def setUp(self):
        esp, self.seq = build.plugin_bytes()
        self.header_flags = struct.unpack_from("<I", esp, 8)[0]
        self.records = [(tag, form_id, list(fields(payload))) for tag, form_id, payload in records(esp)]
        self.own_index = len(build.MASTERS) << 24

    def test_light_plugin_contains_only_new_records(self):
        self.assertEqual(self.header_flags, 0x200)
        self.assertEqual([t for t, _, _ in self.records], [b"TES4"] + [b"FLST"] * 4 + [b"QUST"])
        self.assertEqual({f for _, f, _ in self.records[1:]}, {self.own_index | n for n in range(0x800, 0x805)})
        self.assertEqual([v.decode().rstrip("\0") for t, v in self.records[0][2] if t == b"MAST"], list(build.MASTERS))
        _, count, next_id = struct.unpack("<fII", dict(self.records[0][2])[b"HEDR"])
        self.assertEqual((count, next_id), (7, 0x805))

    def test_seq_references_the_start_enabled_quest(self):
        _, quest_id, quest = self.records[-1]
        self.assertEqual(struct.unpack("<I", self.seq), (quest_id,))
        self.assertEqual(struct.unpack_from("<H", dict(quest)[b"DNAM"])[0] & 1, 1)

    def test_script_properties_resolve_to_corresponding_ordered_catalogs(self):
        vmad = dict(self.records[-1][2])[b"VMAD"]
        self.assertEqual(struct.unpack_from("<HHH", vmad), (5, 2, 1))
        length = struct.unpack_from("<H", vmad, 6)[0]
        self.assertEqual(vmad[8:8 + length].decode(), build.SCRIPT)
        _, prop_count = struct.unpack_from("<BH", vmad, 8 + length)
        pos = 11 + length
        bindings = {}
        for _ in range(prop_count):
            size = struct.unpack_from("<H", vmad, pos)[0]
            key = vmad[pos + 2:pos + 2 + size].decode()
            pos += 2 + size
            prop_type, flags, padding, alias, form_id = struct.unpack_from("<BBHhI", vmad, pos)
            self.assertEqual((prop_type, flags, padding, alias), (1, 1, 0, -1))
            pos += 10
            bindings[key] = form_id
        self.assertEqual(bindings.pop("NativeCooldown"), build.NATIVE_COOLDOWN)
        lists = {f: [struct.unpack("<I", v)[0] for t, v in fs if t == b"LNAM"]
                 for _, f, fs in self.records[1:-1]}
        self.assertEqual(lists[bindings["ReviewedTalents"]], [row[1] for row in build.TALENTS])
        self.assertEqual(lists[bindings["ReviewedSpells"]], [row[2] for row in build.TALENTS])
        self.assertEqual(lists[bindings["LearningPerks"]], [row[3] for row in build.TALENTS])
        self.assertEqual(lists[bindings["PlayableRaces"]], list(build.RACES))
        self.assertEqual(len(set(lists[bindings["ReviewedTalents"]])), len(build.TALENTS))
        version, fragments, filename, aliases = struct.unpack_from("<BHHH", vmad, pos)
        self.assertEqual((version, fragments, filename, aliases), (2, 0, 0, 1))
        alias_bind = struct.unpack_from("<HhIHHH", vmad, pos + 7)
        self.assertEqual(alias_bind, (0, 0, self.records[-1][1], 5, 2, 1))
        self.assertEqual(vmad[pos + 21:], b"\x17\x00SKI_PlayerLoadGameAlias\0\0\0")
        quest = dict(self.records[-1][2])
        self.assertEqual(quest[b"ALST"], struct.pack("<I", 0))
        self.assertEqual(quest[b"ALFR"], struct.pack("<I", 0x14))


class PapyrusContractTests(unittest.TestCase):
    script = (build.ROOT / "source" / (build.SCRIPT + ".psc")).read_text()
    bridge = (build.ROOT / "source" / "ETR_CooldownBridge.psc.inc").read_text()

    def test_defaults_and_persistent_identity(self):
        for rule in ("Bool enabled = False", "Bool pauseSneaking = True", "Bool requireDrawn = True",
                     "Float entryDelay = 2.0", "Shout[] choices", "SetSliderDialogRange(0.0, 30.0)",
                     "SetSliderDialogInterval(0.5)", "Game.IsWordUnlocked(word)", "Player.HasPerk("):
            self.assertIn(rule, self.script)

    def test_first_load_allocates_selection_without_casting_none_to_array(self):
        ensure = self.script.split("Function EnsureChoices()", 1)[1].split("EndFunction", 1)[0]
        self.assertIn("If choices.Length == 0", ensure)
        self.assertIn("choices = New Shout[16]", ensure)
        self.assertNotIn("choices == None", ensure)
        self.assertIn("EnsureChoices()", self.script.split("Event OnGameReload()", 1)[1].split("EndEvent", 1)[0])

    def test_one_request_in_a_tick_and_stopped_scheduler(self):
        self.assertEqual(self.script.count("bridge.ETR_TryActivate("), 1)
        self.assertEqual(self.bridge.count(".Cast(Player, Player)"), 1)
        self.assertIn("If ticking || !watching", self.script)
        self.assertIn("enabled && HasSelection()", self.script)
        self.assertIn("Return 0.20", self.script)
        self.assertNotIn("RegisterForUpdate(", self.script)
        self.assertNotIn("Utility.Wait", self.script + self.bridge)

    def test_encounter_posture_and_manual_guards_precede_reservation(self):
        tick = self.script.split("Float Function Tick(Int token)", 1)[1]
        self.assertLess(tick.index("If !Player || Player.IsDead() || !Player.IsInCombat()"), tick.index("enteredAt = now"))
        self.assertLess(tick.index("entryDelay - (now - enteredAt)"), tick.index("If !ControlsReady()"))
        self.assertLess(tick.index("If !ControlsReady()"), tick.index("ETR_TryActivate("))
        self.assertIn("(pauseSneaking && Player.IsSneaking()) || (requireDrawn && !Player.IsWeaponDrawn())", self.script)
        self.assertIn("manualShout == talent && Utility.GetCurrentRealTime() < manualUntil", self.script)
        self.assertIn("If Player.GetVoiceRecoveryTime() > 0.0", self.bridge)
        self.assertIn("If remaining > 0.0", self.bridge)

    def test_cast_uses_existing_cooldown_and_has_no_input_or_equipment_writes(self):
        for operation in ("TapKey(", "HoldKey(", "EquipShout(", "UnequipShout(", "SendAnimationEvent(", "PlaceAtMe("):
            self.assertNotIn(operation, self.script + self.bridge)
        self.assertIn('GetNthRecoveryTime(0) * Player.GetActorValue("ShoutRecoveryMult")', self.bridge)
        self.assertIn("CooldownTimes[index] - GetTimeElapsed()", self.bridge)
        self.assertIn("CooldownTimes[index] = recovery + GetTimeElapsed()", self.bridge)
        self.assertIn("If recovery <= 0.0", self.bridge)
        self.assertLess(self.bridge.index("controller.CanCommit("), self.bridge.index("Player.SetVoiceRecoveryTime("))
        self.assertLess(self.bridge.index("Player.SetVoiceRecoveryTime("), self.bridge.index(".Cast(Player, Player)"))


if __name__ == "__main__":
    unittest.main()
