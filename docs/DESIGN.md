# Custom pieces

The `design_piece` MCP tool (and the in-browser chat's "My pieces" flow) lets you model any piece of furniture, lamp or decoration from scratch using a small declarative geometry language. The tool renders two views and shows them to you — check the picture, improve it, and place it once it looks right.

## Quick example

```json
{
  "name": "Arc floor lamp",
  "place": "floor",
  "size": {"w": [0.35, 0.3, 0.5], "d": [0.35, 0.3, 0.5], "h": [1.9, 1.6, 2.2]},
  "materials": {
    "brass": {"kind": "metal", "color": "#b8860b", "name": "Brass"},
    "shade": {"kind": "fabric", "color": "#f5f0e8", "name": "Shade"}
  },
  "parts": [
    {"type": "cylinder", "from": [0, 0, 0], "to": [0, 0.04, 0], "r": "0.17", "material": "brass", "name": "base"},
    {"type": "cylinder", "from": [0, 0.02, 0], "to": ["w*0.4", "h*0.85", 0], "r": 0.015, "material": "brass", "name": "arm"},
    {"type": "lathe", "at": ["w*0.4", "h*0.85", 0],
      "profile": [[0.14, 0], [0.18, 0.04], [0.18, 0.22], [0.14, 0.26], [0.04, 0.26]],
      "material": "shade", "name": "shade"}
  ],
  "light": ["w*0.4", "h*0.85", 0]
}
```

## The coordinate system

```
       y (up)
       │
       │
       └────── x (left → right, −w/2 to +w/2)
      /
     z (back → front, 0 to d)
```

- **x** runs left to right from `−w/2` to `+w/2`.
- **y** runs upward from 0 (the floor or mounting point) to `h`.
- **z** runs from the back (0) to the front (d). The front face is at `+z`.

## Expressions

Every numeric field that takes a dimension can be a plain number or an expression string. Expressions let the piece stay resizable when the user changes `w`, `h` or `d`:

```
"w/2 - 0.05"      half the width minus 5 cm gap
"h * 0.42"        42 % of the height
"min(w, d) * 0.1" smaller of width/depth, times 10 %
```

Allowed operators: `+ − * / ( )`, functions `min max sin cos abs round floor ceil sqrt`, constants `pi`. In repeated parts `i` is the current index (0-based) and `n` is the repeat count.

**Rule:** keep thicknesses as fixed numbers (a 2 cm shelf is always 2 cm thick) and let lengths follow `w`, `h`, `d`. That way the piece looks right at any size.

## Fields

### `name`
Display name. Used as the catalogue label and to derive the piece's id (`my-arc-floor-lamp`).

### `place`
Where the piece sits: `floor` `back` (against a wall) `wall` (hung) `ceil` (ceiling) `top` (on furniture) `rug`.

### `size`
Normal, minimum and maximum for each axis in metres:
```json
{"w": [0.80, 0.60, 1.20], "d": [0.45, 0.40, 0.60], "h": [0.75, 0.70, 0.85]}
```
The first value is the default; the other two are the range the user can resize to in the editor.

### `materials`
A dict of material slots. Each slot has a `kind`, a default `color` (hex), and a `name` shown to the user in the colour picker. The `name` is what appears in `change_piece`'s `colors` parameter.

**Kinds:**

| Kind | Looks like |
|---|---|
| `paint` | Flat or satin wall paint |
| `wood` | Timber with grain texture |
| `metal` | Brushed or polished metal |
| `fabric` | Cloth, upholstery |
| `glass` | Transparent with a tint |
| `mirror` | Reflective |
| `ceramic` | Smooth, slightly shiny |
| `zellige` | Hand-made tiles with relief |
| `plain` | Flat, no texture |
| `glow` | Emits light (use for bulbs and LED strips) |

### `parts`
A list of geometry primitives that together make the piece. Each part has a `type`, a `material` (key from `materials`), and a `name`.

Optional on every part:

| Field | What it does |
|---|---|
| `turn` | Yaw in degrees around the part's own centre (or `pivot`) |
| `tilt` | Pitch in degrees |
| `roll` | Roll in degrees |
| `pivot` | `[x, y, z]` — rotate around this point instead of the centre |
| `repeat` | Integer — duplicate the part this many times |

---

## Part types

### `box`
A rectangular cuboid with optional rounded edges.

```json
{"type": "box", "x": [-0.4, 0.4], "y": [0, 0.02], "z": [0, 0.45], "round": 0.015, "material": "wood", "name": "shelf"}
```

| Field | Description |
|---|---|
| `x` | `[from, to]` |
| `y` | `[from, to]` |
| `z` | `[from, to]` |
| `round` | Edge chamfer radius in metres |

---

### `cylinder`
A straight or tapered cylinder between two points. Useful for legs, rails, handles, and arms at any angle.

```json
{"type": "cylinder", "from": [0, 0, 0], "to": [0, 0.72, 0], "r": 0.025, "material": "metal", "name": "leg"}
```

For a tapered leg set `r2` to the radius at the far end:
```json
{"type": "cylinder", "from": [0, 0, 0], "to": [0, 0.72, 0], "r": 0.03, "r2": 0.015, "material": "wood", "name": "leg"}
```

---

### `ball`
A sphere or ellipsoid.

```json
{"type": "ball", "at": [0, 0.6, 0], "r": 0.08, "material": "ceramic", "name": "knob"}
```

For an ellipsoid pass `r` as a list: `[rx, ry, rz]`.

---

### `lathe`
A solid of revolution — a profile rotated around the y axis. Good for vases, lampshades, turned legs, and bowls.

```json
{
  "type": "lathe",
  "at": [0, 0, 0],
  "profile": [[0.0, 0.0], [0.12, 0.0], [0.14, 0.08], [0.10, 0.28], [0.06, 0.32]],
  "material": "ceramic",
  "name": "vase"
}
```

`profile` is a list of `[radius, height]` points from bottom to top. `at` is the base centre.

---

### `cushion`
A box with rounded corners, good for seat pads, pillows, and bolsters.

```json
{"type": "cushion", "at": [0, 0.42, 0], "size": [0.52, 0.12, 0.54], "soft": 0.6, "material": "fabric", "name": "seat pad"}
```

| Field | Description |
|---|---|
| `at` | Centre of the cushion |
| `size` | `[w, h, d]` |
| `soft` | 0.1 = firm and square; 1.0 = very round |

---

### `shape`
An arbitrary 2D outline extruded in z — a shape seen from the front. Good for arches, brackets, and irregular panels.

```json
{
  "type": "shape",
  "points": [[-0.3, 0], [-0.3, 0.6], [0, 0.9], [0.3, 0.6], [0.3, 0]],
  "z": [0, 0.04],
  "material": "wood",
  "name": "headboard arch"
}
```

---

### `slab`
An arbitrary 2D outline extruded in y — a shape seen from above. Good for organic table tops.

```json
{
  "type": "slab",
  "points": [[-0.5, -0.25], [-0.52, 0], [-0.5, 0.25], [0.5, 0.28], [0.52, 0], [0.5, -0.25]],
  "y": [0.73, 0.76],
  "material": "wood",
  "name": "top"
}
```

---

### `front`
A cupboard door or drawer face with a style and optional knob. Attach to a carcass box.

```json
{"type": "front", "x": -0.2, "y": 0, "z": 0.3, "style": "shaker", "knob": [0, 0.5], "knob_material": "brass", "material": "paint", "name": "door"}
```

| Field | Description |
|---|---|
| `x` | Left edge of the door |
| `y` | Bottom edge |
| `z` | Front face of the carcass |
| `style` | `shaker` `slab` `bead` `reeded` `arch` `glass` `rattan` |
| `knob` | `[x_fraction, y_fraction]` — 0 to 1 within the door |
| `knob_material` | Material key for the knob |

---

## `light`
A point `[x, y, z]` where the piece casts light. Use for pendants, floor lamps, and wall sconces. The renderer places a warm point light here when evening mode is on.

---

## Practical tips

**Proportions.** Real furniture dimensions to work from: seat height 42–46 cm, table 75 cm, kitchen worktop 90 cm, bed 50–60 cm high including mattress, standard door 200 × 80 cm.

**Make it look real.** Add legs (a sofa without legs looks like a brick), seams between cushions, small gaps between doors, chamfers on sharp edges, and a little sag in fabric parts (`soft: 0.4`).

**Parts must touch.** A leg that does not reach the seat looks broken. Use expressions to keep parts connected as the size changes.

**Iterate.** The tool shows two rendered views — front-right and back. If the picture does not match what was asked, call `design_piece` again with the same `id` and change only the parts that are wrong.

**Doubts.** The result may include a `check_these` list of things the tool found suspicious — an expression that could produce a negative length at some size, a part that goes outside the bounding box, etc. Fix those before placing the piece.

## Changing an existing piece

Pass `id` to update a piece instead of creating a new one. Read it first with `read_piece`:

```
read_piece("my-arc-floor-lamp")
```

Then call `design_piece` with the same `id` and only the fields that change. Parts are replaced as a whole — if you change `parts`, send the complete list.
