"""plan.json from the Funda pipeline -> <slug>.json for the site.   house_json.py <house folder> <out.json> [report text]"""
import json, re, sys
from pathlib import Path
import numpy as np
from shapely.geometry import Polygon
EN = [(r'woonkamer|living|zitkamer', 'Living room'), (r'eetkamer|dining', 'Dining room'), (r'keuken|kitchen', 'Kitchen'), (r'slaapkamer|bedroom|master', 'Bedroom'), (r'badkamer|bathroom|douche', 'Bathroom'), (r'toilet|\bwc\b', 'Toilet'), (r'bijkeuken|utility', 'Utility room'), (r'was(ruimte|kamer|hok)|laundry', 'Laundry'), (r'overloop|landing', 'Landing'), (r'entree|entrance|portaal', 'Entrance'),
      (r'\bhal\b|gang|hall|corridor', 'Hall'), (r'studeer|werkkamer|kantoor|study|office', 'Study'), (r'zolder|attic|vliering', 'Attic'), (r'kelder|cellar|basement', 'Cellar'), (r'berging|storage|schuur|shed', 'Storage'), (r'garage|carport', 'Garage'), (r'balkon|balcony', 'Balcony'), (r'terras|tuin|terrace|patio', 'Terrace'), (r'kast|closet|inloop', 'Closet'), (r'serre|conservatory', 'Conservatory'), (r'techni|cv\b|meterkast', 'Technical'), (r'trap|stairs', 'Stairs'), (r'hobby|speel', 'Hobby room'), (r'kamer|room', 'Room')]
LV = {-1: 'Cellar', 0: 'Ground', 1: 'First', 2: 'Second', 3: 'Third'}
def label(n):
    n = n.lower(); hit = [e for rx, e in EN if re.search(rx, n)]
    if 'Utility room' in hit and 'Kitchen' in hit and not re.search(r'(^|[^j])keuken', n.replace('bijkeuken', '')): hit.remove('Kitchen')
    if len(hit) > 1 and 'Room' in hit: hit.remove('Room')
    return ' + '.join(dict.fromkeys(hit[:2])) or 'Small room'
r3 = lambda q: [[round(float(x), 3), round(float(y), 3)] for x, y in q]
def rooms(f, ops):
    o = np.array(f['offset']); out = []
    for r in f['rooms']:
        p = Polygon(np.array(r['polys'][0]['outer']) + o).simplify(.012).buffer(-.02, join_style=2)
        if p.geom_type != 'Polygon': p = max(p.geoms, key=lambda g: g.area) if not p.is_empty else p
        if p.is_empty or p.area < .4: continue
        c = np.array(p.exterior.coords)[:-1]
        if not p.exterior.is_ccw: c = c[::-1]
        edges = []
        for a, b in zip(c, np.roll(c, -1, 0)):
            e = b - a; L = np.hypot(*e)
            if L < .02: continue
            t = e / L; n = np.array([-t[1], t[0]]); cuts = []
            for i, k in enumerate(ops):
                q = np.array(k['quad']); w = q[2] - q[1]; w = w / (np.hypot(*w) or 1)
                if abs(w @ t) < .93: continue
                s = (q - a) @ t; h = np.abs((q - a) @ n); near = np.argsort(h)[:2]
                if h[near].max() > .22: continue
                lo, hi = max(0, s[near].min()), min(L, s[near].max())
                if hi - lo > .1: cuts.append([round(float(lo), 3), round(float(hi), 3), i])
            edges.append(dict(a=r3([a])[0], b=r3([b])[0], cuts=sorted(cuts)))
        out.append(dict(name=r['name'], label=label(r['name']), area=round(p.area, 2), poly=r3(c), edges=edges))
    return out
def guess_toilet(F):
    """plans often draw the toilet without naming it: the one small unnamed room off the hall, when the house has no other"""
    if any('Toilet' in r['label'] for f in F for r in f['rooms']): return
    hit = []
    for f in F:
        hall = {c[2] for r in f['rooms'] if re.search('Hall|Entrance|Landing', r['label']) for e in r['edges'] for c in e['cuts']}
        hit += [r for r in f['rooms'] if r['label'] == 'Small room' and .75 <= r['area'] <= 2.2 and hall & {c[2] for e in r['edges'] for c in e['cuts']}]
    if len(hit) == 1: hit[0]['label'] = 'Toilet'
def convert(d, out, report=None):
    P = json.load(open(d / 'plan.json')); F = []; seen = {}
    for p in P['floors']:
        o = np.array(p['offset']); S = lambda q: r3(np.array(q) + o); ops = []
        for k in p['openings']:
            q = np.array(k['quad']) + o; w = float(np.hypot(*(q[2] - q[1]))); e = dict(kind=k['kind'], outside=k['outside'], quad=r3(q))
            if k['kind'] == 'opening' and w >= .62: e['y0'] = 0          # an open passage between two rooms
            ops.append(e)
        lb = 'Attic' if p['roof'] else 'Shed' if p['name'].startswith('Bijgebouw') else LV.get(p['level'], f"Floor {p['level']}"); seen[lb] = seen.get(lb, 0) + 1
        F.append(dict(name=p['name'], label=lb + (f' {seen[lb]}' if seen[lb] > 1 else ''), level=p['level'], height=max(p['height'], 2.1), roof=p['roof'], footprint=S(p['footprint']['outer']), walls=[dict(outer=S(w['outer']), holes=[S(h) for h in w['holes']]) for w in p['walls']], openings=ops, rooms=rooms(p, ops)))
    guess_toilet(F)
    t = re.sub(r'^(huis|appartement|house|apartment)-', '', P['title']); lab = ' '.join(w if w[0].isdigit() else w.capitalize() for w in t.split('-'))
    json.dump(dict(title=P['title'], label=lab, link=P['link'], auto=True, report=report, floors=F), open(out, 'w'), separators=(',', ':'))
if __name__ == '__main__': convert(Path(sys.argv[1]), Path(sys.argv[2]), sys.argv[3] if len(sys.argv) > 3 else None)
