"""Build the light Masterwork Manuals plugin from the installed Enderal masters."""

import argparse
from collections import defaultdict
from pathlib import Path
import struct
import sys

PROJECT = Path(__file__).resolve().parent
sys.path.insert(0, str(PROJECT.parent / "EnderalTalentRotation" / "tools"))
from records import Record, fields, load_plugins, local_ref, records, text

MASTERS = ("Skyrim.esm", "Update.esm", "Enderal - Forgotten Stories.esm")
PLUGIN = "Enderal Uncapped - Masterwork Manuals"
LOCAL = len(MASTERS) << 24
QUEST = LOCAL | 0x800
CONFIRM = LOCAL | 0x801
GOLD = 0xF
LEARNING = 0x031ACB
CRAFTING = 0x085A79

SKILLS = (
    ("OneHanded", "One-Handed", 0x039935, LEARNING),
    ("TwoHanded", "Two-Handed", 0x039939, LEARNING),
    ("Marksman", "Marksman", 0x085642, LEARNING),
    ("Block", "Block", 0x039944, LEARNING),
    ("Smithing", "Handicraft", 0x0E7635, CRAFTING),
    ("HeavyArmor", "Heavy Armor", 0x03F86D, LEARNING),
    ("LightArmor", "Light Armor", 0x0E75F2, LEARNING),
    ("Pickpocket", "Sleight of Hand", 0x0E7631, CRAFTING),
    ("Lockpicking", "Lockpicking", 0x0E762D, CRAFTING),
    ("Sneak", "Sneak", 0x08591B, LEARNING),
    ("Alchemy", "Alchemy", 0x0E7625, CRAFTING),
    ("Speechcraft", "Rhetoric", 0x0E7639, CRAFTING),
    ("Alteration", "Mentalism", 0x08561B, LEARNING),
    ("Conjuration", "Entropy", 0x085623, LEARNING),
    ("Destruction", "Elementalism", 0x085617, LEARNING),
    ("Illusion", "Psionics", 0x08561F, LEARNING),
    ("Restoration", "Light Magic", 0x085627, LEARNING),
    ("Enchanting", "Enchanting", 0x0E7629, CRAFTING),
)


def z(value):
    return value.encode("ascii") + b"\0"


def w(value):
    data = value.encode("ascii")
    return struct.pack("<H", len(data)) + data


def u(value):
    return struct.pack("<I", value)


def sub(tag, data):
    return struct.pack("<4sH", tag, len(data)) + data


def body(*items):
    return b"".join(sub(tag, data) for tag, data in items)


def record(tag, data, form=0, flags=0):
    return struct.pack("<4sIIIIHH", tag, len(data), flags, form, 0, 44, 0) + data


def group(tag, data):
    return struct.pack("<4sI4siHHHH", b"GRUP", len(data) + 24, tag, 0, 0, 0, 0, 0) + data


def vmad(script, bindings):
    result = struct.pack("<HHH", 5, 2, 1) + w(script) + struct.pack("<BH", 0, len(bindings))
    for name, value in bindings.items():
        if isinstance(value, str):
            result += w(name) + bytes((2, 1)) + w(value)
        else:
            result += w(name) + bytes((1, 1)) + struct.pack("<HhI", 0, -1, value)
    return result


def resources(index):
    base = MASTERS[0]
    for form, tag in ((GOLD, b"MISC"), (LEARNING, b"GLOB"), (CRAFTING, b"GLOB")):
        if index[base, form].tag != tag:
            raise ValueError(f"Unexpected training resource {form:06X}")
    manuals = {}
    output = []
    for i, (skill, title, stock_id, points) in enumerate(SKILLS):
        stock = index[base, stock_id]
        if stock.tag != b"ALCH" or stock.name.split(": ", 1)[-1] != title + ", Master" or len(stock.fields[b"EFID"]) != 1:
            raise ValueError(f"Incorrect Master book for {title}")
        effect = index[stock.ref(stock.first(b"EFID"))]
        if effect.tag != b"MGEF" or stock.files != [base] or effect.files != [base]:
            raise ValueError(f"Unexpected Master book or effect binding for {title}")
        price = struct.unpack_from("<I", stock.first(b"ENIT"))[0]
        if price != (520 if points == LEARNING else 200):
            raise ValueError(f"Master book value changed for {title}")

        manual_id = LOCAL | (0x810 + 2 * i)
        effect_id = manual_id + 1
        name = "Masterwork Manual: " + title
        manual = body(
            (b"EDID", z("EU_Manual_" + skill)),
            (b"OBND", stock.first(b"OBND")),
            (b"FULL", z(name)),
            (b"KSIZ", stock.first(b"KSIZ")),
            (b"KWDA", stock.first(b"KWDA")),
            (b"MODL", stock.first(b"MODL")),
            (b"MODT", stock.first(b"MODT")),
            (b"DATA", stock.first(b"DATA")),
            (b"ENIT", u(1) + stock.first(b"ENIT")[4:]),
            (b"EFID", u(effect_id)),
            (b"EFIT", stock.first(b"EFIT")),
        )
        magic = body(
            (b"EDID", z("EU_Study_" + skill)),
            (b"VMAD", vmad("EU_MasterworkManual", {
                "Training": QUEST, "Manual": manual_id, "MasterBook": stock_id, "Points": points, "Skill": skill,
            })),
            (b"FULL", z(name)),
            (b"MDOB", effect.first(b"MDOB")),
            (b"KSIZ", effect.first(b"KSIZ")),
            (b"KWDA", effect.first(b"KWDA")),
            (b"DATA", effect.first(b"DATA")),
            *[(b"SNDD", sound) for sound in effect.fields[b"SNDD"]],
            (b"DNAM", z("Requires base skill 100. Spend one skill point and pay the current study fee.")),
        )
        manuals[base, stock_id] = manual_id
        output.extend(((b"ALCH", manual_id, manual), (b"MGEF", effect_id, magic)))
    return manuals, output


def linked_vendor_stocks(index):
    chests = set()
    for faction in index.values():
        if faction.tag != b"FACT" or not faction.first(b"VENC"):
            continue
        reference = index.get(faction.ref(faction.first(b"VENC")))
        if reference and reference.tag == b"REFR" and reference.first(b"NAME"):
            chests.add(reference.ref(reference.first(b"NAME")))
    return chests


def merchant_overrides(index, manuals):
    stock = []
    available = set()
    for key in sorted(linked_vendor_stocks(index)):
        container = index.get(key)
        if not container or container.tag != b"CONT":
            continue
        entries = container.fields[b"CNTO"]
        items = dict.fromkeys(container.ref(entry) for entry in entries)
        wanted = [item for item in items if item in manuals]
        if not wanted:
            continue
        supported = {b"EDID", b"OBND", b"FULL", b"MODL", b"MODT", b"COCT", b"CNTO", b"DATA", b"SNAM", b"QNAM"}
        if set(container.fields) - supported or container.files != list(MASTERS[:len(container.files)]):
            raise ValueError(f"Unexpected inventory format in {container}")
        if len(container.first(b"COCT")) != 4 or container.first(b"COCT") != u(len(entries)):
            raise ValueError(f"Invalid item count in {container}")
        # The destination plugin uses the same master index for all original links.
        available.update(wanted)
        additions = [struct.pack("<Ii", manuals[item], 1) for item in wanted]
        new_fields = {
            **container.fields,
            b"COCT": [u(len(entries) + len(additions))],
            b"CNTO": entries + additions,
        }
        if container.first(b"FULL"):
            new_fields[b"FULL"] = [z(container.name)]
        data = body(*[(tag, raw) for tag, values in new_fields.items() for raw in values])
        file, local = key
        stock.append((b"CONT", (MASTERS.index(file) << 24) | local, data))
    if available != manuals.keys():
        raise ValueError("Some manuals would have no merchant")
    return stock


def build(data, output):
    kinds = {b"ALCH", b"MGEF", b"CONT", b"FACT", b"REFR", b"GLOB", b"MISC"}
    index = load_plugins(data, MASTERS, kinds)
    manuals, new_records = resources(index)
    vendors = merchant_overrides(index, manuals)
    new_records += [
        (b"QUST", QUEST, body(
            (b"EDID", z("EU_ManualTrainingQuest")),
            (b"VMAD", vmad("EU_ManualTraining", {"Gold": GOLD, "ConfirmStudy": CONFIRM}) +
             struct.pack("<BHHH", 2, 0, 0, 0)),
            (b"FULL", z("Masterwork Study")),
            (b"DNAM", struct.pack("<HBBII", 1, 40, 0, 0, 0)),
            (b"NEXT", b""),
        )),
        (b"MESG", CONFIRM, body(
            (b"EDID", z("EU_ConfirmStudy")),
            (b"DESC", z("Study to reach skill rank %.0f?\n\nCost: %.0f pennies and one training point.")),
            (b"INAM", u(0)),
            (b"DNAM", u(1)),
            (b"ITXT", z("Study")),
            (b"ITXT", z("Cancel")),
        )),
    ]
    groups = defaultdict(list)
    for tag, form, payload in new_records + vendors:
        groups[tag].append(record(tag, payload, form))
    metadata = body(
        (b"HEDR", struct.pack("<fII", 1.7, len(new_records) + len(vendors) + len(groups), 0x834)),
        (b"CNAM", z("Enderal Uncapped")),
        *[(tag, value) for master in MASTERS for tag, value in
          ((b"MAST", z(master)), (b"DATA", bytes(8)))],
    )
    plugin = record(b"TES4", metadata, flags=0x200)
    # Follow the masters' group order. Load effects before the items using them.
    order = (b"MGEF", b"CONT", b"ALCH", b"QUST", b"MESG")
    plugin += b"".join(group(tag, b"".join(groups[tag])) for tag in order)
    output.mkdir(parents=True, exist_ok=True)
    (output / (PLUGIN + ".esp")).write_bytes(plugin)
    seq = output / "SEQ" / (PLUGIN + ".seq")
    seq.parent.mkdir(exist_ok=True)
    seq.write_bytes(u(QUEST))
    print(f"Built {len(manuals)} manuals and {len(vendors)} confirmed merchant inventory overrides")
    verify(data, output, vendors)


def verify(data, output, vendors):
    stream = records((output / (PLUGIN + ".esp")).read_bytes())
    signature, _, header = next(stream)
    if signature != b"TES4" or tuple(text(raw) for tag, raw in fields(header) if tag == b"MAST") != MASTERS:
        raise ValueError("Unexpected plugin master list")
    records_by_id = {form: Record(tag, local_ref(form, (*MASTERS, PLUGIN)), raw,
                                  (*MASTERS, PLUGIN), {}) for tag, form, raw in stream}
    if len(records_by_id) != 2 * len(SKILLS) + 2 + len(vendors):
        raise ValueError("Wrong record count")
    originals = load_plugins(data, MASTERS, {b"CONT", b"ALCH"})
    loaded_effects = set()
    for form, entry in records_by_id.items():
        if entry.tag == b"MGEF":
            loaded_effects.add(u(form))
        if entry.tag == b"ALCH" and entry.first(b"EFID") not in loaded_effects:
            raise ValueError(f"Manual precedes its effect: {entry}")
    for i, (skill, _, stock_id, points) in enumerate(SKILLS):
        manual = LOCAL | (0x810 + 2 * i)
        stock = records_by_id[manual]
        effect = records_by_id[manual + 1]
        # Barter dereferences the selected effect without a null check.
        original = originals[MASTERS[0], stock_id]
        if (stock.tag != b"ALCH" or tuple(stock.fields) != tuple(original.fields)
                or stock.fields[b"EFID"] != [u(manual + 1)]
                or stock.fields[b"EFIT"] != original.fields[b"EFIT"]):
            raise ValueError(f"Manual layout differs from Master book for {skill}")
        if stock.first(b"EFID") != u(manual + 1) or effect.first(b"VMAD") != vmad("EU_MasterworkManual", {
            "Training": QUEST, "Manual": manual, "MasterBook": stock_id, "Points": points, "Skill": skill,
        }):
            raise ValueError(f"Incorrect record binding for {skill}")
    for _, form, _ in vendors:
        chest = records_by_id[form]
        original = originals[chest.key]
        entries = chest.fields[b"CNTO"]
        count = len(original.fields[b"CNTO"])
        if entries[:count] != original.fields[b"CNTO"] or chest.first(b"COCT") != u(len(entries)):
            raise ValueError(f"Original inventory was changed for {chest}")
        if any(chest.ref(entry)[0] != PLUGIN or entry[4:] != u(1) for entry in entries[count:]):
            raise ValueError(f"Invalid added stock in {chest}")
    if (output / "SEQ" / (PLUGIN + ".seq")).read_bytes() != u(QUEST):
        raise ValueError("Incorrect SEQ quest ID")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("data", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    build(args.data, args.output)
