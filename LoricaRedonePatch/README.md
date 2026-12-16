# Lorica Redone Stability and Persistence

Enderal SE patch for **Lorica Redone 4.0.1**. **v2 RC11** converts the player to ObjectReference for effect scans and the upkeep script to Quest for bulk registration locks. Both conversions use local variables. It includes RC10's player alias for summons, RC9's live spell registration, RC8's quiet load and RC7's upkeep reconciliation.

- [Install and smoke test](INSTALL.txt)
- Build the local overlay by passing the historical RC3, combined RC6, and RC7 ZIPs, in that order, to `python LoricaRedonePatch/tools/import_patch.py`. The importer selects seven scripts and two default MCM configuration files. It writes to `LoricaRedonePatch/local/Data/`.
- Run `python LoricaRedonePatch/tools/quiet_load.py --pex path/to/pex.exe` to stage RC8. Then run `build_live_registration.py` from `tools/` with SkQE, the matching Enderal and extender source directories, the installed MCM Helper BSA and the Skyrim flags file. See its `--help` for the arguments.
- Run `python LoricaRedonePatch/tools/build_summons.py --pex path/to/pex.exe` on the staged RC9 files. Apply `python LoricaRedonePatch/tools/build_typed_calls.py --pex path/to/pex.exe` to RC10, then run `python LoricaRedonePatch/tests/test_summons.py path/to/pex.exe LoricaRedonePatch/local/Data/Scripts/AIX_UpkeepPlayerScript.pex`.
- Run `python tools/package_mod.py LoricaRedonePatch` for the complete overlay ZIP. Install Lorica Redone 4.0.1 first. The previous patch archives are build inputs only.
- `Developer/` preserves the historical RC7 patch logic and mock-VM tests. Re-running those older tools requires the original RC5 development tree with its assembler and reference inputs. The consolidated installer can be reproduced from the three release archives without RC5.

## Summon upkeep

RC10 overrides the original SPID rule that distributed a dummy spell to NPCs. The player alias registers for kills and reanimation stops on initialization and load. It checks the victim's commanding actor on death and the caster on reanimation stop. Only player-owned events trigger the existing upkeep reconciliation. In-game testing needs to verify that the game still reports the commander at death.

The original effect retains its properties and inert event handlers for older saves. The overlay prevents fresh per-actor subscriptions. It does not rewrite previous saves or purge stored subscriptions. Keep the SPID override and both scripts together.

## Registering spell ranks

The previous add handler used the full upkeep refresh. Its single-spell price setter could revert a shared FormList and update several registries. The subsequent full scan could remove and recreate helper effects. The active-buff guard protected those operations.

The RC9 handler inspects only the two equipped spells, deduplicates the hands, calculates the existing upkeep formula, verifies the single helper appended to the selected rank, and then publishes that rank to the registry. It saves once per request. A shared quest-scoped lock serializes helper edits with existing bulk rebuilds. Full cost refresh, blacklist changes, and manual cleanup retain their original safeguards. Registration defers if the selected rank itself is active or being cast. Existing Lorica eligibility rules still apply.

Run `python LoricaRedonePatch/tests/test_registration.py path/to/pex.exe LoricaRedonePatch/local/Data/Scripts/LR_SpellRegistration.pex` to execute the compiled registration code with mocked native calls. Game-level casting, save/reload, and native helper timing still need the smoke test.

## Credits and release permissions

Lorica Redone was created by Y3sMan, based on the original Lorica by Aix. Y3sMan permits credited bug fixes and feature improvements. Their listing also restricts reuploading the original mod elsewhere, conversions to other games, and Donation Points on releases using their assets. It explicitly lists Enderal SE support. Publish this as an overlay for that existing support, require the original, credit both authors, and disable Donation Points. This repo keeps derived Lorica PEX and configuration in the ignored local build. [Lorica Redone and its permissions](https://www.nexusmods.com/skyrimspecialedition/mods/51414?tab=description) · [Aix's original Lorica](https://www.nexusmods.com/skyrimspecialedition/mods/20821)
