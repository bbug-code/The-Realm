# The Realm | Design notes 01

Single-player open-world high fantasy. Realistic materials, expressive silhouettes and hand-painted details. Switch between first and third person during exploration. Plan the world first, then individual towns, characters, gameplay and chapter quests through the ending.

## Feyrin appearance

Rowan is a Feyrin woman from the Autumn Territory. Feyrin ears rise close to the head. A slim lobe opens into a rounded outer rim, then tapers to a high point angled slightly back. Keep the inner fold visible beneath the rim and sweep the hair behind the ear.

### Rowan’s 3D style

Keep the first [3D model and idle pose](../source-art/characters/Rowan-Real.html#outfit) as Rowan’s visual reference. Preserve her original facial proportions, copper hairstyle, and relaxed arms.

The [selected illustrations](../source-art/characters/Rowan-Approved-Views.jpeg) and [full concept sheet](../source-art/characters/Rowan-Concept-01.png) remain available as concept art.

## Current world layout

[Interactive map](Realm-Map.html) | [Parchment artwork](../game/interface/map/realm.png) | [Creator sketch](../source-art/maps/Layout-reference.jpg) | [Climate references](locations/Climates.md)

The Dreadful Forest occupies the center. Roads skirt the dark trees and low mist. Each of the four surrounding territories has two towns and one castle. The northwest river opens into the sea. Water extends to the parchment frame in both western corners.

The [development reference](../source-art/maps/Realm-playable-boundary.png) preserves the red line marking the planned playable area. Keep that line off the player map. The dark lines show territory borders.

| Territory | Gameplay environment |
|---|---|
| Northwest (Vaelgard) | Winter mountains and snowy passes |
| Northeast (Aurenfall) | Cool fall woodland with autumn foliage |
| Southeast (Eldoria) | Spring hills, wildflowers and a freshwater lake |
| Southwest (Sunspire) | Summer countryside and an ocean coast |

Keep the toggle map in the original parchment palette. Show snow through pale peaks and suggest mist with light gaps among olive trees. Reserve seasonal color schemes for the 3D world.

### Vaelgard

Ironpeak is the upper-left town, west of the northbound road. Pinehaven lies southeast of Ironpeak, on the road toward the eastern bridge. Castle Blackfrost stands southwest of both towns.

### Aurenfall

Copperwood lies in the autumn woods just north of the road. Maplewick sits by the river near the bridge.

Aurenfall’s citadel has copper domes, layered stone ramparts and golden banners.

### Eldoria

Mistwater sits on the eastern shore of the lake and Willowbend on the southern shore.

### Sunspire

Pearlshore lies on the coast. Peach Grove sits inland.

In **Peach Grove**, players can buy fresh peaches from a town vendor or pick them from trees just outside town. They can eat the peaches either way.

Sunspire’s coastal castle has sweeping arches and tall pointed spires.

### Earlier naming draft

The following names and positions remain in the prototype data for compatibility. The new map supersedes the central castle layout. All castles outside Vaelgard remain unnamed. Forest access and playable terrain are still open.
- Frostfell in the north holds Rimegate at the pass and Belltarn on the alpine lake.
- Elderwood in the west holds Hartwell near the great tree and Mossford by the mill.
- Sunreach in the east holds Highmere on the plateau and Amberfall above the falls.
- Saltmere in the south holds Reedwick in the marsh and Gullhaven on the coast.
- Crownwatch Castle stands at the center. Names and placement are drafts.

## Town vendors and foraging

Each of the eight towns has one or two vendors who sell a small selection of local goods. Players can buy those goods in town or forage for the same items in the surrounding area.

## Inns and rest

Each of the eight towns has an inn where players can rent a room and sleep until morning. Sleeping at an inn restores the player's health.

## Exploration
The world map opens at full extent with territory names and illustrated icons. At 150% zoom, town and castle names replace territory labels. Zooming back out restores the overview.
M or a remappable controller button opens and closes the paper map. Keep unexplored terrain gray. Reveal a local area as the player travels, remember it in the save, and keep secret locations hidden until discovered. The top compass scrolls with the camera in both views. Show nearby landmarks, tracked quests and custom waypoints. Use a question mark for an unknown site.
Show local time on the map. Dawn, daylight, dusk and night change light, shop hours, travel encounters and opportunities to meet companions. Allow waiting. Repeat time-sensitive social opportunities on later days.

### Early story quest — A Whistle Away (working title)

Early in the story, the player helps someone who offers a choice of three horses as payment. The player keeps one horse and unlocks **Whistle for Horse** in the tools menu. Using it calls the chosen horse to the player so they can mount up and travel faster across the Realm. Save the horse choice and the unlocked action with the player's progress.

Proposed scene after Evangeline's pledge, before the first long journey between towns. A storm has broken a paddock gate. A stable keeper teaches the player a short whistle and asks them to bring three horses home. The player follows hoofprints and uses the whistle to coax each horse back. Once all three are safe, the keeper offers a choice of a chestnut, a dapple gray or a black horse with a white blaze. On the road out of town, the player whistles again and their chosen horse comes running.

## Character design
The creator designs each named character individually. Players build their own protagonist. Proposed player options include name, pronouns, ancestry, body proportions, facial features, complexion, hair, eyes, markings, voice and starting clothing. Preview the full body and first-person hands in daylight and torchlight.
For each cast member record name, role, home, appearance, clothing, vocal tone, daily routine, personal goal, relationships, personal quest and whether romance is available. For romanceable characters define friendship and romantic paths, key choices and consequences. Leave the cast open for the creator to design.

## Peoples of the Realm
Orcs, elves, fae, pixies, shapeshifters and lesser fae inhabit the Realm. Their cultures, abilities and playable options remain open.

## Evangeline — Pixie
[First character sheet](../source-art/characters/Evangeline.png)

Evangeline comes from the Dreadful Forest. She is a small female pixie with fair peach-toned skin, small pointed ears and eyes like deep pools of black. Her straight brown hair flows down to her bottom. Her translucent wings carry shades of purple. Wispy white flower petals overlap to form a delicate dress that falls just below her knees. She goes barefoot and wears no jewelry. The four elongated wings in the illustration are a design proposal.

### First quest | Tutorial
1. Partway through the quest, the player finds Evangeline in mortal danger and rescues her.
2. She follows the player for the rest of the tutorial. Follow Trail remains locked.
3. At quest completion, she reveals that she is the last pixie in the Realm, expresses her lifelong debt and pledges to stay at the player's side.
4. After the final line, Evangeline becomes a permanent companion and Follow Trail unlocks. Save both changes together.

### Proposed rescue and closing scene
A glass lantern hangs among the roots of a fallen tree. Each pulse of purple light drains a little more color from the wings of the pixie trapped inside. A faint chime draws the player closer. Inspecting the lantern reveals a clasp beneath its base. Opening it teaches object interaction. Evangeline flies free, leaving a few purple sparks.

At the end of the quest, she settles on the player's open palm. The following text appears one line at a time, accompanied only by soft, wordless sounds.

- A wavering note. “I kept calling until I could barely make a sound. You heard me.”
- A low hum. “There used to be so many of us that the woods would sing at dusk.”
- A pause. “I'm the last pixie in all the Realm.”
- Two soft, rising notes. “You saved my life. I'm forever in your debt.”
- A clear chime. “Wherever you go, I'll be at your side. Forever.”

### Follow Trail
Show “Follow Trail unlocked” after her pledge. Prompt the player to track a quest and toggle Follow Trail. Evangeline flies ahead along a walkable route to the current objective, leaving a trail of sparkling purple dust. Switching the trail off keeps the quest tracked and Evangeline at the player's side.

## Dialogue illustrations
Use Rowan’s expressive colored-pencil sketch as the style reference. Show most speakers from the shoulders up. Draw small creatures such as pixies in full, keeping their feet, wings and other extremities visible beside the dialogue.

## Dialogue and quest writing
All characters communicate through on-screen text and expressive, wordless sounds. No spoken words. Give each character a recognizable sound and vary pitch, rhythm and duration to convey the feeling of each line. Keep every clue and choice understandable with sound off.
Suggested pixie cues include two rising notes for curiosity, a low wavering hum for concern and a brief airy trill for delight. Play a short cue when a line appears. Let players read at their own pace.
Write dialogue alongside each quest. For each exchange record the quest stage, trigger, speaker, on-screen line, intended emotion, sound cue, player choices and any resulting changes to the quest or relationship.

## Preview
Open Preview.html beside both PNGs. The color illustration stands in for gameplay. Click to simulate a route, with the printed arrow marking the starting point and the circle marking current position. Reloading resets progress. Demo time advances one hour every five seconds outside the map. Wait advances the clock manually. The compass is static. This is a map interaction study.

