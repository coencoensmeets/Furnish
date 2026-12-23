"""blender -b --factory-startup -P export_assets.py -- <House dir (win)> <out dir (win)>
Library + loose decor -> small GLBs: one mesh per material, material names kept (the site supplies the materials)."""
import bpy, bmesh, sys, os, glob, json, math, re, random
from mathutils import Vector as V
HOUSE, OUT = sys.argv[sys.argv.index('--') + 1:][:2]; T = os.path.join(HOUSE, 'tools'); F = os.path.join(T, 'funda'); sys.path[:0] = [T, F]
import hb, house_assets as HA
SC = bpy.context.scene; [bpy.data.objects.remove(o) for o in list(bpy.data.objects)]
rng = random.Random(4); TEX = os.path.join(F, 'deco'); LIB = os.path.join(HOUSE, 'Assets'); LIBC = {}
for f in glob.glob(LIB + '/**/*.blend', recursive=True):
    with bpy.data.libraries.load(f, link=False, assets_only=True) as (s, d): d.collections = list(s.collections)
    for c in d.collections: LIBC[c.name] = c
g = HA.M(); src = open(os.path.join(F, 'decorate.py'), encoding='utf-8').read()
cut = lambda a, b: src[src.index(a):src.index(b)]
exec(cut('def img(', '# ---------- plumbing')); exec(cut('class at:', 'def surfaces(')); exec(cut('def art(', '# ---------- shell'))
G = {}
class new:
    def __init__(s, name): s.n = name
    def __enter__(s):
        c = bpy.data.collections.new(s.n); r = bpy.data.objects.new(s.n, None); c.objects.link(r); hb.CUR['col'], hb.CUR['root'] = c, r; G[s.n] = c
    def __exit__(s, *a): pass
with new('Table lamp'): lamp(0, 0, 0)
with new('Flower vase'): vase(0, 0, 0, CER, .18, .055, 7)
with new('Terracotta vase'): vase(0, 0, 0, g['terra'], .2)
with new('Basket'): basket(0, 0, 0)
with new('Pouf'): hb.cushion('Pouf', (.55, .55, .32), (0, 0, .18), VO, .7, cuts=8)
with new('Floor cushions'):
    hb.cushion('Mattress', (1.9, .85, .2), (0, 0, .11), VG, .3, cuts=10)
    for i, (x, m) in enumerate(((-.7, VR), (-.22, VC), (.26, VO), (.74, VB))): hb.cushion('Cushion', (.46, .42, .14), (x, .27, .42), m, 1.2, rot=(68, 0, 4 * (-1) ** i), cuts=8)
with new('Sheepskin'): hb.cushion('Sheepskin', (1.05, .7, .035), (0, 0, .022), VC, 1.6, cuts=10, wobble=.03)
with new('Blanket chest'): hb.box('Chest', (.95, .40, .42), (0, 0, .22), OAK, .008); hb.cushion('Pad', (.92, .38, .07), (0, 0, .46), VO, .4, cuts=6)
with new('Side table'): hb.tapered_leg('Leg', .025, .06, .46, (0, 0, 0), WAL); hb.cylinder('Top', .24, .03, (0, 0, .475), OAK, 48, bev=.006)
with new('Shoe bench'): bench(.9, .32, .45, 0, 0, 2)
with new('Hook rail'): hooks(-.5, .5, 0, 0, 5, (1, 2))
with new('Washing machine'):
    hb.box('Body', (.6, .58, .84), (0, 0, .43), hb.plain('Appliance cream', (.78, .74, .66), .3), .01); hb.cylinder('Ring', .19, .03, (0, -.305, .45), BRASS, 48, rot=(90, 0, 0), bev=.008); hb.cylinder('Glass', .155, .035, (0, -.308, .45), BLACK, 48, rot=(90, 0, 0)); hb.box('Top', (.62, .61, .03), (0, 0, .90), OAK, .003)
with new('Freestanding bath'):
    b = hb.lathe('Bath', [(.40, .58), (.415, .57), (.40, .5), (.34, .12), (.28, .03), (0, .03)], CER, 72, thick=.02, loc=(0, 0, .0)); b.scale = (2.0, .92, 1); hb.box('Feet', (.9, .34, .05), (0, 0, .025), WAL, .01)
    hb.tube('Tap', [V((0, .41, .0)), V((0, .41, .82)), V((0, .33, .9)), V((0, .20, .82))], .011, BRASS); hb.box('Board', (.22, .82, .02), (.35, 0, .59), OAKY, .005); hb.cushion('Towel', (.30, .20, .05), (.35, -.1, .625), VC, .5, cuts=5)
with new('Sideboard with record player'):
    hb.box('Sideboard', (1.36, .36, .46), (0, 0, .40), g['walx'], .006)
    for i in range(3): hb.box('Door', (.43, .015, .41), ((i - 1) * .447, -.187, .40), g['walx'], .004); HA.knob('Knob', ((i - 1) * .447 + .15, -.205, .48), g, .01)
    for sx in (-1, 1):
        for y in (.12, -.12): hb.tapered_leg('Leg', .018, .012, .17, (sx * .6, y, 0), WAL)
    hb.box('Player', (.42, .33, .09), (.28, 0, .68), OAK, .008); hb.cylinder('Platter', .14, .012, (.24, 0, .731), BLACK, 48); hb.cylinder('Label', .045, .003, (.24, 0, .739), VR, 24); hb.tube('Arm', [V((.44, .11, .75)), V((.42, -.01, .76)), V((.33, -.05, .745))], .005, BRASS, res=6)
with new('Fireplace'):
    for s in (-1, 1): hb.box('Leg', (.17, .11, 1.06), (s * .60, -.055, .53), OAKZ, .006); hb.box('Tiles', (.24, .02, 1.0), (s * .40, -.02, .52), g['zellige'])
    hb.box('Tiles top', (.56, .02, .28), (0, -.02, .88), g['zellige']); hb.box('Shelf', (1.46, .24, .055), (0, -.12, 1.09), OAK, .008); hb.box('Frieze', (1.37, .09, .10), (0, -.05, 1.01), OAK, .006)
    hb.box('Firebox', (.56, .02, .72), (0, -.012, .38), hb.plain('Soot', (.012, .01, .009), .9)); hb.box('Hearth', (1.36, .40, .03), (0, -.2, .015), hb.plain('Hearth tile', (.30, .10, .05), .5), .006)
    for i in range(4): hb.cylinder('Log', .035, .36, ((i - 1.5) * .04, -.10 - .03 * (i % 2), .075 + .055 * (i // 2)), hb.plain('Bark', (.10, .07, .04), .8), 12, rot=(0, 88, 12 * i - 20))
    fm = hb.glow('Fire', (1, .36, .06), 14)
    for i in range(5): hb.lathe('Flame', [(.002, .20 + .05 * (i % 3)), (.02, .11), (.03, .04), (.005, 0)], fm, 12, loc=((i - 2) * .06, -.11, .15))
for n, f, w, h, tv in (('Painting, wide florals', 'floral_wide.png', 1.5, .96, 0), ('Painting, florals on sage', 'floral_sage.png', .62, .86, 0), ('Painting, florals on clay', 'floral_clay.png', .60, .84, 0), ('Frame TV (art mode)', 'landscape.png', 1.05, .60, 1)):
    with new(n): art(n, f, w, h, 0, 0, -h / 2, WAL if tv else OAK)
with new('Easel TV (art mode)'):
    for s in (-1, 1): hb.box('Easel leg', (.035, .035, 1.75), (s * .33, .02, .86), WAL, .005, rot=(-6, s * -9, 0))
    hb.box('Easel leg', (.035, .035, 1.65), (0, .17, .8), WAL, .005, rot=(8, 0, 0)); hb.box('Ledge', (1.1, .08, .035), (0, -.05, .78), WAL, .005); art('Easel TV', 'landscape.png', 1.05, .60, 0, -.03, .83, OAK)
with new('Desk setup'):
    screen(.3, .16, 0, .62, 0)
    with at(-.55, 0, 0, 12): hb.box('Laptop', (.33, .23, .014), (0, 0, .007), hb.plain('Aluminium', (.45, .44, .42), .35, .8), .004); hb.box('Laptop screen', (.33, .008, .21), (0, .14, .11), BLACK, .003, rot=(-14, 0, 0))
    hb.box('Keyboard', (.40, .13, .02), (.3, -.13, .01), WAL, .005)
with new('Wine rack'):
    for i in range(6): hb.box('Rack', (.02, .28, 1.0), (-.5 + i * .2, 0, .5), WAL)
    for k in range(6): hb.box('Rack', (1.02, .28, .02), (0, 0, .01 + k * .2), WAL)
    for i in range(5):
        for k in range(5):
            if rng.random() < .75: hb.cylinder('Bottle', .038, .27, (-.4 + i * .2, -.01, .062 + k * .2), hb.plain('Bottle glass', (.02, .05, .02), .1), 16, rot=(90, 0, 0), bev=.01)
with new('Flatweave runner'): hb.box('Runner', (.7, 2.4, .01), (0, 0, .005), HA.rug_mat('Flatweave rug'), .003)
SKIP = {'Wall panelling 100 (sage)', 'Arched window wooden'}
allc = {**{k: v for k, v in LIBC.items() if k not in SKIP}, **G}
srgb = lambda c: ''.join('%02x' % round(255 * max(0, min(1, (12.92 * x if x <= .0031308 else 1.055 * x ** (1 / 2.4) - .055)))) for x in c[:3])
def colour(m):
    b = next((n for n in m.node_tree.nodes if n.type == 'BSDF_PRINCIPLED'), None)
    if not b: return (.8, .8, .8), .5, 0, 0, 0
    i = b.inputs['Base Color']; c = tuple(i.default_value)
    if i.links:
        n = i.links[0].from_node
        if n.type == 'MIX': c = tuple((p + q) / 2 for p, q in zip(n.inputs[6].default_value, n.inputs[7].default_value))
        elif n.type == 'VALTORGB': e = n.color_ramp.elements; c = tuple(sum(x.color[k] for x in e) / len(e) for k in range(4))
    return c[:3], b.inputs['Roughness'].default_value, b.inputs['Metallic'].default_value, b.inputs['Transmission Weight'].default_value, b.inputs['Emission Strength'].default_value
MATS = {}; META = {}
def export(name, col, target=9000):
    slug = re.sub(r'[^a-z0-9]+', '-', name.lower()).strip('-'); off = col.instance_offset.copy()
    if col.name not in SC.collection.children: SC.collection.children.link(col)
    for o in col.all_objects:
        for m in o.modifiers:
            if m.type == 'SUBSURF': m.levels = 1
            if m.type == 'BEVEL': m.segments = min(m.segments, 2)
        if o.type == 'CURVE': o.data.resolution_u = min(o.data.resolution_u, 6); o.data.bevel_resolution = 2
    bpy.context.view_layer.update(); dg = bpy.context.evaluated_depsgraph_get(); by = {}
    lights = [list(o.matrix_world.translation - off) for o in col.all_objects if o.type == 'LIGHT']
    for o in col.all_objects:
        if o.type not in ('MESH', 'CURVE') or o.hide_render: continue
        e = o.evaluated_get(dg); me = bpy.data.meshes.new_from_object(e, preserve_all_data_layers=True, depsgraph=dg); 
        if not me.polygons: continue
        # generated coords (rugs) before moving
        mats = [s.material for s in o.material_slots] or [None]; bb = [V(b) for b in o.bound_box]; lo, hi = V([min(b[k] for b in bb) for k in range(3)]), V([max(b[k] for b in bb) for k in range(3)])
        used = {min(p.material_index, len(mats) - 1) for p in me.polygons}; mw = o.matrix_world.copy(); mw.translation -= off
        keep = any(m and any(n.type == 'TEX_IMAGE' for n in m.node_tree.nodes) for m in mats)
        old = me.uv_layers.active.data if (keep and me.uv_layers) else None; olduv = [tuple(d.uv) for d in old] if old else None
        while me.uv_layers: me.uv_layers.remove(me.uv_layers[0])
        uv = me.uv_layers.new(name='UVMap').data; mn = mats[0].name if mats[0] else ''
        along = {'X': 0, 'Y': 1, 'Z': 2}.get((re.search(r'grain (\w)', mn) or [0, None])[1], max(range(3), key=lambda k: (hi - lo)[k]) if 'oak' in mn.lower() or 'stained' in mn else 0); rug = 'Flatweave' in mn; j = (hash(o.name) % 97) / 97
        for p in me.polygons:
            ax = max(range(3), key=lambda k: abs(p.normal[k]))
            for li in p.loop_indices:
                c = me.vertices[me.loops[li].vertex_index].co
                if olduv: uv[li].uv = olduv[li]
                elif rug: uv[li].uv = ((c.x - lo.x) / max(1e-6, hi.x - lo.x), (c.y - lo.y) / max(1e-6, hi.y - lo.y))
                else:
                    r = [k for k in range(3) if k != ax]; u_ = along if along in r else r[0]; v_ = next(k for k in r if k != u_); uv[li].uv = (c[u_] + j, c[v_] + j * 3)
        me.transform(mw)
        if mw.determinant() < 0: me.flip_normals()
        for mi in used:
            m = mats[mi]; nm = re.sub(r'\.\d{3}$', '', m.name) if m else 'Default'
            q = me
            if len(used) > 1:
                q = me.copy(); bm = bmesh.new(); bm.from_mesh(q); bmesh.ops.delete(bm, geom=[f for f in bm.faces if min(f.material_index, len(mats) - 1) != mi], context='FACES'); bm.to_mesh(q); bm.free()
            by.setdefault(nm, []).append(q)
            if m and nm not in MATS:
                c, r, mt, tr, em = colour(m); im = next((n.image for n in m.node_tree.nodes if n.type == 'TEX_IMAGE' and n.image), None)
                MATS[nm] = dict(c=srgb(c), r=round(r, 2), m=round(mt, 2), t=round(tr, 2), e=round(em, 2), img=None)
                if im:
                    fn = re.sub(r'[^a-z0-9]+', '-', nm.lower()).strip('-') + '.png'; im2 = im.copy(); s = min(1, 1024 / max(im2.size)); im2.scale(int(im2.size[0] * s), int(im2.size[1] * s)); im2.filepath_raw = os.path.join(OUT, fn); im2.file_format = 'PNG'; im2.save(); MATS[nm]['img'] = fn
                    mp = next((n for n in m.node_tree.nodes if n.type == 'MAPPING'), None); MATS[nm]['uv'] = list(mp.inputs['Scale'].default_value)[:2] if mp else [1, 1]
    tris = {n: sum(sum(len(p.vertices) - 2 for p in q.polygons) for q in ms) for n, ms in by.items()}; tot = sum(tris.values()); objs = []
    tmp = bpy.data.scenes.new('x'); bpy.context.window.scene = tmp; P = []
    for n, ms in by.items():
        os_ = []
        for q in ms:
            q.materials.clear(); m = bpy.data.materials.get('X ' + n) or bpy.data.materials.new('X ' + n); q.materials.append(m)
            for p in q.polygons: p.material_index = 0
            o = bpy.data.objects.new(n, q); tmp.collection.objects.link(o); os_.append(o)
        bpy.ops.object.select_all(action='DESELECT'); [o.select_set(True) for o in os_]; bpy.context.view_layer.objects.active = os_[0]
        if len(os_) > 1: bpy.ops.object.join()
        o = os_[0]; o.name = n
        if tot > target and tris[n] > 400:
            d = o.modifiers.new('d', 'DECIMATE'); d.ratio = max(.04, target / tot); bpy.ops.object.modifier_apply(modifier='d')
        P += [v.co.copy() for v in o.data.vertices]; objs.append(o)
    lo, hi = [min(p[k] for p in P) for k in range(3)], [max(p[k] for p in P) for k in range(3)]
    bpy.ops.object.select_all(action='SELECT')
    bpy.ops.export_scene.gltf(filepath=os.path.join(OUT, slug + '.glb'), use_active_scene=True, export_yup=True, export_apply=False, export_animations=False, export_image_format='NONE', export_materials='EXPORT', export_skins=False, export_morph=False)
    n_ = sum(sum(len(p.vertices) - 2 for p in o.data.polygons) for o in objs)
    META[slug] = dict(name=name, min=[round(lo[0], 3), round(lo[2], 3), round(-hi[1], 3)], max=[round(hi[0], 3), round(hi[2], 3), round(-lo[1], 3)], lights=[[round(l[0], 3), round(l[2], 3), round(-l[1], 3)] for l in lights], tris=n_)
    bpy.context.window.scene = SC; bpy.data.scenes.remove(tmp); SC.collection.children.unlink(col); print('ASSET', slug, tot, '->', n_)
for n, c in allc.items(): export(n, c, 16000 if 'bed' in n.lower() or 'sofa' in n.lower() or 'sectional' in n.lower() else 7000)
json.dump(dict(assets=META, materials=MATS), open(os.path.join(OUT, 'assets.json'), 'w'), indent=0)
print('DONE', len(META), sum(m['tris'] for m in META.values()))
