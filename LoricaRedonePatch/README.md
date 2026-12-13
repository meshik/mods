# Lorica Redone Stability and Persistence

Enderal SE patch for **Lorica Redone 4.0.1**. The imported **v2 RC7** overlay includes the preceding fixes and compact MCM settings. It preserves registered maintained spells on ordinary loads and can restore missing upkeep entries when it finds a surviving player-cast helper effect.

- [Install and smoke test](INSTALL.txt)
- Build the local overlay by passing the historical RC3, combined RC6, and RC7 ZIPs, in that order, to `python LoricaRedonePatch/tools/import_patch.py`. The importer selects seven scripts and two default MCM configuration files. It writes to `LoricaRedonePatch/local/Data/`.
- Run `python tools/package_mod.py LoricaRedonePatch` to make the complete overlay ZIP. A user installs Lorica Redone 4.0.1 first. The previous patch archives are build inputs only.
- `Developer/` preserves the historical RC7 patch logic and mock-VM tests. Re-running those older tools requires the original RC5 development tree with its assembler and reference inputs. The consolidated installer can be reproduced from the three release archives without RC5.

All nine consolidated runtime files match the installed overlay byte-for-byte. All seven PEX files passed a structural rewrite check. The historical RC7 mock tests require the missing RC5 development tree.

## Credits and release permissions

Lorica Redone was created by Y3sMan, based on the original Lorica by Aix. The original Nexus listing permits credited bug fixes and has separate restrictions on redistribution, conversion, other authors' assets, and Donation Points. This repo tracks the patch tooling and documentation. The local overlay contains derived Lorica scripts and configuration. Review the intended Nexus release under those terms before upload, and keep the original mod as a dependency. [Original mod and permissions](https://www.nexusmods.com/skyrimspecialedition/mods/51414?tab=description)
