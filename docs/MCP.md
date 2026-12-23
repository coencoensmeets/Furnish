# MCP server

`interior_mcp.py` is a Model Context Protocol server that exposes the live design file to any MCP-compatible client — Claude Code, the in-browser chat panel, or your own agent. Every write goes through the same geometry engine the browser uses, so a piece is only placed where it actually fits.

## Connecting

Start Furnish, then connect a Claude Code session to the running editor:

```bash
claude --mcp-config interior_mcp_config.json
```

The config points at `interior_mcp.py` and passes two environment variables:

| Variable | What it does |
|---|---|
| `INTERIOR_DESIGN_FILE` | Path to the live design JSON — the file the browser is editing |
| `INTERIOR_VIEW` | JSON object `{"floor": 1, "room": 3}` — which floor and room the user is looking at. Set by the browser and read by the server to resolve commands like "furnish this room" without naming it |

The server speaks MCP over stdio. The browser's own chat panel connects through `/api/claude` (see [Browser chat](#browser-chat) below).

## Tools

### `state`

Read the whole layout. Call this first before doing anything else.

```
state(floor?)
```

Returns every room on every floor (or one floor if `floor` is given): name, type, dimensions in cm, door and window count, nooks, walkability, and the full list of pieces with their ids and sizes. Also reports which room the user is currently looking at, and any pieces that ended up outside a room.

**When to call it.** Before placing or moving anything, and after `fix_layout` to verify walking problems are resolved.

---

### `catalogue`

Read everything that can be placed: built-ins with size ranges and options, loose furniture with sizes, plants, and your own custom pieces.

```
catalogue()
```

Returns three sections: `built_ins`, `furniture` (grouped), and `plants_and_flowers`, plus `my_pieces` for anything you have designed. Use the `id` field from here in `place_piece`.

---

### `place_piece`

Put a piece in a room. The exact position, rotation and size are worked out automatically — walls, doors, windows and other pieces are respected.

```
place_piece(piece, room, where?, near_item?, width?, depth?, height?, options?, rotation?, height_on_wall?, tight?)
```

| Parameter | Type | What it does |
|---|---|---|
| `piece` | string | Catalogue id from `catalogue()` |
| `room` | string | Room name, e.g. `"Living room"`. Partial matches work. Omit if `INTERIOR_VIEW` is set |
| `where` | `any` `nook` `corner` `wall` `centre` | Preferred position. `nook` means the alcove listed in `state()` |
| `near_item` | int | Id of a piece it belongs with — required for things placed on top of furniture |
| `width` / `depth` / `height` | float (metres) | Only pass if the user asked for a specific size. Built-ins shrink to fit without these |
| `options` | dict | Built-in options, e.g. `{"sink": true, "splash": "arch"}` |
| `rotation` | float | Degrees, clockwise from north |
| `height_on_wall` | float | Metres from the floor — for wall-hung pieces |
| `tight` | bool | Skip the 60 cm walkway rule. Only use this when the user insists after being told |

If `ok` is false in the result, nothing was placed. Report the `reason` and offer an alternative.

---

### `move_piece`

Move a piece that is already in the layout, within its room or to another room. Same placement rules as `place_piece`.

```
move_piece(id, room?, where?, near_item?, rotation?, may_shrink?, tight?, instead_of?, remove_other?)
```

| Parameter | Type | What it does |
|---|---|---|
| `id` | int | The piece to move, from `state()` |
| `room` | string | Move to a different room. Omit to stay in the current one |
| `may_shrink` | bool | Allow a built-in to get smaller to fit |
| `instead_of` | int | Put this piece exactly where another piece stands now. The displaced piece finds a new place, or is removed if `remove_other` is true |
| `remove_other` | bool | Remove the displaced piece instead of finding it a new place |

The result includes `moved_cm` (how far it moved) and `where` (a description of the final position). Report both.

**Swapping two pieces.** Use `instead_of` — not two separate moves. The result says where the displaced piece ended up.

---

### `fix_layout`

Lay out a whole room again so that people can walk everywhere.

```
fix_layout(room, force?)
```

Use this for every remark about walking, space, a blocked room or a bad layout. Moving individual pieces rarely solves a walkability problem. The tool keeps groups of pieces together and leaves the kitchen in place. If a piece cannot fit anywhere it is left out — the result lists those under `left_out_because_no_room`. Undo in the browser brings them back.

`force = true` runs the layout again even if the room is already walkable.

---

### `change_piece`

Change a piece in place: resize a built-in, change its options, repaint its materials, or rotate a free-standing piece.

```
change_piece(id, width?, depth?, height?, options?, colors?, rotation?)
```

`colors` is a dict of material name to hex colour, e.g. `{"Paint": "#8e9a7b", "Wood": "#b98252", "Tiles": "#6e8f6a"}`. Material names come from `state()`.

Built-ins have size ranges — the tool rejects values outside them. Free-standing furniture has a fixed size; pass nothing for `width`, `depth` or `height` for those.

---

### `remove_piece`

Remove one piece by id.

```
remove_piece(id)
```

If the piece has anything on top of it (a lamp on a table, a vase on a shelf), those are removed too. The result lists what else was taken.

---

### `clear_room`

Remove every piece from one room.

```
clear_room(room)
```

Only call this when the user explicitly asks to empty the room.

---

### `furnish_room`

Furnish one whole room from scratch in the house style.

```
furnish_room(room)
```

Replaces everything currently in the room. The room must have a type set (Living, Bedroom, etc.) — use `style_room` to set one first if it does not. The result lists what was removed and what was placed.

---

### `style_room`

Set the floor finish, wall finish, panelling style, or room type.

```
style_room(room, floor_kind?, floor_color?, wall_kind?, wall_color?, panel_style?, panel_color?, room_type?)
```

**Floor kinds:** `planks` `herringbone` `square` `checker` `zellige` `patchwork` `lime`

**Wall kinds:** `lime` `paint` `zellige` `metro` `patchwork` `floral` `leaf` `stripe`

**Panel styles:** `none` `frames` `shaker` `bead` `batten` `grid` `tall` `slats` `boards`

**Room types:** `kitchen` `bathroom` `living` `bedroom` `hallway` `study` `toilet` `utility`

Colours are hex strings. Setting the wall kind clears any per-wall overrides so the whole room gets the new finish.

---

### `design_piece`

Make a new piece of furniture, lamp or decoration, or change an existing one. See [Custom pieces](DESIGN.md) for the full reference.

```
design_piece(name?, place?, size?, materials?, parts?, note?, light?, id?)
```

The result includes a rendered picture of the piece from two angles. Check it, compare it to what was asked, and call `design_piece` again with the same `id` to refine it. Place it with `place_piece` once it looks right.

---

### `read_piece`

Read the full definition and a picture of one of your own pieces.

```
read_piece(id)
```

Call this before changing a custom piece so you can see its current definition.

---

## Walkability

After every write operation the result includes either `walking` (a summary: good, or possible but narrow) or `walking_problems` (a list of blocked paths). If `walking_problems` is in the result, the layout is not done — call `fix_layout` on that room.

If `fix_layout` does not resolve it, call it again with `force = true`. If the user then says it is still wrong, believe them: the layout tool's own verdict is not proof.

## Locking

Concurrent tool calls on the same design file are serialised with a file lock (`DESIGN.lock`). Two sessions writing at the same time will not corrupt the design.

## Browser chat

The browser's chat panel calls `/api/claude` (SSE) instead of using MCP directly. The server posts the current design and the user's view with every request so Claude always starts from the live state. The session id is kept across messages so the conversation has memory within one browser session.
