# Asset register

| File | Origin | Use today | Before commercial use |
|---|---|---|---|
| [Realm](../../source-art/maps/Realm.png) | Generated during design with imagegen | World reference and browser study | Confirm rights, final edits and disclosure |
| [Paper](../../source-art/maps/Paper.png) | Generated from Realm with imagegen | Map reference and browser study | Separate player marker, labels and fog. Review rights and disclosure |
| [Evangeline](../../source-art/characters/Evangeline.png) | Generated from the creator's character brief with imagegen | Character reference | Review rights and disclosure |
| Pledge text and test quest | Creator's story beats and AI-assisted draft | English test dialogue | Approve final script and review disclosure |
| [Rowan in woodland armor](../../source-art/characters/Rowan-Real.html) | AI-assisted modeling, costume, rig and animation. Adapted [MakeHuman head and targets](https://github.com/makehumancommunity/makehuman/tree/master/makehuman/data) and [toigo freckled skin](https://static.makehumancommunity.org/assets/assetpacks/skins01.html) | Separate preview and game asset, 2026-12-18 | [CC0 for MakeHuman artwork](https://github.com/makehumancommunity/makehuman/blob/master/LICENSE.md) and CC0 for the skin. Review final edits and disclosure |

The armored Rowan source is [packed in Blender](../../source-art/characters/Rowan-Real.blend). The head and hands use the MakeHuman base with an adult female shape blend. Edits include tapered ears, custom facial and eyelid changes, and hand placement. The freckled texture is masked to the head and neck and tinted. The editable Blender file and GLB work without external downloads. The browser preview uses the full high-detail mesh. Select Three views to inspect the front, profile and back together.

To regenerate from the modeling script, put MakeHuman's base.obj, the three female-young macrodetail target files and both ear-shape-pointed target files directly in the rowan-art subfolder of the Windows temporary directory. Extract Skins 01 there, preserving the folder containing toigo's freckled texture. Run tools/rowan_real.py in Blender 4.3 background mode. This overwrites generated files including the Blender source, so save hand edits separately.

For each new asset record creator, source, date, license, permitted uses, evidence, modifications, AI assistance and whether the item ships. Keep third-party notices here. Check [Godot notices](https://docs.godotengine.org/en/stable/about/complying_with_licenses.html) and [Valve's content survey](https://partner.steamgames.com/doc/gettingstarted/contentsurvey) before distribution.
## Seasonal character studies

On 2026-12-18 the creator supplied annotated sketches for Liora, Slyren, Theron and Nerissa. The AI-assisted Blender models adapt the MakeHuman head, hands and CC0 freckled texture credited under Rowan above. The generator changes the face shapes and coloring, constructs the costumes and hair, and bakes idle motion. These are review assets with game exports under `game/characters/<lowercase name>/`. Review before shipping.

The editable Blender sources, stills and standalone animated viewers share each character's name under `source-art/characters/`. The viewers support rotation, zoom and three views. Each viewer embeds its own GLB.

To rebuild from the project root, use Rowan's source dependencies plus the [male MakeHuman target](https://github.com/makehumancommunity/makehuman/blob/master/makehuman/data/targets/macrodetails/caucasian-male-young.target) in the same temporary folder for Slyren and Theron. Run `blender -b -P tools/seasonal.py -- Liora` with Blender 4.3, substituting the character's name. This replaces that character's outputs. Back up hand edits first. Run `node tools/check-seasonal.cjs Liora Slyren Theron Nerissa` to check the exported skin weights, idle endpoints and embedded models.
