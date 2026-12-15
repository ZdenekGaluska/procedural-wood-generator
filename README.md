# Procedural Wood

A Blender add-on that generates a procedural wood material with annual rings, knots, fibers
and 15 presets for different species and growing conditions.

The material is a **3D solid texture**: the object behaves as if it was carved out of one tree trunk.
The grain continues across edges without any UV map, the end grain shows rings and the sides show stripes and arches.

[![Add-on demo (video)](docs/images/demo_preview.png)](docs/procedural_wood_demo.mp4)

*Demo, 76 s (click to open the video). Music: Elektronomia – Sky High [NCS Release].*

Made as a semester project for the computer graphics course BI-PGA at FIT CTU in Prague.
This is the short version. Full documentation: [English](docs/documentation_en.md) · [Czech](docs/documentation_cs.md).

**Contents:** [Gallery](#gallery) · [How I approached it](#how-i-approached-it) · [How it works](#how-it-works) ·
[What I would improve](#what-i-would-improve) · [User guide](#user-guide) · [Use of AI](#use-of-ai) · [Sources](#sources)

---

## Gallery

![Species presets](docs/images/presets_species_side_view.png)

*Different species: Spruce, Fir, Pine Sap and Larch.*

![Growth site presets](docs/images/presets_sites_side_view.png)

*One species, different growing conditions: resonance, mountain, lowland and fertilized spruce.*

![Knots](docs/images/knot_distance.png)

*The same knot cut at three distances from the center of the trunk: along the branch, as a live knot and as a dead knot.*

![Finishes](docs/images/finishes.png)

*The same spruce as raw, aged, oiled and lacquered wood.*

---

## How I approached it

**Start from how a tree grows.** A trunk gains one layer every year, and almost everything visible on a board
is just a cut through those layers. So instead of drawing a wood pattern on a surface, I model the trunk
and let the object cut through it.

**Why a 3D texture and not a 2D one?** Many wood tutorials distort a wave texture on a UV map. It looks fine on a plane,
but on a box the edges do not match and knots look like stickers. In 3D all faces agree automatically.
It was also the more interesting problem, and the result is more useful.

**Build it in blocks.** I built every step by hand in the node editor first, where I could see the result right away,
and only then rewrote it in Python. The main decision was that the first part of the model returns a *year of growth*,
not a color. Thanks to that I could add knots later without rewriting the rings.

**Problems I had to solve:**

- I used a Voronoi texture to get rings of random width, but the profile of a ring was hard to control. I went back
  to a simple fractional part and moved the randomness into a slow noise and a random shade for each year.
- When the noise was too strong, the year stopped growing with the distance from the center and the rings merged.
  The noise has to stay weaker than the ring density.
- Dead knots use high powers that would overflow in the shader, so the values are divided by the ring density
  before the calculation and multiplied back after it.

---

## How it works

![One year from black to white](docs/images/peachey_steps.png)

*The core of the model: every ring goes from 0 (spring) to 1 (end of summer).*

1. **Position.** Take the position inside the object and bend it slightly with noise, so the rings are not perfect circles.
2. **Year of growth.** The distance from the trunk axis × ring density gives a number such as 12.85: year 12, 85 % into that year.
3. **Knots.** Every branch has its own year of growth. A point belongs to whatever grew there first, the trunk or the branch,
   and a smooth minimum blends the two, so the rings bend around the knot.
4. **Ring profile.** The fractional part becomes the transition from light earlywood to dark latewood, gradual for spruce, abrupt for pine.
5. **Look.** Fibers, color, roughness and bump are added on top.

Python computes nothing per pixel. It only builds the node tree, one function per step, and Blender evaluates it while rendering.
Formulas and code structure are in the [full documentation](docs/documentation_en.md#theory).

---

## What I would improve

- **Dead knots.** They are the weakest part. The shape follows the paper, but the transition into the surrounding wood,
  the bark and the color still do not look natural enough.
- **Resin.** Streaks and spots of resin around knots, which are typical for pine and spruce.
- **Cracks** in knots and on the end grain from drying.
- **More natural branches.** They are straight and spread evenly now. Conifers have curved branches that grow in groups at the same height.
- **Pores and rays.** Needed for oak or ash. Maple, beech and birch are only imitated by color and low contrast.
- **Sheen along the fibers**, which is visible mainly on lacquered wood.
- **Real scale.** The rings in the presets are about ten times wider than in real wood, so that they are readable.
- **Baking to textures** directly from the add-on, for use in game engines.

---

## User guide

### Requirements

- Blender 5.2 (the version it was developed and tested in; the demo video was recorded in 5.3.1). Works in Cycles and EEVEE.
- A mesh object. No UV map is needed.

### Installation

1. Zip the `procedural_wood` folder of this repository (the folder itself, with `__init__.py` inside).
2. In Blender open **Edit → Preferences → Get Extensions**, click the arrow in the top right corner
   and choose **Install from Disk…**. Select the zip.

   ![Install from Disk in Get Extensions](docs/images/install_addon.png)

3. Make sure the add-on is enabled in the **Installed** list.

### Quick start

1. Select a mesh object and switch the viewport to **Material Preview** or **Rendered**.
2. Press **N**, open the **Wood** tab, type a material name and click **Create Wood**.
3. Open the **Create Wood** panel in the bottom left corner of the viewport (or press **F9**).
   Pick a **Preset** and change anything you like. Every change rebuilds the material immediately.

![Create Wood panel](docs/images/ui_panel.png)

### Editing the material later

The panel disappears after any other action in Blender, but the settings are stored on the material.
Select the object, type the **same material name** and click **Create Wood** again to continue.

- **Same name on another object:** both objects share one material and change together.
- **Different name:** an independent material.

### How the wood is placed on the object

Imagine that the object is carved out of a trunk. The trunk axis is the **local Z axis** and goes through the object origin.

- **Object Mode:** moving, rotating or scaling the object moves the wood with it, the pattern stays the same.
- **Edit Mode:** the mesh moves inside the wood, so the pattern changes. Applying scale or rotation (**Ctrl+A**) does the same.
- **Board lying along X or Y:** set **Axis Tilt** Y or X to 90° (type the value in, the slider stops at 30°).
- **Board cut from the side of the trunk:** move the center of the rings outside the object with **Center Location**.
  The wide faces then show the typical arches.

![Center of the trunk inside and outside the board](docs/images/center_location.png)

*Left: the center of the trunk is inside the board. Right: far outside of it.*

**Density** is the number of rings per unit, so a small object needs a higher Density to show the same number of rings.

### Parameters

<details>
<summary><b>Show all parameters</b></summary>

#### General

| Parameter | What it does |
| --- | --- |
| Name | Name of the material. An existing material with this name is rebuilt, not duplicated. |
| Preset | Sets all parameters for a wood species (see below). |
| Finish | Surface treatment: Raw, Aged, Oiled, Lacquered (see below). |

#### Colors

| Parameter | What it does |
| --- | --- |
| Light | Color of the earlywood, the light part of a ring that grows in spring. |
| Mid | Color of the transition between earlywood and latewood. |
| Dark | Color of the latewood, the dark part of a ring that grows in summer. |

#### Annual Rings

| Parameter | What it does |
| --- | --- |
| Profile | How fast a ring turns from light to dark: **Gradual**, **Medium** or **Abrupt** (a sharp dark line, typical for pine and larch). |
| Latewood | Share of the dark part in one ring (0.25 = the last quarter of the ring is dark). |
| Seed | Different random layout of wide and narrow rings. |
| Density | Rings per unit, see above. |
| Spacing Scale | How often the tree switches between periods of fast and slow growth. Higher = more frequent changes. |
| Irregularity | How much the ring widths differ. 0 = all rings equally wide. |
| Year Variation | Randomly darkens whole rings. 0.25 = a ring can be up to 25 % darker. |

If Irregularity is too high compared to Density, neighboring rings merge or disappear.
Keep roughly Irregularity × Spacing Scale below Density.

#### Knots

Knots are the remains of branches. Every branch starts at the pith and grows out of the trunk.
A branch that died while the tree kept growing leaves a **dead knot**: darker, with a dark outline.

| Parameter | What it does |
| --- | --- |
| Count | Number of knots (0–20). 0 turns knots off. |
| Seed | Different random knot layout. |
| Height | Range along the trunk axis where knots are placed (in object units). The knots are spread evenly over the range and go around the trunk like branches of a real tree. |
| Tilt | Angle of the branch upwards from horizontal, in degrees. |
| Length | How far the branch reaches from the pith (in object units). A knot shows up on a face only if the branch is long enough to reach it. |
| Death Year | Ring number (counted from the pith) when the branch died. From this ring on, the knot is dead. A high value gives only live knots. |
| Ring Ratio | How much slower the branch grew than the trunk. Higher = thinner knot. |

Each knot gets its own random values from the Min–Max ranges.

#### Trunk Shape

| Parameter | What it does |
| --- | --- |
| Seed | Different random shape of the rings. |
| Lobe Strength | How much the rings deviate from perfect circles. 0 = circles. |
| Lobe Scale | Size of the bulges. Higher = more, smaller bulges. |
| Lobe Roughness | Amount of small detail on the bulges. |
| Center Location X, Y | Moves the pith (the center of the rings). |
| Axis Tilt X, Y | Tilts the trunk axis in degrees. A small tilt makes the arches ("cathedrals") on faces parallel to the axis, 90° lays the trunk on its side (type the value in, the slider stops at 30°). |

#### Fibers

Wood is made of long cells along the trunk. They show up as fine streaks on the sides and as dots on the end grain.

| Parameter | What it does |
| --- | --- |
| Seed | Different random fiber pattern. |
| Scale | Size of the fibers. Higher = finer. |
| Strength | How visible the fibers are. |

#### Surface

| Parameter | What it does |
| --- | --- |
| Roughness Light, Dark | Roughness of the earlywood and latewood. The dense latewood is usually a bit glossier. |
| Bump Distance | Depth of the relief of the rings. 0 = perfectly flat surface. |

</details>

### Presets and finishes

A preset sets all parameters except the seeds and the finish. It is only a starting point, everything can be changed afterwards.
All presets have knots turned off, add them with **Count** in the Knots group.

| Group | Presets |
| --- | --- |
| Conifers | Spruce, Fir, Pine Sap, Pine Heart, Larch |
| Hardwoods (imitation) | Maple, Beech, Birch |
| Spruce from different sites | Resonance, Mountain, Lowland, Fertilized |
| Pine from different sites | Lapland, Dominant, Suppressed |

The colors and ring widths are based on published measurements, partly completed by estimates. Treat them as approximate.

**Finishes:** Raw, Aged (yellower and slightly darker), Oiled (darker, warmer, a bit glossier) and Lacquered (darker, with a clear glossy coat).

### Good to know

- **Create Wood replaces the first material** of the object.
- **Manual changes in the node tree are lost** when the material is rebuilt.
- Many knots make the shader slower to compile. The object can stay white for a few seconds.
- Very dense rings can flicker from far away. Lower the Density or render with more samples.
- For game engines, bake the material to textures first.

---

## Use of AI

I used the AI assistant Claude (Anthropic) for:

- **Research** and comparison of known algorithms, and consulting the approach.
- **Presets:** finding the studies and calibrating the colors. The file `data.py` was created by the AI and I checked the results.
- **Dead knots:** the final look (colors and the irregular bark outline).
- **Documentation:** drafts of the text from my notes.

## Sources

- Peachey, D. R. (1985). Solid texturing of complex surfaces. *SIGGRAPH '85*.
- Larsson, M. et al. (2022). Procedural texturing of solid wood with knots. *ACM Transactions on Graphics*, 41(4).
- Wayward Art Company. [Procedural Wood Material in Blender](https://www.youtube.com/watch?v=NPiK25I07TE) (mixing of the fibers, dark line around dead knots).

The studies behind the presets are listed in the [full documentation](docs/documentation_en.md#preset-sources).
