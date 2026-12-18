# The Realm | Technical plan
17 December 2026 • Windows single-player RPG • Recommendation for a local prototype

**Start with [Godot 4.8 Standard for Windows x86-64](https://godotengine.org/download/archive/4.8-stable/), typed GDScript and GL Compatibility.** Download matching export templates once. Use a native Windows executable for playtests. The first investment should be a small, measurable 3D route on this laptop. Defer full production until both the authoring workflow and the game prove usable offline.

## 1. Scope and constraints

The [design notes](Design.md), [world concept](../source-art/maps/Realm.png), [parchment map](../source-art/maps/Paper.png), [Evangeline sheet](../source-art/characters/Evangeline.png) and [browser study](Preview.html) are the starting materials. The HTML demonstrates exploration and time changes on illustrations. There is no playable 3D project in this folder. Retain the illustrations as references. A production map needs separate art, text, icons and a movable player marker.

| Confirmed design | Still open or proposed |
|---|---|
| One single-player high fantasy realm, four territories, two towns each, one castle | Place names, political boundaries, terrain scale, precise starting area and how seamless transitions must be |
| Realistic proportions and artistic detail, first- and third-person views, customizable player, individually designed cast | Body sliders, playable ancestries, transformation mechanics, camera behavior in combat |
| Orcs, elves, fae, shapeshifters and lesser fae, romanceable characters | Faction rules, romance eligibility and story consequences |
| Top compass, toggleable parchment map, gray unexplored areas, day and night | Time speed, waiting, schedules, map controls, travel mechanics |
| Chapters, quest tracking, text dialogue with expressive wordless tones, Evangeline's rescue and permanent guidance | Exact rescue, wording, later chapters, combat, inventory, economy and crafting |
| Development, building and gameplay on this PC, potential Steam distribution | Steam achievements, cloud synchronization, release platforms beyond Windows |

## 2. Hardware and engine choice

Local observations from Windows, Node OS and filesystem APIs and the graphics driver registry. No 3D benchmark has been run.

| Component | Observed | Design consequence |
|---|---|---|
| HP Laptop 15-fd0xxx | Windows 11 Home x64, Intel N200, 4 logical processors | Use prebuilt engine and export templates, lightweight scripts and small imports |
| Intel UHD integrated GPU | [N200 specifications](https://www.intel.com/content/www/us/en/products/sku/231804/intel-processor-n200-6m-cache-up-to-3-70-ghz/specifications.html) list OpenGL 4.6 | Test the installed driver's real behavior. Graphics and Windows compete for system RAM |
| Memory | 3.66 GiB OS-visible, about 432 MiB free in one snapshot | Run one heavy tool at a time. Close the editor for standalone performance tests. Expect memory pressure |
| C drive | 40.6 GiB free of 118 GiB at inspection | Keep at least 15 GiB free as a working target for Windows, temporary imports and paging. Watch imported assets, duplicates, builds and history |
| Tools | Git 2.56.1 and Git LFS 3.8.1 available | Use a local repository and a separate backup. No hosted service needed |

[Godot's requirements](https://docs.godotengine.org/en/stable/about/system_requirements.html) list 4 GB minimum and 8 GB recommended for the native editor, 2 GB minimum for a simple native export, and OpenGL 3.3 for Compatibility. This PC sits at the edge even for simple development. An exported game can run well while the editor struggles. Both must pass.

[Unity 6](https://docs.unity3d.com/6000.0/Documentation/Manual/system-requirements.html) recommends at least 8 GB for its editor. [Unreal Engine 5](https://dev.epicgames.com/documentation/en-us/unreal-engine/hardware-and-software-specifications-for-unreal-engine) recommends 32 GB system and 8 GB graphics memory. Both have attractive world and animation tooling, but neither is a practical starting point on this laptop. [Godot Compatibility](https://docs.godotengine.org/en/stable/tutorials/rendering/renderers.html) targets low-end machines. GDScript avoids a separate .NET SDK and IDE. Keep the engine version fixed through the first milestone.

## 3. Local production tools

| Work | Start with | File and workflow |
|---|---|---|
| Code, levels, UI, animation | Godot desktop editor, built-in debugger, profiler and script editor | Text scenes and resources (.tscn and .tres), .gd scripts. A plain text editor can handle scripts while Godot is closed |
| 3D | Godot primitives, [Blockbench desktop](https://blockbench.net/wiki/blockbench/formats/) for simple props, licensed low-poly rig for early tests | Keep source files outside the import tree. Use [glTF 2.0 or GLB](https://docs.godotengine.org/en/stable/tutorials/assets_pipeline/importing_3d_scenes/available_formats.html). Test a skeleton, animation and clothing before buying packs |
| Characters | Shared base rig where anatomy allows, modular heads, hair, clothing and palettes, Skeleton3D, AnimationPlayer and AnimationTree | Start with a few interchangeable presets and one independently styled NPC. Add custom rigs or face morphs only after timing and fitting tests |
| Painting, textures and map | [PhotoDemon](https://photodemon.org/) for layered painting, PNG exports | Prefer hand-painted shading and clean silhouettes. Start with small texture atlases and one larger hero texture. Keep detailed portraits in conversation UI |
| Sound | [Audacity](https://www.audacityteam.org/) plus [Godot audio](https://docs.godotengine.org/en/stable/tutorials/assets_pipeline/importing_audio_samples.html) | Short mono WAVs for tones and cues. Stream Ogg Vorbis for music and ambience. Separate music, tones, effects and UI volume buses |
| Narrative | Markdown drafts, small typed Godot Resources and localization keys | One quest file per quest. Store translated strings in translation tables. No online AI, text-to-speech or dialogue plugin required |
| Data, testing and builds | Local files, GDScript tests, PowerShell, Godot command line | Versioned saves, repeatable test paths and exported Windows builds. No remote database, server, account, streamed assets or hosted build service |
| Revision history | Local Git, selective LFS, independent offline backup | Track source scenes, scripts, art and license records. Ignore .godot/, builds and local saves. Back up LFS objects too. Restore-test the backup |

These desktop art tools still need a trial on this PC. [Blender's Windows minimum](https://www.blender.org/download/requirements/) is 8 GB. High-detail sculpting, hair simulation and complex rig production are significant risks here. Author props and a simple character locally before committing to a detailed custom cast. Avoid a workflow that requires launching Blender every time Godot imports assets.

## 4. Runtime architecture

Keep definitions immutable and store changing facts in a single local game state. Give every chapter, objective, character, settlement, landmark and world exit a permanent ID. Save IDs and values instead of scene references. Use signals for changes so UI, music, companion behavior and saves stay aligned.

### World and navigation

- Start with a hub road, two adjoining terrain sections and an interior reached through a door. Use distinct, reusable scenes for terrain, town districts, interiors and the castle. Load only the current area and a small amount of nearby content. Use [background loading](https://docs.godotengine.org/en/stable/tutorials/io/background_loading.html) and instantiate on the main thread. If the overlap exceeds memory, use a short local loading transition at a natural boundary.
- Reuse props and materials, instance repeated foliage in small clusters, use simple collision, distance cutoffs and [levels of detail](https://docs.godotengine.org/en/stable/tutorials/performance/optimizing_3d_performance.html). Keep distant mountains and rooftops as silhouettes. One directional sun, sky color and painted shading establish the time of day. Start with shadows disabled on low settings.
- Store a lightweight road graph with gates, bridges, building entrances and region exits connecting all locations. Filter edges by unlocked doors and story state. Use AStar3D for distant routes, then [NavigationServer3D](https://docs.godotengine.org/en/stable/tutorials/navigation/navigation_using_navigationpaths.html) on prebuilt walkable surfaces to reach the next exit in the loaded section. Verify the endpoint is reachable. If blocked, choose another route or tell the player which prerequisite is missing.
- A shared game clock drives sun, ambient color and schedules. Reconstruct distant NPCs from the clock and story flags when an area loads. Simulate nearby actors only. Include a fallback opportunity for critical conversations when an NPC is asleep or away.

### Player, maps and presentation

- Use CharacterBody3D with one input and interaction system. Switch Camera3D between an eye pivot and a collision-aware SpringArm3D. Hide obstructing head and hair in first person. Retain the same appearance, movement, quest target and interaction distance in both views.
- Use InputMap actions with remappable keyboard, mouse and controller bindings. Use Control nodes in a CanvasLayer. Offer text scaling, adjustable camera sensitivity and reduced sparkle intensity. Include a visible cue for every important sound.
- Derive compass icons from the relative camera bearing to each known point. Use the same world coordinates for the map, quest markers and route planner. Store a grid of explored cells per save. Apply a gray mask to unknown land and hide secret markers until discovered. Use a separate player arrow. The current paper illustration has a printed arrow and labels that need separating. Validate the road layout against the eventual terrain at each town and bridge.

### Narrative, romance and Evangeline

- A chapter references quest IDs. Each quest defines prerequisites, stages, objectives, dialogue and completion effects. Track one active objective initially. A dialogue line has a speaker, text key, emotion, cue, conditions, responses and effects. Use the same system for romance, friendship and consequences. Keep irreversible choices as explicit flags. Validate missing IDs, unreachable stages, dead ends and accidental repeat rewards.
- Give each character a small bank of wordless tones. Vary phrasing and pitch by emotion. Stop an old cue if the player advances early. Keep all meaning on screen. Let the player advance at their own pace.
- Represent Evangeline's status as absent, rescued or pledged. She joins during the tutorial rescue. Until the pledge she follows without guiding. On the final line, commit the quest completion and pledged status in one save update. Derive permanent companionship and Follow Trail availability from that status. A separate toggle controls whether she guides right now.
- For the [Evangeline design](../source-art/characters/Evangeline.png), try a simple animated hair mesh, white petal skirt and a few tinted wing planes. Keep translucent overlap minimal. Her purple trail uses a capped pool of fading camera-facing sprites sampled along the player's walkable path. Compatibility lacks [native particle trails](https://docs.godotengine.org/en/stable/tutorials/rendering/renderers.html). Let Evangeline fly slightly above the path and wait a short distance ahead. Replan when the objective changes, an exit changes or the player strays. Clear stale sparkles on a toggle or transition.
- If shapeshifting becomes a playable ability, keep story identity separate from the active form. Define a form's mesh, rig, movement and collision as a preset. Test doors and camera clearance before allowing multiple body sizes.

### Saves and durability

Use [Godot user data](https://docs.godotengine.org/en/stable/tutorials/io/data_paths.html) under `user://saves/` for versioned JSON, with local settings in a separate ConfigFile. Store player appearance and location, world time, chapter progress, objective IDs, relationships, Evangeline's status, exploration, and persistent world changes. Rebuild temporary paths after loading. Include an explicit schema version and a migration test. Write to a temporary file, validate it, rotate a previous good copy and recover gracefully from interrupted writes. Keep test saves separate from release saves.

## 5. Local proof before full production

The following are proposed tests and targets. No measured FPS or verified editor performance is available yet.

| Test | What to build and verify | Decision |
|---|---|---|
| 1. Offline toolchain | Once the Windows binary, matching templates, tools and assets are on disk, disconnect networking. Open a small 3D project, change a script, import a prop, export locally, close Godot and run the EXE with Steam closed. Save, quit and reload. | Confirm the entire edit, build and play loop works within memory. Stop expanding if simple editing regularly hangs or crashes |
| 2. Representative road | Two sections, one town edge, one doorway, water or foliage, several moving NPCs, one customized player and Evangeline with sparkles. Switch both cameras and day/night. Walk the route repeatedly for 15 minutes. | Start at 1280 × 720, low settings and a 30 FPS goal. Aim for 95% of ordinary gameplay frames at or below 33.3 ms with the cap off. Log crossing stalls separately. Watch RAM, disk paging, free storage and whether memory stabilizes |
| 3. Playable tutorial | Move from a small starting settlement to the rescue, return for the pledge, then track a second objective through a doorway and across a boundary. Include a short NPC choice and one relationship change. | Verify the trail stays locked until the pledge, changes destination correctly and never leads through a wall. Verify saved state before rescue, after rescue and after unlock. Test muted sound and the map in both views |
| 4. Content pipeline | Make one simple prop and a character variation locally, import and animate them, replace a placeholder quest and give it working tones. Test the densest planned scene again with representative art. | Measure effort and memory before multiplying work across eight towns and the castle. Do not infer full-world performance from an empty scene |

Use Task Manager for system memory, integrated GPU and disk pressure. Use Godot's profiler to isolate costly scripts, and collect frame times locally in the standalone build. If a test fails, try smaller connected outdoor sections, fewer active actors, cheaper materials and explicit door transitions. If a minimal project still fails to edit or play locally, the current hardware cannot yet be relied on for the proposed 3D scope. Keep the illustrated prototype for quest design while reassessing scope or hardware. No assumption is made that the laptop's memory can be upgraded.

### Repeatable local release

Keep `game/` for the Godot project, `source-art/` for editable originals, `docs/` for design and rights records, and `builds/` for generated files. Create a Windows Desktop x86-64 export preset. Example PowerShell command from the future project root after setup, with a local path in $Godot and an existing output folder.

```powershell
& $Godot --headless --path .\game --export-release "Windows Desktop" "../builds/Realm.exe"
```

Ship the [Windows export](https://docs.godotengine.org/en/stable/tutorials/export/exporting_for_windows.html) with its separate PCK and any required supporting files. Test it from a clean folder. A headless export alone cannot verify graphics or gameplay. Keep one working release locally and copy milestone backups to a separate drive.

## 6. Optional Steam release

1. **Now.** Record source, authorship, licenses, required attribution, AI assistance and intended use for art, text, sounds, fonts and plugins. Record the existing generated illustrations as concepts. Review what reaches players in the final game against Valve's [content survey](https://partner.steamgames.com/doc/gettingstarted/contentsurvey). Include [Godot and third-party notices](https://docs.godotengine.org/en/stable/about/complying_with_licenses.html) with distribution.
2. **When a demo is stable.** Retain the standalone build. Valve allows release without [Steamworks API integration](https://partner.steamgames.com/doc/sdk/api). Use [SteamPipe](https://partner.steamgames.com/doc/sdk/uploading) to upload the packaged Windows files and test privately. Steam account setup, uploads and store work require connectivity. They stay outside the local development loop.
3. **Optional features.** Use [Steam Auto-Cloud](https://partner.steamgames.com/doc/features/cloud) for release saves only. Exclude device settings, development saves and caches. Handle multiple Steam users before enabling sync. Only introduce a compatible Steam plugin for features such as achievements. Gameplay must function when the plugin is absent.
4. **Before launch.** Review the current [Steam Direct terms](https://partner.steamgames.com/steamdirect). At this review, Valve lists US$100 per product, recoupable after US$1,000 adjusted gross revenue. Allow for onboarding, waiting periods, a public Coming Soon page for at least two weeks and build review. Publish minimum hardware requirements only after testing a release build.

**Order of work** — Test local editing and standalone performance, build the rescue and pledge, finish one representative settlement, then expand by territory and chapter. Decide the combat model, playable ancestries, customization depth and world scale before mass-producing characters and environments.

