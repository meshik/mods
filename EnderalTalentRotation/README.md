# Enderal Talent Rotation

Enderal Talent Rotation activates selected learned combat talents automatically. The 0.5.0 Preview 7 installer targets Steam Enderal SE 2.1.4.4 on runtime 1.7.104.0.

## Install

Install the ZIP directly through MO2 or Vortex, enable `Enderal Talent Rotation.esp`, and launch through SKSE. The archive root is Data-relative for manual installs. See the [installation and smoke-test checklist](docs/INSTALL.txt) for upgrading from an earlier preview.

This mod requires Enderal’s bundled SkyUI and SKSE 2.3.1, Address Library for runtime 1.7.104, a compatible build of Papyrus Extender, and [Dual Casting Fix 1.0.1](https://github.com/powerof3/DualCastingFix/releases/tag/v1.0.1) with the 1.7.99+ installer option.

Choose learned talents in the MCM, then enable automation. Sneaking and sheathed weapons pause it by default. The combat entry delay defaults to two seconds, and F10 disables automation. The MCM supports 23 talents, including Well of Life and Shock Nova. Reopen it after learning a talent to opt in. Existing selections carry over. The **Dangerous - Area Effects** section appears below other learned talents. Highlight an entry to see its risks. See the [talent audit](docs/talent_policy.csv) for the full list and [installation notes](docs/INSTALL.txt) for stance, apparition and wolf-form rules.

**Protect nearby friendlies** defaults to on. Automation skips the six dangerous talents without spending their cooldowns while a living, loaded ally or neutral actor is nearby. This includes non-hostile creatures and summons. Other talents and manual casts remain available. **Friendly check radius** defaults to 2,400 game units and adjusts from 600 to 3,600. The check covers the area around you at activation only. Effects can reach beyond the radius, linger after someone moves closer or hit distant bystanders at Fire Arrow's impact.

## Compatibility

The ESP is light-flagged and adds a quest and four FormLists. The SKSE DLL intercepts the compiled script loader for `_00e_game_talentcooldownsc`, verifies the original bytes selected by the game, and provides the loader with an in-memory copy containing three additional ETR methods. The download contains neither the original script nor a modified PEX. A cooldown replacement, a shout overhaul, or a different version of Enderal requires a new audit. The [validation notes](docs/VALIDATION.md) record the remaining gameplay risks.

Disable automation in the MCM before reverting to a pre-install save. Use that save for permanent removal.

The Nexus title, archive name, and SkyUI display name can change with the public branding. For existing saves, keep `Enderal Talent Rotation.esp`, its local FormIDs, `Enderal Talent Rotation.seq`, and the attached script name stable.

## Build

Use Python 3.11 or newer, [SkQE 0.97](https://github.com/cecell/skqe-papyrus-tools/releases/tag/v0.97), and Windows x64 GCC, tested with [w64devkit 2.12.0](https://github.com/skeeto/w64devkit/releases/tag/v2.12.0). Extract `ScriptsEnderal.zip` into a local workspace directory. Extract `scripts/_00e_game_talentcooldownsc.pex` from the installed `E - Misc.bsa`, for example using BSArch. Point `--extender` at the directory containing the installed `PO3_SKSEFunctions.psc`.

```powershell
python tools/build.py --data "$EnderalData" --source local/enderal/source/scripts `
  --extender "$EnderalData/source/scripts" --original-pex local/bsa/scripts/_00e_game_talentcooldownsc.pex `
  --compiler local/pex.exe --cc local/w64devkit/bin/gcc.exe
python -m unittest discover -s tests -v
```

The builder verifies the audited master, executable, Enderal source and original PEX hashes. It compiles the controller and uses a local compilation of the cooldown script to generate the data for ETR’s three methods. The build maps the new methods’ string references onto Enderal’s existing string table and adds entries required by ETR. It compiles the DLL with that data and the executable fingerprint. Temporary compiled files and extracted game inputs stay in ignored project directories.

For xEdit validation use an isolated Data directory with copies of the masters and the generated ESP. Apply `tools/ValidateETR.pas` to the ESP. Compare the script’s printed fixed quest ID with the four-byte SEQ.
