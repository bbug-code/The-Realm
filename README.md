# The Realm

A Windows-first, single-player fantasy RPG scaffold. The test field is a small development scene. The eight towns, player art and gameplay systems are planned content.

## Start here

- [Open the local parchment map study](documentation/Preview.html) in a browser. Press M to switch maps, click the map to uncover a route and use Wait to change time. The study uses the original art and runs independently of Godot.
- [Design](documentation/Design.md) · [Technical plan](documentation/Technical-Plan.md) · [Manual tests](tests/README.md) · [Asset records](documentation/licenses/Assets.md)
- [World](source-art/maps/Realm.png) · [Paper map](source-art/maps/Paper.png) · [Evangeline](source-art/characters/Evangeline.png)

## Godot

Use [Godot 4.8 Standard x86-64](https://godotengine.org/download/archive/4.8-stable/) with matching export templates for Windows builds. Import **game/project.godot** and press F5 in the editor. After the initial tool and template downloads the workflow is local. The Compatibility renderer starts in a 960 x 540 window with a 1280 x 720 design size. No Steam or .NET dependency.

The starter route uses placeholders on an empty lane. The purple sphere represents Evangeline. Walk north, approach her and press E to rescue her. Use E again to advance each line and acknowledge the last one. The pledge unlocks guidance and tracks a test destination at the north gate. Toggle G and follow the purple dots. There is no recorded dialogue or finished animation yet.

| Action | Default |
|---|---|
| Move and turn | WASD, arrows or right mouse drag. Left and right sticks on a controller |
| Camera | V or right stick click |
| Rescue and advance | E or gamepad A |
| Guidance | G or D-pad up |
| Survey grid | M or gamepad Back |
| Advance six hours | T |
| Save and load | F5 and F9 in game |

The small survey grid tests persistent exploration. The illustrated map remains a separate study. Saves use Godot's user data directory under %APPDATA%/TheRealm. Editor/debug saves use dev_saves and release saves use saves. Settings remain separate.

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
