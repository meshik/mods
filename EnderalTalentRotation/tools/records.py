"""Inspect local Skyrim SE plugin records without writing to the game."""

import argparse
from collections import defaultdict
from pathlib import Path
from struct import Struct, unpack_from
from zlib import decompress

HEADER = Struct("<4sIIIIHH")
SUBRECORD = Struct("<4sH")


def records(data, start=0, end=None):
    end = len(data) if end is None else end
    while start < end:
        tag, length, flags, form_id, *_ = HEADER.unpack_from(data, start)
        content = start + HEADER.size
        stop = start + length if tag == b"GRUP" else content + length
        if stop > end or stop < content:
            raise ValueError(f"Invalid record at offset {start:#x}")
        if tag == b"GRUP":
            yield from records(data, content, stop)
        else:
            body = data[content:stop]
            if flags & 0x40000:
                body = decompress(body[4:])
            yield tag, form_id, body
        start = stop


def fields(body):
    offset = 0
    while offset < len(body):
        tag, length = SUBRECORD.unpack_from(body, offset)
        offset += SUBRECORD.size
        if tag == b"XXXX":
            length, = unpack_from("<I", body, offset)
            offset += 4
            tag, _ = SUBRECORD.unpack_from(body, offset)
            offset += SUBRECORD.size
        stop = offset + length
        if stop > len(body):
            raise ValueError(f"Truncated {tag!r} at offset {offset:#x}")
        yield tag, body[offset:stop]
        offset = stop


def text(data):
    return data.rstrip(b"\0").decode("utf-8", errors="replace")


def local_ref(form_id, files):
    if form_id:
        return files[form_id >> 24], form_id & 0xFFFFFF
    return None


class Record:
    def __init__(self, tag, key, body, files, strings):
        self.tag, self.key, self.files = tag, key, files
        self.fields = defaultdict(list)
        for name, value in fields(body):
            self.fields[name].append(value)
        self.editor_id = text(self.first(b"EDID"))
        name = self.first(b"FULL")
        self.name = strings.get(unpack_from("<I", name)[0], "") if strings and len(name) == 4 else text(name)

    def first(self, tag):
        return next(iter(self.fields[tag]), b"")

    def ref(self, data, offset=0):
        return local_ref(unpack_from("<I", data, offset)[0], self.files)

    def __str__(self):
        file, form_id = self.key
        return f"{file}:{form_id:06X} {self.editor_id} {self.name}".rstrip()


def read_strings(path):
    if not path.is_file():
        return {}
    data = path.read_bytes()
    count, size = unpack_from("<II", data)
    base = 8 + 8 * count
    if base + size != len(data):
        raise ValueError(f"Invalid strings table {path.name}")
    return {
        key: text(data[base + offset:data.index(0, base + offset)])
        for key, offset in Struct("<II").iter_unpack(data[8:base])
    }


def load_plugins(data, names, wanted):
    index = {}
    for name in names:
        stream = records((data / name).read_bytes())
        tag, _, header = next(stream)
        if tag != b"TES4":
            raise ValueError(f"Missing plugin header in {name}")
        files = [text(v) for t, v in fields(header) if t == b"MAST"] + [name]
        strings = read_strings(data / "Strings" / (Path(name).stem + "_english.strings"))
        for tag, form_id, body in stream:
            if tag in wanted:
                key = local_ref(form_id, files)
                index[key] = Record(tag, key, body, files, strings)
    return index


def report(index):
    for record in index.values():
        if record.tag in (b"RACE", b"MGEF", b"SPEL") and (
            "talentcooldown" in record.editor_id.lower() or record.tag == b"RACE"
        ):
            print(record, record.first(b"DATA")[:8].hex())
        if record.tag != b"SHOU":
            continue
        print(record)
        for tier in record.fields[b"SNAM"]:
            word = index.get(record.ref(tier))
            spell = index.get(record.ref(tier, 4))
            recovery, = unpack_from("<f", tier, 8)
            print(f"  {recovery:g} s | {word} | {spell}")
            if not spell:
                continue
            print(f"    SPIT {spell.first(b'SPIT').hex(' ')}")
            for effect_id, efit in zip(spell.fields[b"EFID"], spell.fields[b"EFIT"], strict=True):
                effect = index.get(spell.ref(effect_id))
                print(f"    {unpack_from('<fII', efit)} {effect}")
                if effect:
                    vmad = effect.first(b"VMAD")
                    script = text(vmad[8:8 + unpack_from("<H", vmad, 6)[0]]) if vmad else ""
                    print(f"      {effect.first(b'DATA').hex(' ')} {script}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("data", type=Path)
    parser.add_argument("plugins", nargs="+")
    args = parser.parse_args()
    report(load_plugins(args.data, args.plugins, {b"SHOU", b"SPEL", b"RACE", b"WOOP", b"MGEF"}))
