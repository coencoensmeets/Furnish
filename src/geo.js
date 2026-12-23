import * as THREE from 'three';
/** Collects boxes and quads per material slot, then makes one mesh per slot. Units are metres, front is +z. */
export class Geo {
  constructor() { this.s = new Map(); }
  slot(n) { let g = this.s.get(n); if (!g) this.s.set(n, g = { p: [], n: [], u: [], i: [] }); return g; }
  /** a,b,c,d counter-clockwise seen from the front */
  quad(slot, a, b, c, d, uv) {
    const g = this.slot(slot), k = g.p.length / 3, ux = b[0] - a[0], uy = b[1] - a[1], uz = b[2] - a[2], vx = d[0] - a[0], vy = d[1] - a[1], vz = d[2] - a[2];
    let nx = uy * vz - uz * vy, ny = uz * vx - ux * vz, nz = ux * vy - uy * vx; const l = Math.hypot(nx, ny, nz) || 1; nx /= l; ny /= l; nz /= l;
    if (!uv) { const w = Math.hypot(ux, uy, uz), h = Math.hypot(vx, vy, vz); uv = [0, 0, w, 0, w, h, 0, h]; }
    for (const q of [a, b, c, d]) { g.p.push(...q); g.n.push(nx, ny, nz); }
    g.u.push(...uv); g.i.push(k, k + 1, k + 2, k, k + 2, k + 3);
  }
  /** Box with a chamfered front edge, which is what makes joinery catch the light. grain: 'x' | 'y' */
  box(slot, x0, x1, y0, y1, z0, z1, { ch = .003, grain, back = false, off } = {}) {
    if (x1 - x0 < 1e-4 || y1 - y0 < 1e-4 || z1 - z0 < 1e-4) return;
    ch = Math.min(ch, (x1 - x0) / 3, (y1 - y0) / 3, (z1 - z0)); const zc = z1 - ch, X0 = x0 + ch, X1 = x1 - ch, Y0 = y0 + ch, Y1 = y1 - ch;
    const vert = grain ? grain === 'y' : (y1 - y0) > (x1 - x0), o = off ?? ((x0 * 7.3 + y0 * 3.1) % 1);
    const f = (a, b, c, d, w, h, flip) => this.quad(slot, a, b, c, d, (vert !== !!flip) ? [o, 0, o, w, o + h, w, o + h, 0].map((v, i) => v + (i % 2 ? o * 3 : 0)) : [o, 0, o + w, 0, o + w, h, o, h].map((v, i) => v + (i % 2 ? o * 3 : 0)));
    const w = x1 - x0, h = y1 - y0, d = z1 - z0;
    f([X0, Y0, z1], [X1, Y0, z1], [X1, Y1, z1], [X0, Y1, z1], w, h);
    if (ch) { f([x0, y0, zc], [x1, y0, zc], [X1, Y0, z1], [X0, Y0, z1], w, ch); f([X0, Y1, z1], [X1, Y1, z1], [x1, y1, zc], [x0, y1, zc], w, ch); f([x0, y0, zc], [X0, Y0, z1], [X0, Y1, z1], [x0, y1, zc], ch, h); f([X1, Y0, z1], [x1, y0, zc], [x1, y1, zc], [X1, Y1, z1], ch, h); }
    f([x1, y0, zc], [x1, y0, z0], [x1, y1, z0], [x1, y1, zc], d, h); f([x0, y0, z0], [x0, y0, zc], [x0, y1, zc], [x0, y1, z0], d, h);
    f([x0, y1, zc], [x1, y1, zc], [x1, y1, z0], [x0, y1, z0], w, d); f([x0, y0, z0], [x1, y0, z0], [x1, y0, zc], [x0, y0, zc], w, d);
    if (back) f([x1, y0, z0], [x0, y0, z0], [x0, y1, z0], [x1, y1, z0], w, h);
  }
  /** Flat outline in the xy plane at height z (list of [x,y]) */
  face(slot, pts, z = 0, holes = []) {
    const v = pts.map(p => new THREE.Vector2(...p)), hs = holes.map(h => h.map(p => new THREE.Vector2(...p))); if (THREE.ShapeUtils.isClockWise(v)) v.reverse(); hs.forEach(h => { if (!THREE.ShapeUtils.isClockWise(h)) h.reverse(); });
    const t = THREE.ShapeUtils.triangulateShape(v, hs), g = this.slot(slot), k = g.p.length / 3; for (const q of [...v, ...hs.flat()]) { g.p.push(q.x, q.y, z); g.n.push(0, 0, 1); g.u.push(q.x, q.y); } for (const f of t) g.i.push(k + f[0], k + f[1], k + f[2]);
  }
  /** Round solid around a vertical axis: profile [[r,y],...] from bottom to top */
  lathe(slot, prof, x, y, z, seg = 20, sx = 1, sz = 1) {
    const g = this.slot(slot), k = g.p.length / 3, n = prof.length;
    prof.forEach(([r, h], i) => { const a = prof[Math.max(0, i - 1)], b = prof[Math.min(n - 1, i + 1)], dr = b[0] - a[0], dh = b[1] - a[1], l = Math.hypot(dr, dh) || 1;
      for (let j = 0; j <= seg; j++) { const t = j / seg * Math.PI * 2, c = Math.cos(t), s = Math.sin(t); g.p.push(x + r * c * sx, y + h, z + r * s * sz); g.n.push(c * dh / l, -dr / l, s * dh / l); g.u.push(j / seg * r * 6, h); } });
    for (let i = 0; i < n - 1; i++) for (let j = 0; j < seg; j++) { const a = k + i * (seg + 1) + j, b = a + seg + 1; g.i.push(a, b, a + 1, a + 1, b, b + 1); }
  }
  knob(x, y, z, r = .013) { const g = new Geo(); g.lathe('m', [[r * .5, 0], [r * .5, .01], [r, .016], [r * .8, .026], [0, .029]], 0, 0, 0, 12); this.merge(g, 'metal', p => [x + p[0], y - p[2], z + p[1]]); }
  /** Soft cushion: a rounded, puffed box */
  cushion(slot, cx, cy, cz, w, h, d, tilt = 0, turn = 0, pw = .32) {
    const g = this.slot(slot), k = g.p.length / 3, U = 18, W = 12, sg = (v, e) => Math.sign(v) * Math.abs(v) ** e, ct = Math.cos(tilt), st = Math.sin(tilt), cr = Math.cos(turn), sr = Math.sin(turn);
    const pt = (i, j) => { const a = i / U * 2 * Math.PI, b = (j / W - .5) * Math.PI; let x = sg(Math.cos(b), pw) * sg(Math.cos(a), pw) * w / 2, y = sg(Math.cos(b), pw) * sg(Math.sin(a), pw) * h / 2, z = Math.sin(b) * d / 2; [y, z] = [y * ct - z * st, y * st + z * ct]; [x, z] = [x * cr + z * sr, -x * sr + z * cr]; return [cx + x, cy + y, cz + z]; };
    for (let j = 0; j <= W; j++) for (let i = 0; i <= U; i++) { const p = pt(i, j), e = .02, a = pt(i + e, j), b = pt(i, Math.min(W, j + e)), c = pt(i, Math.max(0, j - e)); const u = [a[0] - p[0], a[1] - p[1], a[2] - p[2]], v = [b[0] - c[0], b[1] - c[1], b[2] - c[2]]; let n = [u[1] * v[2] - u[2] * v[1], u[2] * v[0] - u[0] * v[2], u[0] * v[1] - u[1] * v[0]]; const l = Math.hypot(...n); n = l > 1e-9 ? n.map(q => q / l) : [0, (j ? 1 : -1) * -st, (j ? 1 : -1) * ct]; g.p.push(...p); g.n.push(...n); g.u.push(i / U * (w + h), j / W * d * 3); }
    for (let j = 0; j < W; j++) for (let i = 0; i < U; i++) { const a = k + j * (U + 1) + i, b = a + U + 1; g.i.push(a, a + 1, b, a + 1, b + 1, b); }
  }
  merge(o, slot, fn) { for (const [n, s] of o.s) { const g = this.slot(slot ?? n), k = g.p.length / 3, z = fn([0, 0, 0]); for (let i = 0; i < s.p.length; i += 3) { g.p.push(...fn([s.p[i], s.p[i + 1], s.p[i + 2]])); const q = fn([s.n[i], s.n[i + 1], s.n[i + 2]]); g.n.push(q[0] - z[0], q[1] - z[1], q[2] - z[2]); } g.u.push(...s.u); for (const i of s.i) g.i.push(k + i); } }
  build(matFor, tag) {
    const G = new THREE.Group();
    for (const [n, s] of this.s) { if (!s.i.length) continue; const b = new THREE.BufferGeometry(); b.setAttribute('position', new THREE.Float32BufferAttribute(s.p, 3)); b.setAttribute('normal', new THREE.Float32BufferAttribute(s.n, 3)); b.setAttribute('uv', new THREE.Float32BufferAttribute(s.u, 2)); b.setIndex(s.i); const m = new THREE.Mesh(b, matFor(n)); m.castShadow = m.receiveShadow = true; m.userData.slot = n; if (tag) Object.assign(m.userData, tag); G.add(m); }
    return G;
  }
}
