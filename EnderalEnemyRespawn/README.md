# Enderal Enemy Respawn

Eligible enemies return after 124 in-game hours (5 days and 4 hours), even while the player stays in a cleared cell. The mod refreshes the enemy's own inventory. Environmental loot and resources follow the game's normal cell reset rules.

The preview targets Steam Enderal SE 2.1.4.4 on runtime 1.7.104. It covers 2,295 stock enemy placements across 846 cells, including ordinary wolves, Coastal Deerstalkers, Lost Ones, bandits, and constructs. Selection follows inherited actor data and includes ordinary enemies without the vanilla Respawn flag. Named encounters, quest actors, unique set-item carriers, and actors with special death or activation scripts are excluded.

The in-cell check uses the game's death timer and resets the original actor. It keeps one controller on the player alias and creates no extra actors, per-enemy scripts or growing death history.

See [installation and smoke tests](INSTALL.txt) for requirements, compatibility and behavior to verify in game.

## Build

Use Python 3.11+ and [SkQE 0.97](https://github.com/cecell/skqe-papyrus-tools/releases/tag/v0.97). Extract the version-matching Enderal Papyrus sources locally. Install a compatible Papyrus Extender in the game Data directory for its source imports.

```powershell
python EnderalEnemyRespawn/build.py --data "$EnderalData" --source "$EnderalScripts" --compiler "$Skqe"
python tools/package_mod.py EnderalEnemyRespawn
```

The builder checks the three master fingerprints, audits actor and cell placements, and writes its local review table to `local/encounters.tsv`. xEdit 4.1.5f reported zero record errors for the preview. Timing, same-cell resurrection, and behavior after reloading a save await gameplay validation.
