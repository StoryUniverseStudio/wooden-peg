# Wooden peg

An adjustable whittled wooden peg for Blender: tent pegs, stakes and markers.

![Five pegs made from the same model](images/shapes.jpg)

- **Cut by hand:** knife marks, an uneven point and a battered top
- **A notch** to hold a rope
- **Any size:** from a small peg to a stake
- **Three detail levels:** for 4K close-ups, normal shots and backgrounds
- **CC0:** free for anything, with no credit needed

## Quick start

1. **For an adjustable one,** open `Wooden peg.blend`, or append the **Wooden peg** object to your scene. Select it and change the settings in its Geometry Nodes modifier.
2. **For a common size,** use the settings under [Common sizes](#common-sizes).
3. Replace the two placeholder materials. The pictures here show **Oak** and **Oak end grain** from [Oak wood](https://github.com/StoryUniverseStudio/wood-oak).

The origin is at ground level, so the point is already below ground.

Made and tested in Blender 5.3. Older versions haven't been tested.

## Settings

| Setting | What it does |
|---|---|
| Length, Thickness | The size |
| Above ground | How much is above the origin |
| Point | How much of the length is sharpened |
| Notch, Notch height | How deep it is, and how far below the top |
| Knife marks | From a smooth, round stick to flat cuts |
| Bend | A slight curve |
| Hammered | How battered the top is |
| Seed | A different peg for each number |
| Wood, End grain | The materials |
| Detail | Hero, Standard or Background |

## Common sizes

These are settings, not finished files. Each one is under `presets` in [asset.json](asset.json), so you can set the same numbers yourself, or have a finished shape made. For that you need [Asset format](https://github.com/StoryUniverseStudio/asset-format) in a folder beside this one:

```
blender -b --factory-startup --python-exit-code 1 -P ../asset-format/compile.py -- asset.json --library .. --make "peg-300-a:Hero"
```

| Piece | Length | For |
|---|---|---|
| Peg 300 A, B and C | 30 cm | Holding down a shelter |
| Small peg 180 | 18 cm | Light sheets |
| Stake 600 | 60 cm | Marking out land |

Names, sizes and origins match at every level, so you can swap one level for another.

## Detail levels

![Hero, Standard and Background versions](images/detail-levels.jpg)

| Level | Faces on Peg 300 A |
||---|---|
| Hero | 46,240 |
| Standard | 1,008 |
| Background | 72 |

![Close-up at Hero detail](images/close-up.jpg)

## Using your own materials

- Three point attributes, from 0 to 1, are there for your materials to use: `grime`, which is stronger below ground, `wear` on the battered top, and `cavity` in the notch.
- The UV map is called `UVMap`. One unit is 1 metre, with the grain along U. The cut end is centred on 0.225, 0.225, to suit [Oak wood](https://github.com/StoryUniverseStudio/wood-oak).

## Changing the design

You don't need any scripts to use this. The one that makes the Blender file is in [Asset authoring](https://github.com/StoryUniverseStudio/asset-authoring), with those for our other assets.

Notes for AI agents are in [AGENTS.md](AGENTS.md). The version and other details are in [asset.json](asset.json), in a [format](https://github.com/StoryUniverseStudio/asset-format) that programs can read.

## Textures

None are included. The pictures use other repositories, made from the textures below with their colours adjusted.

All textures were made by [ambientCG](https://ambientcg.com/) and released under CC0. No credit is required, but they deserve it.

| Used for | Texture | Original | Also listed at | Download used |
|---|---|---|---|---|
| Oak | Wood 049 | [ambientCG](https://ambientcg.com/a/Wood049) | [CC0 Textures](https://cc0-textures.com/t/cc0t-wood-049) | [8K JPG](https://ambientcg.com/get?file=Wood049_8K-JPG.zip) |
| Cut ends | Tree End 003 | [ambientCG](https://ambientcg.com/a/TreeEnd003) | [CC0 Textures](https://cc0-textures.com/t/cc0t-tree-end-003) | [4K JPG](https://ambientcg.com/get?file=TreeEnd003_4K-JPG.zip) |

See [ambientCG's licence page](https://docs.ambientcg.com/license/) for their terms.

## Made with AI assistance

This was made with AI assistance, using **Claude Opus 5.6** by [Anthropic](https://www.anthropic.com/) (model ID `claude-opus-5-6`) in [Claude Code](https://claude.com/claude-code).

- **What the AI did:** wrote the Blender Python scripts that generate the models and materials, chose the textures, rendered the previews and wrote this readme.
- **What a person did:** directed the work, set the quality target and reviewed the results.
- **What isn't from this process:** the texture images, which are ambientCG's work, as credited above.

## Licence

[CC0 1.0 Universal](https://creativecommons.org/publicdomain/zero/1.0/). You can copy, change and use this for anything, including commercial work, without asking or giving credit. The full text is in [LICENSE](LICENSE).

## Versions

- **1.1.0:** finished files are no longer stored here. Their settings are under `presets` in `asset.json`, and [Asset format](https://github.com/StoryUniverseStudio/asset-format) makes them. The script has moved to [Asset authoring](https://github.com/StoryUniverseStudio/asset-authoring). The adjustable file is the same
- **1.0.1:** adds tags and a thumbnail to asset.json. The Blender files are the same
- **1.0.0:** first version
