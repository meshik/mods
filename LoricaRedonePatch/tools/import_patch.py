"""Recreate the complete local Lorica overlay from the three original updates."""

import argparse
import json
from pathlib import Path
from zipfile import ZipFile

ROOT = Path(__file__).resolve().parents[1]
CONFIG = "MCM/Config/Lorica Redone/config.json"
RC7 = {"Scripts/AIX_UpkeepPlayerScript.pex", "Scripts/AIX_UpkeepCompatibilityScript.pex"}
GENERATED = "Scripts/LR_SpellRegistration.pex"


def import_patch(rc3, rc6, rc7):
    manifest = json.loads((ROOT / "package.json").read_text(encoding="utf-8"))
    data = ROOT / manifest["runtime"]
    members = {}
    with ZipFile(rc3) as base, ZipFile(rc6) as settings, ZipFile(rc7) as hotfix:
        for name in manifest["files"]:
            if name == GENERATED:
                continue
            if name in RC7:
                members[name] = hotfix.read("Data/" + name)
            elif name == CONFIG:
                members[name] = settings.read("Data/" + name)
            else:
                members[name] = base.read(name)
    json.loads(members[CONFIG])
    for name, contents in members.items():
        if name.endswith(".pex") and not contents.startswith(bytes.fromhex("fa57c0de0302")):
            raise ValueError(f"Invalid Skyrim PEX: {name}")
        if not contents:
            raise ValueError(f"Empty overlay file: {name}")
    for name, contents in members.items():
        path = data / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(contents)
    (data / GENERATED).unlink(missing_ok=True)
    return len(members)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("rc3", type=Path, help="Lorica_Redone_v2_RC3_Performance_and_Duration.zip")
    parser.add_argument("rc6", type=Path, help="Enderal_Lorica_RC6_Compact_Statistics_Update.zip")
    parser.add_argument("rc7", type=Path, help="Lorica_Redone_v2_RC7_Buff_Persistence_Hotfix.zip")
    args = parser.parse_args()
    print(f"Imported {import_patch(args.rc3, args.rc6, args.rc7)} Lorica overlay files.")
