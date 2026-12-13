# Natural Arcane Recovery

Enderal SE Arcane Fever recovery with configurable Magicka, Mentalism, and Light Magic scaling. The imported baseline is **v0.8 RC1**, the installed update that batches recovery notices by six game hours. This complete installer includes the existing plugin, startup SEQ, MCM config, and both scripts.

- [Install and smoke test](INSTALL.txt)
- Build the installer from the repository root with `python tools/package_mod.py NaturalArcaneRecovery`. It writes the versioned ZIP to this project's `dist/`.
- `Data/` holds the canonical runtime. `source/` includes the supplied PSC and editable assembly of the exact shipped PEX. The release script was produced by a bytecode update. Use the compiled artifact and assembly as the authority when a PSC differs.
- `Developer/` contains the original update generator, inputs, and mock-VM tests. Run `python NaturalArcaneRecovery/Developer/patch.py`, then `python NaturalArcaneRecovery/Developer/test.py`. Output goes to the ignored `Developer/package/` directory.

Keep the plugin filename and local FormIDs stable for existing saves. This import makes no gameplay changes.

The original generator rebuilt the player alias byte-for-byte. The mock-VM tests passed, and xEdit Check for Errors reported zero errors across 14 records.
