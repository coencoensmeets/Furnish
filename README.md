# Furnish

Sims-style 3D interior editor for a Funda listing. Paste a link, get the floor plan, drag in furniture. Three.js in the browser, a small Python server for reading plans, furniture modelled in Blender.

## Quick start

```bash
npm start          # builds and serves on http://localhost:5180
```

Requires Node 22+ and Python 3 with dependencies in `~/.local/share/house-plan-venv/`. For live editing, also run `npx vite` (port 5181) alongside.

## Loading a house

1. Click the house button in the site and paste a Funda listing URL.
2. The server finds the floor plans in Downloads (a saved page or brochure) or accepts dropped files.
3. `server.py` calls `tools/funda_house.py`, then `tools/house_json.py` writes `houses/<slug>-<id>.json`.
4. `src/autostyle.js` furnishes the rooms automatically.

Funda plans must be saved locally first — the server does not fetch from Funda itself.

## Adding furniture

1. Model the piece in Blender and run `tools/export_assets.py` inside Blender.
2. `node tools/pack.mjs <web_export>` packs the GLB.
3. `node tools/thumbs.mjs http://localhost:5181 <chromium> 3 0|1|2` renders thumbnails (dev server must be running).
4. Register the piece in `src/items.js` with a placement type (`floor`, `back`, `wall`, `ceil`, `top`, `rug`) and a catalogue group.

## Source layout

| File | What it does |
|---|---|
| `src/autostyle.js` | Auto-furnishes a house by room type |
| `src/builtins.js` | Procedural built-ins (kitchens, wardrobes, …) |
| `src/panelling.js` | Wall panelling styles |
| `src/materials.js` | Finishes and colour palette |
| `src/walk.js` | Walkability checks and comfort constraints |
| `src/place.js` | Furniture placement and snapping |
| `src/claude.js` | In-browser Claude assistant via MCP |
| `server.py` | Serves the site and turns a Funda link into a house |
| `tools/` | Blender export, GLB packing, thumbnail rendering |

## Claude MCP

`interior_mcp.py` exposes the design state as an MCP server so a Claude session can read and edit the layout. Load `interior_mcp_config.json` as an MCP config in Claude Code.

## Test server

```bash
FUNDA_OUT=/path/to/funda HOUSES_DIR=/path/to/houses FUNDA_DOWNLOADS=/path/to/downloads \
  python server.py 5182
```
