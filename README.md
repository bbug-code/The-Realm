# The Realm

[Open the interactive world map](documentation/Realm-Map.html) ? [Original layout](source-art/maps/Layout-reference.jpg)

A Windows-first single-player fantasy RPG. Chapter One is playable in Aurenfall. See the [controls and chapter guide](documentation/Godot-Chapter-One.md) and [story outline](documentation/History-and-Story.md).

## Start here

[Current game design](documentation/Design.md) | [Territory climates](documentation/locations/Climates.md) | [Current in-game map](game/interface/map/realm.png)

The current map shows four castles around the Dreadful Forest. The old map study below and the prototype settlement data predate this layout.

- [Open the local parchment map study](documentation/Preview.html) in a browser. Press M to switch maps, click the map to uncover a route and use Wait to change time. The study uses the original art and runs independently of Godot.
- [Design](documentation/Design.md) · [Technical plan](documentation/Technical-Plan.md) · [Manual tests](tests/README.md) · [Asset records](documentation/licenses/Assets.md)
- [World](source-art/maps/Realm.png) · [Paper map](source-art/maps/Paper.png) · [Evangeline](source-art/characters/Evangeline.png)

## Godot

Use [Godot 4.8 Standard x86-64](https://godotengine.org/download/archive/4.8-stable/) with matching export templates for Windows builds. Import **game/project.godot** and press F5 in the editor. After the initial tool and template downloads the workflow is local. The Compatibility renderer starts in a 960 x 540 window with a 1280 x 720 design size. No Steam or .NET dependency.

Select **Start New Game** for Chapter One. E advances text, Space skips the dream, and WASD and the mouse move and look. Press M for the illustrated [Realm map](documentation/Realm-Map.html) and Tab to switch to the [3D Aurenfall study](documentation/3d%20map%20creation.html) in Godot. The original web studies remain available for comparison.

| Action | Default |
|---|---|
| Sprint / interact / camera | Shift / E / V |
| Inventory / journal / guidance | I / J / G |
| Map / 3D view | M / Tab |
| Pause / wait six hours | P / T |
| Save / load | F5 / F9 in game |

Chapter saves are under %APPDATA%/TheRealm/chapter_dev in the editor and %APPDATA%/TheRealm/chapter in a release export.

## Commands

Run these from this directory in PowerShell. The process-scoped RemoteSigned setting permits local scripts without changing PC policy. Check needs no game engine. For the remaining commands supply the Godot console executable via GODOT4, the -Godot argument, or PATH.

```powershell
powershell.exe -NoProfile -ExecutionPolicy RemoteSigned -File .\tools\Realm.ps1 Check
$env:GODOT4 = 'C:\Tools\Godot\Godot_v4.8-stable_win64_console.exe'
powershell.exe -NoProfile -ExecutionPolicy RemoteSigned -File .\tools\Realm.ps1 Editor
powershell.exe -NoProfile -ExecutionPolicy RemoteSigned -File .\tools\Realm.ps1 Play
powershell.exe -NoProfile -ExecutionPolicy RemoteSigned -File .\tools\Realm.ps1 Test
powershell.exe -NoProfile -ExecutionPolicy RemoteSigned -File .\tools\Realm.ps1 Build
```

The path above is an example. Test imports resources, checks saves and story data and starts the main scene headlessly. Build also exports **builds/Windows/TheRealm.exe** and **TheRealm.pck**. Keep both files together. No binaries are included in a fresh checkout.

## Layout

| Directory | Responsibility |
|---|---|
| game/characters and game/companions | Player, NPCs, appearance options and Evangeline |
| game/world | Region and town folders, castle, interiors, field, world data and navigation |
| game/quests, dialogue, romance and localization | Chapter and objective data, pledge, friendship example, text and cue IDs |
| game/gameplay | Reserved space for interaction, inventory, combat and abilities |
| game/systems | State, saves, platform boundary, time, settings and input |
| game/interface | HUD, survey map, journal, dialogue, character creator and menus |
| game/animations, audio, materials, shaders and textures | Runtime assets and placeholders |
| source-art | High-resolution references and editable originals outside Godot imports |
| documentation | Design notes, earlier technical proposal, story and location drafts, rights records |
| game/tests, tests and tools | Engine tests, static checks, manual plan and build commands |
| builds/Windows | Generated local Windows exports |

The prior technical plan is a planning snapshot. This README gives the current folder names and export command. Keep source assets outside game/ until needed. Use Git LFS for selected binary formats. Keep the OneDrive project available offline and avoid concurrent edits from different PCs. Store an independent backup including LFS objects. No remote is required. See [Steam preparation](documentation/Steam.md) when considering release.
