/** Panelling styles. Each one fills a rectangle of wall: x0..x1, y0..y1, standing z proud of it. */
const cols = (w, pitch) => Math.max(1, Math.round(w / pitch));
const frame = (g, x0, x1, y0, y1, t = .026, d = .014) => { if (x1 - x0 < 3 * t || y1 - y0 < 3 * t) return; g.box('panel', x0, x1, y0, y0 + t, 0, d, { ch: .006 }); g.box('panel', x0, x1, y1 - t, y1, 0, d, { ch: .006 }); g.box('panel', x0, x0 + t, y0 + t, y1 - t, 0, d, { ch: .006 }); g.box('panel', x1 - t, x1, y0 + t, y1 - t, 0, d, { ch: .006 }); };
const stiles = (g, x0, x1, y0, y1, n, sw, rails, d) => { const W = x1 - x0; for (const y of rails) g.box('panel', x0, x1, y[0], y[1], 0, d, { ch: .004 }); for (let i = 0; i <= n; i++) { const c = x0 + W * i / n, a = i ? c - sw / 2 : x0, b = i < n ? (i ? c + sw / 2 : x0 + sw) : x1; for (let k = 0; k < rails.length - 1; k++) g.box('panel', i === n ? x1 - sw : a, b, rails[k][1], rails[k + 1][0], 0, d, { ch: .004 }); } };
export const PANELS = {
  none: { name: 'Plain wall', h: 0 },
  frames: { name: 'Classic frames', note: 'Raised mouldings, calm and simple', h: 1.1, pitch: .6, draw(g, x0, x1, y0, y1, o) { const n = cols(x1 - x0, o.pitch), W = (x1 - x0) / n, m = .055; for (let i = 0; i < n; i++) frame(g, x0 + W * i + m, x0 + W * (i + 1) - m, y0 + (y0 ? .05 : .2), y1 - .1); } },
  shaker: { name: 'Shaker', note: 'Flat boards with recessed panels', h: 1.1, pitch: .5, draw(g, x0, x1, y0, y1, o) { const w = Math.min(.09, (x1 - x0) / 4); stiles(g, x0, x1, y0, y1, cols(x1 - x0, o.pitch), w, [[y0, y0 + (y0 ? .06 : .16)], [y1 - .10, y1]], .016); } },
  bead: { name: 'Tongue and groove', note: 'Narrow boards, cottage feel', h: 1.2, pitch: .1, draw(g, x0, x1, y0, y1, o) { const n = cols(x1 - x0, o.pitch), W = (x1 - x0) / n; for (let i = 0; i < n; i++) g.box('panel', x0 + W * i + .0008, x0 + W * (i + 1) - .0008, y0, y1, 0, .014, { ch: .006 }); } },
  batten: { name: 'Board and batten', note: 'With a peg shelf on top', h: 1.5, pitch: .42, shelf: true, draw(g, x0, x1, y0, y1, o) { stiles(g, x0, x1, y0, y1, cols(x1 - x0, o.pitch), .055, [[y0, y0 + (y0 ? .05 : .15)], [y1 - .13, y1]], .018); } },
  grid: { name: 'Square grid', note: 'Old townhouse squares', h: 1.35, pitch: .42, draw(g, x0, x1, y0, y1, o) { const r = Math.max(1, Math.round((y1 - y0 - .1) / o.pitch)), a = y0 + (y0 ? 0 : .09), R = [[y0, a + .05]]; for (let i = 1; i <= r; i++) { const y = a + (y1 - a) * i / r; R.push(i === r ? [y1 - .06, y1] : [y - .03, y + .03]); } stiles(g, x0, x1, y0, y1, cols(x1 - x0, o.pitch), Math.min(.06, (x1 - x0) / 4), R, .016); } },
  tall: { name: 'Tall frames', note: 'Full height, double panels', h: 2.45, pitch: .85, draw(g, x0, x1, y0, y1, o) { const n = cols(x1 - x0, o.pitch), W = (x1 - x0) / n, m = .06, s = .92; for (let i = 0; i < n; i++) { const a = x0 + W * i + m, b = x0 + W * (i + 1) - m; if (y0 < s && y1 > s + .4) { frame(g, a, b, y0 + (y0 ? .05 : .2), s - .04); frame(g, a, b, s + .05, y1 - .1); } else frame(g, a, b, y0 + (y0 ? .05 : .2), y1 - .06); } } },
  slats: { name: 'Oak slats', note: 'Warm wood, for one wall', h: 2.55, pitch: .055, wood: true, draw(g, x0, x1, y0, y1, o) { const n = cols(x1 - x0, o.pitch), W = (x1 - x0) / n; for (let i = 0; i < n; i++) g.box('panel', x0 + W * i + W * .17, x0 + W * (i + 1) - W * .17, y0, y1, 0, .022, { ch: .003, grain: 'y', off: (i * .37) % 1 }); } },
  boards: { name: 'Horizontal boards', note: 'Wide shiplap', h: 1.2, pitch: .16, draw(g, x0, x1, y0, y1, o) { const n = cols(y1 - y0, o.pitch), W = (y1 - y0) / n; for (let i = 0; i < n; i++) g.box('panel', x0, x1, y0 + W * i + .0015, y0 + W * (i + 1) - .0015, 0, .014, { ch: .005 }); } },
};
/** wall: {L, H, gaps:[{x0,x1,y0,y1}]} → free rectangles below height h, around doors and windows */
export function freeRects(L, h, gaps) {
  const out = []; let s = 0; for (const c of [...gaps].sort((a, b) => a.x0 - b.x0)) { if (c.x1 <= s) continue; if (c.x0 > s) out.push([s, c.x0, 0, h]); if (c.y0 > 0) out.push([Math.max(s, c.x0), c.x1, 0, Math.min(h, c.y0)]); if (h > c.y1 + .05) out.push([Math.max(s, c.x0), c.x1, c.y1, h]); s = c.x1; } if (L > s) out.push([s, L, 0, h]); return out.filter(r => r[1] - r[0] > .01 && r[3] - r[2] > .02);
}
export function drawPanelling(g, L, H, gaps, cfg) {
  const P = PANELS[cfg.style]; if (!P?.draw) return; const h = Math.min(cfg.h ?? P.h, H), o = { pitch: cfg.pitch ?? P.pitch };
  for (const [x0, x1, y0, y1] of freeRects(L, h, gaps)) {
    const w = x1 - x0; if (w > .16 && y1 - y0 > .12) P.draw(g, x0, x1, y0, y1, o); else if (w > .02) g.box('panel', x0, x1, y0, y1, 0, .012, { ch: .002 });
    if (y0 === 0) g.box('panel', x0, x1, 0, .12, 0, .022, { ch: .008 });
    if (y1 === h && h < H - .02) { g.box('panel', x0, x1, h - .03, h + .015, 0, .034, { ch: .01 }); if (P.shelf) { g.box('panel', x0, x1, h + .015, h + .04, 0, .11, { ch: .004 }); const n = cols(w, o.pitch); if (w > .5) for (let i = 0; i < n; i++) g.knob(x0 + w * (i + .5) / n, h - .065, .02, .015); } }
  }
}
