"""Build a mod-manager-ready archive for the audited Enderal installation."""

import argparse
import base64
import hashlib
from pathlib import Path
import shutil
import struct
import subprocess
import zipfile

from bridge_recipe import make_recipe
from records import load_plugins

ROOT = Path(__file__).resolve().parents[1]
PLUGIN = "Enderal Talent Rotation.esp"
SCRIPT = "ETR_CombatMCM"
COOLDOWN = "_00e_game_talentcooldownsc"
VERSION = "0.5.0-preview.6"
DLL = "EnderalTalentRotation.dll"
MASTERS = ("Skyrim.esm", "Update.esm", "Enderal - Forgotten Stories.esm")
HASHES = {
    "Skyrim.esm": "92f5d5490ef9216b67c6bf5986e52dcba75dab5d0fe892c76a0e535eaa4e76e4",
    MASTERS[-1]: "0dd6d96bf2768315658457839a840829cae77011df8eb9d1846a29355d3bfad2",
    COOLDOWN + ".psc": "f53bf182efd40380ded00624ce7df73473498c951da4b2bc87c246b2a15e35ae",
    COOLDOWN + ".pex": "e0e81beb90e7a17c424f562ef59d106c31c749f512e5dcbae1e91271469885c9",
    "SkyrimSE.exe": "846efccf0c1374d71f892907f46549560f2fcb0a75cb87a3eed438baa0f1402f",
}

# Name, shout, original tier-one spell, granting memory, and base effect.
# IDs use the ESP master order. Affinities grant a spell instead of a memory perk.
FS = 2 << 24
RECALL = FS | 0x01EC77  # Learned directly on crafting the first trinket.
AFFINITIES = {FS | 0x02F0E8, FS | 0x02F0E9, FS | 0x02F0EA}
TALENTS = (
    ("Focus",       0x07FB42, 0x07FB48, 0x03FD4D, 0x07FA7A),
    ("Rocksolid",   0x066839, 0x067225, 0x069D64, 0x067243),
    ("Iron Maiden", 0x066838, 0x06720B, 0x069D6B, 0x067238),
    ("Assassination", 0x07FB43, 0x07FB4B, 0x0C0882, 0x07FA7D),
    ("Tempest",     0x07FB41, 0x07FB46, 0x07BCD6, 0x07FA7C),
    ("Well of Life", 0x0B6E5F, 0x0B6E54, 0x069D09, 0x0B6E60),
    ("Shock Nova", 0x10D1BA, 0x111E23, 0x069D1C, 0x10D1B2),
    ("Archaic Might", 0x013E07, 0x013F3A, 0x069D4B, 0x07F82F),
    ("Eye of the Storm", 0x03A473, 0x03A472, 0x069CEC, 0x03A46E),
    ("Flash Powder", 0x03C6B3, 0x0F8625, 0x069D33, 0x0EEE92),
    ("Psionic Veil", 0x03C6BD, 0x03C6BE, 0x0F8688, 0x067239),
    ("Blade Dance", 0x066836, 0x067208, 0x069D5B, 0x06724F),
    ("Fire Arrow", 0x05C233, 0x05C24D, 0x069CD3, 0x05BD36),
    ("Skaraggian Stance", 0x066832, 0x067221, 0x0B651E, 0x067249),
    ("Qyranian Stance", 0x066834, 0x0F865A, 0x069D54, 0x06723D),
    ("Net of Souls", FS | 0x01E97C, FS | 0x01E976, FS | 0x01E95B, FS | 0x01E977),
    ("United Souls", FS | 0x02F1AD, FS | 0x02F1A9, FS | 0x02F0EA, FS | 0x02F1A8),
    ("Call Apparition", RECALL, FS | 0x01EC76, RECALL, FS | 0x01EC75),
    ("Call of the Hunt", FS | 0x02EA9F, FS | 0x02EAB2, FS | 0x029BBD, FS | 0x02EAB1),
    ("Detoxification", FS | 0x02EAA0, FS | 0x02EAC4, FS | 0x029BCA, FS | 0x02EAC5),
    ("Switch Instinct", FS | 0x02EFD8, FS | 0x02EFD7, FS | 0x029BBE, FS | 0x02EFD6),
    ("Colossus", FS | 0x02F19A, FS | 0x02F19E, FS | 0x02F0E9, FS | 0x02F19F),
    ("Massacre", FS | 0x02F395, FS | 0x02F390, FS | 0x02F0E8, FS | 0x02F38F),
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
        s, sp, p, m = (index[(MASTERS[form >> 24], form & 0xFFFFFF)] for form in (shout, spell, perk, effect))
        grant_type = b"SPEL" if perk in AFFINITIES else b"PERK"
        if shout == RECALL:
            grant_type = b"SHOU"
        if (s.tag, sp.tag, p.tag, m.tag) != (b"SHOU", b"SPEL", grant_type, b"MGEF"):
            raise ValueError(f"Wrong record type for {name}")
        if any(s.ref(tier, 4) != sp.key for tier in s.fields[b"SNAM"]) or len(s.fields[b"SNAM"]) != 3:
            raise ValueError(f"Invalid shout tier data for {name}")
        for tier in s.fields[b"SNAM"]:
            recovery = struct.unpack_from("<f", tier, 8)[0]
            if (shout == RECALL and recovery != 0) or (shout != RECALL and recovery <= 0):
                raise ValueError(f"Unexpected recovery for {name}")
        if m.key != sp.ref(sp.first(b"EFID")):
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


def compile_native(args, recipe, exe, work, output):
    # PE section mapping for the vtable and routine verified against 1.7.104.
    # Store a SHA-256 fingerprint instead of any executable bytes in the DLL.
    pe = struct.unpack_from("<I", exe, 0x3C)[0]
    section_count, timestamp = struct.unpack_from("<HI", exe, pe + 6)
    optional_size = struct.unpack_from("<H", exe, pe + 20)[0]
    image_size = struct.unpack_from("<I", exe, pe + 0x50)[0]
    image_base = struct.unpack_from("<Q", exe, pe + 0x30)[0]

    def read_rva(rva, size):
        for index in range(section_count):
            row = pe + 24 + optional_size + index * 40
            address, disk_size, offset = struct.unpack_from("<III", exe, row + 12)
            if address <= rva and rva + size <= address + disk_size:
                start = offset + rva - address
                return exe[start:start + size]
        raise ValueError(f"RVA 0x{rva:x} is not on disk")

    expected_target = 0x14A42C0
    vtable = 0x1B25D38
    if struct.unpack("<Q", read_rva(vtable + 3 * 8, 8))[0] != image_base + expected_target:
        raise ValueError("The compiled-script loader differs from the audited executable")
    loader_length = 64
    loader_digest = hashlib.sha256(read_rva(expected_target, loader_length)).digest()

    def c_bytes(name, data):
        return f"static const uint8_t {name}[] = {{" + ", ".join(f"0x{byte:02x}" for byte in data) + "};"

    header = [
        f"#define ETR_STOCK_SIZE {recipe['stockSize']}",
        f"#define ETR_PATCHED_SIZE {recipe['installedSize']}",
        f"#define ETR_EXE_IMAGE_SIZE 0x{image_size:x}",
        f"#define ETR_EXE_TIMESTAMP 0x{timestamp:x}",
        f"#define ETR_LOADER_PREFIX_SIZE {loader_length}",
        c_bytes("loader_digest", loader_digest),
        c_bytes("stock_digest", bytes.fromhex(recipe["stockSha256"])),
        c_bytes("patched_digest", bytes.fromhex(recipe["installedSha256"])),
        "typedef struct { size_t offset, remove, size; const uint8_t *bytes; } BridgeEdit;",
    ]
    for index, edit in enumerate(recipe["edits"]):
        header.append(c_bytes(f"edit_{index}", base64.b64decode(edit["bytes"])))
    header.append("static const BridgeEdit bridge_edits[] = {")
    for index, edit in enumerate(recipe["edits"]):
        header.append(f"    {{ {edit['offset']}, {edit['remove']}, sizeof(edit_{index}), edit_{index} }},")
    header.append("};")
    (work / "bridge_data.h").write_text("\n".join(header) + "\n", encoding="ascii")
    output.parent.mkdir(parents=True, exist_ok=True)
    subprocess.run([str(args.cc), "-std=c17", "-O2", "-Wall", "-Wextra", "-Werror",
                    "-shared", "-static-libgcc", "-I", str(work),
                    str(ROOT / "tools/native/cooldown_loader.c"), "-lbcrypt", "-o", str(output)],
                   check=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--data", type=Path, required=True)
    parser.add_argument("--source", type=Path, required=True, help="Extracted ScriptsEnderal.zip source/scripts")
    parser.add_argument("--extender", type=Path, required=True, help="Directory containing the installed PO3_SKSEFunctions.psc")
    parser.add_argument("--original-pex", type=Path, required=True, help="Original installed cooldown PEX extracted from E - Misc.bsa")
    parser.add_argument("--compiler", type=Path, required=True, help="Path to SkQE pex.exe")
    parser.add_argument("--cc", type=Path, required=True, help="Path to the x64 Windows GCC executable")
    parser.add_argument("--output", type=Path, default=ROOT / "dist" / f"Enderal-Talent-Rotation-{VERSION}.zip")
    args = parser.parse_args()
    args.compiler = args.compiler.resolve()
    args.cc = args.cc.resolve()
    exe = args.data.parent / "SkyrimSE.exe"
    for path in (args.data / MASTERS[0], args.data / MASTERS[-1], args.original_pex,
                 args.source / (COOLDOWN + ".psc"), exe):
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
    controller = stage / "Scripts" / (SCRIPT + ".pex")
    bridge = stage / "Scripts" / (COOLDOWN + ".pex")
    recipe = make_recipe(args.original_pex.read_bytes(), bridge.read_bytes())
    dll = stage / "SKSE" / "Plugins" / DLL
    compile_native(args, recipe, exe.read_bytes(), work, dll)
    esp, seq = plugin_bytes()
    (stage / PLUGIN).write_bytes(esp)
    (stage / "SEQ" / (Path(PLUGIN).stem + ".seq")).write_bytes(seq)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    pending = args.output.with_suffix(".tmp")
    try:
        with zipfile.ZipFile(pending, "w", zipfile.ZIP_DEFLATED) as archive:
            for path in (stage / PLUGIN, stage / "SEQ" / (Path(PLUGIN).stem + ".seq"), controller, dll):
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
