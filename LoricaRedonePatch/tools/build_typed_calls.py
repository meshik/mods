"""RC11. Match Papyrus parameter types in the RC10 hand-written assembly."""
import argparse
from pathlib import Path
import re
import subprocess
from tempfile import TemporaryDirectory

from build_live_registration import edit_function

ROOT = Path(__file__).resolve().parents[1]
PLAYER = "AIX_UpkeepPlayerScript"
COMPAT = "AIX_UpkeepCompatibilityScript"


def cast_arguments(method, variable, kind, source, pattern, expected):
    # Cast at the call site. A jump to its preceding label must execute the cast.
    def update(match):
        return f"            CAST {variable} {source}\n{match[1]}{variable}"

    method, count = re.subn(pattern + re.escape(source) + r"\b", update, method)
    if count != expected:
        raise ValueError(f"Expected {expected} calls for {variable}, found {count}")
    return method.replace("          .endLocalTable",
                          f"            .local {variable} {kind}\n          .endLocalTable", 1)


def update_script(name, text):
    if name == PLAYER:
        for event, count in (("OnUpdate", 3), ("AdjustDebuffPenalties", 1),
                             ("DispelAllToggledSpells", 1)):
            text = edit_function(text, event, lambda body: cast_arguments(
                body, "lrPlayerRef", "ObjectReference", "::PlayerREF_var",
                r"(?im)^( +CALLSTATIC po3_sksefunctions GetActiveMagicEffects \S+ )", count))
    elif name == COMPAT:
        for event in ("AddDebuffs", "RemoveAllDebuffs"):
            text = edit_function(text, event, lambda body: cast_arguments(
                body, "lrOwner", "Quest", "self",
                r"(?im)^( +CALLSTATIC LR_SpellRegistration (?:BeginDefinitionEdit|Unlock) \S+ )", 2))
    return text


def build(pex, data):
    scripts = data / "Scripts"
    with TemporaryDirectory(dir=data.parent) as tmp:
        work = Path(tmp)
        for name in (PLAYER, COMPAT):
            script = name + ".pex"
            listing = work / (name + ".pas")
            subprocess.run([pex, "asm", scripts / script, "--out", listing], check=True)
            patched = update_script(name, listing.read_text(encoding="utf-8"))
            listing.write_text(patched, encoding="utf-8")
            subprocess.run([pex, "assemble", listing, "--out", work / script], check=True)
            subprocess.run([pex, "asm", work / script, "--out", listing], check=True)
            result = listing.read_text(encoding="utf-8")
            variable, count = ("lrPlayerRef", 5) if name == PLAYER else ("lrOwner", 4)
            calls = re.findall(rf"CAST {variable} [^\n]+\n +CALLSTATIC [^\n]+ {variable}\b", result)
            if len(calls) != count:
                raise ValueError(f"Failed cast verification in {script}")
        for script in work.glob("*.pex"):
            script.replace(scripts / script.name)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--pex", type=Path, required=True)
    parser.add_argument("--data", type=Path, default=ROOT / "local" / "Data")
    args = parser.parse_args()
    build(args.pex.resolve(), args.data.resolve())
