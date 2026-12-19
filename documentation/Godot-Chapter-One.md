# The Realm · A Flicker of Hope

Open game/project.godot in Godot 4.8 Standard and press F5. Start New Game begins the dream. Load Game uses the latest Chapter One checkpoint. Prototype lane saves are kept separate.

## Play

| Control | Action |
|---|---|
| E / gamepad A | Interact or advance dialogue. Space skips the opening dream. |
| WASD, mouse, arrows, Shift | Move, look, turn, sprint. Escape releases the pointer. Click to capture it again. |
| V | First or third person |
| I | Eight-slot satchel. Click bread or crystals when prompted. |
| J | Quest journal with the three paid jobs |
| M | Open or close the parchment map. The red arrow marks the traveler and gold marks the destination. |
| Wheel, drag, 0, R | Zoom, pan, fit or toggle the original sketch |
| 1–5 on parchment | Vaelgard, Aurenfall, forest, Sunspire, Eldoria |
| Tab on map | Switch between the parchment and the live Aurenfall scene |
| 1–9 in 3D | Overview, Maplewick, Copperwood, treehouse, river, ascent, citadel, market and library |
| Left drag, right drag, wheel in 3D | Orbit, pan, zoom |
| G | Toggle Evangeline’s trail after her pledge |
| P, T, F5, F9 | Pause, wait six hours, save, load |

## Chapter route

1. **The Lost Pixie** starts on the west bank near Maplewick. Walk east, customize the traveler, wash and eat. Follow the gold marker west. Free the pixie with the dagger. Sprint back through the tear and east into the river. Check on her and go to Maplewick for a meal and a room.
2. **A Little Bit of Magic** takes you from Maplewick to Copperwood’s treehouse library and then the citadel market. The three jobs pay two coins each. The six coins buy both crystals. Use them separately from the satchel. Evangeline joins after the final line.
3. **By the Firelight** takes you down the switchbacks to a clearing. Gather wood, set up camp and talk. The player can keep exploring after the chapter ends.

The initial purse, prices and payouts are provisional. Choosing Copperwood for the manuscripts uses the existing library. The traveler’s ancestry field is free text until playable races are chosen. The dream uses text, and the traveler preview, forest encounter, room and campsite use simple stand-in visuals. Vendors and jobs use location interactions. Terrain follows the ground mesh and bridge profiles. Buildings, trees and cliffs do not yet have full collision. The 3D map uses native Godot materials and cameras. Custom browser shaders and animation effects can differ. Only Aurenfall and a small forest encounter are traversable.

## Authoring and checks

The main scene instances world/regions/aurenfall/aurenfall.scn. The scripts in interface/map control the parchment and atlas. Chapter order is in quests/chapter_01.tres. The three quest resources hold objective IDs, 3D map coordinates, triggers and dialogue keys. English text is in localization/realm.en.po. The full outline is in History-and-Story.md. Legacy tutorial and follow_trail resources are unused.

The packed scene and textures ship with the project. No JavaScript is run during play. To regenerate after changing the original 3D study, use the project root with Node, @napi-rs/canvas available to Node, and GODOT4 pointing at the Godot console executable.

~~~powershell
node tools/aurenfall.cjs .
& $env:GODOT4 --headless --path game --import
& $env:GODOT4 --headless --path game --script "$PWD/tools/bake_aurenfall.gd"
powershell.exe -NoProfile -ExecutionPolicy RemoteSigned -File .\tools\Realm.ps1 Test -Godot $env:GODOT4
~~~

The tests check map interaction, save round trips, quest data and all 36 objectives. The chapter test places the traveler at each target. A second route test drives the player controller between objectives with sprint, interaction and satchel inputs. Neither replaces a manual playthrough.
