"""Verify release bindings and ESP/SEQ data without starting the game."""

from pathlib import Path
import csv
import re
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
        self.assertIn("If choices.Length < 32", ensure)
        self.assertIn("expanded = New Shout[32]", ensure)
        self.assertIn("expanded[i] = choices[i]", ensure)
        self.assertIn("choices = expanded", ensure)
        self.assertLessEqual(len(build.TALENTS), 32)
        self.assertIn("talentOptions = New Int[32]", self.script)
        self.assertNotIn("choices == None", ensure)
        self.assertIn("EnsureChoices()", self.script.split("Event OnGameReload()", 1)[1].split("EndEvent", 1)[0])

    def test_slot_policies_and_record_audit(self):
        names = [row[0] for row in build.TALENTS]
        self.assertEqual(names[5:8], ["Well of Life", "Shock Nova", "Archaic Might"])
        self.assertEqual(names[12:15], ["Fire Arrow", "Skaraggian Stance", "Qyranian Stance"])
        self.assertEqual(names[16:], ["United Souls", "Call Apparition", "Call of the Hunt",
                                      "Detoxification", "Switch Instinct", "Colossus", "Massacre"])
        with (build.ROOT / "docs/talent_policy.csv").open() as audit:
            expected = {r["Talent"]: (r["Origin"], int(r["Local FormID"], 16))
                        for r in csv.DictReader(audit) if r["Decision"] == "Included"}
        self.assertEqual(expected, {name: (build.MASTERS[shout >> 24], shout & 0xFFFFFF)
                                    for name, shout, *_ in build.TALENTS})

    def test_dangerous_group_preserves_catalog_indices(self):
        warnings = self.script.split("String Function AreaWarning", 1)[1].split("EndFunction", 1)[0]
        slots = [int(i) for i in re.findall(r"slot == (\d+)", warnings)]
        self.assertEqual([build.TALENTS[i][0] for i in slots], [
            "Shock Nova", "Archaic Might", "Flash Powder", "Fire Arrow",
            "Call of the Hunt", "Detoxification"])
        self.assertLess(self.script.index('ShowTalentGroup(False, "Learned combat talents")'),
                        self.script.index('ShowTalentGroup(True, "Dangerous - Area Effects")'))
        group = self.script.split("Int Function ShowTalentGroup", 1)[1].split("EndFunction", 1)[0]
        self.assertLess(group.index("If IsLearned(i, talent)"), group.index("AddHeaderOption(heading)"))
        self.assertIn("talentOptions[i] = AddToggleOption", group)
        self.assertIn("If regular + dangerous == 0", self.script)

    def test_bystander_check_only_for_ready_dangerous_talents(self):
        scan = self.script.split("Bool Function HasNearbyBystander()", 1)[1].split("EndFunction", 1)[0]
        self.assertIn("FindAllReferencesOfFormType(Player, 62, checkRadius)", scan)
        self.assertIn("other != Player && !other.IsDead() && !other.IsDisabled() && !other.IsHostileToActor(Player)", scan)
        commit = self.script.split("Bool Function CanCommit", 1)[1].split("EndFunction", 1)[0]
        guard = 'protectBystanders && AreaWarning(slot) != "" && (areaBlocked || HasNearbyBystander())'
        self.assertLess(commit.index("!CanApply("), commit.index(guard))
        self.assertIn("areaBlocked = True", commit.split(guard)[1].split("Return False")[0])
        tick = self.script.split("Float Function Tick", 1)[1].split("EndFunction", 1)[0]
        self.assertLess(tick.index("areaBlocked = False"), tick.index("While visited"))
        self.assertLess(self.bridge.index("If remaining > 0.0"), self.bridge.index("controller.CanCommit("))
        self.assertLess(self.bridge.index("controller.CanCommit("), self.bridge.index("CooldownShouts[index] = talent"))

    def test_protection_defaults_and_reset(self):
        reset = self.script.split("If option == resetOption", 1)[1].split("EndIf", 1)[0]
        for setting in ("protectBystanders = True", "checkRadius = 2400.0"):
            self.assertIn(setting, self.script.split("Int Function GetVersion")[0])
            self.assertIn(setting, reset)
        self.assertIn("protectBystanders = !protectBystanders", self.script)
        self.assertIn("checkRadius = value", self.script)
        self.assertIn("SetSliderDialogRange(600.0, 3600.0)", self.script)

    def test_guarded_self_casts(self):
        self.assertIn("!originalSpell.IsHostile() || slot == 6 || slot == 7 || slot == 18", self.script)
        self.assertIn("!base.IsEssential() && !base.IsProtected()", self.script)
        self.assertIn("Player.HasMagicEffect(originalSpell.GetNthEffectMagicEffect(0))", self.script)
        self.assertIn("If (slot >= 18) != InWolfForm()", self.script)
        self.assertIn("talent == ForgottenStories(0x01EC77) && talent.GetNthRecoveryTime(0) == 0.0", self.script)
        self.assertIn("Return apparition && !recalled", self.script)
        self.assertEqual(self.script.count("originalSpell.Cast("), 1)
        self.assertLess(self.script.index("recalled = True"), self.script.index("originalSpell.Cast("))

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
