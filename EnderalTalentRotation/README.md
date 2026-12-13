# Enderal Talent Rotation

The [0.5.0 preview 2 archive](dist/Enderal-Talent-Rotation-0.5.0-preview.2.zip) is a Data-relative mod package built for Steam Enderal SE 2.1.4.4 on runtime 1.7.104.0. Both scripts compiled against the installed game’s sources. xEdit validated the plugin. Preview 2 fixes the talent selection initialization error reported by the game’s Papyrus log.

## Install

Install the ZIP in MO2 or Vortex as a separate mod and enable `Enderal Talent Rotation.esp`. For manual installation, extract the archive into Data. Use a disposable save for the preview. The ZIP includes the [installation and smoke-test checklist](docs/INSTALL.txt).

This build uses Enderal’s bundled SkyUI and SKSE 2.3.1, Address Library for runtime 1.7.104, Papyrus Extender 6.5.2.1.0 as installed, and [Dual Casting Fix 1.0.1](https://github.com/powerof3/DualCastingFix/releases/tag/v1.0.1) with the 1.7.99+ installer option. The fix is required before the MCM will schedule casts. Install it separately if needed.

Choose learned talents in the MCM, then enable automation. Sneaking and sheathed weapons pause it by default. The combat entry delay defaults to two seconds, and F10 disables automation. The current selection includes Focus, Rocksolid, Iron Maiden, Assassination and Tempest. See the [talent audit](docs/talent_policy.csv) for exclusions.

## Compatibility

The ESP is light-flagged and adds a quest and four FormLists. The archive supplies a loose `_00e_game_talentcooldownsc.pex` with three additive bridge methods. Give it priority over the stock BSA. A cooldown replacement, a shout overhaul, or a different version of Enderal requires a new audit. The [validation notes](docs/VALIDATION.md) record the remaining gameplay risks.

Disable automation in the MCM before reverting to a pre-install save. Use that save for permanent removal. The v0.3 and v0.4 folders and templates supplied with the handoff are development references.

The Nexus title, archive name, and SkyUI display name can change with the public branding. For existing saves, keep `Enderal Talent Rotation.esp`, its local FormIDs, `Enderal Talent Rotation.seq`, and the attached script name stable.

## Build

Use Python 3.11 or newer and [SkQE 0.97](https://github.com/cecell/skqe-papyrus-tools/releases/tag/v0.97). Extract `ScriptsEnderal.zip` into a local workspace directory. Extract `scripts/_00e_game_talentcooldownsc.pex` from the installed `E - Misc.bsa`, for example using BSArch. Point `--extender` at the directory containing the installed `PO3_SKSEFunctions.psc`.

```powershell
python tools/build.py --data "$EnderalData" --source local/enderal/source/scripts `
  --extender "$EnderalData/source/scripts" --original-pex local/bsa/scripts/_00e_game_talentcooldownsc.pex `
  --compiler local/pex.exe
python -m unittest discover -s tests -v
```

The builder verifies the audited master, Enderal source and original PEX hashes. It appends the bridge to a local copy of the installed script source and compiles the two runtime scripts. Generated files, extracted sources and dependencies stay in ignored project directories.

For xEdit validation use an isolated Data directory with copies of the masters and the generated ESP. Apply `tools/ValidateETR.pas` to the ESP. Compare the script’s printed fixed quest ID with the four-byte SEQ.
