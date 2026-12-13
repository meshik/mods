# Natural Athletics

Enderal SE stamina-based movement, swimming, breath, and jump bonuses, with optional endurance training. **v0.5 RC8.1** is based on the installed Independent Jump Height update. It corrects the primary actor value and projectile fields on three self effects. The full installer includes the existing plugin and startup SEQ. Keep those names and the plugin's local FormIDs stable on upgrades.

- [Install and smoke test](INSTALL.txt)
- Build the installer from the repository root with `python tools/package_mod.py NaturalAthletics`. It writes the versioned ZIP to this project's `dist/`.
- `Data/` holds the canonical runtime. `source/` contains editable SkQE PEX assembly for this exact runtime. The older PSC and the latest hand-assembled PEX are different, so the project maintains the latter as the release baseline.
- `Developer/` preserves the RC8 generator, its original mod-owned inputs, and simulated VM tests. Run `python NaturalAthletics/Developer/test_rc8.py NaturalAthletics/Data/Scripts/NA_PlayerAlias.pex` and `python NaturalAthletics/Developer/test_menu.py` from the repository root. The generator writes only to `NaturalAthletics/local/rebuild/Data/`.

The ESP retains the RC8 record identities. The PEX, SEQ, and MCM configuration match RC8. Test the three repaired effects in game before publication.

Offline validation passed the RC8 mocked-VM suite, the MCM binding checks, and xEdit Check for Errors on 21 records. The ESP repair moved the existing values into their proper fields and cleared the projectile references.
