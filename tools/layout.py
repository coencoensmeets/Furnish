"""The decorated Blender house → starting design + stairs for the site. usage: layout.py inst.json house.json"""
import json, sys, re, math
I = json.load(open(sys.argv[1])); H = json.load(open(sys.argv[2])); A = json.load(open('public/assets/assets.json'))['assets']; slug = lambda n: re.sub(r'[^a-z0-9]+', '-', n.lower()).strip('-')
FL = {f['name']: i for i, f in enumerate(H['floors'])}; LV = [-2.35, 0, 2.85, 5.7]; items = []
def add(f, a, x, y, h=0, r=0, s=None, c=None): items.append({k: v for k, v in dict(a=a, f=f, x=round(x, 3), y=round(y, 3), h=round(h, 3), r=round(r, 1), s=s, c=c).items() if v is not None}); assert a in A, a
def built(f, b, x, y, r, w, h, d, **k): items.append(dict(b=b, f=f, x=round(x, 3), y=round(y, 3), h=0, r=r, w=w, d=d, seed=len(items) * 7 + 3, **{'hh': h}, **k))
for n, col, x, y, z, r, s in I:
    if col.endswith('doors and windows') or re.match(r'Kitchen|Built-in|Wall panelling', n): continue
    if n == 'Oak bookcase 100' and 'Snug' in col: continue
    f = next(i for k, i in FL.items() if col.startswith(k)); add(f, slug(n), x, y, z - LV[f], r, None if all(abs(k - 1) < .01 for k in s) else [s[0], s[2], s[1]])
K, B, E, Z = 0, 1, 2, 3
for t in [(B, 'fireplace', 5.775, -14.375, 0, 90), (B, 'frame-tv-art-mode', 5.775, -14.375, 1.68, 90), (B, 'sideboard-with-record-player', 9.245, -11.68, 0, -90), (B, 'painting-florals-on-clay', 9.435, -11.68, 1.67, -90), (B, 'table-lamp', 9.245, -11.25, .635, 0), (B, 'painting-wide-florals', 6.92, -10.295, 1.75, 10.4), (B, 'table-lamp', 8.95, -16.24, .79, 0), (B, 'flower-vase', 7.45, -12.65, .425, 0), (B, 'side-table', 7.35, -15.75, 0, 0), (B, 'terracotta-vase', 7.35, -15.75, .49, 0), (B, 'sheepskin', 6.95, -14.45, .01, 14), (B, 'flower-vase', 7.75, -8.35, .765, 0), (B, 'washing-machine', 7.085, -2.70, 0, -90), (B, 'hook-rail', 10.1, -9.73, 1.7, 10), (B, 'flatweave-runner', 6.65, -5.72, .013, 90),
    (E, 'painting-wide-florals', 10.775, -15.0, 1.65, -90), (E, 'blanket-chest', 8.17, -16.31, 0, 187), (E, 'table-lamp', 8.17, -16.31, .5, 0), (E, 'easel-tv-art-mode', 9.1, -7.45, 0, -90), (E, 'painting-florals-on-sage', 5.275, -7.45, 1.7, 90), (E, 'pouf', 8.25, -6.35, 0, 0), (E, 'table-lamp', 7.25, -7.4, .425, 0), (E, 'desk-setup', 5.68, -3.95, .755, 90), (E, 'table-lamp', 5.55, -2.98, .755, 0), (E, 'painting-florals-on-clay', 9.475, -3.45, 1.68, -90), (E, 'freestanding-bath', 7.18, -10.62, 0, 8.2), (E, 'basket', 8.02, -12.15, 0, 9), (E, 'painting-florals-on-sage', 10.775, -11.9, 1.72, -90), (E, 'flatweave-runner', 9.05, -11.75, .013, 0),
    (Z, 'floor-cushions', 8.0, -12.0, 0, 8), (Z, 'pouf', 7.0, -14.7, 0, 0), (Z, 'pouf', 8.9, -14.7, 0, 20), (Z, 'basket', 10.4, -15.8, 0, 90), (Z, 'basket', 10.4, -15.35, 0, 90), (K, 'wine-rack', 8.0, -13.45, 0, 6), (K, 'flatweave-rug-200x300', 7.9, -15.2, .013, 0)]: add(*t)
add(E, 'flatweave-rug-200x300', 7.0, -3.7, .013, 90, [.8, 1, .8])
built(B, 'kitchen', 5.445, -8.235, 90, 3.68, 2.2, .62, opts=dict(shelf=False)); built(B, 'tall', 8.72, -6.345, 0, 1.26, 2.4, .62)
built(B, 'dropzone', 9.66, -15.86, 90, .95, 2.05, .28); built(B, 'kitchen', 7.40, -4.06, -90, 1.94, 1.5, .6, opts=dict(hob=False, arch=False, shelf=False)); built(B, 'dropzone', 5.43, -2.72, 90, 1.1, 2.1, .36)
built(B, 'kitchen', 9.32, -3.95, -90, 1.9, 2.2, .6, opts=dict(hob=False, sink=False, arch=False)); built(B, 'tall', 8.3, -2.12, 1.5, 1.24, 2.3, .6, opts=dict(nook=False))
built(E, 'wardrobe', 6.83, -13.62, 6.8, 2.46, 2.55, .6); built(E, 'library', 6.6, -5.41, 0, 2.5, 2.45, .38); built(E, 'wardrobe', 6.68, -1.985, 0, 1.25, 2.45, .6)
built(K, 'library', 5.52, -15.3, 90, 3.2, 2.0, .34, opts=dict(base=False))
S, C, P, T = '#8e9a7b', '#ede3d0', 'planks', 'square'; OAK, TER = '#c08a5a', '#b5603a'
def rm(style=None, fin=('lime', C), floor=(P, OAK), color=S, w=None):
    d = dict(panel=dict(style=style or 'none', color=color), fin=dict(kind=fin[0], color=fin[1]), floor=dict(kind=floor[0], color=floor[1])); 
    if w: d['w'] = w
    return d
rooms = {'0:0': rm(floor=('square', '#a59a86')), '1:0': rm('bead', floor=(T, TER)), '1:1': rm(), '1:2': rm('frames', floor=(T, TER)), '1:3': rm('frames', ('floral', '#ffffff'), (T, TER), '#c98466'), '1:4': rm(), '1:5': rm('frames'), '1:6': rm('frames'), '1:7': rm('frames', floor=(T, TER)),
    '2:0': rm(), '2:1': rm(), '2:2': rm('frames'), '2:3': rm(floor=(T, TER)), '2:4': rm(), '2:5': rm('frames'), '3:0': rm()}
json.dump(dict(v=1, house='klimmenderstraat-104', rooms=rooms, items=[dict(id=i + 1, **t) for i, t in enumerate(items)]), open('public/houses/klimmenderstraat-104.style.json', 'w'), separators=(',', ':'))
EN = [['Pantry cellar'], ['Utility room', 'Workshop', 'Hall', 'Toilet', 'Kitchen', 'Stairs', 'Living room', 'Entrance'], ['Study', 'Snug', 'Landing', 'Bathroom', 'Attic stairs', 'Main bedroom'], ['Loft']]
for f, e, l in zip(H['floors'], EN, ('Cellar', 'Ground', 'First', 'Attic')):
    f['label'] = l
    for r, n in zip(f['rooms'], e): r['label'] = n
H['label'] = 'Klimmenderstraat 104'
H['floors'][1]['stairs'] = [dict(x=10.265, y=-12.93, n=13, run=.155, rise=2.85 / 13, w=.80, r=0, runner=True)]; H['floors'][0]['stairs'] = [dict(x=10.5, y=-13.83, n=6, run=.2, rise=.21, w=.68, r=0)]; H['floors'][2]['stairs'] = [dict(x=8.18, y=-12.93, n=6, run=.15, rise=.215, w=.62, r=96, runner=True)]
H['floors'][2]['holes'] = {'2': [[9.84, -12.93], [10.70, -12.93], [10.70, -10.92], [9.84, -10.92]]}; H['floors'][2]['rail'] = [dict(x=9.805, y0=-12.93, y1=-10.86)]
json.dump(H, open(sys.argv[2], 'w'), separators=(',', ':')); print(len(items), 'items')
