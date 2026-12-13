# Game mods

Each mod has its own project directory, install instructions, and release archive.

| Project | Imported version |
| --- | --- |
| [Enderal Talent Rotation](EnderalTalentRotation/) | 0.5.0 preview 2 |
| [Natural Athletics](NaturalAthletics/) | 0.5 RC8.1 |
| [Natural Arcane Recovery](NaturalArcaneRecovery/) | 0.8 RC1 |
| [Lorica Redone Stability and Persistence patch](LoricaRedonePatch/) | v2 RC7 |

Build a project into its own `dist/` folder before publication. Installer ZIPs use Data-relative paths and contain the runtime files and installation notes. List dependencies separately. Preserve shipped plugin filenames, local FormIDs, and attached script identities when changing public branding. Treat release-candidate archives as previews until their gameplay checks pass.

For Nexus publication, verify the credits, asset permissions, dependency versions, and the AI disclosure rules in effect on the upload date. Keep proprietary game inputs, third-party packages, and personal settings outside version control. [Nexus file submission guidelines](https://help.nexusmods.com/article/28-file-submission-guidelines)
