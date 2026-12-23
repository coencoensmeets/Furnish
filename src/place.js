/** Finds a real place for a piece in a room: against a wall, in a nook, on the floor, on a table. No browser needed, so the chat tools use it too. */
import { inPoly } from './house.js'; import * as I from './items.js'; import { BUILTINS } from './builtins.js'; import { sides } from './bath.js'; import { walker, COMFORT, TIGHT } from './walk.js';
/** height of the usable top, where that is not simply the highest point */
export const TOPS = { 'sideboard-with-record-player': .635, 'round-walnut-coffee-table-90': .425, 'round-oak-dining-table-120': .765, 'side-table': .49, 'desk-for-two-200': .755, 'blanket-chest': .5, 'dog-crate-side-table-boxer': .79 };
const SOFT = ['rug', 'top', 'ceil'], cm = v => Math.round(v * 100), rad = d => d * Math.PI / 180;
export const areaOf = P => Math.abs(P.reduce((a, p, i) => { const q = P[(i + 1) % P.length]; return a + p[0] * q[1] - q[0] * p[1]; }, 0) / 2);
export const sizeOf = it => { const b = I.bounds(it); return it.b ? [cm(it.w), cm(it.d), cm(it.hh)] : [0, 2, 1].map(k => cm(b.max[k] - b.min[k])); };
export const itemsIn = (house, items, R) => items.filter(i => i.f === R.i && house.roomAt(i.x + Math.sin(rad(i.r)) * .06, i.y - Math.cos(rad(i.r)) * .06, R.i) === R);
const at = (e, s, h) => [e.b[0] + e.t[0] * s + e.n[0] * h, e.b[1] + e.t[1] * s + e.n[1] * h];
/** alcoves: a short wall with walls on both sides, opening into a wider room */
export function nooks(R) {
  const P = R.r.poly, out = (x, y) => !inPoly(x, y, P), L = [];
  for (const e of R.edges) { if (e.L < .55 || e.L > 2.4) continue; let d = 0; const shut = h => out(...at(e, -.17, h)) && out(...at(e, e.L + .17, h)); if (!shut(.12) || !shut(.3)) continue; while (d < 4 && shut(d + .05) && !out(...at(e, e.L / 2, d + .05))) d += .05; if (d < .3 || d > 2.2 || out(...at(e, e.L / 2, d + .3))) continue; L.push({ e, w: e.L, d }); }
  return L;
}
export function rules(house, items, R, it) {
  const P = R.r.poly, A = areaOf(P), wc = /Toilet/.test(R.r.label || ''), kd = wc ? .15 : A < 3 ? .35 : .6, keep = R.edges.flatMap(e => e.gaps.filter(g => g.y0 === 0).map(g => [at(e, g.x0, -.05), at(e, g.x1, -.05), at(e, g.x1, kd), at(e, g.x0, kd)]));
  const others = items.filter(o => o.id !== it.id && o.f === R.i && !SOFT.includes(I.placeOf(o))).map(o => { const b = I.bounds(o), h = o.h || 0; return { o, c: I.corners(o, .035), a: h + b.min[1] + .03, z: h + b.max[1] - .03 }; });
  const windows = R.edges.flatMap(e => e.gaps.map(g => ({ y0: g.y0, p: [.15, .5, .85].map(k => at(e, g.x0 + (g.x1 - g.x0) * k, .02)) })));
  return {
    inside(c) { const q = I.corners(c, .03); return q.every((p, i) => { const n = q[(i + 1) % 4]; return [0, .25, .5, .75].every(t => inPoly(p[0] + (n[0] - p[0]) * t, p[1] + (n[1] - p[1]) * t, P)); }) && !P.some(p => inPoly(p[0], p[1], I.corners(c, .035))); },
    door: c => keep.some(k => I.overlap(k, I.corners(c, .03))), glass: c => { const q = I.corners(c, -.03), t = I.bounds(c).max[1] + (c.h || 0); return windows.some(w => t > w.y0 + .02 && w.p.some(p => inPoly(p[0], p[1], q))); },
    hits(c) { const b = I.bounds(c), h = c.h || 0, a = h + b.min[1] + .03, z = h + b.max[1] - .03, q = I.corners(c, .035); return others.filter(o => Math.min(z, o.z) > Math.max(a, o.a) && I.overlap(q, o.c)).map(o => o.o); },
    front(c, f = .45) { const r = rad(c.r), b = I.bounds(c), q = I.corners(c, .05).map((p, i) => i > 1 ? [p[0] + Math.sin(r) * f, p[1] - Math.cos(r) * f] : p); return b.max[1] < .3 || (inPoly((q[2][0] + q[3][0]) / 2, (q[2][1] + q[3][1]) / 2, P) && !others.some(o => o.a < 1.2 && o.o.id !== c.id && I.overlap(q, o.c))); },
  };
}
/** free distance between two pieces, seen from above, in metres */
export function gapBetween(a, b) { const A = I.corners(a), B = I.corners(b); if (I.overlap(A, B)) return 0; let m = 1e9; for (const [P, Q] of [[A, B], [B, A]]) for (const p of P) for (let i = 0; i < 4; i++) { const u = Q[i], v = Q[(i + 1) % 4], x = v[0] - u[0], y = v[1] - u[1], t = Math.max(0, Math.min(1, ((p[0] - u[0]) * x + (p[1] - u[1]) * y) / (x * x + y * y || 1))); m = Math.min(m, Math.hypot(p[0] - u[0] - x * t, p[1] - u[1] - y * t)); } return m; }
/** says how near it really is */
const nearby = (c, n) => { if (!n) return ''; const g = gapBetween(c, n); return g < .5 ? `, next to the ${I.nameOf(n)}` : `, ${cm(g)} cm away from the ${I.nameOf(n)}${g > 1.2 ? ' (NOT next to it: there was no free place closer)' : ''}`; };
/** what stands on a piece, and how to take it along */
export const onTop = (items, it) => { const q = I.corners(it, -.02), h = (it.h || 0) + (TOPS[it.a] ?? I.bounds(it).max[1]); return items.filter(o => o !== it && o.f === it.f && I.placeOf(o) === 'top' && Math.abs((o.h || 0) - h) < .12 && inPoly(o.x, o.y, q)); };
export const carry = (from, to, L) => { const d = rad(from.r - to.r), c = Math.cos(d), s = Math.sin(d); return L.map(o => { const x = o.x - from.x, y = o.y - from.y; return { ...o, x: +(to.x + x * c - y * s).toFixed(3), y: +(to.y + x * s + y * c).toFixed(3), r: +(o.r + to.r - from.r).toFixed(3) }; }); };
const list = (max, min, step = .05) => { const L = []; for (let v = max; v > min + .001; v -= step) L.push(+v.toFixed(3)); L.push(min); return L; };
/**
 * it: the piece ({a} or {b, w?, d?, hh?, opts?}); o.where: any | nook | corner | wall | centre; o.near: item; o.at: [x, y]; o.fixed: never shrink; o.over: corners of the spot it has to stand on.
 * Gives { it, note } or { error }.
 */
export function place(house, items, it, R, o = {}) {
  const B = it.b && BUILTINS[it.b]; let r = put(house, items, it, R, o); if (!r.error || !B || o.fixed || it.w || it.d || it.hh || I.placeOf(it) !== 'floor') return r;
  for (const k of [.8, .65, .5]) { const s = put(house, items, { ...it, w: +(B.w[0] * k).toFixed(2), d: +(B.d[0] * k).toFixed(2), hh: +(B.h[0] * k).toFixed(2) }, R, o); if (!s.error) return { ...s, note: s.note + ', in a smaller size' }; } return r;       // a plant can simply be a younger one
}
function put(house, items, it, R, o = {}) {
  const H = house.floors[R.i].H, B = it.b && BUILTINS[it.b], P = I.placeOf(it), base = { h: 0, r: 0, ...it, f: R.i }, _ = B && ['w', 'd', 'h'].forEach(k => { const f = k === 'h' ? 'hh' : k; base[f] = Math.max(B[k][1], Math.min(B[k][2], base[f] ?? B[k][0], k === 'h' ? H - .03 : 99)); base.seed ??= 7; }), rule = rules(house, items, R, base), solid = (x, y) => !inPoly(x, y, R.r.poly), poly = R.r.poly, mid = [0, 1].map(k => (Math.min(...poly.map(p => p[k])) + Math.max(...poly.map(p => p[k]))) / 2), goal = o.at || (o.near && [o.near.x, o.near.y]);
  const W = walker(R, items.filter(i => i.id !== base.id && itemsIn(house, [i], R).length)), loose = o.tight || B?.group === 'bath', NARROW = '; it leaves little room to walk past', noWay = n => ({ error: `${n} fits in this room, but it would leave no room to walk or block another piece. Offer something smaller, another room, or moving a piece. Only if the user wants it anyway: tight = true` }); let left = 2500; const fine = c => W.ok(c, TIGHT), ok = (c, r) => left-- > 0 && W.ok(c, r);
  const done = (c, note) => { for (const k of ['x', 'y', 'r', 'h']) c[k] = +(c[k] || 0).toFixed(3); return { it: c, note }; };
  if (P === 'ceil') { const p = goal || mid; return inPoly(p[0], p[1], poly) ? done({ ...base, x: p[0], y: p[1], h: H - .012 }, o.near ? `above the ${I.nameOf(o.near)}` : 'in the middle of the ceiling') : { error: 'That point is outside the room' }; }
  if (P === 'top') { if (!o.near) return { error: 'This stands on furniture. Give near_item: the id of a table, chest or sideboard' }; const n = o.near, b = I.bounds(n); return done({ ...base, x: n.x, y: n.y, r: n.r, h: (n.h || 0) + (TOPS[n.a] ?? b.max[1]) }, `on the ${I.nameOf(n)}`); }
  const wallish = P === 'back' || P === 'wall'; let nk = null; if (o.where === 'nook') { nk = nooks(R); if (!nk.length) return { error: 'This room has no nook' }; }
  if (!wallish) { // open floor
    let best = null, squeezed = null, narrow = 0; const p0 = goal || mid, rs = o.r != null ? [o.r] : P === 'rug' ? [0, 90] : [0];
    for (const w of P === 'rug' || o.tight ? [0] : [COMFORT, TIGHT]) { if (best) break; narrow = w === TIGHT; for (let k = 0; k < 900; k++) { const q = .055 * Math.sqrt(k) * 2, a = k * 2.4, x = p0[0] + q * Math.cos(a), y = p0[1] + q * Math.sin(a); for (const r of rs) { const c = { ...base, x, y, r, h: P === 'rug' ? .013 : 0 }; if (!rule.inside(c) || (o.over && !I.overlap(I.corners(c), o.over))) continue; if (P !== 'rug' && (rule.door(c) || rule.hits(c).length)) continue; let v = -q; if (o.where === 'corner') v = -Math.min(...poly.map(m => Math.hypot(m[0] - x, m[1] - y))); if (best && v <= best.v) continue; if (w && !ok(c, w)) { if (!squeezed || v > squeezed.v) squeezed = { v, c }; continue; } best = { v, c }; } if (best && o.where !== 'corner') break; } }
    if (!best && squeezed) { if (!loose) return noWay(I.nameOf(base)); best = squeezed; narrow = 1; }
    if (best && o.tight && P !== 'rug') narrow = !W.ok(best.c, TIGHT);
    return best ? done(best.c, 'on open floor' + nearby(best.c, o.near) + (narrow ? NARROW : '')) : { error: `No free floor for ${I.nameOf(base)} (${sizeOf(base).slice(0, 2).join(' × ')} cm) in this room` };
  }
  const top0 = it.hh ?? B?.h[0], hh = B ? Math.max(B.h[1], Math.min(B.h[2], top0, H - .03)) : 0; if (B && B.h[1] > H - .02) return { error: `The ceiling is too low here for ${B.name}` };
  const lim = (v, k) => Math.max(B[k][1], Math.min(B[k][2], v));
  let squeezed = null; const search = (R0, ignore) => { let skip = 1e9; // largest size that fits, best spot for it
    const edges = nk ? nk.map(n => n.e) : R.edges, widest = Math.max(...edges.map(e => e.L)), sizes = !B ? [[0, 0]] : (o.fixed ? [[lim(it.w ?? B.w[0], 'w'), lim(it.d ?? B.d[0], 'd')]] : list(lim(it.w ?? (nk ? widest - .006 : B.w[0]), 'w'), B.w[1], .03).flatMap(w => list(lim(it.d ?? (nk ? Math.max(B.d[0], Math.min(B.d[2], nk[0].d)) : B.d[0]), 'd'), B.d[1], .04).map(d => [w, d])).sort((a, b) => b[0] * b[1] - a[0] * a[1]));
    for (const [w, d] of sizes) { if (w * d > skip) continue; const all = []; const c0 = B ? { ...base, w, d, hh, seed: it.seed ?? 7 } : base, b = I.bounds(c0), W = b.max[0] - b.min[0], top = b.max[1];
      for (const e of edges) { if (e.L < W + .004) continue; const lo = -b.min[0] + .003, hi = e.L - b.max[0] - .003, n = Math.max(1, Math.ceil((hi - lo) / .04)); for (let k = 0; k <= n; k++) { const s = lo + (hi - lo) * k / n, h = P === 'wall' ? (o.h ?? it.h ?? 0) || Math.min(1.55, H - top - .05) : 0; if (e.gaps.some(g => g.y0 < h + top - .02 && g.y1 > h + b.min[1] && g.x0 < s + b.max[0] && g.x1 > s + b.min[0])) continue;
        const [x, y] = at(e, s, -b.min[2] + .012), c = { ...c0, x, y, h, r: e.ry * 180 / Math.PI }; if (P === 'back' && (!rule.inside(c) || rule.door(c))) continue; if (o.over && !I.overlap(I.corners(c), o.over)) continue; if (B && rule.glass(c)) continue; if (!ignore && rule.hits(c).length) continue;
        const q = B?.auto ? sides(c, solid) : null; if (q && (!q.clear || (nk && q.layout !== 'niche'))) continue; const side = Math.min(s + b.min[0], e.L - s - b.max[0]); let v = o.where === 'corner' ? -side * 3 : (B?.auto ? -side * 2 : -Math.abs(s - e.L / 2) * .25 + Math.min(e.L, 4) * .15); if (q) { v += { niche: 1.5, left: .8, right: .8, back: 0 }[q.layout]; if (R0.auto !== false) c.opts = { ...c.opts, layout: q.layout }; } if (P === 'back' && !rule.front(c)) v -= 1.2; if (goal) v -= Math.hypot(x - goal[0], y - goal[1]) * 1.5; all.push({ v, c, side }); } }
      if (!all.length) continue; all.sort((a, b) => b.v - a.v); if (ignore || P !== 'back') return all[0]; if (o.tight) return { ...all[0], narrow: !fine(all[0].c) }; for (const r of [COMFORT, TIGHT]) { const q = all.find(q => ok(q.c, r)); if (q) return { ...q, narrow: r === TIGHT }; } squeezed ||= all[0]; if (loose) break; skip = w * d * .92; }
    return null; };
  let hit = search({}); if (!hit && squeezed) { if (!loose) return noWay(I.nameOf(base)); hit = { ...squeezed, narrow: true }; } if (hit) { const c = hit.c, tight = P === 'back' && !rule.front(c); return done(c, (nk ? 'in the nook' : hit.side < .05 ? 'in a corner against the wall' : 'against the wall') + nearby(c, o.near) + (hit.narrow ? NARROW : tight ? '; little space in front of it' : '')); }
  const name = I.nameOf(base), free = search({}, true); if (free) { const w = rule.hits(free.c); return { error: `${name} would fit${nk ? ' in the nook' : ''} (${sizeOf(free.c).slice(0, 2).join(' × ')} cm), but this is in the way: ${w.map(i => `${I.nameOf(i)} (id ${i.id})`).join(', ')}. Ask before removing or moving it` }; }
  return { error: `${name} does not fit${nk ? ` in the nook (${nk.map(n => `${cm(n.w)} × ${cm(n.d)} cm`).join(', ')})` : ' against any wall of this room'}. ${B ? `Its smallest size is ${cm(B.w[1])} × ${cm(B.d[1])} cm` : `It is ${sizeOf(base).slice(0, 2).join(' × ')} cm`}` };
}
