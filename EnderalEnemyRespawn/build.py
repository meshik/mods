"""Audit Enderal enemy placements and build the light plugin and Papyrus script."""

import argparse
from hashlib import file_digest
from pathlib import Path
import re
from struct import pack, unpack_from
import subprocess
import sys
from zlib import decompress

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT.parent / "EnderalTalentRotation" / "tools"))
from records import HEADER, Record, fields, local_ref, text

MASTERS = {
    "Skyrim.esm": "92f5d5490ef9216b67c6bf5986e52dcba75dab5d0fe892c76a0e535eaa4e76e4",
    "Update.esm": "7cfedc88531fa23413b349cfda79067b8ba981b478428427dc1dadf985978801",
    "Enderal - Forgotten Stories.esm": "0dd6d96bf2768315658457839a840829cae77011df8eb9d1846a29355d3bfad2",
}
NAME = "Enderal Enemy Respawn"
SCRIPT = "EER_PlayerAlias"
WATCH = {b"TES4", b"ACHR", b"NPC_", b"CELL", b"WRLD", b"ECZN", b"QUST", b"LCTN", b"FACT"}

# These factions contain hostile actors that can be unaggressive until the
# player approaches their warning radius. AnimalFaction alone includes prey.
ENEMY_FACTIONS = set("""
    ArpFaction BanditFaction BanditFriendFaction MagicCreatureFaction
    SpiderFaction SprigganFaction StarlingBotFaction UndeadFaction PossessedFaction
    NehrimArmyFaction Creature_CrabFaction Creature_DragonFaction
    Creature_ElementalMudFaction Creature_FishPredatorFaction Creature_FourtuskFaction
    Creature_GlacierHoundFaction Creature_TriceratopsFaction Creature_TyargeFaction
    Creature_AncestralSpiritFaction Creature_BearFaction Creature_BlackWolfFaction
    Creature_BoneripperFaction Creature_DeerstalkerFaction Creature_ElementalFireFaction
    Creature_ElementalFrostFaction Creature_ElementalMudFaction Creature_ElementalSoilFaction
    Creature_ElementalWolfFaction Creature_LeopardFaction Creature_LionFaction
    Creature_MagicAnomalyFaction Creature_PusbugFaction Creature_RatBigFaction
    Creature_SpecterFaction Creature_SteppeCrusherFaction Creature_TigerFaction
    Creature_TrollFaction Creature_VatyrFaction Creature_WispFaction Creature_WolfFaction
""".split())


STORY_ID = re.compile(r"(?:^|_)(?:mq|nq|nqr|cqc|fs_?(?:nq|nqr)|sc)\d", re.IGNORECASE)
UNIQUE_BASE = re.compile(r"(?:^|_)uni", re.IGNORECASE)
SAFE_SCRIPTS = {
    "_00e_epondeath", "defaultblockactivation",
    "_00e_enemygroupchildscript", "_00e_enemygroupparentscript",
}
# These stock bases represent specific characters or encounters despite
# lacking the Unique flag. Use editor IDs so the audit works in any language.
NAMED_BASES = set("""
    _05E_BanditBossGalgart _14E_Anthal _15E_VatyrVaBossHeuschober
    _15E_VatyrVaBossHeuschoberOben _30E_BanditWirtin01 _30E_DerSkaraggHexer
    _30E_Underwaterbeast _33E_BanditKartis _33E_BanditPodrim
    _35E_EsartiraGoldenforst _36E_LostOneLord_Miskamuhr _50E_CrystalWidow
    _55E_Urtas _60E_EistrollMomog _70E_EistrollGrodrok
""".split())
# These individual Lost One placements carry unique set pieces. The same
# bases are also used for ordinary encounters elsewhere.
SPECIAL_PLACEMENTS = {("Skyrim.esm", ref) for ref in (0x02323A, 0x036D6A, 0x13CA4C)}


def walk(data, start=0, end=None, cell=0, world=0):
    end = len(data) if end is None else end
    while start < end:
        kind, size, flags, form_id, *_ = HEADER.unpack_from(data, start)
        body = start + HEADER.size
        if kind == b"GRUP":
            stop = start + size
            child_cell = flags if form_id == 6 else cell
            child_world = flags if form_id == 1 else world
            yield from walk(data, body, stop, child_cell, child_world)
        else:
            stop = body + size
            if kind in WATCH:
                payload = data[body:stop]
                if flags & 0x40000:
                    payload = decompress(payload[4:])
                yield kind, flags, form_id, cell, world, payload
        if stop < body or stop > end:
            raise ValueError(f"Invalid record at {start:#x}")
        start = stop


def read_masters(data):
    index = {}
    placement = {}
    for name, expected in MASTERS.items():
        with (data / name).open("rb") as stream:
            if file_digest(stream, "sha256").hexdigest() != expected:
                raise ValueError(f"{name} differs from the audited Enderal installation")
            stream.seek(0)
            contents = walk(stream.read())
        kind, _, _, _, _, header = next(contents)
        if kind != b"TES4":
            raise ValueError(f"Invalid master {name}")
        files = [text(value) for tag, value in fields(header) if tag == b"MAST"] + [name]
        for kind, flags, form_id, cell, world, payload in contents:
            key = local_ref(form_id, files)
            index[key] = Record(kind, key, payload, files, {})
            if kind == b"ACHR":
                placement[key] = (flags, local_ref(cell, files), local_ref(world, files))
    return index, placement


def referenced_actors(index):
    references = set()
    for record in index.values():
        if record.tag == b"QUST":
            references.update(record.ref(value) for value in record.fields[b"ALFR"])
            references.update(record.ref(value) for value in record.fields[b"ALUA"])
        if record.tag == b"LCTN":
            for tag in (b"ACSR", b"LCSR"):
                for data in record.fields[tag]:
                    references.update(record.ref(data, offset + 4) for offset in range(0, len(data), 16))
    return references


def has_ordinary_scripts(record):
    vmad = record.first(b"VMAD")
    if not vmad:
        return True
    count, = unpack_from("<H", vmad, 4)
    if count != 1:
        return count == 0
    length, = unpack_from("<H", vmad, 6)
    return text(vmad[8:8 + length]).lower() in SAFE_SCRIPTS


def actor_config(base):
    config = base.first(b"ACBS")
    if base.tag == b"NPC_" and len(config) >= 24:
        return unpack_from("<I", config)[0], unpack_from("<H", config, 18)[0]
    return None


def template_source(base, mask, index):
    seen = set()
    while base and base.key not in seen:
        seen.add(base.key)
        config = actor_config(base)
        if config is None:
            return None
        if not config[1] & mask:
            return base
        template = base.first(b"TPLT")
        base = index.get(base.ref(template)) if template else None
    return None


def eligible_base(base, index, protected):
    sources = [template_source(base, flag, index) for flag in (0x80, 0x04, 0x10, 0x200)]
    if any(source is None for source in sources):
        return False
    config, affiliations, ai, scripts = sources
    if base.key in protected or (actor_config(base)[0] | actor_config(config)[0]) & 0x80000822:
        return False

    editor_id = base.editor_id.lower()
    if base.editor_id in NAMED_BASES or STORY_ID.search(editor_id) or UNIQUE_BASE.search(editor_id):
        return False
    if any(word in editor_id for word in ("permadead", "friendly", "peaceful", "summon", "trapped", "vision")):
        return False
    if not has_ordinary_scripts(base) or not has_ordinary_scripts(scripts):
        return False
    faction_keys = (affiliations.ref(faction) for faction in affiliations.fields[b"SNAM"])
    factions = {index[key].editor_id for key in faction_keys if key in index}
    if factions & {"IsGuardFaction", "IgnoreInCombatFaction", "Creature__SummonableFaction", "PlayerAlliesFaction"}:
        return False
    return bool(factions & ENEMY_FACTIONS) or ai.first(b"AIDT")[:1] in (b"\x02", b"\x03")


def select_encounters(index, placements):
    protected = referenced_actors(index) | SPECIAL_PLACEMENTS
    encounters = {}
    for key, (flags, cell_key, world_key) in placements.items():
        actor = index[key]
        cell = index.get(cell_key)
        world = index.get(world_key)
        # Placed corpses and initially disabled refs can be scene props.
        if flags & 0x00000A20 or key in protected or cell is None:
            continue
        if actor.first(b"XESP") or actor.first(b"XLRT") or not has_ordinary_scripts(actor) or STORY_ID.search(actor.editor_id):
            continue
        if STORY_ID.search(cell.editor_id) or cell.editor_id.lower().startswith("test"):
            continue
        if world_key and (world is None or STORY_ID.search(world.editor_id)):
            continue
        zone_ref = actor.first(b"XEZN") or cell.first(b"XEZN")
        if zone_ref:
            zone_owner = actor if actor.first(b"XEZN") else cell
            zone = index[zone_owner.ref(zone_ref)]
            if zone.first(b"DATA")[10] & 1:
                continue
        base = index.get(actor.ref(actor.first(b"NAME"))) if actor.first(b"NAME") else None
        if base and eligible_base(base, index, protected):
            encounters[key] = base.key
    return encounters


def sub(tag, body):
    return pack("<4sH", tag, len(body)) + body


def record(tag, body, form_id=0, flags=0):
    return HEADER.pack(tag, len(body), flags, form_id, 0, 44, 0) + body


def group(tag, body):
    return pack("<4sI4siHHHH", b"GRUP", len(body) + 24, tag, 0, 0, 0, 0, 0) + body


def z(value):
    return value.encode("ascii") + b"\x00"


def w(value):
    value = value.encode("ascii")
    return pack("<H", len(value)) + value


def form_id(key):
    master, value = key
    return (list(MASTERS).index(master) << 24) | value


def make_plugin(encounters):
    quest_id = (len(MASTERS) << 24) | 0x800
    lists = b""
    alias = w(SCRIPT) + pack("<BH", 0, 2)
    for offset, (name, items) in enumerate((("EncounterActors", encounters), ("EncounterBases", set(encounters.values()))), 1):
        list_id = quest_id + offset
        body = sub(b"EDID", z("EER_" + name))
        body += b"".join(sub(b"LNAM", pack("<I", item)) for item in sorted(map(form_id, items)))
        lists += record(b"FLST", body, list_id)
        alias += w(name) + pack("<BBHhI", 1, 1, 0, -1, list_id)

    # A start-game-enabled quest with its script attached to the player alias.
    vmad = pack("<HHH", 5, 2, 0) + pack("<BHHH", 2, 0, 0, 1)
    vmad += pack("<HhIHHH", 0, 0, quest_id, 5, 2, 1) + alias
    quest = sub(b"EDID", z("EER_RespawnController")) + sub(b"VMAD", vmad)
    quest += sub(b"DNAM", pack("<HBBII", 1, 30, 0, 0, 0))
    quest += sub(b"NEXT", b"") + sub(b"ANAM", pack("<I", 1))
    quest += sub(b"ALST", bytes(4)) + sub(b"ALID", z("PlayerRef")) + sub(b"FNAM", bytes(4))
    quest += sub(b"ALFR", pack("<I", 0x14)) + sub(b"VTCK", bytes(4)) + sub(b"ALED", b"")

    header = sub(b"HEDR", pack("<fII", 1.7, 5, 0x803)) + sub(b"CNAM", z(NAME))
    for master in MASTERS:
        header += sub(b"MAST", z(master)) + sub(b"DATA", bytes(8))
    plugin = record(b"TES4", header, flags=0x200)
    plugin += group(b"QUST", record(b"QUST", quest, quest_id)) + group(b"FLST", lists)
    return plugin, pack("<I", quest_id)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for option in ("data", "source", "compiler"):
        parser.add_argument("--" + option, type=Path, required=True)
    args = parser.parse_args()
    game = args.data.resolve()
    source = args.source.resolve()
    index, placements = read_masters(game)
    encounters = select_encounters(index, placements)
    if not encounters:
        raise ValueError("No eligible encounters were found")
    plugin, seq = make_plugin(encounters)
    output = ROOT / "Data"
    for directory in (output / "Scripts", output / "SEQ", ROOT / "local"):
        directory.mkdir(parents=True, exist_ok=True)
    imports = ";".join(map(str, (ROOT / "source", source, game / "Source" / "Scripts")))
    subprocess.run(
        [str(args.compiler.resolve()), "compile", str(ROOT / "source" / (SCRIPT + ".psc")),
         "--import", imports, "--flags", str(source / "TESV_Papyrus_Flags.flg"),
         "--out", str(output / "Scripts"), "--user", "EER", "--computer", "EER"],
        check=True,
    )
    if not (output / "Scripts" / (SCRIPT + ".pex")).read_bytes().startswith(bytes.fromhex("fa57c0de0302")):
        raise ValueError("Unexpected compiled Papyrus format")
    (output / (NAME + ".esp")).write_bytes(plugin)
    (output / "SEQ" / (NAME + ".seq")).write_bytes(seq)
    audit = ["reference\tbase\tcell"]
    for key, base in sorted(encounters.items()):
        audit.append(f"{form_id(key):08X}\t{index[base].editor_id}\t{index[placements[key][1]].editor_id}")
    (ROOT / "local" / "encounters.tsv").write_text("\n".join(audit) + "\n", encoding="utf-8")
    print(f"{len(encounters)} placed enemies across {len(set(placements[key][1] for key in encounters))} cells")


if __name__ == "__main__":
    main()
