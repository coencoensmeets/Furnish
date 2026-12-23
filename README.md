<p align="center">
  <img src="https://img.shields.io/badge/three.js-r188-CBDA72?style=for-the-badge&labelColor=1E1F24" alt="Three.js r188">
  <img src="https://img.shields.io/badge/python-standard%20library-A59FE2?style=for-the-badge&labelColor=1E1F24" alt="Python, standard library">
  <img src="https://img.shields.io/badge/furniture-blender-F28C4E?style=for-the-badge&labelColor=1E1F24" alt="Furniture modelled in Blender">
  <img src="https://img.shields.io/badge/license-MIT-F5CD62?style=for-the-badge&labelColor=1E1F24" alt="MIT licence">
</p>

<p align="center">
  <b>A Sims-style 3D interior editor for a Funda listing.</b><br>
  Paste a link, get the floor plan, drag in furniture.
</p>

<p align="center">
  <a href="#quick-start"><strong>Quick start</strong></a> ·
  <a href="#loading-a-house">Loading a house</a> ·
  <a href="#adding-furniture">Adding furniture</a> ·
  <a href="#the-claude-assistant">Claude assistant</a> ·
  <a href="#the-manual">The manual</a>
</p>

<br>

<img src="docs/readme/tour.gif" alt="A tour: floor plan overview, living room detail, evening lighting, walk-through mode" width="100%">

<br>

## Why

You find a listing on Funda. The floor plan is there, the photos are there, but nothing tells you whether your sofa fits in the living room or whether the bed will block the wardrobe door.

Furnish turns the floor plan into a 3D room and lets you try. The furniture is modelled in Blender at real dimensions so the fit is honest. The Claude assistant reads the layout and can rearrange it, place a piece you describe, or explain why the room is not working. Auto-style furnishes every room in one go so you have something to edit rather than an empty floor.

## A tour

### The floor plan to scale

The server reads the floor plans and turns them into a JSON floor plan — room boundaries, doors, windows, and wall openings. Every dimension comes from the plan itself. If the plans carry no written sizes it asks for the total floor area and estimates from there.

<img src="docs/readme/overview.png" alt="Floor plan overview: all rooms furnished, cutaway view" width="100%">

### Drag, rotate, and colour

Each piece of furniture snaps to its natural position: sofas and beds against walls, tables and rugs in the centre, lamps on the ceiling. Grab a corner to rotate. Click a colour swatch to repaint a material. The room holds the edit and you can undo anything.

<img src="docs/readme/living.png" alt="Living room detail: sofa, fireplace, bookcase, rug" width="100%">

### Evening light

Switch to evening mode and the pendant lamps and wall lights come on. The room renders in warm lamp light against a dark background — a faster way to judge whether a space feels right than staring at a flat plan.

<img src="docs/readme/evening.png" alt="Living room in evening light: lamps on, dark background" width="100%">

### Auto-style in one click

**Auto-style** reads the room label — Living, Bedroom, Kitchen, Bathroom — and furnishes it with a full set of pieces sized to fit. It checks walkability as it goes and leaves clear paths in front of every door. The result is a starting point, not a final answer.

<img src="docs/readme/bedroom.png" alt="Main bedroom auto-styled: wardrobe, bed, armchair, mirror" width="100%">

### Walk through

**Walk through** drops you into the room at eye level. Drag to look, W A S D to walk. It is the closest thing to standing in the flat before the viewing.

<img src="docs/readme/walk.png" alt="Walk-through mode: first-person view of the living room" width="100%">

### Walkability

The editor checks whether people can move through the room after every change. A room with a walking problem is marked, and **Fix layout** rearranges the pieces until the paths are clear. If the first pass is not enough, **Force fix** tries harder.

### The Claude assistant

A chat panel sits beside the floor plan. Tell it what you want — "move the sofa to face the window", "add a bookcase against the left wall", "it still feels cramped" — and it reads the state, picks tools, and updates the layout. It will not place something that does not fit and says so when it cannot. After every change the floor plan updates.

### Design your own piece

If the catalogue does not have what you need, describe it. The assistant calls a design tool, shows you a render, compares it to what you asked, and refines it until it is right. Place it straight from the chat.

## Quick start

1. Install dependencies and build:

```bash
npm start
```

This builds the site and serves it on `http://localhost:5180`. For live editing, also run `npx vite` (port 5181) alongside.

**What it needs.** Node 22+ and Python 3. The server uses the standard library only. A virtual environment at `~/.local/share/house-plan-venv/` holds the Python dependencies for reading floor plans — set `PLAN_PYTHON` to point at a different interpreter.

2. Open `http://localhost:5180`.

3. Click the house button and paste a Funda listing URL. The server fetches the floor plans automatically; drop a saved PDF or page only if the automatic fetch does not work.

## Loading a house

Paste a Funda link and the server fetches the floor plans directly. If it cannot reach them it falls back to your Downloads folder (a saved page or brochure PDF), or accepts files dropped on the site.

Once the plans arrive it runs them through two steps:

1. `tools/funda_house.py` reads the PDF and extracts room polygons, openings, and dimensions. If the plans carry no written dimensions it asks for the total floor area and estimates from there.
2. `tools/house_json.py` writes `houses/<slug>-<id>.json`. `src/autostyle.js` can furnish it straight away.

If a plan is still downloading when you drop it, the server waits for the file to stop growing before it starts. To add a house whose listing ID you already know without going through the button, add it to `KNOWN` in `server.py`.

**Test server.** Run a second instance with its own folders by setting `FUNDA_OUT`, `HOUSES_DIR` and `FUNDA_DOWNLOADS`, and passing another port:

```bash
FUNDA_OUT=/path/to/funda HOUSES_DIR=/path/to/houses FUNDA_DOWNLOADS=/path/to/downloads \
  python server.py 5182
```

## Adding furniture

Furniture is modelled in Blender at real-world dimensions and exported as compressed GLB.

1. Model the piece in Blender. Run `tools/export_assets.py` inside Blender to export it.
2. `node tools/pack.mjs <web_export>` compresses the GLB with meshopt and writes it into `public/assets/models/`.
3. `node tools/thumbs.mjs http://localhost:5181 <chromium> 3 0|1|2` renders the catalogue thumbnail. The dev server must be running.
4. Register the piece in `src/items.js` with a placement type and a catalogue group:

```js
'my-piece': c('back', 'Seating', 'My piece name')
```

Placement types: `floor`, `back` (against a wall), `wall` (hung), `ceil`, `top` (on furniture), `rug`.

## The Claude assistant

`interior_mcp.py` exposes the design state as an MCP server. Claude reads the layout, places and moves pieces, fixes walkability, and designs custom furniture. The system prompt keeps it honest: it only reports what a tool call actually confirms.

To connect a Claude Code session to the running editor, load `interior_mcp_config.json` as an MCP config:

```bash
claude --mcp-config interior_mcp_config.json
```

The config points at `interior_mcp.py` and passes the path to the live design file through the `INTERIOR_DESIGN_FILE` environment variable.

## The manual

| Section | What's inside |
|---|---|
| [Loading a house](#loading-a-house) | How the server reads floor plans, what it does when dimensions are missing, and the test server |
| [Adding furniture](#adding-furniture) | The Blender export pipeline, GLB packing, thumbnail rendering, and the catalogue entry |
| [The Claude assistant](#the-claude-assistant) | The MCP server, what tools it exposes, and how to connect a Claude Code session |
| [Source layout](#source-layout) | What each file in `src/` and `tools/` does |

**Detailed docs:**

| Doc | What it covers |
|---|---|
| [docs/MCP.md](docs/MCP.md) | Every MCP tool — parameters, return values, walkability, locking, and the browser chat API |
| [docs/BUILTINS.md](docs/BUILTINS.md) | Every built-in piece — sizes, options, and bathroom auto-fit |
| [docs/DESIGN.md](docs/DESIGN.md) | Custom piece geometry — all part types, expressions, materials, and tips |
| [docs/FURNITURE.md](docs/FURNITURE.md) | The full Blender → GLB → catalogue pipeline |

## Source layout

| File | What it does |
|---|---|
| `src/autostyle.js` | Furnishes a house by room type — one pass, every room |
| `src/builtins.js` | Procedural built-ins: kitchens, wardrobes, shelving, bathrooms |
| `src/panelling.js` | Wall panelling styles drawn in Three.js |
| `src/materials.js` | Finishes, colour palette, and texture atlases |
| `src/walk.js` | Walkability checks, comfort thresholds, and corridor constraints |
| `src/place.js` | Furniture placement, snapping, and wall-fitting logic |
| `src/arrange.js` | Multi-piece arrangement — groups and alignments |
| `src/house.js` | Floor plan geometry: room polygons, openings, and storey stacking |
| `src/items.js` | Catalogue metadata and GLB loading |
| `src/claude.js` | In-browser Claude chat and tool dispatch |
| `src/ui.js` | The full editor UI |
| `server.py` | Serves the built site and turns a Funda link into a house JSON |
| `interior_mcp.py` | MCP server: reads and edits the live design file |
| `tools/export_assets.py` | Blender script — exports selected objects as GLB |
| `tools/pack.mjs` | Compresses a web export with meshopt |
| `tools/thumbs.mjs` | Renders catalogue thumbnails via a headless browser |
| `tools/house_json.py` | Converts a Funda export into the house JSON format |
| `tools/textures.py` | Processes and atlases texture images |
