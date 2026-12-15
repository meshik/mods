# Natural Athletics

Enderal SE stamina-based movement, swimming, breath, and jump bonuses, with optional endurance training. **v0.5 RC8.5** fixes the two Unavailable readouts and the associated Papyrus errors on existing saves. Keep the ESP filename and local FormIDs stable on upgrades.

- [Install and smoke test](INSTALL.txt)
- Build the installer from the repository root with `python tools/package_mod.py NaturalAthletics`. It writes the versioned ZIP to this project's `dist/`.
- `Data/` holds the canonical runtime. `source/` contains editable SkQE PEX assembly for this exact runtime. The older PSC and the latest hand-assembled PEX are different, so the project maintains the latter as the release baseline.
- `Developer/` preserves the RC8 generator, its original mod-owned inputs, and simulated VM tests. Run `python NaturalAthletics/Developer/test_rc8.py NaturalAthletics/Data/Scripts/NA_PlayerAlias.pex` and `python NaturalAthletics/Developer/test_menu.py` from the repository root. The generator writes only to `NaturalAthletics/local/rebuild/Data/`.

## How the readout works

RC8.4 could receive an apparent effect object from GetActiveMagicEffects and still log "Active Effect is None" inside [GetActiveEffectSpell](https://github.com/powerof3/PapyrusExtenderSSE/blob/v6.5.2/src/Papyrus/Functions/ActiveMagicEffect/Functions.cpp#L7). RC8.5 uses [HasActiveMagicEffect and HasActiveSpell](https://github.com/powerof3/PapyrusExtenderSSE/blob/v6.5.2/src/Papyrus/Functions/Actor.cpp#L685-L748) to check the two dedicated effects and their ability directly on the actor. Neither the controller nor the menu passes active effect objects back to native functions.

The controller verifies ownership, presence of each requested positive effect, and the two spell definition values before committing movement to appliedSpeed and jump to CurrentBonus. The menu reads those existing values. Inactive bonuses show 0%. An active cast awaiting confirmation shows Updating. Unavailable remains for missing prerequisites or invalid bindings. Changes made solely to a running instance by another mod cannot be measured this way. Physical jump height also requires a working Jumping Bonus hook.

No new saved fields, scripts or timers are needed. Older saves that predate the actor-value correction still receive the existing one-time migration. A reset spell definition triggers one reconciliation. Lingering effects block stacking while the controller retries DispelSpell on its own ability.

## Validation

Pass the previous RC8.4 player PEX as an optional second argument to test_rc8.py to reproduce the logged failure and verify the upgrade in the same simulated VM. The tests exercise the shipped bytecode with simulated engine calls. In-game validation is pending.
