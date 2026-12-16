"""Build the RC10 player alias and retire the per-actor Lorica listener."""
import argparse
from pathlib import Path
import subprocess
from tempfile import TemporaryDirectory

PLAYER = "AIX_UpkeepPlayerScript"
EFFECT = "YM_Lorica_EffectFinish_Conjuration"
ROOT = Path(__file__).resolve().parents[1]


def function(source, name):
    return source.split("        .function " + name + "\n", 1)[1].split("        .endFunction", 1)[0]


def inject(source, name, locals_, code):
    old = function(source, name)
    new = old.replace("          .endLocalTable", locals_ + "          .endLocalTable")
    new = new.replace("          .code\n", "          .code\n" + code)
    return source.replace(".function " + name + "\n" + old, ".function " + name + "\n" + new)


def patch(player, effect):
    if "LRReconcileSummons" in player:
        raise ValueError("Start with RC9 scripts")
    for event in ("OnInit", "OnPlayerLoadGame"):
        player = inject(player, event, """            .local ::lrAlias Alias
            .local ::lrResult None
""", """            CAST ::lrAlias self
            CALLSTATIC PO3_Events_Alias RegisterForActorKilled ::lrResult ::lrAlias
            CALLSTATIC PO3_Events_Alias RegisterForActorReanimateStop ::lrResult ::lrAlias
""")
    # Preserve RC9's upkeep logic, including its active-spell and archetype checks.
    old = function(effect, "OnActorKilled")
    body = old[old.index("            CALLSTATIC utility Wait"):]
    body = body.replace("::PlayerScript_var", "self")
    # The old bound-spell path is unreachable after the summon archetype checks.
    body = (body[:body.index("            COMPAREEQ ::lrStable4 ::lrStable11 17")]
            + body[body.index("            JUMP label0"):])
    helper = """        .function LRReconcileSummons
          .userFlags 0
          .docString ""
          .return None
          .paramTable
          .endParamTable
""" + old[old.index("          .localTable"):old.index("          .code")] + "          .code\n" + body + "        .endFunction\n"
    for event, args, check in (
        ("OnActorKilled", ("akVictim", "akKiller"), """            CAST ::ok akVictim
            JUMPF ::ok done
            CALLSTATIC po3_sksefunctions GetCommandingActor ::owner akVictim
"""),
        ("OnActorReanimateStop", ("akTarget", "akCaster"), "            ASSIGN ::owner akCaster\n"),
    ):
        helper += f"""        .function {event}
          .userFlags 0
          .docString ""
          .return None
          .paramTable
            .param {args[0]} actor
            .param {args[1]} actor
          .endParamTable
          .localTable
            .local ::ok Bool
            .local ::owner actor
            .local ::NoneVar None
          .endLocalTable
          .code
{check}            CAST ::ok ::owner
            JUMPF ::ok done
            COMPAREEQ ::ok ::owner ::PlayerREF_var
            JUMPF ::ok done
            CALLMETHOD LRReconcileSummons self ::NoneVar
            done:
            RETURN None
          .endCode
        .endFunction
"""
    player = player.replace("      .endState\n", helper + "      .endState\n", 1)
    # Keep existing properties and event signatures for older saves. Even detached
    # effects may receive pending events, so avoid native calls on them entirely.
    for event in ("OnEffectStart", "OnActorKilled", "OnActorReanimateStart", "OnActorReanimateStop"):
        old = function(effect, event)
        effect = effect.replace(old, old.split("          .localTable")[0] + """          .localTable
          .endLocalTable
          .code
            RETURN None
          .endCode
""")
    return {PLAYER: player, EFFECT: effect}


def build(pex, data):
    scripts = data / "Scripts"
    with TemporaryDirectory(dir=data.parent) as tmp:
        work = Path(tmp)

        def disassemble(folder, name):
            listing = work / (name + ".pas")
            subprocess.run([pex, "asm", folder / (name + ".pex"), "--out", listing], check=True)
            return listing.read_text(encoding="utf-8")

        patched = patch(disassemble(scripts, PLAYER), disassemble(scripts, EFFECT))
        for name, source in patched.items():
            listing = work / (name + ".pas")
            listing.write_text(source, encoding="utf-8")
            subprocess.run([pex, "assemble", listing, "--out", work / (name + ".pex")], check=True)
            result = disassemble(work, name)
            if name == EFFECT:
                if "RegisterForActor" in result or "GetTargetActor" in result:
                    raise ValueError("Legacy listener still active")
            else:
                for event in ("ActorKilled", "ActorReanimateStop"):
                    if result.count("RegisterFor" + event) != 2:
                        raise ValueError(event)
                    if "LRReconcileSummons" not in function(result, "On" + event):
                        raise ValueError(event)
                if "HasActiveSpell" not in function(result, "LRReconcileSummons"):
                    raise ValueError("Missing upkeep guard")
        for name in patched:
            (work / (name + ".pex")).replace(scripts / (name + ".pex"))
    (data / "Lorica_Redone_DISTR.ini").write_text(
        "; RC10 handles summons on the player alias. No NPC dummy spell needed.\n", encoding="ascii")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--pex", type=Path, required=True)
    parser.add_argument("--data", type=Path, default=ROOT / "local" / "Data")
    args = parser.parse_args()
    build(args.pex.resolve(), args.data.resolve())
