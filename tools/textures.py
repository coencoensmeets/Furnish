"""Neutral (tintable) textures for the site. House colours come from the material, so one wood image serves oak, walnut or paint."""
import numpy as np, cv2, sys
from pathlib import Path
O = Path(__file__).parent.parent / 'public/assets/tex'; O.mkdir(parents=True, exist_ok=True); rng = np.random.default_rng(3)
D = Path('/mnt/c/Users/coenc/Documents/House/tools/funda/deco')
def save(n, im, q=88): cv2.imwrite(str(O / f'{n}.webp'), np.clip(im, 0, 255).astype(np.uint8), [cv2.IMWRITE_WEBP_QUALITY, q])
def wrapblur(a, sx, sy):
    p = 3 * int(max(sx, sy)) + 1; p = min(p, a.shape[0]); return cv2.GaussianBlur(np.pad(a, p, 'wrap').astype(np.float32), (0, 0), sx, sigmaY=sy)[p:-p, p:-p]
def norm(a): return (a - a.mean()) / (a.std() + 1e-6)
def grain(h, w):
    n = norm(wrapblur(rng.normal(0, 1, (h, w)), 60, 1.1)); b = norm(wrapblur(rng.normal(0, 1, (h, w)), 90, 9)); return n * .6 + np.sin(b * 3.2) * .55
g = grain(512, 512); save('wood', 222 + g * 15)
def planks(n, H=1024, W=1024, rows=8):
    im = np.zeros((H, W), np.float32); ph = H // rows
    for r in range(rows):
        cuts = sorted((rng.integers(0, W) + np.array([0, W // 2 + rng.integers(-120, 120)])) % W); gr = grain(H, W)[:ph]; tone = [rng.uniform(.80, 1.05) for _ in range(2)]
        x = np.arange(W); seg = ((x >= cuts[0]) & (x < cuts[1])).astype(int); im[r * ph:(r + 1) * ph] = (222 + gr * 13) * np.array(tone)[seg]
        for c in cuts: im[r * ph:(r + 1) * ph, max(0, c - 1):c + 1] *= .5
        im[r * ph:r * ph + 2] *= .5
    save(n, im)
planks('planks')
S = 1024; u = 128; L = 4                                         # herringbone, blocks 1x4, tile = 8 units
im = np.full((S, S), 110, np.float32); gs = [grain(512, 512) for _ in range(5)]
for i in range(-8, 16):
    for j in range(-2, 4):
        for hv in (0, 1):
            x0 = (i + j * 8 + (0 if not hv else 0)); y0 = i
            if hv: bx, by, bw, bh = x0 + 0, y0 + 1, 1, L
            else: bx, by, bw, bh = x0, y0, L, 1
            t = rng.uniform(.82, 1.05); G = gs[rng.integers(5)][:u, :u * L]; G = G.T if hv else G
            rng_ = [(ox, oy) for ox in (-8, 0, 8) for oy in (-8, 0, 8)]
            for ox, oy in rng_:
                X, Y = (bx + ox) * u, (by + oy) * u
                xa, ya, xb, yb = max(X, 0), max(Y, 0), min(X + bw * u, S), min(Y + bh * u, S)
                if xb - xa > 0 and yb - ya > 0:
                    b = (222 + G * 13) * t; b = b.copy(); b[:2] *= .5; b[:, :2] *= .5; im[ya:yb, xa:xb] = b[ya - Y:yb - Y, xa - X:xb - X]
save('herringbone', im)
def tiles(n, k, vary, brick=False, grout=205, size=1024, ratio=1, gap=4):
    im = np.full((size, size), grout, np.float32); rows = k * ratio; px = size // k; py = size // rows
    for r in range(rows):
        for c in range(-1, k + 1):
            x = c * px + (px // 2 if brick and r % 2 else 0); t = 222 * rng.uniform(1 - vary, 1 + vary * .35)
            if c in (-1, k): continue_ = True
            blot = norm(cv2.GaussianBlur(rng.normal(0, 1, (py, px)).astype(np.float32), (0, 0), px / 7)) * 9 + t
            for ox in (0, size, -size):
                xa, xb = max(0, x + ox + gap // 2), min(size, x + ox + px - gap // 2)
                if xb > xa and 0 <= c < k: im[r * py + gap // 2:(r + 1) * py - gap // 2, xa:xb] = blot[gap // 2:py - gap // 2, xa - x - ox:xb - x - ox]
    save(n, im)
tiles('zellige', 10, .26); tiles('metro', 5, .06, True, 190, ratio=2); tiles('square', 4, .10, gap=6)
im = np.zeros((1024, 1024), np.float32)
for r in range(4):
    for c in range(4): im[r * 256:(r + 1) * 256, c * 256:(c + 1) * 256] = (245 if (r + c) % 2 else 120) * rng.uniform(.95, 1.02)
im += wrapblur(rng.normal(0, 1, im.shape), 14, 14) * 60; im[::256] *= .8; im[:, ::256] *= .8; save('checker', im)
save('patchwork', cv2.resize(cv2.imread(str(D / 'patchwork.png')), (960, 960)))
def flowers(n, bg, c1, c2, c3):
    a = cv2.imread(str(D / 'wallpaper.png')).astype(np.float32); save(n, a)
flowers('floral', 0, 0, 0, 0)
S = 512; im = np.full((S, S), 236, np.float32)                    # leaf print, tinted
for cx, cy, a0 in ((128, 128, 25), (384, 384, 25), (384, 128, -25), (128, 384, -25)):
    for k in range(-4, 5):
        for s in (-1, 1):
            y = cy + k * 21; x = cx + k * a0 * .45; cv2.ellipse(im, (int(x + s * 17), int(y)), (17, 6), s * -32, 0, 360, 178, -1, cv2.LINE_AA)
    cv2.line(im, (int(cx - 4.6 * a0 * .45), cy - 97), (int(cx + 4.6 * a0 * .45), cy + 97), 165, 3, cv2.LINE_AA)
save('leaf', im)
im = np.full((512, 512), 238, np.float32)
for k in range(8): im[:, k * 64:k * 64 + 26] = 205
save('stripe', im)
save('lime', 226 + norm(wrapblur(rng.normal(0, 1, (512, 512)), 40, 34)) * 8 + norm(wrapblur(rng.normal(0, 1, (512, 512)), 7, 6)) * 3)
yy, xx = np.mgrid[0:256, 0:256]; save('weave', 205 + 22 * np.sin(xx * np.pi / 4) * np.sin(yy * np.pi / 4) + rng.normal(0, 9, (256, 256)))
W, H = 512, 768; im = np.zeros((H, W, 3), np.float32); x = np.arange(W) / W; tri = np.abs(((x * 9) % 1) - .5)   # rug, as in Blender
hx = lambda r, g, b: np.array([b, g, r], float); C = [hx(226, 214, 190), hx(166, 88, 62), hx(226, 214, 190), hx(190, 150, 76), hx(102, 106, 72), hx(226, 214, 190)]; P = [0, .45, .55, .65, .78, .88]
for r in range(H):
    v = (r / H * 6 + tri * .7) % 1; k = np.searchsorted(P, v, 'right') - 1; im[r] = np.array(C)[k]
b = 22; m = np.zeros((H, W), bool); m[:b] = m[-b:] = True; m[:, :b] = m[:, -b:] = True; im[m] = hx(150, 76, 52); im *= (1 + .05 * np.sin(np.arange(H) * 1.6))[:, None, None]; save('rug', im)
for f in ('floral_wide', 'floral_sage', 'floral_clay', 'landscape'): i = cv2.imread(str(D / f'{f}.png')); s = 900 / max(i.shape[:2]); save(f, cv2.resize(i, None, fx=s, fy=s, interpolation=cv2.INTER_AREA), 84)
