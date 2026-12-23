# Built-ins

Built-ins are parametric pieces that resize and adapt to the room. They are drawn in Three.js at runtime rather than loaded from a GLB file, so every dimension is exact and every option changes the geometry.

Place a built-in with `place_piece` or by dragging from the **Built-ins** tab in the sidebar. After placing, grab the resize handles at the edges to change its width, or use the inspector panel to set an exact size and toggle options.

## Living and storage

### Wardrobe wall — `wardrobe`

Floor-to-ceiling wardrobe with sliding or hinged doors. Width 60–500 cm, depth 35–70 cm, height 180–260 cm.

| Option | What it does |
|---|---|
| `top` | Adds top cupboards above the main doors |
| `open` | Opens the middle bay — good for a mirror or display shelf |

---

### Bookcase wall — `library`

Oak shelves over optional low cupboards. Width 60–500 cm, depth 22–60 cm, height 120–260 cm.

| Option | What it does |
|---|---|
| `base` | Adds closed cupboards at the bottom |
| `books` | Fills the shelves with books |
| `arch` | Arched tops on each shelf bay |

---

### Window seat nook — `nook`

A bench built into an alcove between two shelf towers. Width 90–450 cm, depth 40–70 cm, height 110–260 cm.

| Option | What it does |
|---|---|
| `towers` | Adds shelf towers on each side |
| `bridge` | Adds a shelf bridging the two towers above the bench |

---

### Kitchen run — `kitchen`

Base cabinets with worktop, sink, hob and splashback. Width 120–550 cm, depth 55–70 cm, height 90–260 cm.

| Option | What it does |
|---|---|
| `sink` | Ceramic farmhouse sink |
| `hob` | Hob cut into the worktop |
| `shelf` | Open shelf above the worktop |
| `splash` | Splashback style: `arch` / `straight` / `none` |

---

### Appliance garage — `tall`

A tall unit that hides the fridge, coffee machine, and mixer behind full-height doors. Width 60–300 cm, depth 55–75 cm, height 200–260 cm.

| Option | What it does |
|---|---|
| `nook` | Open coffee nook at counter height |
| `tiles` | Tiles inside the nook |

---

### Hidden TV wall — `media`

A joinery wall that hides the TV behind a large painting that slides away. Width 180–500 cm, depth 30–60 cm, height 160–260 cm.

| Option | What it does |
|---|---|
| `sides` | Side shelves flanking the TV panel |
| `art` | Shows the painting over the TV |

---

### Drop zone — `dropzone`

Coat hooks, shoe storage and baskets for the hallway. Width 70–300 cm, depth 28–50 cm, height 160–260 cm.

| Option | What it does |
|---|---|
| `shelf` | Top shelf above the hooks |
| `baskets` | Wicker baskets in the lower compartments |

---

### Arched niche — `niche`

A recessed arched alcove with glossy tiles and brass shelves. Width 50–240 cm, depth 16–50 cm, height 120–260 cm.

| Option | What it does |
|---|---|
| `cupboard` | Adds a cupboard below the niche |
| `shelves` | Adds shelves inside the arch |

---

### Built-in desk — `desk`

A desk for two with closed storage. Width 90–400 cm, depth 50–85 cm, height 75–260 cm.

| Option | What it does |
|---|---|
| `drawersL` | Drawer unit on the left |
| `drawersR` | Drawer unit on the right |
| `shelves` | Shelves above the desk |

---

## Bathroom

### Fitted shower — `shower`

A fitted shower for a niche or corner. Width 70–220 cm, depth 70–140 cm, height 190–260 cm.

| Option | What it does |
|---|---|
| `tray` | White shower tray |
| `bars` | Metal bars in the glass panel |
| `shelf` | Built-in shelf |
| `seat` | Fold-down seat |
| `layout` | `niche` / `left` / `right` / `back` — which walls the shower is against |
| `entry` | `door` / `screen` / `curtain` / `open` — how you get in |

---

### Built-in bath — `tub`

A recessed bath with a panelled front. Width 120–200 cm, depth 65–100 cm, height 50–68 cm.

| Option | What it does |
|---|---|
| `tiled` | Tiled bath panel instead of painted |
| `board` | Adds an oak bath board |

---

### Bath with shower — `bathshower`

A bath that also has a shower over it. Width 120–200 cm, depth 65–100 cm, height 200–260 cm.

| Option | What it does |
|---|---|
| `tiled` | Tiled bath panel |
| `board` | Oak bath board |
| `side` | `left` / `right` — which end the shower is at |
| `screen` | `glass` / `curtain` / `none` |

---

### Wall-hung toilet — `wc`

A wall-hung toilet with a concealed cistern. Can be sized tall to include a cupboard above. Width 38–180 cm, depth 48–65 cm, height 85–260 cm.

| Option | What it does |
|---|---|
| `tiled` | Tiled wall behind the toilet |
| `seat` | Wooden toilet seat |
| `plant` | Small plant pot on the cistern |

---

### Compact basin — `basin`

A small wall-hung or vanity basin. Width 34–80 cm, depth 20–45 cm, height 85–230 cm. Use this for tight spaces.

| Option | What it does |
|---|---|
| `rail` | Towel rail on the side |
| `under` | `cupboard` / `shelf` / `none` — storage below |
| `shape` | `arch` / `round` / `rect` / `none` — basin shape |

---

### Bathroom vanity — `vanity`

A vanity unit with one or two basins, drawers, and a mirrored cabinet. Width 50–240 cm, depth 36–65 cm, height 170–260 cm.

| Option | What it does |
|---|---|
| `mirror` | Mirror or mirrored cabinet above |
| `strip` | Wall-mounted light strip |
| `drawers` | Drawer unit below |
| `bowls` | `1` / `2` — number of basins |
| `bowl` | `inset` / `bowl` — inset or countertop basin |
| `shape` | `arch` / `round` / `rect` — basin shape |

---

### Towel radiator — `towels`

A slim heated towel rail. Width 35–80 cm, depth 8–16 cm, height 100–200 cm.

| Option | What it does |
|---|---|
| `towels` | Shows towels hanging on the rail |

---

### Linen cupboard — `linen`

A tall narrow cupboard for towels and bathroom linen. Width 30–120 cm, depth 20–50 cm, height 120–260 cm.

| Option | What it does |
|---|---|
| `open` | Open shelves in the middle section |

---

### Washing cupboard — `laundry`

A cupboard housing a washing machine, with an optional dryer stacked above. Width 64–160 cm, depth 62–80 cm, height 92–260 cm.

| Option | What it does |
|---|---|
| `doors` | Doors in front of the machines |
| `dryer` | Stacked tumble dryer above the washer |

---

## Resizing in the editor

Grab either side handle to resize width. Grab the bottom handle (where visible) for depth. The inspector panel shows the exact size and lets you type a value directly.

Built-ins respect their minimum and maximum sizes. If you try to drag outside the range the handle snaps back.

## Bathroom pieces and auto-fit

Bathroom built-ins (`shower`, `tub`, `bathshower`, `wc`, `basin`, `vanity`) fit themselves to the nearest wall when you place or move them. The piece checks which of its sides are against walls and chooses the right layout automatically (`niche` for a shower in a corner, `left` or `right` for one against one wall). If the automatic fit is wrong, change `layout` or `side` in the options manually.
