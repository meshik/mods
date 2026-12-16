# Passive Fever Recovery

Turns Blessing of the Discipline into passive Arcane Fever recovery, with configurable Magicka, Mentalism, and Light Magic scaling. **v0.9 RC2** passes the blessing as a Form to HasSpell so the controller can verify removal and restoration without a type mismatch. The conversion uses a local variable and adds no saved fields.

- [Install and smoke test](INSTALL.txt)
- Build the installer from the repository root with `python tools/package_mod.py NaturalArcaneRecovery`. It writes the versioned ZIP to this project's `dist/`.
- `Data/` holds the canonical runtime. `source/` includes the supplied PSC and editable assembly of the exact shipped PEX. The release script was produced by a bytecode update. Use the compiled artifact and assembly as the authority when a PSC differs.
- Assemble the current alias with `pex.exe assemble NaturalArcaneRecovery/source/NAR_PlayerAlias.pas --out NaturalArcaneRecovery/Data/Scripts/NAR_PlayerAlias.pex`. Run its mock-VM tests with `python NaturalArcaneRecovery/Developer/test.py`. The historical v0.8 generator in `Developer/patch.py` still writes to the ignored `Developer/package/` directory.

Keep `NaturalArcaneRecovery.esp`, the local FormIDs, `NaturalArcaneRecovery.seq`, and the MCM config identifier stable for existing saves. The new name is a display name. Recovery and scaling calculations retain their v0.8 behavior.

Mock-VM tests cover quiet reload, recovery, scaling, and log diagnostics. xEdit Check for Errors reported zero errors across 14 records on the same ESP.
