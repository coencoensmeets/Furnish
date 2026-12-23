/** Can you still walk through the room? Every door must stay reachable from every other door, and every piece must be usable. Widths are given as a radius: .36 is a path of about 70 cm. */
import * as I from './items.js'; import { inPoly } from './house.js';
const SOFT = ['rug', 'top', 'ceil'];
const WIDE = /^(wardrobe|library|tall|kitchen|linen|laundry|media|oak-bookcase)/, SMALL = /chair|stool|pouf|basket|fig$|dining-table/;
export const COMFORT = .36, TIGHT = .3;
/** does it stand in the way? A lamp or shelf on the wall does not */
export const blocks = it => { const p = I.placeOf(it), b = I.bounds(it); return !SOFT.includes(p) && !/^interior-door/.test(it.a || '') && !(p === 'wall' && (b.max[2] - b.min[2] < .3 || (it.h || 0) + b.min[1] > 1.2)); };
export function walker(R, items = [], G = .06) {
  const P = R.r.poly, x0 = Math.min(...P.map(p => p[0])), y0 = Math.min(...P.map(p => p[1])), nx = Math.ceil((Math.max(...P.map(p => p[0])) - x0) / G) + 1, ny = Math.ceil((Math.max(...P.map(p => p[1])) - y0) / G) + 1, N = nx * ny;
  let F = new Float32Array(N); const list = [], cache = new Map(), base = new Map();
  for (let j = 0; j < ny; j++) for (let i = 0; i < nx; i++) { const x = x0 + i * G, y = y0 + j * G; if (!inPoly(x, y, P)) continue; let d = 9; for (let k = 0; k < P.length; k++) { const a = P[k], b = P[(k + 1) % P.length], ux = b[0] - a[0], uy = b[1] - a[1], t = Math.max(0, Math.min(1, ((x - a[0]) * ux + (y - a[1]) * uy) / (ux * ux + uy * uy || 1))); d = Math.min(d, Math.hypot(x - a[0] - ux * t, y - a[1] - uy * t)); } F[j * nx + i] = d; }
  const doors = R.edges.flatMap(e => e.gaps.filter(g => g.y0 === 0).map(g => ({ e, g }))), cell = (x, y) => { const i = Math.round((x - x0) / G), j = Math.round((y - y0) / G); return i < 0 || j < 0 || i >= nx || j >= ny ? -1 : j * nx + i; };
  /** the same field with one more piece in it */
  const plus = (F, it, m = 0) => { const c = I.corners(it, -m), q = new Float32Array(F), cx = (c[0][0] + c[2][0]) / 2, cy = (c[0][1] + c[2][1]) / 2, w = Math.hypot(c[1][0] - c[0][0], c[1][1] - c[0][1]), d = Math.hypot(c[3][0] - c[0][0], c[3][1] - c[0][1]), ax = (c[1][0] - c[0][0]) / w, ay = (c[1][1] - c[0][1]) / w, bx = (c[3][0] - c[0][0]) / d, by = (c[3][1] - c[0][1]) / d;
    for (let j = 0, k = 0; j < ny; j++) for (let i = 0; i < nx; i++, k++) { if (!q[k]) continue; const X = x0 + i * G - cx, Y = y0 + j * G - cy, a = Math.max(0, Math.abs(X * ax + Y * ay) - w / 2), b = Math.max(0, Math.abs(X * bx + Y * by) - d / 2), v = Math.sqrt(a * a + b * b); if (v < q[k]) q[k] = v; } return q; };
  /** the connected floor where a person of this width can walk: the part that reaches most doors */
  const flood = (F, r) => { const L = new Int32Array(N), Q = new Int32Array(N), size = [0]; let n = 0; r -= G * .35;
    for (let s = 0; s < N; s++) { if (L[s] || F[s] < r) continue; L[s] = ++n; let a = 0, b = 0; Q[b++] = s; while (a < b) { const k = Q[a++], i = k % nx; if (i && !L[k - 1] && F[k - 1] >= r) { L[k - 1] = n; Q[b++] = k - 1; } if (i < nx - 1 && !L[k + 1] && F[k + 1] >= r) { L[k + 1] = n; Q[b++] = k + 1; } if (k >= nx && !L[k - nx] && F[k - nx] >= r) { L[k - nx] = n; Q[b++] = k - nx; } if (k < N - nx && !L[k + nx] && F[k + nx] >= r) { L[k + nx] = n; Q[b++] = k + nx; } } size[n] = b; }
    const at = doors.map(({ e, g }) => { const s = new Set(); for (let u = g.x0 + .1; u <= g.x1 - .1 + 1e-6; u += .06) for (const h of [.02, .1, .2]) { const k = cell(e.b[0] + e.t[0] * u + e.n[0] * (r + h), e.b[1] + e.t[1] * u + e.n[1] * (r + h)); if (k >= 0 && L[k]) s.add(L[k]); } return s; });
    let m = 0, v = -1; for (let c = 1; c <= n; c++) { const q = at.filter(s => s.has(c)).length * 1e6 + size[c]; if (q > v) { v = q; m = c; } } return { L, m, doors: at.map(s => s.has(m)) }; };
  /** which share of each side can be stood at: front, back, left, right */
  const reach = (it, S, r) => { const c = I.corners(it, 0), side = (a, b, o) => { let n = 0; const dx = a[0] - o[0], dy = a[1] - o[1], l = Math.hypot(dx, dy) || 1, len = Math.hypot(b[0] - a[0], b[1] - a[1]), m = (r + .08) / len; for (let i = 0; i < 9; i++) { const t = m < .5 ? Math.max(m, Math.min(1 - m, (i + .5) / 9)) : .5 /* the ends are used from the middle: a wall may stand right next to it */, x = a[0] + (b[0] - a[0]) * t, y = a[1] + (b[1] - a[1]) * t; if ([.02, .08, .16].some(h => { const k = cell(x + dx / l * (r + h), y + dy / l * (r + h)); return k >= 0 && S.L[k] === S.m && S.m; })) n++; } return n / 9; }; return { front: side(c[3], c[2], c[0]), back: side(c[0], c[1], c[3]), left: side(c[0], c[3], c[1]), right: side(c[1], c[2], c[0]) }; };
  const usable = (it, S, r) => { const id = it.b || it.a, q = reach(it, S, r); if (SMALL.test(id)) return true; if (/bed$/.test(id)) return Math.max(q.left, q.right) >= .55; if (WIDE.test(id)) return q.front >= .85; return Math.max(...Object.values(q)) >= (['back', 'wall'].includes(I.placeOf(it)) ? .5 : .3); };
  /** floor where someone could stand, but that nobody can get to: which cells, and how much in m2 */
  const cutOff = (F, S, r) => { const near = new Uint8Array(N); let q = []; for (let k = 0; k < N; k++) if (S.m && S.L[k] === S.m) { near[k] = 1; q.push(k); } for (let step = Math.ceil((r + .12) / G); step > 0; step--) { const n = []; for (const k of q) for (const m of [k - 1, k + 1, k - nx, k + nx]) if (m >= 0 && m < N && !near[m] && F[m] > .05) { near[m] = 1; n.push(m); } q = n; } let c = 0; for (let k = 0; k < N; k++) if (!near[k] && F[k] >= .17) c++; return c * G * G; };
  const now = r => { if (!cache.has(r)) { const S = flood(F, r); cache.set(r, { S, use: list.map(i => usable(i, S, r)), lost: cutOff(F, S, r) }); } return cache.get(r); };
  for (const r of [COMFORT, TIGHT, .25]) { const S = flood(F, r); base.set(r, { doors: S.doors, lost: cutOff(F, S, r) }); }
  const W = {
    add(it) { if (!blocks(it)) return; list.push(it); F = plus(F, it); cache.clear(); }, save: () => [F, list.length], back([f, n]) { F = f; list.length = n; cache.clear(); }, dump: () => ({ F, list: [...list] }), load(d) { F = d.F; list.length = 0; list.push(...d.list); cache.clear(); },
    /** floor that would be cut off with this piece added, in m2, on top of what the empty room already loses */
    lost(it, r = TIGHT) { const Q = it && blocks(it) ? plus(F, it) : F; return Math.max(0, cutOff(Q, flood(Q, r), r) - base.get(r).lost); },
    /** does the room stay walkable with this piece? o.grow: extra space around it (chairs); o.free: the piece itself need not be reached */
    ok(it, r = COMFORT, o = {}) { if (!blocks(it)) return true; const Q = plus(F, it, o.grow || 0); return [r, TIGHT, .25].filter((v, i) => !i || v < r).every(v => { const S0 = now(v), S = flood(Q, v); /* what could be reached before, must stay so, also where it was already narrow */ return !S0.S.doors.some((d, k) => d && !S.doors[k]) && (o.free || o.grow || usable(it, S, v)) && (o.lost === Infinity || cutOff(Q, S, v) <= Math.max(S0.lost, base.get(v)?.lost || 0) + (o.lost ?? .15)) && !list.some((i, k) => S0.use[k] && !usable(i, S, v)); }); },
    sides(it, r = TIGHT) { return reach(it, flood(plus(F, it), r), r); },
    /** what is wrong at this width: { lost: m2 of floor nobody can get to, doors: count that is cut off, items: pieces you cannot use } */
    faults(r = TIGHT) { const { S, use, lost } = now(r), b = base.get(r).doors; return { lost: +Math.max(0, lost - base.get(r).lost).toFixed(1), doors: b.filter((d, k) => d && !S.doors[k]).length, items: list.filter((_, k) => !use[k]) }; },
  };
  items.forEach(W.add); return W;
}
/** the verdict on a room in words, the same everywhere: chat, site and tests */
export function verdict(R, items) { const W = walker(R, items), f = W.faults(TIGHT), c = W.faults(COMFORT), bad = [...(f.doors ? ['The way between the doors is blocked or narrower than 60 cm'] : []), ...(f.lost >= .4 ? [`${f.lost} m² of the floor cannot be reached, because the way to it is narrower than 60 cm`] : []), ...f.items.map(i => `Not enough room to use or reach the ${I.nameOf(i)} (id ${i.id})`)]; return { ok: !bad.length, wide: !bad.length && !c.doors && !c.items.length && c.lost < .4, problems: bad }; }
