# Lorica Redone Stability and Persistence

Enderal SE patch for **Lorica Redone 4.0.1**. **v2 RC8** sends routine load, repair, and compatibility progress to the Papyrus log. Missing dependency warnings and feedback for manual spell and repair actions remain visible. It includes RC7's maintained spell persistence and upkeep reconciliation.

- [Install and smoke test](INSTALL.txt)
- Build the local overlay by passing the historical RC3, combined RC6, and RC7 ZIPs, in that order, to `python LoricaRedonePatch/tools/import_patch.py`. The importer selects seven scripts and two default MCM configuration files. It writes to `LoricaRedonePatch/local/Data/`.
- Run `python LoricaRedonePatch/tools/quiet_load.py --pex path/to/pex.exe`, then `python tools/package_mod.py LoricaRedonePatch` for the complete overlay ZIP. Install Lorica Redone 4.0.1 first. The previous patch archives are build inputs only.
- `Developer/` preserves the historical RC7 patch logic and mock-VM tests. Re-running those older tools requires the original RC5 development tree with its assembler and reference inputs. The consolidated installer can be reproduced from the three release archives without RC5.

The RC8 changes affect two scripts. All seven PEX files passed a structural rewrite check. The historical RC7 mock tests require the missing RC5 development tree.

## Credits and release permissions

Lorica Redone was created by Y3sMan, based on the original Lorica by Aix. Y3sMan permits credited bug fixes and feature improvements. Their listing also restricts reuploading the original mod elsewhere, conversions to other games, and Donation Points on releases using their assets. It explicitly lists Enderal SE support. Publish this as an overlay for that existing support, require the original, credit both authors, and disable Donation Points. This repo keeps derived Lorica PEX and configuration in the ignored local build. [Lorica Redone and its permissions](https://www.nexusmods.com/skyrimspecialedition/mods/51414?tab=description) · [Aix's original Lorica](https://www.nexusmods.com/skyrimspecialedition/mods/20821)
