// The product of the brochure, built from code with three.js: the drone, its motor, the pictures and the line drawings.
// Lengths are in millimetres. x is to the right of the drone, y is up, z is to the front.
const V3 = (x, y, z) => new THREE.Vector3(x, y, z), TAU = 2 * Math.PI;
const SIZE = { wheelbase: 400, prop: 228, body: [62, 32, 102], foot: -84 };
const SKINS = { chalk: ['Chalk', 0xe9e6df, 0xf26a21], slate: ['Slate', 0x3b444d, 0xf26a21], signal: ['Signal', 0xe4571b, 0x20262c] };

// ---- shapes ----
// A skin over rings of points: arms, legs and propellers.
function loft(rings, caps = true) {
  const n = rings[0].length, p = [], index = [];
  for (const r of rings) for (const v of r) p.push(v.x, v.y, v.z);
  for (let i = 0; i < rings.length - 1; i++) for (let j = 0; j < n; j++) { const a = i * n + j, b = i * n + (j + 1) % n; index.push(a, b, a + n, b, b + n, a + n); }
  if (caps) for (const [r, turn] of [[rings[0], 1], [rings.at(-1), 0]]) {
    const o = p.length / 3, c = r.reduce((s, v) => s.add(v), V3(0, 0, 0)).divideScalar(n); p.push(c.x, c.y, c.z); for (const v of r) p.push(v.x, v.y, v.z);
    for (let j = 0; j < n; j++) turn ? index.push(o, o + 1 + (j + 1) % n, o + 1 + j) : index.push(o, o + 1 + j, o + 1 + (j + 1) % n);
  }
  const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(p, 3)); g.setIndex(index); g.computeVertexNormals(); return g;
}
// A tube from a to b, with an oval section that changes from one end to the other.
function strut(a, b, [w0, h0], [w1, h1], bow = 0, n = 28, steps = 14) {
  const dir = b.clone().sub(a).normalize(), side = dir.clone().cross(Math.abs(dir.y) > 0.8 ? V3(0, 0, 1) : V3(0, 1, 0)).normalize(), up = side.clone().cross(dir);
  return loft(Array.from({ length: steps + 1 }, (_, i) => { const t = i / steps, c = a.clone().lerp(b, t).addScaledVector(up, bow * Math.sin(Math.PI * t)), e = t * t * (3 - 2 * t), w = w0 + (w1 - w0) * e, h = h0 + (h1 - h0) * e;
    return Array.from({ length: n }, (_, j) => { const q = TAU * j / n; return c.clone().addScaledVector(side, w * Math.cos(q)).addScaledVector(up, h * Math.sin(q)); }); }));
}
// Half of the body: between a box and an egg.
function shell([a, b, c], from, to, e = 0.72, grow = 0) {
  const g = new THREE.SphereGeometry(1, 128, 40, 0, TAU, from, to - from), P = g.attributes.position, N = g.attributes.normal, s = (v, k) => Math.sign(v) * Math.abs(v) ** k;
  for (let i = 0; i < P.count; i++) { const x = P.getX(i), y = P.getY(i), z = P.getZ(i), n = V3(s(x, 2 - e) / a, s(y, 2 - e) / b, s(z, 2 - e) / c).normalize(); P.setXYZ(i, (a + grow) * s(x, e), (b + grow) * s(y, e), (c + grow) * s(z, e)); N.setXYZ(i, n.x, n.y, n.z); }
  return g;
}
function roundBox(w, h, d, r, bevel = 2) {
  const s = new THREE.Shape(), x = w / 2 - bevel, y = h / 2 - bevel; r = Math.min(r, x, y);
  s.moveTo(-x + r, -y); s.lineTo(x - r, -y); s.absarc(x - r, -y + r, r, -Math.PI / 2, 0); s.lineTo(x, y - r); s.absarc(x - r, y - r, r, 0, Math.PI / 2); s.lineTo(-x + r, y); s.absarc(-x + r, y - r, r, Math.PI / 2, Math.PI); s.lineTo(-x, -y + r); s.absarc(-x + r, -y + r, r, Math.PI, 1.5 * Math.PI);
  return THREE.toCreasedNormals(new THREE.ExtrudeGeometry(s, { depth: d - 2 * bevel, bevelSize: bevel, bevelThickness: bevel, bevelSegments: 6, curveSegments: 14 }).translate(0, 0, -d / 2 + bevel), 0.7);
}
// A turned part. With less than a full turn, the two cut faces are closed.
function turned(profile, turn = TAU, from = 0) {
  const pts = profile.map(([r, y]) => new THREE.Vector2(r, y)), out = [];
  for (let i = 0; i < pts.length; i++) out.push(new THREE.LatheGeometry([pts[i], pts[(i + 1) % pts.length]], 72, from, turn));
  if (turn < TAU) for (const f of [from, from + turn]) out.push(new THREE.ShapeGeometry(new THREE.Shape(pts)).rotateY(f - Math.PI / 2));
  return out;
}
// A blade of the propeller: chord, twist and thickness change with the radius.
const blade = { chord: t => 27 * Math.sin(Math.PI * Math.min(1, 0.25 + t * 0.62)) ** 0.8 * (t > 0.93 ? Math.sqrt(Math.max(0.02, 1 - ((t - 0.93) / 0.072) ** 2)) : 1), twist: t => Math.atan(114 / (TAU * 114 * Math.max(t, 0.18))) , thick: t => 0.16 - 0.08 * t };
function section(t, n = 24) { // A NACA four-digit section with four per cent of camber, as points around the quarter chord.
  const c = blade.chord(t), k = blade.thick(t), pts = [];
  for (let j = 0; j < n; j++) { const q = TAU * j / n, x = (1 + Math.cos(q)) / 2, th = 5 * k * (0.2969 * Math.sqrt(x) - 0.126 * x - 0.3516 * x * x + 0.2843 * x ** 3 - 0.1036 * x ** 4), cam = x < 0.4 ? 0.04 / 0.16 * (0.8 * x - x * x) : 0.04 / 0.36 * (0.2 + 0.8 * x - x * x); pts.push([(x - 0.3) * c, (cam + (j < n / 2 ? th : -th)) * c]); }
  return pts;
}
function propeller(dir) {
  const R = SIZE.prop / 2, one = turn => loft(Array.from({ length: 34 }, (_, i) => { const t = 0.07 + 0.93 * i / 33, w = blade.twist(t); return section(t).map(([x, y]) => { const a = x * Math.cos(w) + y * Math.sin(w), h = -x * Math.sin(w) + y * Math.cos(w); return V3(t * R, h, a * dir).applyAxisAngle(V3(0, 1, 0), turn); }); }));
  return [one(0), one(Math.PI)];
}

// ---- materials ----
const M = (color, roughness, metalness = 0, more = {}) => new THREE.MeshPhysicalMaterial({ color, roughness, metalness, side: THREE.DoubleSide, ...more });
function materials([, skin, accent]) {
  return { skin: M(skin, 0.42, 0, { clearcoat: 0.5, clearcoatRoughness: 0.3 }), accent: M(accent, 0.4, 0, { clearcoat: 0.6 }), dark: M(0x1c2126, 0.55), rubber: M(0x101214, 0.9), alloy: M(0xc3c8cc, 0.3, 1), steel: M(0x8d949a, 0.25, 1), carbon: M(0x23282d, 0.35, 0.1, { clearcoat: 1, clearcoatRoughness: 0.12 }),
    glass: M(0x0c1a2c, 0.03, 0, { clearcoat: 1, reflectivity: 1 }), board: M(0x0d5a49, 0.5), chip: M(0x15181b, 0.35), gold: M(0xd2a24a, 0.3, 1), copper: M(0xc7703a, 0.35, 1), magnet: M(0x59616a, 0.35, 0.9), green: new THREE.MeshBasicMaterial({ color: 0x3ee08a }), red: new THREE.MeshBasicMaterial({ color: 0xff4a3a }), label: M(0xf4f1ea, 0.6) };
}

// ---- the drone ----
// Each part has a name, a mass, and the way it moves in the exploded view.
function buildDrone(skin = 'chalk') {
  const m = materials(SKINS[skin]), root = new THREE.Group(), parts = {}, [a, b, c] = SIZE.body, q = SIZE.wheelbase / 2 * Math.SQRT1_2;
  const part = (key, name, detail, mass, move, meshes, count = 1) => { const g = parts[key]?.group ?? new THREE.Group(); g.userData.moves = move; const h = new THREE.Group(); h.userData.move = move; for (const [geo, mat] of meshes) for (const one of [geo].flat()) { const x = new THREE.Mesh(one, m[mat]); x.castShadow = x.receiveShadow = true; h.add(x); } g.add(h); if (!parts[key]) { root.add(g); parts[key] = { key, name, detail, mass, count, group: g }; } return h; };
  const at = (g, x, y, z) => [g].flat().map(k => k.translate(x, y, z)), cyl = (r, h, n = 48, r2 = r) => new THREE.CylinderGeometry(r2, r, h, n);

  part('gnss', 'Position receiver', 'Two bands, corrections by radio', 38, V3(0, 178, -30), [[at(turned([[0, 0], [21, 0], [22, 3], [21, 8], [16, 11], [0, 12]]), 0, b - 3, -36), 'dark'], [at(turned([[21.6, 2.6], [22.6, 2.6], [22.6, 4.4], [21.6, 4.4]]), 0, b - 3, -36), 'accent']]);
  part('top', 'Upper shell', 'Glass-filled nylon, 1.6 mm', 96, V3(0, 118, 0), [[shell(SIZE.body, 0, Math.PI / 2 - 0.03), 'skin'], [at(roundBox(15, 1.6, 34, 0.6, 0.6), 0, b - 0.5, 18), 'accent']]);
  const chips = [[0, 12, 22, 22], [-24, 20, 13, 13], [24, 20, 13, 13], [-22, -16, 16, 10], [22, -16, 16, 10], [0, -22, 12, 12]];
  part('board', 'Flight computer', 'Three inertial units, two of them spare', 64, V3(0, 62, 0), [[at(roundBox(84, 1.8, 74, 0.6, 0.4), 0, 14, 22), 'board'], ...chips.map(([x, z, w, d]) => [at(roundBox(w, 3, d, 1, 0.4), x, 16.4, 22 + z), 'chip']), ...[-30, -18, -6, 6, 18, 30].map(x => [at(roundBox(7, 4, 5, 0.8, 0.4), x, 16.8, -8), 'gold']), ...[[-38, -10], [38, -10], [-38, 54], [38, 54]].map(([x, z]) => [at(cyl(2.4, 3.4, 20), x, 15, z), 'alloy'])]);
  part('battery', 'Battery', '98 Wh, out with one hand', 512, V3(0, 34, -330), [[at(roundBox(68, 25, 118, 5, 2.4), 0, -3, -28), 'dark'], [at(roundBox(52, 19, 5, 4, 1.4), 0, -3, -88.6), 'accent'], ...[-12, -4, 4, 12].map((x, i) => [at(cyl(1.7, 1, 16), x, 10, -72), i < 3 ? 'green' : 'chip']), [at(roundBox(46, 0.5, 40, 0.2, 0.1), 0, 9.7, -28), 'label']]);
  part('bottom', 'Lower shell', 'Carries the arms and the battery rail', 118, V3(0, -30, 0), [[shell(SIZE.body, Math.PI / 2 + 0.03, Math.PI), 'skin'], [shell(SIZE.body, Math.PI / 2 - 0.05, Math.PI / 2 + 0.05, 0.72, -1.2), 'accent'], [at(cyl(10, 7), 0, -b - 1, -34), 'glass'], [at(cyl(12, 5), 0, -b - 0.5, -34), 'dark']]);
  for (const [sx, sz] of [[1, 1], [-1, 1], [-1, -1], [1, -1]]) {
    const out = V3(sx, 0, sz).normalize(), tip = V3(sx * q, 10, sz * q), root0 = V3(sx * 40, 2, sz * 58), dir = sx * sz, go = (o, y) => out.clone().multiplyScalar(o).setY(y);
    const arm = strut(root0, tip.clone().addScaledVector(out, 4).setY(6), [17, 10], [8.5, 6.5], 5);
    part('arm', 'Arm', 'Carbon tube, folds at the root', 42, go(105, 0), [[arm, 'skin'], [at(turned([[0, -9], [17, -9], [18.6, -6], [18.6, 2], [17, 5], [0, 5]]), tip.x, 8, tip.z), 'dark'], [at(new THREE.SphereGeometry(3.4, 24, 16), tip.x + out.x * 18, 5, tip.z + out.z * 18), sz > 0 ? 'green' : 'red']], 4);
    part('leg', 'Leg', 'Springs back after 60 mm of drop', 14, go(105, -58), [[strut(V3(tip.x, 0, tip.z), V3(tip.x + out.x * 12, SIZE.foot + 6, tip.z + out.z * 12), [8, 11], [3.6, 4.2], 0), 'skin'], [at(new THREE.CapsuleGeometry(5.2, 7, 10, 24), tip.x + out.x * 12.4, SIZE.foot + 8.7, tip.z + out.z * 12.4), 'rubber']], 4);
    part('motor', 'Motor', 'Twelve slots, fourteen poles', 58, go(105, 46), [[at(turned([[0, 0], [15, 0], [15, 3], [0, 3]]), tip.x, 13, tip.z), 'dark'], [at(turned([[13.4, 0], [16.4, 0], [16.4, 13], [14.5, 15.6], [4, 16.4], [4, 14.6], [13.4, 13.4]]), tip.x, 17, tip.z), 'alloy'], [at(turned([[3, 0], [13, 0], [13, 12], [3, 12]]), tip.x, 17, tip.z), 'copper'], [at(turned([[16.3, 3.6], [16.8, 3.6], [16.8, 5.6], [16.3, 5.6]]), tip.x, 17, tip.z), 'accent'], [at(cyl(2.5, 14, 24), tip.x, 36, tip.z), 'steel']], 4);
    const turn = 0.5 + sx * 0.55 + sz * 0.9;
    part('prop', 'Propeller', '9 inches, pitch 4.5 inches', 9, go(105, 96), [[at([...propeller(dir), ...turned([[2.6, -4], [8, -4], [8.6, 0], [7, 4.4], [2.6, 5]])].map(g => g.rotateY(turn)), tip.x, 38, tip.z), 'carbon'], [at(turned([[0, 5], [5, 5], [4.4, 8], [0, 9]]), tip.x, 38, tip.z), 'accent']], 4);
  }
  // The camera hangs under the nose, on three axes.
  const y = -54, z = 74;
  part('camera', 'Camera', '24 megapixels, on three axes', 186, V3(0, -112, 62), [[at(cyl(17, 6), 0, -28, z - 10), 'dark'], [at(cyl(9, 12), 0, -33, z - 10), 'alloy'], [new THREE.TubeGeometry(new THREE.CatmullRomCurve3([V3(0, -36, z - 12), V3(20, -36, z - 13), V3(31, -41, z - 9), V3(32, y, z)]), 40, 4.6, 16), 'alloy'], [at(cyl(9, 8).rotateZ(Math.PI / 2), 30, y, z), 'dark'], [at(roundBox(46, 34, 34, 11, 4), 0, y, z), 'skin'],
    [at(turned([[13, 0], [15.4, 0], [15.4, 13], [14.4, 14], [12, 14], [11, 6], [13, 4]]).map(g => g.rotateX(Math.PI / 2)), 0, y, z + 15), 'dark'], [at(turned([[13.6, 14], [14.9, 13.6], [14.9, 14.4], [13.6, 14.6]]).map(g => g.rotateX(Math.PI / 2)), 0, y, z + 15), 'accent'], [at(new THREE.SphereGeometry(16, 48, 24, 0, TAU, 0, 0.82).rotateX(Math.PI / 2), 0, y, z + 10), 'glass'], [at(roundBox(6, 5, 1.4, 1.4, 0.4), 17, y + 11, z + 17), 'glass']]);
  return { root, parts, explode(t) { root.traverse(o => { if (o.userData.move) o.position.copy(o.userData.move).multiplyScalar(t); }); root.updateMatrixWorld(true); } };
}

// ---- the motor, ten times larger and with a quarter cut away ----
function buildMotor() {
  const m = materials(SKINS.chalk), root = new THREE.Group(), T = 1.5 * Math.PI, F = Math.PI * 0.5, open = f => { const x = ((f - F) % TAU + TAU) % TAU; return x > T; };
  const add = (geo, mat) => { for (const g of [geo].flat()) { const x = new THREE.Mesh(g, m[mat]); x.castShadow = x.receiveShadow = true; root.add(x); } }, cut = p => turned(p.map(([r, y]) => [r * 10, y * 10]), T, F);
  add(cut([[0.0, -3], [15, -3], [16.4, -2], [16.4, 0], [6.2, 0], [6.2, 11.5], [4.6, 11.5], [4.6, -1.5], [0, -1.5]]), 'dark');
  add(cut([[15.2, 1], [16.4, 1], [16.4, 13], [14.5, 15.8], [3, 16.6], [2.55, 16.6], [2.55, 13.8], [13.6, 13.2], [15.2, 12]]), 'alloy'); add(cut([[16.4, 3.4], [16.75, 3.4], [16.75, 5.6], [16.4, 5.6]]), 'accent');
  for (let i = 0; i < 14; i++) { const f = TAU * (i + 0.5) / 14; if (!open(f - 0.19) && !open(f + 0.19)) add(turned([[137, 18], [151, 18], [151, 112], [137, 112]], TAU / 14 - 0.05, f - TAU / 28 + 0.025), 'magnet'); }
  add(cut([[6.3, 3.2], [8, 3.2], [8, 9.8], [6.3, 9.8]]), 'steel');
  for (let i = 0; i < 12; i++) { const f = TAU * (i + 0.5) / 12; if (open(f - 0.12) || open(f + 0.12)) continue; const put = g => g.rotateY(f - Math.PI / 2);
    add(put(roundBox(54, 66, 22, 1, 0.6).translate(106, 65, 0)), 'steel'); add(turned([[128, 32], [135, 32], [135, 98], [128, 98]], TAU / 12 - 0.1, f - TAU / 24 + 0.05), 'steel');
    for (let k = 0; k < 6; k++) { const w = 17 + k * 0.4, h = 39, s = new THREE.Shape(); s.absarc(w - 8, h - 8, 8, 0, Math.PI / 2); s.absarc(-w + 8, h - 8, 8, Math.PI / 2, Math.PI); s.absarc(-w + 8, -h + 8, 8, Math.PI, 1.5 * Math.PI); s.absarc(w - 8, -h + 8, 8, 1.5 * Math.PI, TAU); s.closePath();
      const line = new THREE.CatmullRomCurve3(s.getPoints(8).slice(0, -1).map(v => V3(0, v.y, v.x)), true, 'centripetal'); add(put(new THREE.TubeGeometry(line, 72, 3.6, 8, true).translate(87 + k * 7.4, 65, 0)), 'copper'); } }
  add(new THREE.CylinderGeometry(25, 25, 330, 48).translate(0, 145, 0), 'alloy');
  for (const y of [14, 96]) { add(cut([[2.6, y / 10], [3.2, y / 10], [3.2, y / 10 + 1.7], [2.6, y / 10 + 1.7]]), 'gold'); add(cut([[4, y / 10], [4.55, y / 10], [4.55, y / 10 + 1.7], [4, y / 10 + 1.7]]), 'gold'); for (let i = 0; i < 9; i++) { const f = TAU * i / 9; if (!open(f)) add(new THREE.SphereGeometry(5.4, 20, 14).translate(36 * Math.sin(f), y + 8.5, 36 * Math.cos(f)), 'steel'); } }
  root.updateMatrixWorld(true); return { root };
}

// ---- pictures ----
const studio = (() => { let r, env; return () => { if (!r) { r = new THREE.WebGLRenderer({ antialias: true, alpha: true, preserveDrawingBuffer: true }); r.setPixelRatio(1); r.toneMapping = THREE.ACESFilmicToneMapping; r.shadowMap.enabled = true; r.shadowMap.type = THREE.PCFShadowMap; env = new THREE.PMREMGenerator(r).fromScene(new THREE.RoomEnvironment(), 0.03).texture; } return { r, env }; }; })();
// Takes a picture. Gives the image as a data URL, and `at`, which says where a point of the model is in it (0 to 1).
function shoot(root, { from, to = [0, 0, 0], fov = 24, w, h, light = [-260, 620, 380], power = 2.6, ambient = 0.75, floor = null, shade = 0.35, type = 'image/png', back = null, exposure = 1 }) {
  const { r, env } = studio(), scene = new THREE.Scene(), cam = new THREE.PerspectiveCamera(fov, w / h, 20, 9000), sun = new THREE.DirectionalLight(0xfff4e6, power), rim = new THREE.DirectionalLight(0x9cc4ff, power * 0.55);
  cam.position.set(...from); cam.lookAt(...to); cam.updateMatrixWorld(); scene.environment = env; scene.environmentIntensity = ambient; if (back != null) scene.background = new THREE.Color(back);
  sun.position.set(...light); sun.castShadow = true; sun.shadow.mapSize.set(4096, 4096); sun.shadow.radius = 7; sun.shadow.bias = -0.0004; sun.shadow.normalBias = 0.6; Object.assign(sun.shadow.camera, { left: -480, right: 480, top: 480, bottom: -480, near: 10, far: 2400 }); rim.position.set(420, 260, -520); scene.add(root, sun, rim);
  if (floor != null) { const g = new THREE.Mesh(new THREE.PlaneGeometry(6000, 6000).rotateX(-Math.PI / 2), new THREE.ShadowMaterial({ opacity: shade })); g.position.y = floor; g.receiveShadow = true; scene.add(g); }
  r.toneMappingExposure = exposure; r.setSize(w, h, false); r.render(scene, cam); const src = r.domElement.toDataURL(type, 0.9); scene.remove(root);
  return { src, w, h, at: v => { const p = v.clone().project(cam); return [(p.x + 1) / 2, (1 - p.y) / 2]; } };
}

// ---- line drawings ----
// Looks at the model along a direction and gives its visible lines as an SVG path, in millimetres. An edge is a line where the surface
// bends sharply, or where it turns away from the eye. A depth picture of the model says which parts of the lines are hidden.
function drawing(root, dir, up, { res = 3, bend = 32 } = {}) {
  const { r } = studio(), z = V3(...dir).normalize(), x = V3(...up).cross(z).normalize(), y = z.clone().cross(x), segs = [], box = [1e9, 1e9, -1e9, -1e9], min = Math.cos(bend * Math.PI / 180), turns = n => { const [p, q] = n.map(v => v.dot(z)); return (p > 1e-3 && q < 1e-3) || (q > 1e-3 && p < 1e-3); };
  root.updateMatrixWorld(true);
  root.traverse(o => { if (!o.isMesh) return; const g = o.geometry.index ? o.geometry.toNonIndexed() : o.geometry, P = g.attributes.position, N = g.attributes.normal, edges = new Map(), flip = new THREE.Matrix3().getNormalMatrix(o.matrixWorld);
    for (let i = 0; i < P.count; i += 3) {
      const w = [0, 1, 2].map(k => V3().fromBufferAttribute(P, i + k).applyMatrix4(o.matrixWorld)), p = w.map(v => [v.dot(x), v.dot(y), v.dot(z)]), f = w[1].clone().sub(w[0]).cross(w[2].clone().sub(w[0])); if (f.lengthSq() < 1e-9) continue; f.normalize();
      for (const q of p) { box[0] = Math.min(box[0], q[0]); box[1] = Math.min(box[1], q[1]); box[2] = Math.max(box[2], q[0]); box[3] = Math.max(box[3], q[1]); }
      const s = [0, 1, 2].map(k => { const t = V3().fromBufferAttribute(N, i + k).applyMatrix3(flip).dot(z); return Math.abs(t) < 1e-6 ? 0 : t; }), flat = Math.max(...s) - Math.min(...s) < 1e-5, cross = [];
      for (let k = 0; k < 3; k++) { const l = (k + 1) % 3; if (s[k] < 0 !== s[l] < 0 && Math.abs(s[k] - s[l]) > 1e-5) { const t = s[k] / (s[k] - s[l]); cross.push(p[k].map((v, n) => v + (p[l][n] - v) * t)); }
        const key = [w[k], w[l]].map(v => `${Math.round(v.x * 50)},${Math.round(v.y * 50)},${Math.round(v.z * 50)}`), id = key[0] < key[1] ? key.join('|') : key[1] + '|' + key[0]; if (key[0] === key[1]) continue; const e = edges.get(id); e ? (e.n.push(f), e.flat &&= flat) : edges.set(id, { a: p[k], b: p[l], n: [f], flat }); }
      if (cross.length === 2) segs.push(cross);
    }
    for (const e of edges.values()) if (e.n.length === 1 || Math.abs(e.n[0].dot(e.n[1])) < min || (e.flat && turns(e.n))) segs.push([e.a, e.b]); });
  const pad = 4, W = Math.ceil((box[2] - box[0] + 2 * pad) * res), H = Math.ceil((box[3] - box[1] + 2 * pad) * res), cam = new THREE.OrthographicCamera(0, W / res, H / res, 0, 0, 8000), eye = V3().addScaledVector(x, box[0] - pad).addScaledVector(y, box[1] - pad).addScaledVector(z, 3000);
  cam.matrixAutoUpdate = false; cam.matrix.makeBasis(x, y, z).setPosition(eye); cam.matrixWorld.copy(cam.matrix); cam.matrixWorldInverse.copy(cam.matrix).invert(); cam.matrixWorldAutoUpdate = false;
  const target = new THREE.WebGLRenderTarget(W, H, { type: THREE.FloatType, minFilter: THREE.NearestFilter, magFilter: THREE.NearestFilter }), scene = new THREE.Scene(); scene.add(root);
  scene.overrideMaterial = new THREE.ShaderMaterial({ side: THREE.DoubleSide, vertexShader: 'varying float d; void main(){ vec4 p = modelViewMatrix * vec4(position, 1.); d = p.z; gl_Position = projectionMatrix * p; }', fragmentShader: 'varying float d; void main(){ gl_FragColor = vec4(d, 0., 0., 1.); }' });
  const old = r.getClearColor(new THREE.Color()).clone(), alpha = r.getClearAlpha(); r.setRenderTarget(target); r.setClearColor(0x000000, 0); r.clear(); r.render(scene, cam); const depth = new Float32Array(W * H * 4); r.readRenderTargetPixels(target, 0, 0, W, H, depth); r.setRenderTarget(null); r.setClearColor(old, alpha); scene.remove(root); target.dispose();
  const seen = (px, py, pz) => { const i = Math.round((px - box[0] + pad) * res - 0.5), j = Math.round((py - box[1] + pad) * res - 0.5), d = pz - 3000 + 0.7; for (let a = -1; a < 2; a++) for (let b = -1; b < 2; b++) { const k = ((j + b) * W + i + a) * 4; if (depth[k + 3] === 0 || depth[k] <= d) return true; } return false; };
  // Keep the parts of the lines that are seen, and join them to long strokes.
  const ends = new Map(), key = q => `${Math.round(q[0] * 20)},${Math.round(q[1] * 20)}`, lines = [], done = new Set();
  for (const [a, b] of segs) { const L = Math.hypot(b[0] - a[0], b[1] - a[1]); if (L < 0.02) continue; const n = Math.max(1, Math.ceil(L * res / 1.5)); let start = null; const q = t => a.map((v, i) => v + (b[i] - v) * t);
    for (let i = 0; i <= n; i++) { const on = i < n && seen(...q((i + 0.5) / n)); if (on && start == null) start = i / n; if (!on && start != null) { const s = [q(start), q(i / n)], id = [key(s[0]), key(s[1])].sort().join('|'); start = null; if (key(s[0]) === key(s[1]) || done.has(id)) continue; done.add(id); lines.push(s); for (const e of s) { const k = key(e); ends.has(k) ? ends.get(k).push(lines.length - 1) : ends.set(k, [lines.length - 1]); } } } }
  const used = new Uint8Array(lines.length); let d = '';
  for (let i = 0; i < lines.length; i++) { if (used[i]) continue; used[i] = 1; const chain = [...lines[i]];
    for (const way of [1, 0]) for (;;) { const tip = way ? chain.at(-1) : chain[0], prev = way ? chain.at(-2) : chain[1], k = key(tip); let best = -1, turn = 0.6, next; for (const j of ends.get(k)) if (!used[j]) { const o = key(lines[j][0]) === k ? lines[j][1] : lines[j][0], u = [tip[0] - prev[0], tip[1] - prev[1]], v = [o[0] - tip[0], o[1] - tip[1]], c = (u[0] * v[0] + u[1] * v[1]) / (Math.hypot(...u) * Math.hypot(...v) || 1); if (c > turn) { turn = c; best = j; next = o; } } if (best < 0) break; used[best] = 1; way ? chain.push(next) : chain.unshift(next); }
    const len = chain.reduce((s, q, n) => n ? s + Math.hypot(q[0] - chain[n - 1][0], q[1] - chain[n - 1][1]) : 0, 0); if (len < 0.5) continue; const slim = thin(chain, 0.05); d += 'M' + slim.map(q => `${+q[0].toFixed(2)} ${+(-q[1]).toFixed(2)}`).join('L'); }
  return { d, box: { x: box[0], y: -box[3], w: box[2] - box[0], h: box[3] - box[1] }, at: v => [v.dot(x), -v.dot(y)] };
}
function thin(p, e) { if (p.length < 3) return p; const a = p[0], b = p.at(-1), L = Math.hypot(b[0] - a[0], b[1] - a[1]); let m = 0, k = 0; for (let i = 1; i < p.length - 1; i++) { const d = L ? Math.abs((b[0] - a[0]) * (a[1] - p[i][1]) - (a[0] - p[i][0]) * (b[1] - a[1])) / L : Math.hypot(p[i][0] - a[0], p[i][1] - a[1]); if (d > m) { m = d; k = i; } } return m > e ? [...thin(p.slice(0, k + 1), e).slice(0, -1), ...thin(p.slice(k), e)] : [a, b]; }
