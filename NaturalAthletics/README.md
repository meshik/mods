# Natural Athletics

Enderal SE stamina-based movement, swimming, breath, and jump bonuses, with optional endurance training. **v0.5 RC8.4** fixes Papyrus argument types used to check spell ownership and read active magnitudes. The MCM opens on Athletics and displays the applied movement and jump magnitudes on separate rows. Active Effects identifies the two bonuses by name. Keep the ESP filename and local FormIDs stable on upgrades.

- [Install and smoke test](INSTALL.txt)
- Build the installer from the repository root with `python tools/package_mod.py NaturalAthletics`. It writes the versioned ZIP to this project's `dist/`.
- `Data/` holds the canonical runtime. `source/` contains editable SkQE PEX assembly for this exact runtime. The older PSC and the latest hand-assembled PEX are different, so the project maintains the latter as the release baseline.
- `Developer/` preserves the RC8 generator, its original mod-owned inputs, and simulated VM tests. Run `python NaturalAthletics/Developer/test_rc8.py NaturalAthletics/Data/Scripts/NA_PlayerAlias.pex` and `python NaturalAthletics/Developer/test_menu.py` from the repository root. The generator writes only to `NaturalAthletics/local/rebuild/Data/`.

On an existing save, the controller reapplies the athletics effects once so they use the corrected actor-value records. It preserves the saved training ledger and uses the existing update cadence. The jump magnitude describes the magic effect. Physical jump height also requires a working Jumping Bonus hook.

Offline validation covers the applied-magnitude readout, existing-save migration, MCM bindings, and native call signatures against the installed Papyrus declarations. xEdit found zero errors in the 21 ESP records. In-game validation is pending.
