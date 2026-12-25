/* Babi Libre — la ville (5) : les grands magasins. Cap Sud et Carrefour à Marcory, Auchan sur la route de la Riviera, la Boutique Mama Africa au Plateau */
(() => {
const G = window.G, T = THREE, W = G.W, L = G.L, put = G.put, hex = G.hex, k = W.k, { at, strip, KH, PI, label } = k, R = G.rng(4711), pick = a => a[Math.floor(R()*a.length)];

/* ================= enseignes : images de assets/magasins.webp ================= */
let matM = null;
const matMag = () => matM || (matM = G.lit(new T.MeshStandardMaterial({ map: G.magT, alphaTest: .5, roughness: .5, vertexColors: true }), s => {
  s.vertexShader = s.vertexShader.replace('#include <common>', '#include <common>\nattribute float aE; varying float vE;').replace('#include <begin_vertex>', '#include <begin_vertex>\nvE = aE;');
  s.fragmentShader = s.fragmentShader.replace('#include <common>', '#include <common>\nvarying float vE; uniform float uNight;').replace('#include <emissivemap_fragment>', 'totalEmissiveRadiance += diffuseColor.rgb * (vE > 1. ? (vE-1.)*mix(1., 1.25, uNight) : vE*uNight*1.6);'); }));
/* e < 1 : éclairée la nuit ; e > 1 : lumineuse jour et nuit. ep : épaisseur des lettres */
class Mag {
  constructor(m) { this.P = []; this.N = []; this.U = []; this.C = []; this.E = []; this.I = []; this.m = m || new T.Matrix4(); }
  q(id, x, y, z, w, h, o = {}) { const r = G.magR[id]; if (!r) throw Error('magasins '+id); const H = h || w/r[4], [a0, b0, a1, b1] = o.crop || [0, 0, 1, 1], e = .0003, u0 = r[0]+e+(r[2]-2*e)*a0, u1 = r[0]+e+(r[2]-2*e)*a1, v0 = r[1]+e+(r[3]-2*e)*b0, v1 = r[1]+e+(r[3]-2*e)*b1, M = this.m.clone().multiply(new T.Matrix4().compose(new T.Vector3(x, y, z), new T.Quaternion().setFromEuler(new T.Euler(o.rx || 0, o.yaw || 0, 0, 'YXZ')), new T.Vector3(1, 1, 1))), v = new T.Vector3();
    for (let c = o.ep || 0; c >= 0; c--) { const i = this.P.length/3, K = c ? o.tr || [.16, .16, .18] : o.c || [1, 1, 1]; for (const [a, b, U, V] of [[-w/2, -H/2, u0, v1], [w/2, -H/2, u1, v1], [w/2, H/2, u1, v0], [-w/2, H/2, u0, v0]]) { v.set(a, b, -c*.045).applyMatrix4(M); this.P.push(v.x, v.y, v.z); v.set(0, 0, 1).transformDirection(M); this.N.push(v.x, v.y, v.z); this.U.push(U, V); this.C.push(...K.map(t => t**2.2)); this.E.push(c ? 0 : o.e ?? .8); } this.I.push(i, i+1, i+2, i, i+2, i+3); } return this; }
  mesh() { const b = new T.BufferGeometry(); for (const [n, a, s] of [['position', this.P, 3], ['normal', this.N, 3], ['uv', this.U, 2], ['color', this.C, 3], ['aE', this.E, 1]]) b.setAttribute(n, new T.Float32BufferAttribute(a, s)); b.setIndex(this.I); const m = new T.Mesh(b, matMag()); m.receiveShadow = true; m.name = 'enseignes'; return m; }
}
G.Mag = Mag;
/* vitres : transparentes, reflets du ciel */
class Vitre { constructor(m) { this.P = []; this.N = []; this.I = []; this.m = m; } q(a, b, c, d) { const v = new T.Vector3(), i = this.P.length/3, n = new T.Vector3(b[0]-a[0], b[1]-a[1], b[2]-a[2]).cross(new T.Vector3(d[0]-a[0], d[1]-a[1], d[2]-a[2])).normalize().transformDirection(this.m); for (const p of [a, b, c, d]) { v.set(...p).applyMatrix4(this.m); this.P.push(v.x, v.y, v.z); this.N.push(n.x, n.y, n.z); } this.I.push(i, i+1, i+2, i, i+2, i+3); }
  mesh() { if (!this.I.length) return null; const b = new T.BufferGeometry(); b.setAttribute('position', new T.Float32BufferAttribute(this.P, 3)); b.setAttribute('normal', new T.Float32BufferAttribute(this.N, 3)); b.setIndex(this.I); const m = new T.Mesh(b, Vitre.mat || (Vitre.mat = G.lit(new T.MeshStandardMaterial({ color: 0x8fa6b4, transparent: true, opacity: .16, roughness: .05, metalness: .35, depthWrite: false })))); m.renderOrder = 3; m.name = 'vitres'; return m; } }

/* ================= objets ================= */
/* chariot de supermarché : poignée côté -z */
const caddie = G.caddie = (g, q = 1, col = [.10, .28, .72], plein = 0) => { const ac = () => g.mat(L.flat, [.66, .69, .73], { r: .28, m: .8 }), n = q ? 5 : 4, r = q ? .011 : .02, B = [[-.21, .46, -.34], [.21, .46, -.34], [.21, .52, .38], [-.21, .52, .38]], H = [[-.28, .98, -.42], [.28, .98, -.42], [.24, .92, .48], [-.24, .92, .48]]; ac(); for (const P of [B, H]) for (let i = 0; i < 4; i++) g.tube(P[i], P[(i+1)%4], r*1.3, n); const l = (a, b, t) => a.map((v, i) => v+(b[i]-v)*t), m = q ? 7 : 2; for (let i = 0; i < 4; i++) { const N = i%2 ? m : Math.max(2, m-3); for (let j = 0; j < N; j++) g.tube(l(B[i], B[(i+1)%4], j/N), l(H[i], H[(i+1)%4], j/N), r*.7, 3); if (q) for (const t of [.33, .66]) g.tube(l(B[i], H[i], t), l(B[(i+1)%4], H[(i+1)%4], t), r*.7, 3); } if (q) for (let j = 1; j < 6; j++) g.tube(l(B[0], B[3], j/6), l(B[1], B[2], j/6), r*.7, 3);
  for (const s of [-1, 1]) { g.tube([s*.23, .14, .40], [s*.23, .14, -.34], .014, n); g.tube([s*.23, .14, -.34], [s*.25, .98, -.42], .014, n); g.tube([s*.23, .14, .30], [s*.21, .5, .30], .012, n); g.tube([s*.28, .98, -.42], [s*.27, 1.03, -.52], .014, n); } g.mat(L.flat, col, { r: .4 }); g.tube([-.28, 1.03, -.52], [.28, 1.03, -.52], .02, 6); g.mat(L.flat, [.08, .08, .09], { r: .8 }); for (const s of [-.23, .23]) for (const z of [-.32, .38]) { g.push(s, .065, z, 0, 1, 0, PI/2); g.cyl(0, -.014, 0, .062, .062, .028, q ? 10 : 6); g.pop(); }
  if (plein) { const C = [[.86, .24, .12], [.95, .78, .2], [.2, .55, .3], [.92, .9, .84], [.2, .4, .75], [.55, .3, .16]]; for (let i = 0; i < 9; i++) { g.mat(L.flat, C[i%6], { r: .45 }); const x = -.13+(i%3)*.13, z = -.2+(i/3|0)*.22, h = .16+((i*5)%4)*.07; g.box(x-.055, .5+z*.05, z-.08, x+.055, .5+h, z+.08); } } };
G.def('caddie', (g, q) => caddie(g, q), { near: 14, far: 90, r: 1 });
G.def('caddier', (g, q) => caddie(g, q, [.86, .10, .12]), { near: 14, far: 90, r: 1 });
/* bac blanc et sa plante */
const bac = (g, x, z, s = 1, c = [.93, .93, .91]) => { g.mat(L.flat, c, { r: .45 }); g.lathe(x, 0, z, [[.24*s, 0], [.30*s, .02], [.38*s, .72*s], [.34*s, .74*s], [.30*s, .66*s]], 14); g.mat(L.dirt, [.5, .36, .25]); g.cyl(x, .6*s, z, .31*s, .31*s, .05, 10); for (let i = 0; i < 11; i++) { const a = i*2.4, r = .42*s; g.sign('palm', x+Math.cos(a)*r, (1.12+.16*(i%4))*s, z+Math.sin(a)*r, 1.35*s, .4*s, { yaw: -a, rz: .75 }); } };

/* enlève arbres, buissons et leurs troncs d’un rectangle */
const degage = (x0, z0, x1, z1) => { const d = (x, z) => x > x0 && x < x1 && z > z0 && z < z1; for (const n of ['arbre', 'palmier', 'buisson', 'herbe', 'rocher', 'cailloux']) { const p = G.PF[n]; p.list = p.list.filter(i => !d(i.x, i.z)); } for (const c of W.grid.values()) for (const o of c) if (o.r !== undefined && o.r < .6 && d(o.x, o.z)) o.off = 1; };

/* ================= un magasin : repère local, façade vers +z, a le long de la façade ================= */
const LISTE = W.magasins = [], POSE = [], AUTOS = ['sportage', 'corolla', 'xtrail', 'golf', 'tucson', 'clio', 'range', 'accord', 'swift', 'p508', 'classec', 'outlander', 'serie5'];
let na = 0;
const magasin = (o, dessin) => { const { id, x, z, yaw, w, d, h, porte: dp } = o, c = Math.round(Math.cos(yaw)), s = Math.round(Math.sin(yaw)), P = (a, b) => [x+a*c+b*s, z-a*s+b*c], g = at(...P(0, -d/2)), m = new T.Matrix4().compose(new T.Vector3(x, KH, z), new T.Quaternion().setFromAxisAngle(new T.Vector3(0, 1, 0), yaw), new T.Vector3(1, 1, 1)), mg = new Mag(m), vi = new Vitre(m);
  const rect = (a0, b0, a1, b1) => { const p = P(a0, b0), q = P(a1, b1); return [Math.min(p[0], q[0]), Math.min(p[1], q[1]), Math.max(p[0], q[0]), Math.max(p[1], q[1])]; }, sol = (a0, b0, a1, b1, l, bf, dy = .012, pas = 8) => { const r = rect(a0, b0, a1, b1); strip(r[0], r[1], r[2], r[3], l, bf, KH+dy, pas); };
  const zone = rect(-w/2-6, -d-5, w/2+6, o.avant); degage(...zone); W.zones.push(rect(-w/2-8, -2, w/2+8, o.avant+4));
  const box = (a0, b0, a1, b1, H, tag) => { const q = P((a0+a1)/2, (b0+b1)/2); return W.box(q[0], q[1], Math.abs(a1-a0)/2, Math.abs(b1-b0)/2, yaw, H, tag); }, cyl = (a, b, r, H) => { const q = P(a, b); W.cyl(q[0], q[1], r, H); }, objet = (n, a, b, y = 0, sc = 1, t) => { const q = P(a, b); return put(n, q[0], KH, q[1], yaw+y, sc, t); };
  const B = { o, g, mg, vi, P, sol, box, cyl, objet, yaw, L };
  /* hall vitré en retrait : sol clair, plafond éclairé, image du rayon au fond */
  B.hall = (a0, a1, H, D, img, n, opt = {}) => { g.mat(L.flat, [.80, .78, .74], { r: .25 }); g.quad([a0, .02, 0], [a1, .02, 0], [a1, .02, -D], [a0, .02, -D]); g.mat(L.flat, [.90, .89, .86], { r: .8 }); g.quad([a0, H, -D], [a1, H, -D], [a1, H, 0], [a0, H, 0]); g.quad([a0, 0, 0], [a0, 0, -D], [a0, H, -D], [a0, H, 0]); g.quad([a1, 0, -D], [a1, 0, 0], [a1, H, 0], [a1, H, -D]); g.mat(L.flat, [1, .93, .78], { b: .96 }); for (let a = a0+1.4; a < a1-1; a += 3.1) for (let b = .7; b < D; b += 1.5) g.quad([a-.6, H-.02, -b-.1], [a+.6, H-.02, -b-.1], [a+.6, H-.02, -b+.1], [a-.6, H-.02, -b+.1]); const l = (a1-a0)/n; for (let i = 0; i < n; i++) mg.q(img[i%img.length], a0+(i+.5)*l, H/2, -D+.02, l, H, { e: opt.e || 1.62 });
    const al = opt.al || [.13, .14, .16]; g.mat(L.flat, al, { r: .35, m: .5 }); const pas = opt.pas || 2.6, N = Math.round((a1-a0)/pas); for (let i = 0; i <= N; i++) { const a = a0+(a1-a0)*i/N; g.box(a-.05, 0, -.10, a+.05, H, .04, { f: 'xXZ' }); } for (const y of [0, opt.im ?? 2.6]) g.box(a0, y, -.08, a1, y+.12, .03, { f: 'yYZ' }); g.box(a0, H-.14, -.08, a1, H, .04, { f: 'yZ' }); vi.q([a0, 0, -.02], [a1, 0, -.02], [a1, H, -.02], [a0, H, -.02]); };
  /* portes coulissantes : cadre clair et bandes de sécurité */
  B.portes = (a, H = 2.6, l = 3.4) => { g.mat(L.flat, [.75, .77, .8], { r: .25, m: .8 }); for (const t of [-l/2, 0, l/2]) g.box(a+t-.06, 0, -.02, a+t+.06, H, .1, {}); g.box(a-l/2-.06, H, -.02, a+l/2+.06, H+.34, .16); g.mat(L.flat, [.95, .95, .95], { r: .5 }); for (const t of [-l/4, l/4]) g.quad([a+t-l/4+.1, 1.1, .055], [a+t+l/4-.1, 1.1, .055], [a+t+l/4-.1, 1.18, .055], [a+t-l/4+.1, 1.18, .055]); g.mat(L.flat, [.16, .85, .35], { b: .96 }); g.box(a-.12, H+.1, .16, a+.12, H+.2, .18, { f: 'Z' }); g.mat(L.flat, [.16, .16, .17], { r: .95 }); g.box(a-l/2, .02, .2, a+l/2, .035, 1.9, { f: 'Y' }); };
  B.murs = (c, o2 = {}) => { g.mat(o2.l ?? L.plaster, c, { r: .85 }); g.box(-w/2, 0, -d, w/2, h, 0, { f: 'xXzY', ab: .7 }); g.mat(L.flat, [.62, .64, .66], { r: .6 }); for (const [a, b] of [[-w*.25, -d*.4], [w*.2, -d*.6], [w*.05, -d*.3]]) { g.box(a-2, h, b-1.3, a+2, h+1.5, b+1.3); } box(-w/2, -d, w/2, -.1, h); const f = P(0, -d/2); W.fp.push([f[0], f[1], w, d, yaw]); };
  B.bornes = (a0, a1, b, pas = 2.5) => { for (let a = a0; a <= a1+.01; a += pas) { if (Math.abs(a-o.porte) < 1.7) continue; g.mat(L.flat, [.60, .62, .64], { r: .3, m: .6 }); g.cyl(a, 0, b, .11, .11, .95, 10); g.mat(L.flat, [.9, .9, .92], { r: .3 }); g.cyl(a, .78, b, .118, .118, .07, 10); cyl(a, b, .13, 1); } };
  B.jardiniere = (a0, b0, a1, b1, H = .55, c2 = [.86, .82, .74]) => { g.mat(L.block, c2); g.box(a0, 0, b0, a1, H, b1, { ab: .7 }); g.mat(L.grass, [.8, .9, .7]); g.box(a0+.12, H, b0+.12, a1-.12, H+.02, b1-.12, { f: 'Y' }); box(a0, b0, a1, b1, H); for (let i = 0, n = Math.max(2, Math.round((a1-a0)*(b1-b0)/1.6)); i < n; i++) { const q = P(R.r(a0+.4, a1-.4), R.r(b0+.4, b1-.4)); put(i%4 === 3 ? 'herbe' : 'buisson', q[0], KH+H-.1, q[1], R()*6, R.r(.7, 1.05), pick([[.85, 1.05, .75], [1, 1, .8], [.75, 1, .7]])); } };
  B.palme = (a, b, s2 = R.r(.95, 1.15)) => { objet('palmier', a, b, R()*6, s2); cyl(a, b, .3, 5); };
  /* parking : colonnes de places [b de départ, sens], allées d’enrobé, voitures garées, réverbères */
  B.parking = (a0, a1, cols, bmax, taux, lampes = 26) => { sol(a0, cols[0][0]-.4, a1, bmax, L.asphalt, () => .04); const y = .026; g.mat(L.flat, [.90, .90, .86], { r: .8 }); const n = Math.floor((a1-a0-2)/2.7), e0 = a0+(a1-a0-n*2.7)/2; for (const [b, sens] of cols) { for (let i = 0; i <= n; i++) { const a = e0+i*2.7; g.quad([a-.055, y, b+5.2], [a+.055, y, b+5.2], [a+.055, y, b], [a-.055, y, b]); } const f = sens > 0 ? b : b+5.2; g.quad([e0, y, f+.055], [e0+n*2.7, y, f+.055], [e0+n*2.7, y, f-.055], [e0, y, f-.055]); }
    const L2 = []; for (const [b, sens] of cols) for (let i = 0; i < n; i++) if (Math.abs(e0+(i+.5)*2.7-o.porte) > 4.2) L2.push([e0+(i+.5)*2.7, b+2.6, sens]); for (let i = 0; i < taux && L2.length; i++) { const [a, b, sens] = L2.splice(Math.floor(R()*L2.length), 1)[0], q = P(a, b); W.park.push([AUTOS[na++%AUTOS.length], q[0], q[1], yaw+(sens > 0 ? 0 : PI)+(R() < .25 ? PI : 0), na]); }
    g.mat(L.flat, [.93, .93, .9], { r: .8 }); const pa = o.porte, b0 = cols[0][0]-.4; for (let i = 0; i < 6; i++) { const a = pa-2.5+i; g.quad([a, y, b0+4.6], [a+.5, y, b0+4.6], [a+.5, y, b0+.2], [a, y, b0+.2]); } for (let a = a0+4; a < a1; a += lampes) { objet('lampadaire', a, bmax-.8, PI); cyl(a, bmax-.8, .15, 8); } };
  /* totem au bord de la route */
  B.totem = (a, b, img, w2, c2, H = 9) => { g.push(a, 0, b, PI/2); g.mat(L.flat, [.4, .42, .45], { r: .4, m: .5 }); g.box(-.18, 0, -.18, .18, H-1, .18); g.mat(L.flat, c2, { r: .35 }); const hh = w2/G.magR0(img)*1.0+.5; g.box(-w2/2-.3, H-hh, -.16, w2/2+.3, H, .16); g.pop(); const m0 = mg.m; mg.m = m0.clone().multiply(new T.Matrix4().compose(new T.Vector3(a, 0, b), new T.Quaternion().setFromAxisAngle(new T.Vector3(0, 1, 0), PI/2), new T.Vector3(1, 1, 1))); mg.q(img, 0, H-hh/2, .18, w2, 0, { e: .9 }); mg.q(img, 0, H-hh/2, -.18, w2, 0, { e: .9, yaw: PI }); mg.m = m0; cyl(a, b, .3, 6); };
  g.push(x, KH, z, yaw); dessin(B, g); g.pop(); const q = P(dp, 1.5); W.portes.push({ s: id, x: q[0], y: KH+.95, z: q[1], yaw }); label(o.nom, ...P(0, -d/2)); POSE.push([mg, vi]); LISTE.push({ id, nom: o.nom, x, z, yaw, w, d, P, porte: q, avant: o.avant, chariots: o.chariots || 0, garde: P(dp-3, 1.8), dp, al: o.al }); };
G.magR0 = id => G.magR[id][4];

/* ---------- Cap Sud, Marcory ---------- */
magasin({ id: 'capsud', nom: 'Cap Sud', x: 288, z: 66, yaw: -PI/2, w: 66, d: 34, h: 11.5, porte: 3, avant: 52, al: [21.8, 39.2] }, (B, g) => { const { mg, vi, box } = B;
  B.murs([.80, .77, .71]); B.sol(-34, 0, 34, 13.6, L.walk, null, .012); B.parking(-33, 33, [[14, 1], [25.6, -1], [30.8, 1], [42.4, -1]], 51.5, 20);
  // façade : fond sombre au-dessus des vitrines
  g.mat(L.flat, [.09, .11, .14], { r: .35, m: .2 }); g.quad([-14, 4.6, 0], [33, 4.6, 0], [33, 11.5, 0], [-14, 11.5, 0]);
  // aile gauche : cadre doré, bois sombre, liseré lumineux, liste des rayons
  g.mat(L.flat, [.80, .54, .20], { r: .4, m: .15 }); g.box(-33, 0, 0, -14, 12.4, .9, { f: 'xXYZ', ab: .8 }); g.box(-33, 11.5, -3, -14, 12.4, 0, { f: 'xXYz' }); g.mat(L.flat, [.16, .09, .06], { r: .8 }); g.box(-31.4, .9, .9, -16.2, 11.4, .94, { f: 'Z' }); for (let i = 0; i < 26; i++) { g.mat(L.wood, i%2 ? [.40, .24, .15] : [.34, .20, .13], { r: .7 }); const a = -31.1+i*.578; g.box(a, .9, .9, a+.40, 11.4, 1.08, { f: 'xXZ', rot: 1 }); } g.mat(L.flat, [1, .80, .34], { b: .96 }); for (const [a, b, e, f] of [[-31.7, .6, -31.5, 11.7], [-16.1, .6, -15.9, 11.7], [-31.7, 11.5, -15.9, 11.7]]) g.box(a, b, .9, e, f, 1.02, { f: 'Z' }); mg.q('capliste', -24, 6.4, 1.14, 7.6, 0, { e: .95, ep: 2 }); box(-33, 0, -14, 1.1, 12);
  // rotonde vitrée
  const F = a => 3.6*(1-((a-4)/18)**2), n = 18, X = i => -14+36*i/n; for (let i = 0; i < n; i++) { const a = X(i), b = X(i+1), za = F(a), zb = F(b); for (let j = 0; j < 4; j++) { const y0 = 5.2+j*2, y1 = y0+2, v = .85+.3*R(); g.mat(L.flat, [.075*v, .10*v, .14*v], { r: .07, m: .35 }); g.quad([a, y0, za], [b, y0, zb], [b, y1, zb], [a, y1, za]); } g.mat(L.flat, [.14, .16, .19], { r: .3, m: .6 }); g.box(a-.05, 5.2, za-.05, a+.05, 13.2, za+.08, { f: 'xXZ' }); for (let j = 0; j <= 4; j++) g.tube([a, 5.2+j*2, za+.02], [b, 5.2+j*2, zb+.02], .05, 4); g.mat(L.flat, [.3, .32, .35], { r: .6 }); g.quad([a, 13.2, za], [b, 13.2, zb], [b, 13.2, -6], [a, 13.2, -6]); } for (const a of [-14, 22]) { g.mat(L.flat, [.11, .13, .16], { r: .4 }); g.box(a-.05, 5, -6, a+.05, 13.2, .1, { f: 'xXz' }); } g.box(-14, 11.4, -6.05, 22, 13.2, -6, { f: 'z' });
  mg.q('capsud', 4, 9.35, 3.95, 17.2, 0, { e: .95, ep: 4, tr: [.55, .56, .60] });
  // auvent courbe et ses spots
  const A = a => 7.4*(1-((a-5)/26)**2)+.4, m = 22, Y = i => -19+48*i/m; for (let i = 0; i < m; i++) { const a = Y(i), b = Y(i+1), za = Math.max(.3, A(a)), zb = Math.max(.3, A(b)); g.mat(L.flat, [.82, .74, .62], { r: .5 }); g.quad([a, 4.35, 0], [b, 4.35, 0], [b, 4.35, zb], [a, 4.35, za]); g.mat(L.flat, [.88, .87, .85], { r: .4 }); g.quad([a, 4.95, za], [b, 4.95, zb], [b, 4.95, 0], [a, 4.95, 0]); g.quad([a, 4.35, za], [b, 4.35, zb], [b, 4.95, zb], [a, 4.95, za]); if (i%2) for (const t of [.35, .75]) { g.mat(L.flat, [1, .86, .6], { b: .96 }); const zc = za*t; if (zc > .8) g.cyl(a, 4.31, zc, .13, .13, .03, 8, {}); if (zc > .8) { g.push(a, 4.33, zc, 0, 1, PI); g.cyl(0, 0, 0, .14, .14, .02, 10); g.pop(); } } }
  B.hall(-14, 32.6, 4.35, 3, ['vcap2', 'vcap', 'vcap2'], 3, { im: 2.75 }); B.portes(3); g.mat(L.flat, [.10, .11, .13], { r: .3, m: .4 }); for (const a of [-13.6, -5, 11, 20, 29]) { g.box(a-.35, 0, -.1, a+.35, 4.35, .5); box(a-.35, 0, a+.35, .5, 4); }
  // aile droite : lames de bois clair
  for (let i = 0; i < 20; i++) { g.mat(L.wood, i%2 ? [.70, .42, .24] : [.62, .36, .20], { r: .7 }); const a = 22.2+i*.54; g.box(a, 5, 0, a+.34, 11.8, .5, { f: 'xXYZy', rot: 1 }); }
  B.jardiniere(-32, 3, -16, 5.6); B.jardiniere(23, 7.4, 32, 9.6); B.palme(-29, 9); B.palme(-17, 10); B.palme(27, 11.4); B.palme(32, 3.4, .9); B.bornes(-9, 17, 12.4, 2.6); B.totem(-30, 50, 'capsud', 5.4, [.09, .11, .14]); });

/* ---------- Carrefour, Marcory ---------- */
magasin({ id: 'carrefour', nom: 'Carrefour', x: 413, z: -88, yaw: -PI/2, w: 68, d: 34, h: 11.2, porte: 0, avant: 51, chariots: 1, al: [21.4, 38.2] }, (B, g) => { const { mg, box } = B;
  B.murs([.90, .91, .92]); B.sol(-35, 0, 35, 12.6, L.walk, null, .012); B.parking(-34, 34, [[13, 1], [24.6, -1], [29.8, 1], [41.4, -1]], 50, 20);
  // bardage blanc en lames
  for (let j = 0; j < 12; j++) { g.mat(L.flat, j%2 ? [.93, .94, .95] : [.90, .91, .925], { r: .55 }); g.quad([-24, 5.2+j*.52, .30], [26, 5.2+j*.52, .30], [26, 5.2+(j+1)*.52, .34], [-24, 5.2+(j+1)*.52, .34]); } g.mat(L.flat, [.95, .95, .96], { r: .5 }); g.box(-24.2, 11.3, -.4, 26.2, 11.9, .5); g.box(-24.3, 0, 0, -24, 11.9, .5, { f: 'xXZ' }); g.box(26, 0, 0, 26.3, 11.9, .5, { f: 'xXZ' }); g.mat(L.plaster, [.70, .71, .72]); g.quad([-34, 0, 0], [-24, 0, 0], [-24, 11.2, 0], [-34, 11.2, 0], { ao: [.6, .6, 1, 1] }); g.quad([26, 0, 0], [34, 0, 0], [34, 11.2, 0], [26, 11.2, 0], { ao: [.6, .6, 1, 1] }); g.mat(L.flat, [.56, .58, .6], { r: .5 }); for (const a of [-31, -27.6, 28.6, 31.4]) g.box(a-.04, 0, 0, a+.04, 11.2, .05, { f: 'xXZ' });
  // portique rouge
  g.mat(L.flat, [.84, .07, .10], { r: .35 }); g.box(-20.4, 4.7, 0, 24.4, 6.0, 1.5); g.box(-20.4, 0, 0, -19, 4.7, 1.5, { ab: .8 }); g.box(23, 0, 0, 24.4, 4.7, 1.5, { ab: .8 }); box(-20.4, 0, -19, 1.5, 5); box(23, 0, 24.4, 1.5, 5); g.mat(L.flat, [1, .92, .76], { b: .96 }); for (let a = -16; a < 23; a += 4.2) { g.push(a, 4.68, .8, 0, 1, PI); g.cyl(0, 0, 0, .16, .16, .02, 10); g.pop(); }
  B.hall(-19, 23, 4.7, 3, ['vsuper3', 'vsuper'], 3, { al: [.55, .57, .6], im: 2.75 }); B.portes(0, 2.6, 4); g.mat(L.flat, [.58, .60, .62], { r: .5 }); for (const a of [-9.5, 9.5]) { g.box(a-.8, 0, -.1, a+.8, 4.7, .6); box(a-.8, 0, a+.8, .6, 4.7); }
  mg.q('carrefour', 1.5, 8.55, .55, 19.6, 0, { e: .95, ep: 4, tr: [.70, .72, .76] });
  // grand panneau « Bienvenue »
  g.mat(L.flat, [.078, .24, .62], { r: .4 }); g.box(-24.4, 0, .5, -21, 8.2, 1.6); box(-24.4, .5, -21, 1.6, 8); mg.q('bienvenue', -22.7, 4.1, 1.64, 1.75, 7.5, { e: .95 });
  // caddies rangés
  for (const [r, a0, m] of [[0, -18, 11], [1, -18, 9], [2, -18, 10]]) for (let i = 0; i < m; i++) B.objet('caddie', a0+i*.30+r*.1, 3.4+r*.9, PI/2+R.r(-.03, .03)); box(-18.6, 3.0, -14.4, 5.6, 1); g.mat(L.flat, [.66, .68, .7], { r: .3, m: .7 }); for (const b of [2.9, 5.7]) { g.tube([-18.8, 1, b], [-13.6, 1, b], .03, 6); for (const a of [-18.8, -16.2, -13.6]) g.tube([a, 0, b], [a, 1, b], .03, 6); }
  for (let i = 0; i < 7; i++) B.objet('caddie', 13.4+i*.30, 3.6, PI/2); box(13, 3.1, 15.8, 4.1, 1);
  B.jardiniere(-33, 5, -26, 11); B.jardiniere(27, 4, 33, 10); B.palme(-29.5, 8); B.palme(30, 7); B.palme(33.6, 12.4, .9); B.bornes(-12, 12, 11.4, 3); B.totem(-31, 48.6, 'carrefour', 6.6, [.95, .95, .96]); });

/* ---------- Auchan, route de la Riviera ---------- */
magasin({ id: 'auchan', nom: 'Auchan', x: 782, z: -711, yaw: 0, w: 66, d: 34, h: 9.4, porte: -2, avant: 47, chariots: 1, al: [21.4, 37.4] }, (B, g) => { const { mg, box } = B;
  B.murs([.74, .73, .71]); B.sol(-34, 0, 34, 12.6, L.walk, null, .012); B.parking(-33, 33, [[13, 1], [24.6, -1], [29.8, 1]], 40.4, 16); B.sol(-6.5, 40, 6.5, 44.5, L.asphalt, () => .04, .014);
  // mur gauche en panneaux de béton
  g.mat(L.plaster, [.72, .71, .69]); g.quad([-33, 0, 0], [-22, 0, 0], [-22, 9.4, 0], [-33, 9.4, 0], { ao: [.6, .6, 1, 1] }); g.mat(L.flat, [.55, .54, .53], { r: .7 }); for (const y of [2.4, 4.8, 7.2]) g.box(-33, y-.03, 0, -22, y+.03, .03, { f: 'Z' }); for (const a of [-29.4, -25.7]) g.box(a-.03, 0, 0, a+.03, 9.4, .03, { f: 'Z' });
  // cadres rouges
  g.mat(L.flat, [.80, .06, .09], { r: .38 }); g.box(-22, 0, 0, -17.6, 10.4, 1.2, { ab: .8 }); g.box(13.6, 0, 0, 16.6, 10.4, 1.2, { ab: .8 }); g.box(16.6, 8.9, 0, 33.4, 9.9, .8); g.box(32.6, 0, 0, 33.4, 8.9, .8, { ab: .8 }); box(-22, 0, -17.6, 1.2, 9); box(13.6, 0, 16.6, 1.2, 9); g.box(-33.4, 8.9, 0, -22, 9.6, .4);
  // bandeau noir et nom
  g.mat(L.flat, [.045, .05, .065], { r: .3 }); g.box(-18.6, 4.5, 0, 14.6, 12.2, 2.0, { f: 'xXyYZz' }); g.mat(L.flat, [.11, .12, .14], { r: .35 }); for (let i = 1; i < 8; i++) g.box(-18.6+i*4.15-.03, 4.5, 2, -18.6+i*4.15+.03, 12.2, 2.03, { f: 'Z' }); mg.q('auchan', -2, 8.45, 2.24, 17.2, 0, { e: .98, ep: 4, tr: [.30, .05, .07] });
  // aile droite en lames brunes
  for (let i = 0; i < 40; i++) { g.mat(L.wood, i%2 ? [.36, .16, .12] : [.31, .14, .105], { r: .75 }); const a = 16.6+i*.40; g.box(a, 0, 0, a+.31, 8.9, .3, { f: 'xXZ', rot: 1, ab: .75 }); } mg.q('moinscher', 24.6, 5.9, .42, 12.4, 0, { e: .95, ep: 2 });
  g.mat(L.flat, [1, .90, .72], { b: .96 }); for (let a = -16; a < 14; a += 3.8) { g.push(a, 4.48, 1.2, 0, 1, PI); g.cyl(0, 0, 0, .15, .15, .02, 10); g.pop(); }
  B.hall(-17.6, 13.6, 4.5, 3, ['vsuper2'], 2, { im: 2.75 }); B.portes(-2, 2.6, 4);
  for (const [r, m] of [[0, 9], [1, 8]]) for (let i = 0; i < m; i++) B.objet('caddier', 7+i*.30, 3+r*.9, PI/2+R.r(-.03, .03)); box(6.5, 2.5, 10.2, 4.4, 1);
  B.jardiniere(18, 2.4, 32, 4.6); B.jardiniere(-32, 3, -24, 6); B.palme(-28, 9); B.palme(-20.4, 9.6, .95); B.palme(25, 8); B.palme(31.6, 10); B.bornes(-14, 13, 11.4, 2.7); B.totem(-12, 42.2, 'auchan', 5.6, [.045, .05, .065]); });

/* ---------- Boutique Mama Africa, le Plateau ---------- */
magasin({ id: 'mama', nom: 'Boutique Mama Africa', x: 62, z: -640, yaw: PI, w: 27, d: 13, h: 6.8, porte: 0, avant: 7 }, (B, g) => { const { mg, vi, box } = B, OR = [.86, .64, .26], NO = [.045, .045, .05];
  B.murs(NO, { l: L.flat }); B.sol(-15, 0, 19.5, 6.6, L.walk, null, .012); const or = (...a) => { g.mat(L.flat, OR, { r: .22, m: .75 }); g.box(...a); }, no = (...a) => { g.mat(L.flat, NO, { r: .3 }); g.box(...a); };
  // fronton
  no(-13.6, 3.9, 0, 13.6, 7.6, 1.0); or(-13.7, 3.72, 0, 13.7, 3.9, 1.5); or(-13.7, 7.6, -.1, 13.7, 7.75, 1.1); or(-13.75, 3.9, .9, -13.6, 7.6, 1.08); or(13.6, 3.9, .9, 13.75, 7.6, 1.08); mg.q('mama', 0, 5.78, 1.22, 11.4, 0, { e: 1.0, ep: 3, tr: [.42, .28, .08] });
  g.mat(L.flat, [1, .88, .62], { b: .96 }); for (let a = -12; a <= 12; a += 2.4) { g.push(a, 3.71, .75, 0, 1, PI); g.cyl(0, 0, 0, .11, .11, .02, 10); g.pop(); }
  // piliers et trois vitrines
  for (const a of [-13.1, -5.2, 5.2, 13.1]) { no(a-.5, 0, -.1, a+.5, 3.72, .5); or(a-.54, 0, .48, a-.46, 3.72, .56); or(a+.46, 0, .48, a+.54, 3.72, .56); box(a-.5, 0, a+.5, .5, 4); }
  for (const [a0, a1] of [[-12.6, -5.7], [-4.7, 4.7], [5.7, 12.6]]) { B.hall(a0, a1, 3.72, 2.3, ['vmama'], 1, { al: [.05, .05, .055], pas: 3.4, im: 3.0, e: 1.5 }); }
  B.portes(0, 2.5, 3); const M = [0, 1, 2, 3, 1, 0, 3, 2, 0, 2]; for (const [i, a] of [-11.4, -9.9, -8.4, -6.9, -3.6, 3.6, 6.9, 8.4, 9.9, 11.4].entries()) { mg.q('robe'+M[i], a, 1.12, -.75-(i%2)*.25, .92, 2.1, { e: 1.42 }); g.mat(L.flat, [.9, .88, .84], { r: .4 }); g.cyl(a, .02, -.8-(i%2)*.25, .3, .28, .07, 14); }
  // marches, tapis, bacs
  g.mat(L.block, [.62, .60, .57]); g.box(-5, 0, .5, 5, .05, 3.0, { ab: .8 }); g.mat(L.fabric, [.55, .06, .08], { s: 3 }); g.box(-1.6, .05, .5, 1.6, .065, 3.0, { f: 'Y' }); for (const a of [-5.6, 5.6, -12.6, 12.6]) { bac(g, a, 1.7, 1.15); B.cyl(a, 1.7, .4, 1); }
  // « Abidjan c’est la vie ! »
  g.mat(L.block, [.66, .65, .63]); g.box(14.6, 0, -.4, 19.2, 6.6, .2, { ab: .7 }); mg.q('cestlavie', 16.9, 3.55, .24, 3.3, 5.6, { e: .9 }); box(14.6, -.4, 19.2, .2, 6); B.jardiniere(14.8, .4, 19, 1.8, .4); B.palme(-16.6, 2.4, .95); });

/* ---------- Blanchon, prêt-à-porter, Marcory ---------- */
magasin({ id: 'blanchon', nom: 'Blanchon', x: 236.7, z: -78, yaw: -PI/2, w: 26, d: 13, h: 10, porte: 0, avant: 4.2 }, (B, g) => { const { mg, vi, box } = B, NO = [.050, .048, .052], no = (...a) => { g.mat(L.flat, NO, { r: .34, m: .2 }); g.box(...a); }, or = (...a) => { g.mat(L.flat, [.80, .58, .28], { r: .24, m: .7 }); g.box(...a); };
  B.murs([.46, .40, .36]); B.sol(-13.4, 0, 13.4, 1.6, L.walk, null, .012);
  // étage : pierre brune, trois grandes fenêtres et leurs volets
  g.mat(L.block, [.50, .43, .38]); g.quad([-13, 5.3, .02], [13, 5.3, .02], [13, 10, .02], [-13, 10, .02]); g.mat(L.block, [.62, .55, .48]); g.box(-13.3, 9.8, -.4, 13.3, 10.4, .5); g.box(-13.1, 5.3, 0, 13.1, 5.5, .22);
  for (const a of [-9.6, -3.2, 3.2, 9.6]) { g.mat(L.block, [.66, .59, .52]); g.box(a-1.45, 6.0, 0, a+1.45, 9.3, .10, { f: 'xXyYZ' }); g.mat(L.flat, a === 3.2 || a === -9.6 ? [.24, .155, .075] : [.055, .07, .085], { b: a === 3.2 || a === -9.6 ? .95 : 0, r: .1, m: .3 }); g.box(a-1.2, 6.2, .06, a+1.2, 9.05, .13, { f: 'Z' }); no(a-.05, 6.2, .12, a+.05, 9.05, .19); no(a-1.2, 8.1, .12, a+1.2, 8.18, .19); no(a-1.4, 6.0, .1, a+1.4, 6.08, .5); g.mat(L.flat, NO, { r: .4 }); for (let i = 0; i <= 9; i++) g.tube([a-1.35+i*.3, 6.05, .46], [a-1.35+i*.3, 6.95, .46], .016, 4); g.tube([a-1.38, 6.95, .46], [a+1.38, 6.95, .46], .026, 5); }
  // bandeau noir et enseigne blanche
  no(-13.2, 3.95, 0, 13.2, 5.35, .85); or(-13.25, 3.88, 0, 13.25, 3.96, .92); or(-13.25, 5.34, 0, 13.25, 5.40, .92); mg.q('blanchon', 0, 4.66, 1.0, 7.4, 0, { e: 1.35, ep: 2, tr: [.25, .24, .23] });
  g.mat(L.flat, [1, .82, .52], { b: .95 }); for (let a = -11.6; a <= 11.7; a += 2.32) { g.push(a, 3.87, .55, 0, 1, PI); g.cyl(0, 0, 0, .10, .10, .02, 10); g.pop(); }
  // enseigne en drapeau, lisible depuis le trottoir
  no(-12.96, 4.05, .85, -12.84, 5.15, 3.5); { const m0 = mg.m; mg.m = m0.clone().multiply(new T.Matrix4().compose(new T.Vector3(-12.9, 0, 2.2), new T.Quaternion().setFromAxisAngle(new T.Vector3(0, 1, 0), PI/2), new T.Vector3(1, 1, 1))); mg.q('blanchon', 0, 4.6, .075, 2.4, 0, { e: 1.35 }); mg.q('blanchon', 0, 4.6, -.075, 2.4, 0, { e: 1.35, yaw: PI }); mg.m = m0; }
  // piliers, vitrines, porte
  for (const a of [-12.9, -2.6, 2.6, 12.9]) { no(a-.42, 0, -.1, a+.42, 3.9, .42); or(a-.45, 0, .40, a-.39, 3.9, .46); or(a+.39, 0, .40, a+.45, 3.9, .46); box(a-.42, 0, a+.42, .42, 4); }
  for (const [a0, a1, n] of [[-12.5, -3.0, 1], [-2.2, 2.2, 1], [3.0, 12.5, 1]]) B.hall(a0, a1, 3.9, 2.5, [a0 === -2.2 ? 'vblancp' : 'vblanc'], n, { al: NO, pas: 4.8, im: 3.3, e: 1.42 }); B.portes(0, 2.5, 3);
  // mannequins et portants dans les vitrines
  const M = [['aicha', [.95, .94, .92], [.14, .19, .32], 0], ['fete', [.60, .12, .14], [1, 1, 1], 1.4], ['ftee', [.07, .07, .08], [.70, .60, .46], .7], ['robe', [1, 1, 1], [1, 1, 1], 2.2, 3], ['isaac', [.075, .075, .08], [.12, .13, .18], 0, 0, 1], ['cuir', [.10, .09, .09], [.14, .18, .28], .8, 0, 1], ['chemise', [.92, .90, .85], [.60, .50, .36], 1.6, 0, 1], ['fete', [.10, .22, .20], [1, 1, 1], .3]];
  for (const [i, a] of [-11.4, -9.5, -7.4, -4.4, 4.4, 6.6, 8.7, 11.3].entries()) { const [b, top, bot, mt, wax = 0, h] = M[i], q = B.P(a, -.95-(i%2)*.35); g.mat(L.flat, [.88, .86, .82], { r: .3 }); g.cyl(a, .02, -.95-(i%2)*.35, .42, .40, .10, 18); W.spots.push({ x: q[0], z: q[1], y: KH+.12, yaw: B.yaw+[.3, -.2, .15, -.35, .25, -.1, .2, -.4][i], clip: 'idle', T: [h ? 'kevin' : 'lady'], manq: b, mt, wax, tint: { top, bot, shoe: [.2, .19, .18], skin: [1, 1, 1] } }); }
  for (const a of [-5.9, 5.5, 10]) { g.mat(L.flat, [.80, .58, .28], { r: .24, m: .7 }); g.tube([a-.8, 0, -1.9], [a-.8, 1.7, -1.9], .02, 6); g.tube([a+.8, 0, -1.9], [a+.8, 1.7, -1.9], .02, 6); g.tube([a-.8, 1.7, -1.9], [a+.8, 1.7, -1.9], .018, 6); for (let i = 0; i < 8; i++) g.sign('cl'+[0, 7, 11, 2, 5, 1, 0, 11][(i+(a > 6 ? 3 : 0))%8], a-.65+i*.18, 1.28, -1.9, .74, .83, { yaw: PI/2-.25, ao: .95 }); }
  for (const a of [-13.9, 13.9]) { bac(g, a, .8, 1.2, [.10, .10, .105]); B.cyl(a, .8, .42, 1); } g.mat(L.fabric, [.10, .10, .105], { s: 3 }); g.box(-1.5, .02, .2, 1.5, .035, 1.5, { f: 'Y' }); });

/* mise en place des enseignes et des vitres, après la ville */
const pose0 = W.pose; W.pose = scene => { pose0(scene); for (const [m, v] of POSE) for (const o of [m.mesh(), v.mesh()]) if (o) { o.matrixAutoUpdate = false; scene.add(o); (W.vitrines = W.vitrines || []).push(o); } };
})();
