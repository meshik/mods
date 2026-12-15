# Enderal Enemy Respawn

Eligible enemies return after 124 in-game hours (5 days and 4 hours), even while the player stays in a cleared cell. The mod refreshes the enemy's own inventory. Environmental loot and resources follow the game's normal cell reset rules.

The preview targets Steam Enderal SE 2.1.4.4 on runtime 1.7.104. It covers 2,295 stock enemy placements across 846 cells, including ordinary wolves, Coastal Deerstalkers, Lost Ones, bandits, and constructs. Selection follows inherited actor data and includes ordinary enemies without the vanilla Respawn flag. Named encounters, quest actors, unique set-item carriers, and actors with special death or activation scripts are excluded.

One player alias records the game hour of each eligible kill and checks the player's cell before neighboring exterior cells. Sleep, wait and load events request an immediate check after play resumes. Older bodies use the game's death time when available. Missing timestamps start a timer on first sight. The controller resets the original actor and creates no extra actors or per-enemy scripts.

For a quick in-game check, open a corpse's inventory, close it and look in the console for `[EER]`. The line gives the remaining hours or an exclusion reason. With Papyrus logging enabled, search `Papyrus.0.log` for the same prefix to see startup, kills, checks after load or sleep, and reset results.

## Respawn progression

Each mod-handled respawn adds one rank for that individual enemy, up to rank 15. Ranks add 5% of base health, 3 percentage points of physical and Destruction damage, and 5% bonus XP per rank. XP uses Enderal's kill credit and base award. Enemies also gain a small bonus from an audited pool of ordinary items or pennies. The displayed game level uses the original enemy record.

PapyrusUtil stores one progression integer per ranked enemy and at most one death timestamp per tracked placement. Each new death replaces the previous timestamp. The controller clears it after a successful reset or when it sees the actor alive. Temporary ability spells apply the stat bonuses and are removed on death. Keep the `.skse` co-save with the associated game save to retain timers and progression.

See [installation and smoke tests](INSTALL.txt) for requirements, compatibility and behavior to verify in game.

## Build

Use Python 3.11+ and [SkQE 0.97](https://github.com/cecell/skqe-papyrus-tools/releases/tag/v0.97). Extract the version-matching Enderal Papyrus sources locally. Install compatible Papyrus Extender and PapyrusUtil versions in the game Data directory for their source imports.

```powershell
python EnderalEnemyRespawn/build.py --data "$EnderalData" --source "$EnderalScripts" --compiler "$Skqe"
python tools/package_mod.py EnderalEnemyRespawn
```

The builder checks the three master fingerprints, audits actor and cell placements, and writes its local review table to `local/encounters.tsv`. xEdit 4.1.5f reported zero record errors for the preview. Same-cell resurrection, stat and reward application, and behavior after reloading a save await gameplay validation.
