"""Move Lorica's startup and migration notifications to the Papyrus log."""

import argparse
from pathlib import Path
import re
import subprocess
from tempfile import TemporaryDirectory

ROOT = Path(__file__).resolve().parents[1]
STARTUP_MESSAGES = {
    "AIX_UpkeepPlayerScript": {
        "OnUpdate": {
            '"Lorica RC7: disabled in MCM."',
            "::rc7msg",
            '"Lorica: repaired stale upkeep entries."',
            "::rc4msg",
        },
    },
    "AIX_UpkeepCompatibilityScript": {
        "Maintenance": {
            "::temp26",
            '"Finished Updating Lorica Redone\'s Quests. Continuing Updating."',
        },
        "AddRequiem": {'"Installing Lorica compatibility for Requiem."'},
        "AddLostGrimoire": {'"Installing Lorica compatibility for Lost Grimoire."'},
        "AddWitchhunter": {'"Installing Lorica compatibility for Witchhunter."'},
        "AddApocalypse": {'"Installing Lorica compatibility for Apocalypse."'},
    },
}
CALL = re.compile(r"^(\s*)CALLSTATIC debug Notification (::NoneVar) (.*?)(\s*;@line.*)?$", re.I)


def quiet_assembly(source, messages):
    matched = set()
    function = ""
    lines = []
    for line in source.splitlines():
        stripped = line.strip()
        if stripped.startswith(".function "):
            function = stripped.split()[1]
        elif stripped == ".endFunction":
            function = ""
        call = CALL.fullmatch(line)
        if call and call[3] in messages.get(function, ()):
            key = (function, call[3])
            if key in matched:
                raise ValueError(f"Duplicate notification match: {key}")
            matched.add(key)
            if call[3] == "::rc4msg":
                # The next instruction already traces the prepared spell count.
                line = f"{call[1]}NOP{call[4] or ''}"
            else:
                line = f"{call[1]}CALLSTATIC debug Trace {call[2]} {call[3]} 0{call[4] or ''}"
        lines.append(line)
    expected = {(name, message) for name, args in messages.items() for message in args}
    if matched != expected:
        raise ValueError(f"RC7 notification instructions differ: {sorted(expected - matched)}")
    return "\n".join(lines) + "\n"


def build(pex, data):
    with TemporaryDirectory(dir=data.parent) as work:
        work = Path(work)
        scripts = {}
        for name, messages in STARTUP_MESSAGES.items():
            original = data / "Scripts" / (name + ".pex")
            listing = work / (name + ".pas")
            patched = work / original.name
            subprocess.run([pex, "asm", original, "--out", listing], check=True)
            listing.write_text(quiet_assembly(listing.read_text(encoding="utf-8"), messages), encoding="utf-8")
            subprocess.run([pex, "assemble", listing, "--out", patched], check=True)
            scripts[original] = patched
        for original, patched in scripts.items():
            patched.replace(original)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--pex", type=Path, required=True, help="SkQE pex.exe")
    parser.add_argument("--data", type=Path, default=ROOT / "local" / "Data")
    args = parser.parse_args()
    build(args.pex.resolve(), args.data.resolve())
