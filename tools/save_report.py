# /// script
# requires-python = ">=3.11,<3.15"
# dependencies = ["lz4>=4.4,<5"]
# ///
"""Compare Enderal SE saves read-only. Run with uv run tools/save_report.py FILE.ess ..."""
import argparse
from collections import Counter
from pathlib import Path
import struct

import lz4.block


def papyrus_block(save):
    if save[:13] != b"TESV_SAVEGAME" or struct.unpack_from("<I", save, 17)[0] != 12:
        raise ValueError("Expected an SSE v12 save")
    header = 17 + struct.unpack_from("<I", save, 13)[0]
    width, height, compression = struct.unpack_from("<IIH", save, header - 10)
    base = header + 4 * width * height
    size, compressed = struct.unpack_from("<II", save, base)
    if compression != 2 or compressed != len(save) - base - 8 or size > 128 * 1024**2:
        raise ValueError("Expected an LZ4 save with a valid size")
    data = lz4.block.decompress(save[base + 8:], uncompressed_size=size)
    if len(data) != size:
        raise ValueError("Unexpected decompressed length")
    table = 5 + struct.unpack_from("<I", data, 1)[0]
    offsets = struct.unpack_from("<10I", data, table)
    pos = offsets[5] - base
    for _ in range(offsets[8] + 1):
        tag, length = struct.unpack_from("<II", data, pos)
        pos += 8
        if pos + length > len(data):
            raise ValueError("Invalid global data length")
        if tag == 1001:
            return offsets[9], data[pos:pos + length]
        pos += length
    raise ValueError("Missing Papyrus data")


def instances(block):
    if block[:2] != b"\x06\x00":
        raise ValueError("Unsupported Papyrus version")
    pos = 2

    def take(fmt):
        nonlocal pos
        values = struct.unpack_from("<" + fmt, block, pos)
        pos += struct.calcsize("<" + fmt)
        return values[0]

    strings = []
    for _ in range(take("I")):
        size = take("H")
        strings.append(block[pos:pos + size].decode(errors="replace"))
        pos += size
    for _ in range(take("I")):
        members = take("8xI")
        pos += members * 8
    count = take("I")
    return Counter(strings[take("8xI8x")] for _ in range(count))


def listeners(data):
    if data[:4] != b"SKSE":
        raise ValueError("Invalid co-save")
    pos = 20
    counts = Counter()
    tags = {b"LLIK": "kill", b"ATSR": "reanimate_start", b"DNER": "reanimate_stop"}
    for _ in range(struct.unpack_from("<I", data, 16)[0]):
        plugin, num, size = struct.unpack_from("<III", data, pos)
        pos += 12
        end = pos + size
        for _ in range(num):
            tag, version, length = struct.unpack_from("<4sII", data, pos)
            pos += 12
            if plugin == 0x50335045 and tag in tags:
                n = struct.unpack_from("<Q", data, pos)[0]
                if version != 10 or length != 8 * (1 + n):
                    raise ValueError("Unknown Papyrus Extender registration format")
                counts[tags[tag]] = n
            pos += length
        if pos != end:
            raise ValueError("Invalid SKSE block length")
    if pos != len(data):
        raise ValueError("Invalid SKSE length")
    return counts


def report(path):
    save = path.read_bytes()
    changes, block = papyrus_block(save)
    scripts = instances(block)
    print(path.name)
    print(f"ESS {len(save):,} bytes, {changes:,} changed records, "
          f"Papyrus {len(block):,} uncompressed bytes, {scripts.total():,} instances")
    companion = path.with_suffix(".skse")
    if companion.exists():
        data = companion.read_bytes()
        print(f"SKSE {len(data):,} bytes, Papyrus Extender listeners {dict(listeners(data))}")
    else:
        print("Missing SKSE companion")
    for name, count in sorted(scripts.items()):
        if name.lower().startswith(("aix_", "ym_", "lr_", "etr_", "eu_", "eer_", "na_", "nar_")):
            print(f"  {name} {count}")
    return scripts


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("saves", type=Path, nargs="+")
    args = parser.parse_args()
    results = [report(path) for path in args.saves]
    if len(results) > 1:
        print("Largest instance increases", (results[-1] - results[0]).most_common(10))
        print("Largest instance decreases", (results[0] - results[-1]).most_common(10))
