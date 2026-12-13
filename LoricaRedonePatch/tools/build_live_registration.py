"""Compile and bind targeted spell registration against the verified RC8 scripts."""

import argparse
import hashlib
import json
from pathlib import Path
import re
import shutil
import subprocess
from tempfile import TemporaryDirectory

ROOT = Path(__file__).resolve().parents[1]
HELPER = "LR_SpellRegistration"
INPUT_HASHES = {
    "AIX_UpkeepCompatibilityScript": "affd119ad190115beea909432df73145b9f1a7f99404d20daf284bd37abba096",
    "AIX_UpkeepPlayerScript": "0e118facd81ba6a925305a348dd857fbeaafffb549744e7ef3807a521aca81d9",
    "YM_Lorica_AddSpell": "7e7bbac2142c89066e29039dca1002ee4ecc9c4d9abadefc0bc4347f3f192dc8",
    "YM_mcmConfigBase": "8d7e69bf950318178e8e6c56913a3ea4dc5c1a674c7e070f7a67e808c971f287",
}


def edit_function(script, name, edit):
    pattern = re.compile(r"(?im)^        \.function " + re.escape(name) + r"\s*\n")
    locations = list(pattern.finditer(script))
    if len(locations) != 1:
        raise ValueError(f"Expected one function named {name}")
    start = locations[0].end()
    end = script.index("        .endFunction", start)
    method = script[start:end]
    return script[:start] + edit(method) + script[end:]


def replace_entry(method, power):
    locals_at = method.index("          .localTable\n")
    code = [
        "          .localTable",
        "            .local ::NoneVar None",
    ]
    if power:
        code.append("            .local lrMatch Bool")
    code.extend(["          .endLocalTable", "          .code"])
    if power:
        if ".param akcaster actor" not in method.lower():
            raise ValueError("Unexpected caster argument")
        code += [
            "            COMPAREEQ lrMatch akCaster ::PlayerREF_var",
            "            JUMPF lrMatch lrDone",
        ]
    code.append(f"            CALLSTATIC {HELPER} AddEquipped ::NoneVar ::PlayerREF_var ::AIX_UpkeepQuest_var")
    if power:
        code.append("            lrDone:")
    code += ["            RETURN None", "          .endCode"]
    return method[:locals_at] + "\n".join(code) + "\n"


def guard_bulk(method, rebuilding):
    table = "          .endLocalTable\n"
    method = method.replace(table, "            .local lrLocked Bool\n" + table, 1)
    # Patch after the stock early returns, immediately before the snapshots.
    anchor = "            CALLSTATIC jsonutil FormListToArray "
    entry = method.index(anchor)
    ending = method.rindex("            RETURN None")
    if "RETURN " in method[entry:ending]:
        raise ValueError("Unexpected return inside a Lorica bulk edit")
    begin = [
        f"            CALLSTATIC {HELPER} BeginDefinitionEdit lrLocked self",
        "            JUMPT lrLocked lrBulkBegin",
        "            RETURN None",
        "            lrBulkBegin:",
        "            CALLSTATIC storageutil FormListCount ::lrStable1 ::lrStableNullForm pAppliedSpells",
    ]
    if rebuilding:
        begin.append("            ASSIGN ::rc4tracked ::lrStable1")
    else:
        begin += [
            "            COMPAREGT ::lrStable2 ::lrStable1 0",
            "            JUMPT ::lrStable2 lrBulkEnd",
        ]
    end = "" if rebuilding else "            lrBulkEnd:\n"
    end += f"            CALLSTATIC {HELPER} Unlock ::NoneVar self\n"
    return method[:entry] + "\n".join(begin) + "\n" + method[entry:ending] + end + method[ending:]


def build(args):
    data = args.data.resolve()
    if not data.is_relative_to((ROOT / "local").resolve()):
        raise ValueError("Build into LoricaRedonePatch/local first")
    scripts = data / "Scripts"
    config_path = data / "MCM" / "Config" / "Lorica Redone" / "config.json"
    config = json.loads(config_path.read_text(encoding="utf-8"))
    add_actions = [
        option for page in config["pages"] for option in page["content"]
        if option.get("action", {}).get("function") == "AddSpellToLorica"
    ]
    if len(add_actions) != 1:
        raise ValueError("Expected one Lorica Add Spell control")
    add_actions[0]["help"] = "Register the spell ranks in your hands while other buffs stay active. Let the selected spell expire if it is already active."
    for name, expected in INPUT_HASHES.items():
        prior = scripts / (name + ".pex")
        actual = hashlib.sha256(prior.read_bytes()).hexdigest()
        if actual != expected:
            raise ValueError(f"{prior.name} is not the audited RC8 input. Run both prior build steps first.")

    with TemporaryDirectory(dir=data.parent) as folder:
        work = Path(folder)
        imports = ";".join(str(path.resolve()) for path in args.imports)
        resolve = work / "resolve"
        (resolve / "Scripts").mkdir(parents=True)
        for name in ("AIX_UpkeepCompatibilityScript", "AIX_UpkeepPlayerScript"):
            shutil.copyfile(scripts / (name + ".pex"), resolve / "Scripts" / (name + ".pex"))
        shutil.copyfile(args.mcm_bsa, resolve / "MCMHelper.bsa")
        subprocess.run([
            args.pex, "compile", ROOT / "source" / (HELPER + ".psc"),
            "--flags", args.flags, "--import", imports, "--resolve", resolve, "--out", work,
            "--user", "LoricaPatch", "--computer", "Build",
        ], check=True)
        edits = {
            "YM_Lorica_AddSpell": {"AddSpells": lambda method: replace_entry(method, True)},
            "YM_mcmConfigBase": {"AddSpellToLorica": lambda method: replace_entry(method, False)},
            "AIX_UpkeepCompatibilityScript": {
                "AddDebuffs": lambda method: guard_bulk(method, True),
                "RemoveAllDebuffs": lambda method: guard_bulk(method, False),
            },
        }
        for name, functions in edits.items():
            listing = work / (name + ".pas")
            subprocess.run([args.pex, "asm", scripts / (name + ".pex"), "--out", listing], check=True)
            source = listing.read_text(encoding="utf-8")
            for function, edit in functions.items():
                source = edit_function(source, function, edit)
            listing.write_text(source, encoding="utf-8")
            subprocess.run([args.pex, "assemble", listing, "--out", work / (name + ".pex")], check=True)
        for name in (*edits, HELPER):
            (work / (name + ".pex")).replace(scripts / (name + ".pex"))
        config_path.write_text(json.dumps(config, indent=2) + "\n", encoding="utf-8")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--pex", type=Path, required=True)
    parser.add_argument("--flags", type=Path, required=True)
    parser.add_argument("--imports", type=Path, nargs="+", required=True)
    parser.add_argument("--mcm-bsa", type=Path, required=True)
    parser.add_argument("--data", type=Path, default=ROOT / "local" / "Data")
    args = parser.parse_args()
    args.pex = args.pex.resolve()
    build(args)
