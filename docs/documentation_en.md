# Procedural Wood: full documentation

[Short README](../README.md) · [Česká verze](documentation_cs.md)

Blender add-on that generates a procedural wood material: annual rings, knots, fibers
and presets for several wood species. Semester project 3D-T (Procedurální dřevo) for BI-PGA at FIT CTU.

The material is a 3D solid texture. It is computed from the position inside the object,
not from UV coordinates, so the grain continues across edges and every face shows
the cut it would have in a real piece of wood: rings on the end grain, stripes and
"cathedrals" on the long sides.

[![Addon demo (video)](images/demo_preview.png)](procedural_wood_demo.mp4)

*Addon demo, 76 s (click to open the video): creating the material, presets, two independent materials, knots and moving the mesh in Edit Mode.
Music: Elektronomia – Sky High [NCS Release].*

The documentation has three parts:

1. [User documentation](#user-documentation): installation and how to use the add-on
2. [Theory](#theory): how real wood grows and the algorithms behind the material
3. [Programmer documentation](#programmer-documentation): structure of the code

![Procedural wood on the default cube](images/default_wood.png)

*Default values of the add-on, stylized. They do not match any particular species.*

---

## User documentation

### Requirements

- Blender 5.2 (the only version it was tested with). The add-on uses only shader nodes,
  so it works in both Cycles and EEVEE.
- A mesh object. No UV map is needed.

### Installation

1. Zip the `procedural_wood` folder of this repository (the folder itself, with `__init__.py` inside).
   The rest of the repository (README, `docs/`) does not belong in the zip.
2. In Blender open **Edit → Preferences**.

   ![Edit menu with Preferences](images/preferences.png)

3. Go to **Get Extensions**, click the arrow in the top right corner and choose **Install from Disk…**.
   Select the zip.

   ![Install from Disk in Get Extensions](images/install_addon.png)

4. The add-on appears in the **Installed** list. Make sure it is enabled.

The add-on adds a **Wood** tab to the N panel (the sidebar of the 3D Viewport, shown and hidden with **N**).

### Quick start

1. Select a mesh object, for example the default cube.
2. Switch the viewport to **Material Preview** or **Rendered** so you can see the material.
3. Press **N** in the 3D Viewport to open the N panel, switch to the **Wood** tab, type a material name (default `ProcWood`) and click **Create Wood**.
4. Open the **Create Wood** panel in the bottom left corner of the viewport (or press **F9**).
   It contains all the parameters. Every change rebuilds the material immediately.
5. Pick a species in **Preset**, then fine-tune anything you like.

![Create Wood panel](images/ui_panel.png)

### Editing the material later

The parameter panel disappears after any other action in Blender (this is how Blender's
"Adjust Last Operation" panel works). The settings are not lost: they are stored on the material.

To continue editing, select an object, type the **same material name** in the Wood tab and click
**Create Wood** again. The panel opens with the stored settings and you can continue where you left off.

The same way you can put one wood material on more objects: create it once, then select another
object and click Create Wood with the same name. All objects share the material, so a change
of the parameters shows up on all of them.

### How the wood is placed on the object

The wood lives in the object's local coordinates. A good way to imagine it: the object is carved out
of a tree trunk.

- **The trunk axis is the local Z axis** of the object and goes through the object origin.
  On the default cube you see the rings with the pith in the middle on the top and bottom faces,
  and stripes on the sides.
- **Object Mode:** moving, rotating or scaling the whole object moves the wood with it.
  The pattern on the object stays the same, the object just moves together with its wood.
- **Edit Mode:** moving, rotating or scaling the vertices (the mesh) does not move the wood.
  The mesh moves inside the wood, so its pattern changes, as if the object was carved from another part of the trunk.
- **Apply (Ctrl+A)** on scale or rotation writes the object's transform into the vertices of the mesh.
  The pattern therefore changes the same way as after an edit in Edit Mode.
- If your object is long along X or Y (a board lying flat, for example), set **Axis Tilt Y** (or X) to 90°.
  The trunk then lies along the object.
- To get a board cut from the side of the trunk instead of through the pith, move the pith outside
  the object with **Center Location**. The wide faces then show the typical arches.

**Density** is the number of rings per unit of the object's local coordinates. On the default cube
(2 units wide), Density 30 means about 30 rings between the pith and the edge.
One ring is 1 / Density units wide, so a small object needs a higher Density and a large one a lower Density.

### Parameters

The panel is split into the same groups as in the add-on.

#### General

| Parameter | What it does |
| --- | --- |
| Name | Name of the material. An existing material with this name is rebuilt, not duplicated. |
| Preset | Sets all parameters for a wood species (see [Presets](#presets)). |
| Finish | Surface treatment: Raw, Aged, Oiled, Lacquered (see [Finishes](#finishes)). |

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
| Axis Tilt X, Y | Tilts the trunk axis in degrees. A small tilt makes the arches ("cathedrals") on faces parallel to the axis, 90° lays the trunk on its side. |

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

### Presets

A preset first resets all parameters to their defaults and then sets the values of the species.
The **seeds** and the **Finish** stay as they were, so you can try different species on the same random layout.
After choosing a preset you can change any parameter; the preset menu is only a starting point.

Colors of the presets are based on measured colors of planed, untreated, dry wood, and the ring width
and latewood share of the growth-site variants on published measurements. The values are approximate
(see [Preset design](#preset-design)).

| Preset | Description |
| --- | --- |
| Spruce | Light, low contrast, gradual rings. |
| Fir | Similar to spruce, slightly lighter, with a more distinct dark part of the ring. |
| Pine Sap | Pine sapwood: very light, sharp dark latewood lines. |
| Pine Heart | Pine heartwood: a bit darker and more yellow than sapwood. |
| Larch | Darker reddish brown, strong contrast between earlywood and latewood. |
| Maple | Light, almost no visible rings. |
| Beech | Pinkish brown, weak rings. |
| Birch | Very light, nearly uniform. |
| Spruce Resonance | Tonewood from mountain forests: very narrow and regular rings. |
| Spruce Mountain | Mountain stands: narrow rings. |
| Spruce Lowland | Lowland stands: wider rings. |
| Spruce Fertilized | Plantation: very wide rings with little latewood. |
| Pine Lapland | Northern Sweden: narrow rings. |
| Pine Dominant | A large tree that got plenty of light: wide rings. |
| Pine Suppressed | A shaded tree from the same stand: narrow rings with a lot of latewood. |

Maple, Beech and Birch are hardwoods and the add-on only imitates them. It has no pores and no rays
(the shiny flecks typical for beech), so they look correct from a distance but simpler up close.

All presets have knots turned off. Set **Knot Count** to add them.

### Finishes

A finish shifts all colors by a measured average change and adjusts the surface.

| Finish | Change |
| --- | --- |
| Raw | Freshly planed, dry, untreated wood. Over time it turns yellower and darker (see Aged). |
| Aged | Yellower and slightly darker, like wood after months of indoor light. |
| Oiled | Darker and warmer, less rough (a bit glossier). |
| Lacquered | Darker and warmer, with a thin glossy clear coat on top. |

### Good to know

- **Create Wood replaces the first material** of the object. If the object has no material, a new slot is added.
- **Manual changes in the node tree are lost** when the material is rebuilt. The add-on builds the whole tree again on every change.
- Each knot is a node group named `<material name> Knot <number>`. Many knots make the shader slower to compile.
- Very dense rings seen from far away can flicker or form moiré patterns. Lower the Density or render with more samples.
- The material is procedural, so for game engines or other software it has to be baked to image textures first.

---

## Theory

### Principle and sources

The add-on creates a **3D solid texture**: the color of every point is a function of its position
inside the object. The object behaves as if it was carved out of one piece of wood. The grain
continues across edges, and each face shows exactly the pattern that its cut through the trunk would show.

The material is built from **shader nodes**. A shader is evaluated for every sample of the image,
so the detail of the grain does not depend on the density of the mesh. Every step of the model was first
built by hand in the node editor and then rewritten into Python, which builds the node tree.

The model is based on these sources:

- **Peachey (1985)**: annual rings as a function of the distance from the trunk axis. The base of the whole model.
- **Larsson et al. (2022)**: knots as a separate time field of the branch, joined with the field of the trunk
  by a smooth minimum, including dead knots.
- **[Procedural Wood Material in Blender](https://www.youtube.com/watch?v=NPiK25I07TE)** (Wayward Art Company, YouTube):
  the way the fibers are mixed into the rings and the idea of a dark line around a dead knot, which suggests
  a gap between the knot and the surrounding wood.

### Terms

- **Annual ring**: the wood a tree adds in one year. It consists of light **earlywood** (fast growth in spring,
  large cells) and dark **latewood** (slow growth in summer, dense cells). Inside one year earlywood turns
  into latewood gradually. The border between two years is sharp, because the tree does not grow in winter.
- **Pith**: the center of the trunk, the axis the rings grow around.
- **Lobes**: waviness of the rings. A trunk grows unevenly, so the rings on the end grain are not exact circles.
- **Knot**: the part of a branch that is grown into the trunk. A **live knot** is grown together with the
  surrounding wood. A **dead knot** comes from a branch that died: the trunk only grows around it,
  and it is darker with a dark outline.
- **End grain and side grain**: a cut across the trunk axis shows circles of rings, a cut along the axis shows
  stripes. An oblique cut shows arches, called **cathedrals**.

![Pith inside and outside the board](images/center_location.png)

*Left: pith inside the board (straight stripes). Right: pith far outside the board (cathedrals).
Stylized custom values, they do not match any particular species.*
- **Time field** $`t`$: a number that tells for every point when the wood there grew. The whole part of $`t`$ is
  the number of the year, the fractional part tells where inside that year the point lies.

### The model step by step

The core of the model is the time field $`t`$. The rings, the color and the surface are all computed from it.
Knots change $`t`$ before it is split into single years, so the rings bend around the knots the same way
as in real wood.

#### 1. Coordinates and lobes

The input is the position $`P`$ of a point in object coordinates. First the point is moved by a 3D noise,
which creates the lobes. The noise is stretched along the trunk axis (its Z input is multiplied by 0.25),
so the lobes change only slowly with height. **Lobe Strength** sets how far the point moves.
A Mapping node then tilts the trunk axis (**Axis Tilt**) and moves the pith (**Center Location**).

#### 2. Time field (Peachey)

For the distance from the trunk axis only X and Y matter: the position is split into its components and
joined again without Z, and its length is the radius $`r`$. Because $`r`$ is measured from the moved point,
the lobes, the tilt and the moved pith are already included in it.

The year of growth grows with the radius:

```math
t_{stem} = d \cdot r + s\,\big(n(r) - 0.5\big)
```

The first term gives regular rings: $`d`$ is the ring density (**Density**), the number of rings per unit of radius.
The second term adds a 1D noise $`n`$ with strength $`s`$ (**Irregularity**). It changes the growth rate,
so groups of wider and narrower years appear. Subtracting 0.5 centers the noise around zero.
For $`t`$ to keep growing with the radius, roughly $`s \cdot \text{Scale} < d`$ has to hold.
Otherwise neighboring rings merge.

The resulting number $`t`$ is split into two parts. For example, $`t = 12.85`$ means **year 12**
and a point that lies **85 % into that year**. The whole part tells which ring it is (used by the random shade of the year),
the fractional part 0–1 tells where inside the year the point lies (the ring profile is made from it). With Latewood 0.2,
phase 0–0.8 is earlywood and 0.8–1 is latewood. How sharp the transition between them is depends on the profile (see the next step).

![Phase of the year](images/peachey_steps.png)

*Phase of the year (fractional part of $`t`$) shown in grayscale on the end grain. Every jump from white to black is the border between two years.*

#### 3. Ring profile

The fractional part of $`t`$ is the **phase of the year**: 0 is the start of the year (earlywood),
1 its end (latewood). The **ring profile** is a grayscale Color Ramp over the phase that describes how fast
earlywood turns into latewood. The add-on has three profiles: Gradual (slow transition, e.g. spruce),
Medium, and Abrupt (sudden transition, e.g. pine and larch). Every profile starts the year with earlywood,
so the border between two years stays sharp.

**Latewood** sets which share of the year is latewood. When the material is built, Python moves the points
of the ramp: the earlywood part of the profile is stretched or squeezed to the length $`1 - L`$
and the latewood part to the length $`L`$. The shape of the transition stays the same.

#### 4. Fibers

The fibers are a fine 3D noise stretched strongly along the trunk axis (its Z input is multiplied by 0.02).
On the sides they form thin streaks, on the end grain dots. They are mixed into the profile
with the Linear Light mode before the color is applied. This shifts the value of the profile,
so a fiber takes the color of a neighboring part of the year.

![Fiber detail](images/fibers_detail.png)

*Detail of the fibers on the side of a board.*

#### 5. Color

The profile with fibers goes into the color ramp **Light → Mid → Dark**. Every year also gets its own shade:
the number of the year $`\lfloor t \rfloor`$ goes into a White Noise node, which returns one random number
for the whole year, and the color is darkened by up to **Year Variation**.

A finish shifts all colors in the CIELAB color space (see [Finish data](#finish-data)).

#### 6. Surface

Roughness is computed from the same profile as the color. Earlywood is more porous and therefore rougher
than the dense latewood. A knot is smoother, because it is cut across the branch and contains resin.
The bump also comes from the profile, so earlywood and latewood lie at slightly different heights.
The lacquer is a thin glossy Coat layer with a smooth normal.

#### 7. Knots (Larsson et al.)

Each knot has its own time field $`t_{knot}`$: the distance of the point from the branch axis multiplied by the
ring density of the branch $`\rho`$ (**Ring Ratio**). A branch grows slower than the trunk, so $`\rho`$ is much
larger than $`d`$. A Mapping node moves the space to the height where the branch starts and turns it by
the tilt and the direction of the branch. The branch is a line segment of length $`L`$, so its end is rounded.

**Dead knot.** After the year of death $`t_d`$ the branch stops getting thicker, while the trunk keeps growing
around it. The number of years since the death, $`\tau = \max(t_{stem} - t_d,\, 0)`$, is therefore added
to the field of the knot.

**Joining the trunk and the branch.** A point belongs to whichever grew there first, so to the minimum
of both fields. For a smooth transition between the trunk and the branch, the model uses the power smooth
minimum from Larsson et al.:

```math
\mathrm{smin}(a, b, k) = \left(\frac{a^k\, b^k}{a^k + b^k}\right)^{1/k}
```

The sharpness of the joint is $`k = 4.5 + 0.2\,\tau`$, so the joint of a dead knot gets sharper over time.
The smooth minimum is computed on $`t / d`$, so high powers do not overflow and the rounding does not depend
on the ring density. The difference between the smooth and the sharp minimum is the rounding, which is added
with the weight $`f`$. For a live knot $`f = 1`$. For a dead knot $`f`$ drops below zero, the bend of the rings
turns around and the typical "butterfly" pattern appears.

**More knots** are joined so that the result does not depend on their order:

```math
t = \min(t_{stem}, t_{knot,1}, \dots, t_{knot,n}) + \sum_i f_i\,\big(\mathrm{smin}_i - \min_i\big)
```

The color of a knot is controlled by three masks: the whole knot, the dead knot and the dark outline
of the dead knot. The outline suggests the gap (bark) between a dead knot and the stem wood that only grew around it. With more knots, the masks are joined by maximum.

**Placement of the knots** is generated in Python from a seed, so the same seed gives the same knots.
The height range is split into equal slots and every knot gets a random position inside its slot.
The direction changes by the golden angle of 137.5° with a small random spread, so the knots point
to different sides like branches of a real tree.

![The same knot at three distances from the pith](images/knot_distance.png)

*The same knot cut at three distances from the pith, from the closest (left) to the farthest (right):
the knot cut along the branch, a live knot grown together with the rings, and a dead knot with a dark outline.
Preset Fir, finish Aged.*

**Own changes to the paper:** the end of the branch as a capsule, the branch axis through a Mapping node,
the smooth minimum computed on $`t / d`$, the weight $`f`$ through a Map Range node, and own masks and colors of the knots.

### Preset design

The presets show the range of species and growth conditions the model can imitate. They are based on independently
measured values (colors, ring widths, latewood share), which the AI found and turned into presets. The values are,
however, often averaged across different studies, measured on different samples and partly completed by estimates.
Treat the presets as approximate: they may not match a particular piece of wood exactly, and their main purpose
is to show the variability the tool allows.

A preset is only a set of parameter values, the model stays the same. The parameters fall into two groups:

- **Species parameters** (colors, ring profile, latewood share, roughness, knot ranges) describe how the species differ.
- **Site parameters** (ring density and irregularity, lobes) depend mostly on the conditions the tree grew in.

The ring width belongs more to the site than to the species. In one stand, spruce had an average ring of 1.12 mm,
pine 1.52 mm and larch 1.53 mm, while larch alone ranged from 0.35 to 8.65 mm [Czajka and Fabisiak 2016].
The species presets therefore carry mainly species parameters, and the sites have presets of their own.

#### Color calibration

The AI set the preset colors so that the average color of the material over several rings matches the measured mean
of planed, untreated and dry wood. It first estimated them in a Python copy of the shader and then fine-tuned them
with real renders from Blender running as a Python module. Only the means are measured; the contrast between earlywood
and latewood is an estimate. For light woods such as pine, an exact color works against a readable grain, so the presets
keep a readable contrast in exchange for a small difference from the measured mean.

![Species presets from the side](images/presets_species_side_view.png)

![Species presets from the top](images/presets_species_top_view.png)

*From the left: Spruce, Fir, Pine Sap and Larch, finish Raw. From the top in the same order (row by row).*

The ring profile, density and roughness of the species come from their appearance: spruce turns from earlywood
to latewood slowly (Gradual profile), pine and larch suddenly (Abrupt profile), with distinct dark lines.

#### Same species from different sites

The site presets take the colors, profile and roughness from the base preset of spruce or pine. They only change the ring
width, the latewood share and the regularity according to values from studies: resonance spruce from mountain forests
has very narrow and regular rings, mountain spruce narrower than lowland spruce, spruce from a fertilized plantation very wide
rings, pine from northern Sweden narrow ones. Density is converted from the ring width, so the ratios between the presets
match the measurements, even though the rings are shown about ten times wider for readability.

![Site presets from the side](images/presets_sites_side_view.png)

![Site presets from the top](images/presets_sites_top_view.png)

*From the left: Spruce Resonance, Spruce Mountain, Spruce Lowland and Spruce Fertilized, finish Raw. From the top in the same order (row by row).*

An interesting pair are the two pines from the same stand. The suppressed tree grows slowly, has narrow rings and almost
half of every ring is latewood. In the rendered material it therefore came out noticeably darker than the dominant tree,
even though both have the same colors. The difference comes only from the latewood share, the same way as in real wood.

#### Finish data

A finish shifts all colors of the material by a measured difference in CIELAB and changes the surface.

| Finish | Shift ΔL\* · Δa\* · Δb\* | Surface | Source |
| --- | --- | --- | --- |
| Aged | −4.0 · +2.0 · +11.5 | unchanged | alder veneer, 5 months indoors behind window glass |
| Oiled | −7.7 · +4.2 · +7.1 | roughness × 0.6 | light wood (guatambú), mean of 4 vegetable oils |
| Lacquered | −7.1 · +5.5 · +8.1 | glossy Coat layer | spruce with 2K polyurethane lacquer against untreated spruce from another study |

The shift is the same for every species, because data for every combination of species and finish are not available.
The lacquer shift comes from comparing two different studies, so it is only a rough estimate and probably larger than the real one.

![Finishes](images/finishes.png)

*Preset Spruce, from the left: Raw, Aged, Oiled and Lacquered.*

### Limitations

**Species.** The model was designed after pine, so it fits conifers with distinct rings best
(pine, spruce, larch, fir). Diffuse-porous hardwoods (maple, beech, birch) are only imitated by a low contrast
and a matching color. Ring-porous species (oak, ash, elm) need pores and rays, which the model does not have.

**Scale.** Density counts rings per unit of the object coordinates, but the presets are magnified about ten times
for readability (about 11× for spruce and 13× for pine). Values of 26–36 give rings about 3 cm wide on an object
modeled in meters, real wood has 1–5 mm. Realistic values (300–600) would need retuning of the fibers,
lobes and knots and would flicker in the viewport.

**Age of the tree.** The age at a point is roughly Density × distance from the pith in object coordinates.
The age is therefore set indirectly, through Density and Center Location, and depends on the size of the object.

**Shape of the trunk.** The trunk is a cylinder around the Z axis with a tilt and lobes. The model does not include
tapering of the trunk, eccentric growth of leaning trees (compression wood) or wider juvenile rings near the pith.
The width of a year is the same around the whole trunk; only the lobes vary it.

**Knots.** Branches are straight and placed by the golden angle, real conifers have branches in whorls.
The size of a knot comes from Death Year and Ring Ratio together, so it is harder to predict.
Every knot is a node group, so dozens of knots slow down the compilation of the shader.

**Colors and finishes.** The colors come from different studies and instruments, only the means are measured,
and the contrast between earlywood and latewood is an estimate. The color source for beech could not be verified. The finish shift is the same for all species
and was measured on other species (alder, guatambú). The look depends on the view transform;
the presets are calibrated with Standard.

**Surface.** The fibers change only the color. The material has no anisotropic sheen along the fibers.



---

## Programmer documentation

### Development environment

The add-on is written in Python on top of the Blender API (`bpy`) and tested in Blender 5.2. During development it ran
from VS Code with the Blender Development extension: after saving a file, **Blender: Reload Addons** reloads the add-on
without restarting Blender. The add-on has no dependencies outside Blender.

### Structure

| File | Contents |
| --- | --- |
| `procedural_wood/__init__.py` | Parameters, the **Create Wood** operator, the N panel, presets, registration |
| `procedural_wood/nodes.py` | Building the shader node tree, step by step as in the theory |
| `procedural_wood/data.py` | Data with sources: presets, ring profiles, finishes |
| `procedural_wood/blender_manifest.toml` | Name, version and license of the add-on for Blender |

### How the code works

Python computes nothing per pixel. It only **builds a tree of shader nodes**, which Blender evaluates while rendering.
Every step of the model is one function. It takes the sockets of the previous step and returns the sockets
for the next one, so the steps chain together:

```python
def build_material(name, s):
    material = bpy.data.materials.get(name) or bpy.data.materials.new(name)
    nt = material.node_tree
    nt.nodes.clear()                                   # the material is always rebuilt from scratch

    pos = build_coordinates(nt, s)                     # 1. coordinates and lobes → P
    t_stem = build_time_field(nt, pos, s)              # 2. time field (Peachey) → t_stem

    knots = generate_knots(s)                          # 7. knots (Larsson): random parameters in Python
    result = build_knots(nt, pos, t_stem, knots, s.density, name)
    t_hard, offset, masks = merge_knots(nt, t_stem, result)
    t_min = m(nt, 'MINIMUM', t_stem, t_hard, 21.2, 0.3)
    t = m(nt, 'ADD', t_min, offset, 22, 0.3, "t")      # final t

    profile, grain = build_rings(nt, pos, t, s)        # 3.–4. ring profile and fibers
    color = build_color(nt, grain, t, masks, s)        # 5. color
    build_surface(nt, color, profile, masks, s)        # 6. surface
    return material
```

The numbers in the comments match the steps in the theory. Without knots, `merge_knots` returns `t_stem`
and a zero offset, so the rest of the tree stays the same.

**Helpers.** `add_node()` creates a node and places it on a grid, so the tree stays readable in the editor.
`m()` and `vm()` create a Math or Vector Math node in one line. `hex_color()` and the conversions
`linear_to_lab()` / `lab_to_linear()` compute colors and finish shifts in CIELAB.

**Knots** are node groups (`build_knot_group`), one per knot, named after the material, so two materials
do not overwrite each other's knots. Their random parameters are generated by `generate_knots()`
in Python from a seed, so the same seed gives the same knots.

**Noise seeds.** Blender's noise nodes have no seed. `add_noise_seed()` therefore adds constant × seed
to the noise input, which moves the noise to another region while its scale stays the same.

### Parameters and UI

All parameters are defined once in the `WoodProps` class. Both the operator `WOOD_OT_create`
(parameters in the F9 panel) and `WoodSettings`, stored on the material as `material.wood`, inherit from it.
This is why a material can be reopened with the same settings at any time: `invoke()` loads the stored values
and `execute()` builds the material and stores the values back.

Choosing a preset calls `apply_preset()`: it resets the parameters to their defaults (except the seeds and the finish)
and sets the values from `data.PRESETS`. **A new preset** is one more entry in `PRESETS`; the UI menu builds itself.

---

## Use of AI

During the work I used the AI assistant Claude (Anthropic) for these parts:

- **Research:** finding and comparing known algorithms for procedural wood.
- **Preset calibration:** the AI found studies and values for the species, site and finish presets,
  computed the colors, simulated them in Python and calibrated them with real renders (see [Color calibration](#color-calibration)).
  The file `data.py` with these values was created by the AI, and I checked the results.
- **Look of the dead knots:** the final colors and the irregular outline were adjusted by the AI.
- **Documentation:** the AI drafted the text of this README from my notes, and I then edited it.

---

## References

- Peachey, D. R. (1985). Solid texturing of complex surfaces. *Computer Graphics (SIGGRAPH '85)*, 19(3).
- Larsson, M., Ijiri, T., Yoshida, H., Huber, J. A. J., Fredriksson, M., Broman, O., Igarashi, T. (2022).
  Procedural texturing of solid wood with knots. *ACM Transactions on Graphics*, 41(4).
- Wayward Art Company. *Procedural Wood Material in Blender*. YouTube. https://www.youtube.com/watch?v=NPiK25I07TE

### Preset sources

The studies and values for the presets were found by the AI assistant Claude and taken over into the presets by the author.

- Czajka, M., Fabisiak, E. (2016). Radial variation of macrostructural parameters and density of wood in dominant trees
  of coniferous species. *Drewno* 59(197), 180–187. https://doi.org/10.12841/wood.1644-3985.C21.17
  (ring width of spruce, pine and larch in one stand, Table 1)
- Cencin, A., Zanetti, M., Urso, T., Crivellaro, A. (2021). Effects of an innovative densification process on mechanical
  and physical properties of beech and Norway spruce veneers. *Journal of Wood Science* 67, 15.
  https://doi.org/10.1186/s10086-021-01948-w (color of spruce, control samples, Table 3)
- Dinulică, F., Stanciu, M. D., Manea Salca, E.-A. (2026). The color of wood related to its structure in silver fir trees
  from old-growth Carpathian forests. *Forests* 17(4), 472. https://doi.org/10.3390/f17040472
  (color of fir, normal wood, midpoint of the interquartile range, Table 3)
- Grekin, M. (2007). Color and color uniformity variation of Scots pine wood in the air-dry condition.
  *Wood and Fiber Science* 39(2), 279–290. (color of pine sapwood and heartwood)
- Gierlinger, N., Jacques, D., Grabner, M., Wimmer, R., Schwanninger, M., Rozenberg, P., Pâques, L. E. (2004).
  Colour of larch heartwood and relationships to extractives and brown-rot decay resistance. *Trees* 18(1), 102–108.
  https://doi.org/10.1007/s00468-003-0290-y (color of larch heartwood, measured on wood powder, Table 2)
- Dzurenda, L. (2018). Hues of *Acer platanoides* L. resulting from processes of thermal treatment with saturated steam.
  *Drewno* 61(202). https://doi.org/10.12841/wood.1644-3985.241.11 (color of Norway maple, planed surface)
- Hrčková, M., Koleda, P., Koleda, P. (2020). Measuring and analysis colour of birch wood in digital picture.
  *Management Systems in Production Engineering* 28(3), 162–167. https://doi.org/10.2478/mspe-2020-0024
  (color of birch, measured from a digital photo, Table 5)
- Dinulică, F., Albu, C. T., Borz, S. A., Vasilescu, M. M., Petritan, I. C. (2015). Specific structural indexes for
  resonance Norway spruce wood used for violin manufacturing. *BioResources* 10(4), 7525–7543. (resonance spruce, Table 5)
- Michalec, K., Wąsik, R., Barszcz, A., Sowa, J. M. (2020). The effect of stand origin on the wood structure of Norway spruce.
  *Drewno* 63(206). https://doi.org/10.12841/wood.1644-3985.256.01 (mountain and lowland spruce, medians from Table 1)
- Lundgren, C. (2004). Microfibril angle and density patterns of fertilized and irrigated Norway spruce.
  *Silva Fennica* 38(1), 107–117. https://doi.org/10.14214/sf.439 (fertilized spruce)
- Pritzkow, C., Heinrich, I., Grudd, H., Helle, G. (2014). Relationship between wood anatomy, tree-ring widths and wood
  density of *Pinus sylvestris* L. and climate at high latitudes in northern Sweden. *Dendrochronologia* 32(4), 295–302.
  https://doi.org/10.1016/j.dendro.2014.07.003 (pine from northern Sweden)
- Fabisiak, E., Fabisiak, B. (2021). Relationship of tracheid length, annual ring width, and wood density in Scots pine
  (*Pinus sylvestris* L.) trees from different social classes of tree position in the stand. *BioResources* 16(4), 7492–7508.
  (dominant and suppressed pine, Tables 1–2)
- Salca, E., Cismaru, I. (2010). Research upon alder veneers under visible light influence. *Bulletin of the Transilvania
  University of Brașov, Series II* 3(52). (finish Aged, Table 1)
- Ayata, Ü. (2024). Change in wood color due to the use of waste vegetable oils. *Drewno* 67(213), 00020.
  https://doi.org/10.53502/wood-189868 (finish Oiled, Tables 5–7)
- Kúdela, J., Sikora, A., Gondáš, L. (2023). Wood surface finishing with transparent lacquers intended for indoor use,
  and the colour resistance of these surfaces during accelerated aging. *Polymers* 15(3), 747.
  https://doi.org/10.3390/polym15030747 (finish Lacquered, Table 3)

