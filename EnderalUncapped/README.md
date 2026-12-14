# Enderal Uncapped

Enderal Uncapped extends all 18 skills through rank 200, with a 5% compounded gold cost per rank after 100. Players can train through Baka Hero Menu or through the optional Masterwork Manuals plugin. Both routes use the matching Learning or Crafting Points.

## Masterwork Manuals

The light plugin adds 18 manuals to the 33 confirmed merchant inventories that already sell the corresponding Master books. Manuals have a nominal shop price. Reading one at base rank 100 or higher shows the real study fee, calculated from your current rank. The fee uses the corresponding Master book's standard price at 100 Rhetoric, before merchant-specific discounts. Selecting Cancel or failing the cost/rank checks returns the manual. This pricing also applies to stock bought in advance.

Masterwork Manuals uses two Papyrus scripts and a shared training quest with no polling or long-term progression variables. Purchases apply directly to the existing base actor values and point globals. The plugin leaves ordinary book records intact. Merchants may need their next restock after installation.

## Optional Baka integration

The core automatically detects the audited Baka Hero Menu 1.1.0 build and uses its normal purchase flow. The Master-tier quote still includes Baka's existing discounts and settings. The post-100 path maps Sneak to the Sneak Master book and Rhetoric to the Rhetoric Master book, correcting the crossed lookups in Baka 1.1.0 for those purchases.

## Engine scaling

Formulas that formerly clamped the player's skill at 100 now read 200 − 10000 / rank when the skill exceeds 100. The separate weapon enchanting charge formula also improves with diminishing returns. Neither effect patch requires Baka. The DLL adds no co-save records or runtime polling.

## Build and validation

Run from the workspace root with an x64 Windows GCC and the local Papyrus compiler, Python, and Enderal script source. The other build arguments accept alternate tool locations.

    ./EnderalUncapped/build.ps1 -Gcc ./EnderalTalentRotation/local/w64devkit/bin/gcc.exe

The offline tests cover the Baka and standalone runtime paths, all 18 skills across the 100 added ranks, the two manual fee schedules, and the merchant bindings. xEdit 4.1.5f checked 72 records with zero errors. First in-game merchant restock, manual use, and Baka purchase remain to be verified.

The build creates Core and With Manuals ZIPs in dist/. See [installation instructions](INSTALL.txt) and the [full gold schedule](docs/Post-100-prices.csv).

References for the [Baka purchase path](https://github.com/shad0wshayd3-TES5/Enderal-BakaHeroMenu/blob/a80d44a2c972e964a10d139982ba31d3dfc0687c/src/Manager.h) and [engine formula hooks](https://github.com/1990jjhh-ctrl/Beyond-Mastery/blob/v1.2.0/docs/hook-points.md).
