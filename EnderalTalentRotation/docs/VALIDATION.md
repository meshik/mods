# Validation

## Preview 5 expanded rotation

The builder checks 23 shout bindings against the installed masters, including all three spell links, recovery class, first effect, grant type and self delivery. Only Shock Nova, Archaic Might and Call of the Hunt can bypass the hostile spell filter. The original cooldown bridge is unchanged. Call Apparition has no native recovery and uses one controller request per observed combat, with a saved boolean reset out of combat. The selection array grows once from 16 to 32 entries. The controller adds no polling registrations or placed references. Native talents may create their own effects and objects.

The native adapter test produced a runtime overlay for an isolated dependency check. All 89 compiled dependency scripts resolved with that overlay. Isolated xEdit validation reported six records, zero errors and SEQ ID 03000800 for Preview 5. Confirm the expanded menu, migration, native effect cleanup and form transitions in game.

## Preview 4 standard installation

- The Data-relative ZIP contains the ESP, SEQ, ETR controller and Windows x64 SKSE DLL. It can be installed directly through a mod manager. The DLL has the two required SKSE exports and only imports Windows system libraries. The ESP and SEQ match the xEdit-validated Preview 2 files byte for byte.
- Inspection of the installed Steam executable confirmed that the script linker calls `CompiledScriptLoader::GetClass` through slot 3 and that the parser reads via the store's virtual methods and byte-swap flag. The DLL checks the executable metadata, expected slot and loader fingerprint before redirecting the call. It applies the bridge only to the hash-matching cooldown script selected by the game.
- The native test exercised the compiled adapter with a fake engine store and the genuine PEX. It covered unrelated script passthrough, the stock PEX, parser rejection, a different PEX hash, and runtime mismatch. SkQE found exactly three added methods versus stock, reported semantic equivalence with the independently compiled bridge, and passed the PEX rewrite check. The eight plugin and controller tests passed.
- The SKSE log confirmed that the DLL loaded on runtime 1.7.104.0. The standalone adapter test exercises the patch and stream code. In-game cooldown and casting checks remain pending.

## Build and offline checks

- Validation targeted the English Steam release of Enderal SE 2.1.4.4, runtime 1.7.104.0, and SKSE 2.3.1 beta.
- The installed sources came from `ScriptsEnderal.zip`. The cooldown and talent controller PEX files came from `E - Misc.bsa`. BSArch located the original cooldown PEX there, and Champollion confirmed the native storage and functions. The original cooldown PEX SHA-256 is `e0e81beb90e7a17c424f562ef59d106c31c749f512e5dcbae1e91271469885c9`. The build pins the input hashes.
- SkQE 0.97 compiled the controller and cooldown bridge. Caprica 0.3.0 compiled both independently and the semantic comparison found zero differences between compilers. The PEX rewrite check passed for both files. The semantic diff against the installed cooldown PEX found only the three new bridge methods. The static script audit flagged the inherited unbounded wait in Enderal’s existing equip-lock method. The automation bridge acquires that lock without entering the original wait loop.
- xEdit 4.1.5f loaded the light ESP against project-local copies of the masters and ran Check for Errors. It processed six records and reported zero errors. The quest has a forced player alias carrying SkyUI’s stock reload script. The generated SEQ contains fixed ID `03000800` in little-endian order, as expected for the quest in this file’s master list.
- The record audit identified each allowed shout, all three variants, their linked original spell, the associated learning perks, and the primary effect script.
- The installed runtime’s address library and executable were used to inspect the normal voice action. For the active variation it loads the shout recovery field, reads actor value 86 (`ShoutRecoveryMult`), multiplies the two, and sends the result to the recovery setter. Enderal’s talent-teaching scripts write the learned rank’s recovery back to word zero. ETR uses that live word-zero value and actor value. The five reviewed shouts all point all three words to the same spell. Effect conditions and game scripts still govern effect rank. [Enderal source history](https://git.eddoursul.win/enderal/enderalse/src/tag/2.1.4) · [Steam release notes](https://steamcommunity.com/app/976620/announcements/)
- The Dual Casting Fix 1.0.1 1.7.99+ and Papyrus Extender 6.5.2.1.0 binaries declare support for runtime 1.7.104 and the version 5 Address Library format. Install the dependencies separately. [Dual Casting Fix source and release](https://github.com/powerof3/DualCastingFix/releases/tag/v1.0.1) · [SKSE plugin API](https://github.com/ianpatt/skse64/blob/master/skse64/PluginAPI.h)

## Controller and cooldown behavior

The controller polls `IsInCombat` every 0.25 seconds out of combat while enabled with a selection. It uses one update registration and one cast request per update. In combat it checks readiness in rotation order, with 0.20 seconds between successful requests and an adaptive interval of 0.15–0.65 seconds for cooldowns. The entry delay uses a real-time clock. Menus can advance the delay while deferring casts. Posture changes do not reset the delay. Encounters shorter than the observation interval can be missed. After a reload the detector starts a fresh entry delay. Saved selections are references to the original shout forms.

All positive recovery is stored in the stock active magic effect’s timer and arrays. For the equipped owner the bridge uses that owner’s voice recovery time. For other shouts it reads and writes the original timestamp arrays using the effect’s elapsed clock. Invalid recovery values and an unavailable native state defer automation. A zero recovery modifier also defers automation to avoid repeated cast requests with no recovery interval. A profile with a different cooldown system needs a compatibility audit.

Manual activation remains with the engine. The controller observes real shout input and SKSE voice actions and defers the same equipped talent during manual activation. It also checks the equipped state and native timer again before committing. The equip lock coordinates the Papyrus bookkeeping. Engine input and Papyrus still run independently, leaving a small timing window when manual and automatic activation coincide. `Spell.Cast` has a void return, so an engine rejection after reservation can consume recovery without applying the effect. The controller leaves that recovery in place. [Papyrus Spell.Cast](https://papyrus.bellcube.dev/skyrimse/script/spell/function/cast/)

## Gameplay checks pending

Gameplay checks cover casting after combat entry, movement and dual-cast continuity, manual and automatic cooldown sharing, menu and reload behavior, and long-session script and save impact. Use a disposable save for the preview. Check Tempest’s native same-talent refresh at rank one, where the base recovery is shorter than the effect duration.

The project keeps a fixed-size selection array and uses no new references at runtime. Existing native buff scripts retain their own behavior. No frame-time or save-growth measurements were performed. See [the smoke-test checklist](INSTALL.txt).
