import * as THREE from 'three';
const L = new THREE.TextureLoader(), T = {}, C = new Map(); let onload = () => {}; export const setOnLoad = f => onload = f; export let aniso = 8;
export function tex(file, size = [1, 1], srgb = true, base = 'assets/tex/') {
  const k = file + size + srgb; if (T[k]) return T[k]; const t = L.load(base + file, () => onload()); t.wrapS = t.wrapT = THREE.RepeatWrapping; t.repeat.set(1 / size[0], 1 / size[1]); t.anisotropy = aniso; if (srgb) t.colorSpace = THREE.SRGBColorSpace; return T[k] = t;
}
/** kind → how a surface looks; the colour is always free to choose */
const K = {
  paint: c => ({ color: c, roughness: .62 }),
  lime: c => ({ color: c, roughness: .95, map: tex('lime.webp', [2.6, 2.6]) }),
  wood: c => ({ color: c, roughness: .5, map: tex('wood.webp', [1.6, .8]), bumpMap: tex('wood.webp', [1.6, .8], false), bumpScale: .35 }),
  planks: c => ({ color: c, roughness: .5, map: tex('planks.webp', [2.4, 1.2]), bumpMap: tex('planks.webp', [2.4, 1.2], false), bumpScale: .6 }),
  herringbone: c => ({ color: c, roughness: .5, map: tex('herringbone.webp', [.8, .8]), bumpMap: tex('herringbone.webp', [.8, .8], false), bumpScale: .5 }),
  zellige: c => ({ color: c, roughness: .16, map: tex('zellige.webp'), bumpMap: tex('zellige.webp', [1, 1], false), bumpScale: 1.2 }),
  metro: c => ({ color: c, roughness: .16, map: tex('metro.webp', [1, 1]), bumpMap: tex('metro.webp', [1, 1], false), bumpScale: 1 }),
  patchwork: () => ({ color: '#ffffff', roughness: .22, map: tex('patchwork.webp', [1.2, 1.2]) }),
  square: c => ({ color: c, roughness: .55, map: tex('square.webp', [.8, .8]), bumpMap: tex('square.webp', [.8, .8], false), bumpScale: .8 }),
  checker: c => ({ color: c, roughness: .3, map: tex('checker.webp', [1.2, 1.2]) }),
  floral: () => ({ color: '#ffffff', roughness: .9, map: tex('floral.webp', [.42, .42]) }),
  leaf: c => ({ color: c, roughness: .9, map: tex('leaf.webp', [.5, .5]) }),
  stripe: c => ({ color: c, roughness: .9, map: tex('stripe.webp', [.6, .6]) }),
  fabric: c => ({ color: c, roughness: .92, map: tex('weave.webp', [.12, .12]), sheen: .35, sheenRoughness: .45, sheenColor: new THREE.Color(c).lerp(new THREE.Color('#fff'), .35), phys: 1 }),
  metal: c => ({ color: c, roughness: .3, metalness: 1 }),
  ceramic: c => ({ color: c, roughness: .12 }),
  plain: c => ({ color: c, roughness: .6 }),
  glass: c => ({ color: c, roughness: .06, transparent: true, opacity: .42, side: THREE.DoubleSide, depthWrite: false }),
  mirror: () => ({ color: '#e8ecec', roughness: .03, metalness: 1 }),
  glow: c => ({ color: '#000000', emissive: c, emissiveIntensity: 1.1 }),
  rug: () => ({ color: '#ffffff', roughness: 1, map: tex('rug.webp') }),
  carnival: () => ({ color: '#ffffff', roughness: 1, map: tex('carnival-shag.webp') }),
};
export const glows = [];
export function mat(kind, color = '#ffffff', extra) {
  const key = kind + color + (extra ? JSON.stringify(extra) : ''); if (C.has(key)) return C.get(key);
  const { phys, ...o } = extra?.img ? { color: '#ffffff', roughness: extra.r ?? .7, map: tex(extra.img, extra.size, true, extra.base) } : (K[kind] || K.plain)(color); if (extra?.side) o.side = THREE.DoubleSide;
  const m = new (phys ? THREE.MeshPhysicalMaterial : THREE.MeshStandardMaterial)(o); m.userData.key = key; if (kind === 'glow') glows.push(m); C.set(key, m); return m;
}
/** Materials in the exported furniture: which kind they are, the colour, and the label for the recolour buttons */
export function libMat(name, info) {
  const n = name.toLowerCase(), c = '#' + (info?.c || 'cccccc'), R = (kind, color = c, label) => ({ kind, color, label });
  if (/^art /.test(n)) { const f = n.match(/art (\w+)\.png/)[1]; return { kind: 'img', color: '#fff', extra: { img: f + '.webp', size: info.uv.map(v => 1 / v), r: .65 } }; }
  if (/duvet|strandlummer/.test(n)) return { kind: 'img', color: '#fff', extra: { img: 'duvet.webp', size: info.uv.map(v => 1 / v), r: .95 } };
  if (/flatweave/.test(n)) return R('rug'); if (/carnival shag/.test(n)) return R('carnival'); if (/zellige/.test(n)) return R('zellige', '#6e8f6a', 'Tiles'); if (/terracotta floor/.test(n)) return R('square', '#b5603a', 'Floor tiles');
  if (/oak/.test(n)) return R('wood', '#b98252', 'Wood'); if (/walnut|stained|bentwood/.test(n)) return R('wood', '#6b4429', /veneer|solid|stained/.test(n) ? 'Wood' : undefined);
  if (/brass/.test(n)) return R('metal', '#b98d48', 'Metal'); if (/mirror/.test(n)) return R('mirror'); if (/bulb|^fire|led /.test(n)) return R('glow', /fire/.test(n) ? '#ff7a26' : '#ffc27a');
  if (/shade/.test(n)) return R('fabric', '#c98a5a', 'Shade');
  if (/glass/.test(n) && !/bottle/.test(n)) return R('glass', c, /clear|window|door/.test(n) ? undefined : 'Glass');
  if (/velvet|wool|boucle|fabric(?! cord)|kilim|deco |fleece|pillow|linen|cushion/.test(n)) return R('fabric', /fleece/.test(n) ? '#6f4d36' : /avocado/.test(n) ? '#8d9860' : /coral/.test(n) ? '#cf7f66' : c, 'Fabric');
  if (/sage paint/.test(n)) return R('paint', '#8e9a7b', 'Paint'); if (/olive paint/.test(n)) return R('paint', '#5f6648', 'Dark paint'); if (/cream paint/.test(n)) return R('paint', '#ede3d0', 'Frame'); if (/radiator/.test(n)) return R('paint', '#5f6648', 'Paint');
  if (/ceramic|enamel|glaze/.test(n)) return R('ceramic', c, 'Ceramic'); if (/basket$/.test(n)) return R('fabric', '#a57f51'); if (info?.m > .5) return R('metal'); if (/pot$/.test(n)) return R('plain', '#b5603a', 'Pot');
  return R('plain');
}
export const PALETTE = [['Limewash cream', '#ede3d0'], ['Sage', '#8e9a7b'], ['Deep olive', '#5f6648'], ['Zellige green', '#6e8f6a'], ['Clay pink', '#c98466'], ['Terracotta', '#b5603a'], ['Ochre', '#c99a3e'], ['Ruby', '#9e2e45'], ['Lilac', '#a795c4'], ['Honey oak', '#b98252'], ['Walnut', '#5e3b24'], ['Aged brass', '#a8823f']];
