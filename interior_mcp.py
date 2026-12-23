"""Interior Builder MCP server: lets the chat furnish rooms. Runs over stdio, started by the claude CLI.

Every action goes through tools/room_tools.mjs, which uses the site's own geometry, so a piece is only
placed where it really fits. INTERIOR_DESIGN_FILE is the design to change, INTERIOR_VIEW what the user looks at.
"""
import asyncio, base64, fcntl, json, os, subprocess
from pathlib import Path
from typing import Literal
from mcp.server.mcpserver import Image, MCPServer
from mcp.types import ToolAnnotations

ROOT = Path(__file__).resolve().parent
DESIGN = os.environ['INTERIOR_DESIGN_FILE']
VIEW = json.loads(os.environ.get('INTERIOR_VIEW') or '{}')
READ, WRITE = ToolAnnotations(readOnlyHint=True), ToolAnnotations(readOnlyHint=False, destructiveHint=False)
Where = Literal['any', 'nook', 'corner', 'wall', 'centre']
server = MCPServer(name='interior-builder', instructions='Furnish and style rooms in a floor plan. Read state first. Rooms go by name, e.g. "Bathroom".')

def do(op, **a) -> dict:
    q = {'op': op, 'view': VIEW, **{k: v for k, v in a.items() if v is not None}}
    with open(DESIGN + '.lock', 'w') as lock:                       # two calls at once must not overwrite each other
        fcntl.flock(lock, fcntl.LOCK_EX)
        r = subprocess.run(['node', str(ROOT / 'tools' / 'room_tools.mjs'), DESIGN, json.dumps(q)], capture_output=True, text=True, timeout=60)
    if r.returncode or not r.stdout.strip(): return {'ok': False, 'nothing_changed': True, 'reason': (r.stderr.strip().splitlines() or ['The tool failed'])[-1][:300]}
    return json.loads(r.stdout.strip().splitlines()[-1])

@server.tool(annotations=READ, description='All rooms with name, type, size, doors, windows, nooks and the pieces in them (with ids), and which room the user is looking at. Call this first.')
def state(floor: int | None = None) -> dict: return do('state', floor=floor)

@server.tool(annotations=READ, description='Every piece that can be placed: made-to-measure built-ins with size ranges and options, and loose furniture with sizes.')
def catalogue() -> dict: return do('catalogue')

@server.tool(annotations=WRITE, description=(
    'Put a piece (id from catalogue) in a room. The exact spot, turn and size are worked out for you: walls, doors, windows and other pieces are respected. '
    'where: nook = the alcove listed in state; corner; wall; centre; any. near_item: id of a piece it belongs with (needed for things that stand ON furniture). '
    'width/depth/height in metres, only if the user asks for a size; built-ins shrink to fit. If ok is false nothing was placed: tell the user the reason. A walking route of at least 60 cm between all doors and to every piece is kept free; tight = true skips that, only when the user insists.'))
def place_piece(piece: str, room: str, where: Where = 'any', near_item: int | None = None, width: float | None = None, depth: float | None = None, height: float | None = None,
                options: dict | None = None, rotation: float | None = None, height_on_wall: float | None = None, tight: bool = False) -> dict:
    return do('place', piece=piece, room=room, where=where, near_item=near_item, width=width, depth=depth, height=height, options=options, rotation=rotation, height_on_wall=height_on_wall, tight=tight)

@server.tool(annotations=WRITE, description='Move a piece that is already there, within its room or to another room. Same rules as place_piece. may_shrink lets a built-in get smaller to fit. '
    'instead_of = id of another piece: put this one exactly WHERE THAT PIECE STANDS NOW ("X should be where Y is", "swap X and Y"); it is made smaller if needed and Y gets another place, or goes away with remove_other = true. '
    'near_item only means close to it, on free floor. Read where, moved_cm and the distance in the result, and report that.')
def move_piece(id: int, room: str | None = None, where: Where = 'any', near_item: int | None = None, rotation: float | None = None, may_shrink: bool = False, tight: bool = False, instead_of: int | None = None, remove_other: bool = False) -> dict:
    return do('move', id=id, room=room, where=where, near_item=near_item, rotation=rotation, may_shrink=may_shrink, tight=tight, instead_of=instead_of, remove_other=remove_other)

@server.tool(annotations=WRITE, description='Lay out a WHOLE room again with the pieces that are in it, so that people can walk everywhere and reach everything. Use this for every remark about walking, space, a blocked or cramped room, or a bad layout: moving single pieces does not solve that. '
    'Pieces that belong together stay together; the kitchen stays where it is. A piece is only left out if there is really no room: name those to the user (Undo brings them back). force = true lays it out again although you can already walk everywhere.')
def fix_layout(room: str, force: bool = False) -> dict: return do('fix', room=room, force=force)

@server.tool(annotations=WRITE, description='Change a piece: size in metres and options (built-ins only), colours as {"Paint": "#8e9a7b", "Tiles": ..., "Wood": ..., "Metal": ...}, or rotation (free-standing pieces only).')
def change_piece(id: int, width: float | None = None, depth: float | None = None, height: float | None = None, options: dict | None = None, colors: dict[str, str] | None = None, rotation: float | None = None) -> dict:
    return do('change', id=id, width=width, depth=depth, height=height, options=options, colors=colors, rotation=rotation)

@server.tool(annotations=WRITE, description='Remove one piece by id.')
def remove_piece(id: int) -> dict: return do('remove', id=id)

@server.tool(annotations=WRITE, description='Remove everything from ONE room. Only when the user asks for it.')
def clear_room(room: str) -> dict: return do('clear', room=room)

@server.tool(annotations=WRITE, description='Furnish one whole room in the house style. Replaces everything in that room, so only when the user wants the whole room done.')
def furnish_room(room: str) -> dict: return do('furnish', room=room)

@server.tool(annotations=WRITE, description='Set the floor, wall finish, wall panelling or type of one room. Colours are hex.')
def style_room(room: str, floor_kind: Literal['planks', 'herringbone', 'square', 'checker', 'zellige', 'patchwork', 'lime'] | None = None, floor_color: str | None = None,
               wall_kind: Literal['lime', 'paint', 'zellige', 'metro', 'patchwork', 'floral', 'leaf', 'stripe'] | None = None, wall_color: str | None = None,
               panel_style: Literal['none', 'frames', 'shaker', 'bead', 'batten', 'grid', 'tall', 'slats', 'boards'] | None = None, panel_color: str | None = None,
               room_type: Literal['kitchen', 'bathroom', 'living', 'bedroom', 'hallway', 'study', 'toilet', 'utility', ''] | None = None) -> dict:
    return do('style', room=room, floor_kind=floor_kind, floor_color=floor_color, wall_kind=wall_kind, wall_color=wall_color, panel_style=panel_style, panel_color=panel_color, room_type=room_type)

HOW = """Make a new piece of furniture, lamp or decoration for the user's own catalogue ("my pieces"), or change one by giving its id (then only give the fields that change; parts are replaced as a whole). You get a picture back: check it and improve it. Afterwards place it with place_piece, using the id.
Metres. x runs left to right from -w/2 to w/2, y up from 0 to h, z from the back (0) to the front (d). The front faces +z.
Every measure is a number or a sum as text with w, h, d (the current size), so the piece stays resizable: "w/2-0.05". Keep thicknesses fixed and let lengths follow w, h, d. In repeated parts i counts from 0 and n is the count. Allowed: + - * / ( ) min max sin cos abs round floor ceil sqrt pi.
place: floor | back (stands against a wall) | wall (hangs) | ceil (hangs from the ceiling; y = h is the ceiling) | top (stands on a table) | rug.
size: {"w": [normal, smallest, largest], "d": [...], "h": [...]}.
materials: {"oak": {"kind": "wood", "color": "#b98252", "name": "Wood"}, ...}. kind: paint wood metal fabric glass mirror ceramic plain glow (gives light) zellige.
parts, each with type, material and a short name; optional repeat, and turn / tilt / roll in degrees around its own centre (or pivot [x,y,z]):
 box: x [from,to], y [from,to], z [from,to], round (edge size)
 cylinder: from [x,y,z], to [x,y,z], r, r2 (radius at the end, for tapered legs). Any direction, so also for rails, handles and slanted legs
 ball: at [x,y,z], r or [rx,ry,rz]
 lathe: at [x,y,z], profile [[radius, height], ...] from bottom to top: vases, lampshades, turned legs, bowls
 cushion: at (centre), size [w,h,d], soft 0.1 (firm, square) to 1 (round)
 shape: points [[x,y], ...], z [from,to]: an outline seen from the front, e.g. an arch
 slab: points [[x,z], ...], y [from,to]: an outline seen from above, e.g. an organic table top
 front: x, y, z (front face of the carcass), style shaker|slab|bead|reeded|arch|glass|rattan, knob [x,y], knob_material: a cupboard door or drawer
light: [x,y,z] where a lamp shines.
Make it look real: legs, seams, edges, handles, cushions with some sag, small gaps between doors. Parts must touch each other. Proportions as in real furniture: seat 0.42-0.46 high, table 0.75, worktop 0.9."""
def shown(r):
    img = r.pop('image', None)
    return [json.dumps(r, ensure_ascii=False), Image(data=base64.b64decode(img), format='png')] if img else [json.dumps(r, ensure_ascii=False)]

@server.tool(annotations=WRITE, description=HOW, structured_output=False)
def design_piece(name: str | None = None, place: Literal['floor', 'back', 'wall', 'ceil', 'top', 'rug'] | None = None, size: dict[str, list[float]] | None = None, materials: dict[str, dict] | None = None,
                 parts: list[dict] | None = None, note: str | None = None, light: list | None = None, id: str | None = None) -> list:
    return shown(do('design', id=id, definition={k: v for k, v in dict(name=name, place=place, size=size, materials=materials, parts=parts, note=note, light=light).items() if v is not None}))

@server.tool(annotations=READ, description='The full description and a picture of one of the user\'s own pieces. Read it before changing one.', structured_output=False)
def read_piece(id: str) -> list: return shown(do('definition', id=id))

if __name__ == '__main__': asyncio.run(server.run_stdio_async())
