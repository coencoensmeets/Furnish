# Adding furniture

Loose furniture is modelled in Blender at real-world dimensions, exported as a compressed GLB, and registered in the catalogue. The pipeline is:

```
Blender → export_assets.py → pack.mjs → thumbs.mjs → items.js
```

## 1. Model in Blender

Model at real-world scale (1 Blender unit = 1 metre). The piece should sit on the floor at z = 0 and be centred on x = 0, with the front face towards +y (Blender's forward).

Name your objects anything you like — the exporter uses them as mesh names inside the GLB. Material names matter: they become the colour labels the user sees in the inspector.

**Material naming conventions.** The renderer reads material names against a fixed list of finishes:

| Material name prefix | Finish |
|---|---|
| `X paint` | Flat paint — user can repaint |
| `X wood` | Wood grain |
| `X metal` | Brushed metal |
| `X fabric` | Upholstery cloth |
| `X glass` | Transparent |
| `X mirror` | Reflective |
| `X glow` | Light-emitting (for bulbs) |
| Anything else | `plain` — takes the material's base colour |

The `X ` prefix marks a material as colour-swappable. The part after `X ` is the label shown to the user: `X Paint`, `X Wood`, `X Cushion`.

---

## 2. Export from Blender

Run `tools/export_assets.py` inside Blender (**Scripting** workspace → Run Script). It exports each selected object (or the whole scene if nothing is selected) as a separate GLB into a web export folder.

The script sets the correct glTF export options: Draco compression off (meshopt handles that), Y-up, apply modifiers.

---

## 3. Pack

```bash
node tools/pack.mjs <web_export_folder>
```

Reads every GLB in the export folder, compresses geometry with meshopt (smaller than Draco for this kind of mesh, and decodable in a worker), and writes the result into `public/assets/models/`. It also updates `public/assets/assets.json` with the bounding box and material list for each piece.

The bounding box in `assets.json` is what the placement engine uses to check fit. If the mesh is off-centre or rotated, the bounding box will be wrong — fix it in Blender first.

---

## 4. Render thumbnails

```bash
node tools/thumbs.mjs http://localhost:5181 <chromium> [shards index] [filter]
```

The dev server must be running (`npx vite`). The script opens Chromium, loads the site, and calls `app.thumb()` for every piece. Thumbnails are saved as 400 × 300 WebP in `public/assets/thumbs/`.

For a large catalogue you can split the work across multiple processes with `shards` and `index`:

```bash
# render one third each, in parallel
node tools/thumbs.mjs http://localhost:5181 /path/to/chrome 3 0 &
node tools/thumbs.mjs http://localhost:5181 /path/to/chrome 3 1 &
node tools/thumbs.mjs http://localhost:5181 /path/to/chrome 3 2 &
```

To re-render only one piece, pass its id as a regex filter:

```bash
node tools/thumbs.mjs http://localhost:5181 /path/to/chrome 1 0 tufted-sofa
```

---

## 5. Register in the catalogue

Open `src/items.js` and add an entry to the `CAT` object:

```js
'my-piece-id': c('back', 'Seating', 'My piece name'),
```

The `c()` helper takes placement type, group, and display name:

```js
const c = (place, group, name) => ({ place, group, ...(name && { name }) });
```

**Placement types:**

| Type | Behaviour |
|---|---|
| `floor` | Placed freely on the floor |
| `back` | Snaps against the nearest wall |
| `wall` | Hangs on a wall at a chosen height |
| `ceil` | Hangs from the ceiling |
| `top` | Placed on top of another piece |
| `rug` | Placed flat on the floor, slightly raised |

**Groups** (shown as tabs in the sidebar): `Seating` `Tables` `Bed & bath` `Light` `Art & decor` `Plants & flowers` `Loose kitchen` `Other`.

After adding the entry, rebuild (`npm run build`) or reload the dev server.

---

## Colour-swappable pieces

If a piece has materials prefixed with `X ` the user sees colour swatches in the inspector. The colours are stored in the design JSON as `{"X Paint": "#8e9a7b", "X Wood": "#b98252"}`. The MCP tool `change_piece` accepts the same dict under `colors`.

---

## User-uploaded pieces

The browser lets users drag in their own GLB files via **My pieces → Upload**. Uploaded models keep their own materials and are not colour-swappable. They are scaled and rotated based on the user's choices in the upload dialog, then placed like any other piece.

The upload is stored in `elements/my-<slug>.glb`. The piece persists across sessions and is listed in `catalogue()` under `my_pieces`.

---

## Keeping the catalogue small

Each GLB is served to the browser on demand — only pieces that appear in the current design or catalogue panel are fetched. The thumbnails are loaded lazily as the user scrolls. Even a large catalogue (100+ pieces) loads fast because the browser only fetches what it needs.

Compressed GLBs for a typical chair or sofa are 50–150 KB. Avoid exporting unnecessarily dense meshes — the furniture is viewed from a few metres away. 5,000–20,000 triangles per piece is usually enough.
