"""Build the runtime archive from a matching Enderal installation and sources."""

import argparse
import hashlib
from pathlib import Path
import shutil
import struct
import subprocess
import zipfile

from records import load_plugins

ROOT = Path(__file__).resolve().parents[1]
PLUGIN = "Enderal Talent Rotation.esp"
SCRIPT = "ETR_CombatMCM"
COOLDOWN = "_00e_game_talentcooldownsc"
VERSION = "0.5.0-preview.2"
MASTERS = ("Skyrim.esm", "Update.esm", "Enderal - Forgotten Stories.esm")
HASHES = {
    "Skyrim.esm": "92f5d5490ef9216b67c6bf5986e52dcba75dab5d0fe892c76a0e535eaa4e76e4",
    MASTERS[-1]: "0dd6d96bf2768315658457839a840829cae77011df8eb9d1846a29355d3bfad2",
    COOLDOWN + ".psc": "f53bf182efd40380ded00624ce7df73473498c951da4b2bc87c246b2a15e35ae",
    COOLDOWN + ".pex": "e0e81beb90e7a17c424f562ef59d106c31c749f512e5dcbae1e91271469885c9",
}

# Name, shout, original tier-one spell, granting memory, and base effect.
# All are Skyrim.esm file-relative IDs in Enderal's total conversion master.
TALENTS = (
    ("Focus",       0x07FB42, 0x07FB48, 0x03FD4D, 0x07FA7A),
    ("Rocksolid",   0x066839, 0x067225, 0x069D64, 0x067243),
    ("Iron Maiden", 0x066838, 0x06720B, 0x069D6B, 0x067238),
    ("Assassination", 0x07FB43, 0x07FB4B, 0x0C0882, 0x07FA7D),
    ("Tempest",     0x07FB41, 0x07FB46, 0x07BCD6, 0x07FA7C),
)
RACES = (0x013741, 0x013743, 0x013746, 0x013748)
NATIVE_COOLDOWN = 0x10D1AF
QUEST = 0x800


def verify_hash(path):
    with path.open("rb") as stream:
        actual = hashlib.file_digest(stream, "sha256").hexdigest()
    if actual != HASHES[path.name]:
        raise ValueError(f"{path.name} differs from the audited input: {actual}")
    print(f"{path.name}: {actual}", flush=True)


def validate_bindings(data):
    kinds = {b"SHOU", b"SPEL", b"WOOP", b"MGEF", b"PERK", b"RACE"}
    index = load_plugins(data, MASTERS, kinds)
    base = MASTERS[0]
    for name, shout, spell, perk, effect in TALENTS:
        s, sp, p, m = (index[(base, form)] for form in (shout, spell, perk, effect))
        if (s.tag, sp.tag, p.tag, m.tag) != (b"SHOU", b"SPEL", b"PERK", b"MGEF"):
            raise ValueError(f"Wrong record type for {name}")
        if any(s.ref(tier, 4) != sp.key for tier in s.fields[b"SNAM"]) or len(s.fields[b"SNAM"]) != 3:
            raise ValueError(f"Invalid shout tier data for {name}")
        if m.key not in {sp.ref(e) for e in sp.fields[b"EFID"]}:
            raise ValueError(f"Missing audited effect for {name}")
        if struct.unpack_from("<II", sp.first(b"SPIT"), 16) != (1, 0):
            raise ValueError(f"{name} is no longer fire-and-forget self-delivery")
    for race in RACES:
        r = index[(base, race)]
        if r.tag != b"RACE" or not struct.unpack_from("<I", r.first(b"DATA"), 32)[0] & 1:
            raise ValueError(f"Race is not playable: {r}")
    if index[(base, NATIVE_COOLDOWN)].tag != b"MGEF":
        raise ValueError("Native quest bindings differ")


def sub(tag, data):
    return struct.pack("<4sH", tag, len(data)) + data


def record(tag, data, form_id=0, flags=0):
    return struct.pack("<4sIIIIHH", tag, len(data), flags, form_id, 0, 44, 0) + data


def group(tag, payload):
    return struct.pack("<4sI4siHHHH", b"GRUP", len(payload) + 24, tag, 0, 0, 0, 0, 0) + payload


def z(value):
    return value.encode("ascii") + b"\0"


def w(value):
    data = value.encode("ascii")
    return struct.pack("<H", len(data)) + data


def plugin_bytes():
    self_index = len(MASTERS) << 24
    quest_id = self_index | QUEST
    properties = {"NativeCooldown": NATIVE_COOLDOWN}
    lists = (
        ("ReviewedTalents", tuple(row[1] for row in TALENTS)),
        ("ReviewedSpells", tuple(row[2] for row in TALENTS)),
        ("LearningPerks", tuple(row[3] for row in TALENTS)),
        ("PlayableRaces", RACES),
    )
    list_records = []
    for n, (name, values) in enumerate(lists, QUEST + 1):
        form_id = self_index | n
        properties[name] = form_id
        body = sub(b"EDID", z("ETR_" + name))
        body += b"".join(sub(b"LNAM", struct.pack("<I", v)) for v in values)
        list_records.append(record(b"FLST", body, form_id))

    vmad = struct.pack("<HHH", 5, 2, 1) + w(SCRIPT) + struct.pack("<BH", 0, len(properties))
    for key, form_id in sorted(properties.items()):
        # Object format 2 stores unused, alias (-1 = none), then the form ID.
        vmad += w(key) + struct.pack("<BBHhI", 1, 1, 0, -1, form_id)
    # Empty quest-fragment table followed by one scripted reference alias.
    vmad += struct.pack("<BHHH", 2, 0, 0, 1)
    vmad += struct.pack("<HhIHHH", 0, 0, quest_id, 5, 2, 1)
    vmad += w("SKI_PlayerLoadGameAlias") + struct.pack("<BH", 0, 0)

    body = sub(b"EDID", z("ETR_CombatController")) + sub(b"VMAD", vmad)
    body += sub(b"FULL", z("Enderal Talent Rotation"))
    body += sub(b"DNAM", struct.pack("<HBBII", 1, 40, 0, 0, 0))
    body += sub(b"NEXT", b"") + sub(b"ANAM", struct.pack("<I", 1))
    body += sub(b"ALST", bytes(4)) + sub(b"ALID", z("PlayerRef")) + sub(b"FNAM", bytes(4))
    body += sub(b"ALFR", struct.pack("<I", 0x14)) + sub(b"VTCK", bytes(4)) + sub(b"ALED", b"")
    groups = group(b"FLST", b"".join(list_records)) + group(b"QUST", record(b"QUST", body, quest_id))
    header = sub(b"HEDR", struct.pack("<fII", 1.7, len(lists) + 3, QUEST + 1 + len(lists)))
    header += sub(b"CNAM", z("Enderal Talent Rotation"))
    for master in MASTERS:
        header += sub(b"MAST", z(master)) + sub(b"DATA", bytes(8))
    # Light ESP, with new records in the 0x800-0xFFF range.
    return record(b"TES4", header, flags=0x200) + groups, struct.pack("<I", quest_id)


def compile_all(args, source, output):
    imports = ";".join(str(p.resolve()) for p in (source, args.source, args.extender))
    flags = args.source / "TESV_Papyrus_Flags.flg"
    for name in (SCRIPT, COOLDOWN):
        script = source / (name + ".psc")
        command = [str(args.compiler), "compile", str(script), "--import", imports,
                   "--flags", str(flags), "--out", str(output), "--user", "ETR", "--computer", "ETR"]
        subprocess.run(command, check=True)
        pex = output / (name + ".pex")
        if not pex.read_bytes().startswith(bytes.fromhex("fa57c0de0302")):
            raise ValueError(f"Invalid Skyrim PEX header in {pex.name}")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--data", type=Path, required=True)
    parser.add_argument("--source", type=Path, required=True, help="Extracted ScriptsEnderal.zip source/scripts")
    parser.add_argument("--extender", type=Path, required=True, help="Directory containing the installed PO3_SKSEFunctions.psc")
    parser.add_argument("--original-pex", type=Path, required=True, help="Original installed cooldown PEX extracted from E - Misc.bsa")
    parser.add_argument("--compiler", type=Path, required=True, help="Path to SkQE pex.exe")
    parser.add_argument("--output", type=Path, default=ROOT / "dist" / f"Enderal-Talent-Rotation-{VERSION}.zip")
    args = parser.parse_args()
    args.compiler = args.compiler.resolve()
    for path in (args.data / MASTERS[0], args.data / MASTERS[-1], args.original_pex, args.source / (COOLDOWN + ".psc")):
        verify_hash(path)
    validate_bindings(args.data)

    work = ROOT / "build"
    source = work / "source"
    stage = work / "Data"
    for path in (source, stage / "Scripts", stage / "SEQ"):
        path.mkdir(parents=True, exist_ok=True)
    shutil.copyfile(ROOT / "source" / (SCRIPT + ".psc"), source / (SCRIPT + ".psc"))
    upstream = (args.source / (COOLDOWN + ".psc")).read_bytes().decode("utf-8-sig")
    addition = (ROOT / "source" / "ETR_CooldownBridge.psc.inc").read_text()
    (source / (COOLDOWN + ".psc")).write_text(upstream.rstrip() + "\n" + addition, encoding="utf-8")
    compile_all(args, source, stage / "Scripts")
    esp, seq = plugin_bytes()
    (stage / PLUGIN).write_bytes(esp)
    (stage / "SEQ" / (Path(PLUGIN).stem + ".seq")).write_bytes(seq)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    pending = args.output.with_suffix(".tmp")
    try:
        with zipfile.ZipFile(pending, "w", zipfile.ZIP_DEFLATED) as archive:
            for path in (stage / PLUGIN, stage / "SEQ" / (Path(PLUGIN).stem + ".seq"),
                         stage / "Scripts" / (SCRIPT + ".pex"), stage / "Scripts" / (COOLDOWN + ".pex")):
                archive.write(path, path.relative_to(stage).as_posix())
            archive.write(ROOT / "docs" / "INSTALL.txt", "Enderal Talent Rotation.txt")
        with zipfile.ZipFile(pending) as archive:
            corrupt = archive.testzip()
            if corrupt:
                raise ValueError(f"Damaged archive member: {corrupt}")
        pending.replace(args.output)
    finally:
        pending.unlink(missing_ok=True)
    print(args.output.resolve())


if __name__ == "__main__":
    main()
