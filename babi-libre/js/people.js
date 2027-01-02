/* Personnages : maillages partagés, poses calculées sur le CPU, dessin instancié. */
(() => {
const G = window.G = window.G || {};
const NB = 28, W = NB * 3 + 11, MAXP = 400;
const B = G.BONES = {}; // nom d'os -> index
const V3 = THREE.Vector3;

const qmul = (o, a, b, i = 0, j = 0, k = 0) => {
  const ax = a[i], ay = a[i+1], az = a[i+2], aw = a[i+3], bx = b[j], by = b[j+1], bz = b[j+2], bw = b[j+3];
  o[k] = aw*bx + ax*bw + ay*bz - az*by; o[k+1] = aw*by - ax*bz + ay*bw + az*bx;
  o[k+2] = aw*bz + ax*by - ay*bx + az*bw; o[k+3] = aw*bw - ax*bx - ay*by - az*bz;
};
const qrot = (o, q, x, y, z, i = 0) => {
  const a = q[i], b = q[i+1], c = q[i+2], w = q[i+3];
  const tx = 2*(b*z - c*y), ty = 2*(c*x - a*z), tz = 2*(a*y - b*x);
  o[0] = x + w*tx + b*tz - c*ty; o[1] = y + w*ty + c*tx - a*tz; o[2] = z + w*tz + a*ty - b*tx;
};
const qaxis = (x, y, z, a) => { const s = Math.sin(a/2), l = Math.hypot(x, y, z) || 1; return [x/l*s, y/l*s, z/l*s, Math.cos(a/2)]; };
const qfromTo = (a, b) => {
  const la = Math.hypot(...a) || 1, lb = Math.hypot(...b) || 1;
  const d = (a[0]*b[0] + a[1]*b[1] + a[2]*b[2]) / (la*lb);
  if (d < -0.9999) return [0, 1, 0, 0];
  const c = [a[1]*b[2]-a[2]*b[1], a[2]*b[0]-a[0]*b[2], a[0]*b[1]-a[1]*b[0]].map(v => v/(la*lb));
  const q = [...c, 1 + d], l = Math.hypot(...q); return q.map(v => v/l);
};
G.q = { qmul, qrot, qaxis, qfromTo };

/* ---------- animations ---------- */
class Anims {
  constructor(meta, buf) {
    this.bones = meta.bones; this.par = meta.par; meta.bones.forEach((n, i) => B[n] = i);
    this.clips = meta.clips; this.q = new Int16Array(buf, 0, meta.frames * NB * 4); this.h = new Float32Array(buf, meta.hoff, meta.frames * 3);
    this.rest = meta.rest;
    /* marche : la racine reste au-dessus de la position du personnage (les clips d’origine la portaient un mètre devant : on traversait les murs et les gens) */
    for (const c of Object.values(this.clips)) if (c.loop) for (const k of [0, 2]) { let m = 0; for (let i = 0; i < c.n; i++) m += this.h[(c.o+i)*3+k]/c.n; for (let i = 0; i < c.n; i++) this.h[(c.o+i)*3+k] -= m; }
    for (const k in this.rest) this.rest[k] = Float32Array.from(this.rest[k]);
    this.upper = new Float32Array(NB);
    meta.bones.forEach((n, i) => { this.upper[i] = /thigh|calf|foot|ball|pelvis/.test(n) ? 0 : n === 'spine_01' ? .35 : n === 'spine_02' ? .75 : 1; });
  }
  /* échantillonne un clip dans (Q,H) */
  sample(name, t, Q, H) {
    const c = this.clips[name]; if (!c) throw Error('clip ' + name);
    let f = t * 30; const n = c.n;
    if (c.loop) { f = ((f % n) + n) % n; } else f = Math.min(Math.max(f, 0), n - 1);
    const i = Math.floor(f), j = c.loop ? (i + 1) % n : Math.min(i + 1, n - 1), u = f - i;
    let a = (c.o + i) * NB * 4, b = (c.o + j) * NB * 4; const q = this.q, h = this.h;
    for (let k = 0; k < NB; k++, a += 4, b += 4) {
      const d = q[a]*q[b] + q[a+1]*q[b+1] + q[a+2]*q[b+2] + q[a+3]*q[b+3], s = d < 0 ? -u : u, r = 1 - u;
      const x = q[a]*r + q[b]*s, y = q[a+1]*r + q[b+1]*s, z = q[a+2]*r + q[b+2]*s, w = q[a+3]*r + q[b+3]*s, l = 1 / Math.sqrt(x*x + y*y + z*z + w*w);
      Q[k*4] = x*l; Q[k*4+1] = y*l; Q[k*4+2] = z*l; Q[k*4+3] = w*l;
    }
    const ha = (c.o + i) * 3, hb = (c.o + j) * 3;
    for (let k = 0; k < 3; k++) H[k] = h[ha+k]*(1-u) + h[hb+k]*u;
  }
}
const blendQ = (Q, P, w, mask) => {
  for (let k = 0; k < NB; k++) {
    const u = mask ? w * mask[k] : w; if (u <= 0) continue; const i = k*4;
    const d = Q[i]*P[i] + Q[i+1]*P[i+1] + Q[i+2]*P[i+2] + Q[i+3]*P[i+3], s = d < 0 ? -u : u, r = 1 - u;
    const x = Q[i]*r + P[i]*s, y = Q[i+1]*r + P[i+1]*s, z = Q[i+2]*r + P[i+2]*s, v = Q[i+3]*r + P[i+3]*s, l = 1 / Math.sqrt(x*x + y*y + z*z + v*v);
    Q[i] = x*l; Q[i+1] = y*l; Q[i+2] = z*l; Q[i+3] = v*l;
  }
};
const cj = new Float32Array(4), lq = new Float32Array(4), tQ = new Float32Array(NB*4), tH = new Float32Array(3), v = [0,0,0], q1 = new Float32Array(4), q2 = new Float32Array(4);

/* tête, corps, accessoires ; sous une casquette, les cheveux restent visibles sur les côtés (« ~c ») */
const pieces = (h, b, x) => { if (b === 'robe') b = 'robe~pagne'; if (b.endsWith('~pagne') && !x.includes('x_pagne')) x = [...x, 'x_pagne']; const cas = x.includes('k_casquette'), k = x.some(n => n[0] === 'k'), m = MECHES[h], v = VRAIS.has(h); return { l: ['h_'+h+(cas && !v ? '~c' : ''), 'b_'+b, ...x, ...(m && (!k || v) ? [m+(cas ? '~c' : k ? '~k' : '')] : [])], chapeau: k && !cas }; };
/* ---------- un personnage ---------- */
let UID = 0;
/* gestes où le regard reste à l’horizontale */
const LEVEL = new Set(['idle', 'idle2', 'walk', 'walk2', 'walkF', 'jog', 'run', 'wave', 'clap', 'cheer', 'pump', 'sit']);
class Person {
  constructor(crowd, type, o = {}) {
    this.id = UID++; this.crowd = crowd; this.teint0 = o.ton; this.type = type; this.face = new Float32Array(12); this.em = [0, 0, 0, 0]; this.emT = 0; this.cl = Math.random()*4; this.par = 0; this.vol = -1; this.parT = 0; this.hum = 0; this.eg = [0, 0, 0];
    this.pos = new V3(o.x || 0, o.y || 0, o.z || 0); this.yaw = o.yaw || 0; this.scale = o.scale || 1; this.lean = 0; this.pitch = 0;
    this.clip = o.clip || 'idle'; this.t = o.t ?? Math.random()*4; this.rate = o.rate || 1; this.fade = 0; this.fadeT = 0;
    this.up = null; this.upT = 0; this.upW = 0; this.upGoal = 0;
    this.Q = new Float32Array(NB*4); this.H = new Float32Array(3); this.F = new Float32Array(NB*4); this.FH = new Float32Array(3);
    this.P = new Float32Array(NB*3); // positions monde des os
    this.tint = o.tint || {}; this.wax = o.wax || 0; this.phone = o.phone || 0; this.hidden = false; this.visible = false; this.lod = 0; this.dist = 0; this.ik = null; this.stagger = this.id & 3;
    this.look = null; this.bob = 0;
    crowd.anims.sample(this.clip, this.t, this.Q, this.H);
  }
  get scale() { return this._s*(this.k || 1); }
  set scale(v) { this._s = v; }
  get type() { return this._t; }
  set type(t) { const d = this.crowd.dist(t); this._t = t; this.rest = this.crowd.anims.rest[d.s]; const x = d.x || []; this.parts = pieces(d.h, d.b, x); this.ton = this.teint0 || d.t || pick(TONS); this.poil = d.poil || [.020, .016, .014]; this.k = d.k || 1; if (d.f) this.forme(...d.f); else if (d.h instanceof Array || CAST[t].v || CAST[t].h instanceof Array) { const n = (Math.random()+Math.random()+Math.random())/1.5-1; this.forme(Math.max(-.4, Math.min(1, .14+n*.62)), d.s === 'm' ? Math.random()*Math.random() : 0); } else this.forme(0); }
  /* corpulence : gras (-.4 à 1.2) et muscle (0 à 1) ; chaque os élargit sa part du corps, quel que soit l’habit porté */
  forme(gr, mu = 0) { this.gr0 = gr; this.mu0 = mu; if (!gr && !mu) { this.A = this.E = null; return; } const R = this.rest, A = this.A = new Float32Array(NB*12), E = this.E = new Float32Array(NB*3), r = n => { const i = B[n]*3; return [R[i], R[i+1], R[i+2]]; };
    const pose = (n, L, c, d = [0, 0, 0]) => { const o = B[n]*12; A.set(L, o); for (let i = 0; i < 3; i++) A[o+9+i] = c[i]+d[i]-(L[i*3]*c[0]+L[i*3+1]*c[1]+L[i*3+2]*c[2]); }, ap = (n, x) => { const o = B[n]*12; return [0, 1, 2].map(i => A[o+i*3]*x[0]+A[o+i*3+1]*x[1]+A[o+i*3+2]*x[2]+A[o+9+i]-x[i]); };
    const tour = (n, k, vers) => { const a = r(n), b = r(vers), u = [b[0]-a[0], b[1]-a[1], b[2]-a[2]], l = Math.hypot(...u); for (let i = 0; i < 3; i++) u[i] /= l; pose(n, [0, 1, 2].flatMap(i => [0, 1, 2].map(j => (i === j ? k : 0)+(1-k)*u[i]*u[j])), a); }, tronc = (n, sx, sz, dz = 0) => pose(n, [sx, 0, 0, 0, 1, 0, 0, 0, sz], [0, r(n)[1], r('spine_02')[2]], [0, 0, dz]), tout = (n, k) => pose(n, [k, 0, 0, 0, k, 0, 0, 0, k], r(n));
    for (let i = 0; i < NB; i++) A.set([1, 0, 0, 0, 1, 0, 0, 0, 1, 0, 0, 0], i*12);
    tronc('pelvis', 1+.13*gr, 1+.17*gr); tronc('spine_01', 1+.18*gr+.02*mu, 1+.25*gr, .012*gr); tronc('spine_02', 1+.16*gr+.05*mu, 1+.20*gr+.05*mu, .009*gr); for (const n of ['spine_03', 'clavicle_l', 'clavicle_r']) tronc(n, 1+.11*gr+.08*mu, 1+.12*gr+.08*mu, .002*gr);
    tour('neck_01', 1+.13*gr+.07*mu, 'head'); pose('head', [1+.025*gr, 0, 0, 0, 1, 0, 0, 0, 1+.012*gr], r('head'));
    E.set([0, -.021*Math.max(0, gr), 0], B.head*3);   // cou plus court chez les personnes fortes
    for (const c of ['_l', '_r']) { tour('upperarm'+c, 1+.22*gr+.14*mu, 'lowerarm'+c); tour('lowerarm'+c, 1+.16*gr+.09*mu, 'hand'+c); for (const n of ['hand', 'fingA', 'fingB', 'thumb']) tout(n+c, 1+.07*Math.max(0, gr)+.03*mu); tour('thigh'+c, 1+.17*gr+.06*mu, 'calf'+c); tour('calf'+c, 1+.10*gr+.05*mu, 'foot'+c);
      const d = ap('spine_03', r('upperarm'+c)), h = ap('pelvis', r('thigh'+c)); d[0] += Math.sign(r('upperarm'+c)[0])*(.015*Math.max(0, gr)+.005*mu); E.set(d, B['upperarm'+c]*3); E.set([h[0], 0, h[2]*.4], B['thigh'+c]*3); } }
  /* change seulement les habits : corps « b », accessoires « x » ; sans argument, retour à la tenue d’origine */
  habit(b, x) { const d = CAST[this._t]; if (!b) { this.type = this._t; return; } const X = x || d.x || []; let h = d.h; if (typeof h !== 'string') { h = (this.parts?.l.find(n => n.startsWith('h_')) || 'h_'+h[0]).slice(2).split('~')[0]; if (d.s === 'f') h = X.includes('k_foulard') ? 'fbun' : h === 'fvoile' && b !== 'voile' ? 'flong' : h; } this.parts = pieces(h, b, X); }
  /* visage vivant : clignements, regard, parole, humeur */
  visage(dt) { const f = this.face, m = this.crowd.t = this.crowd.t || 0; this.cl -= dt; if (this.cl < -.16) this.cl = 1.6+Math.random()*4.2; f[0] = this.cl < 0 ? Math.sin(Math.min(1, -this.cl/.16)*Math.PI) : f[0]*.5; const bl = CAST[this.type]?.pau ?? .05; if (f[0] < bl) f[0] = bl; if (this.ko) f[0] = 1;
    this.parT += dt; const V = this.par && this.vol >= 0 ? this.vol : -1, a = V >= 0 ? V*1.25 : this.par ? Math.max(0, Math.sin(this.parT*13.1)*.55+Math.sin(this.parT*7.3+1)*.45+.12) : 0, b = this.par ? Math.max(0, Math.sin(this.parT*9.4+2)*.6*Math.sin(this.parT*3.1))*(V >= 0 ? Math.min(1, V*2.2) : 1) : 0, L = Math.min(1, dt*18); f[1] += ((V >= 0 ? a*.75-.13 : this.par ? a*.62 : -.13)-f[1])*L; f[2] += (b*.55-f[2])*L; { /* émotions : colère, tristesse, frayeur, joie ; elles montent vite et retombent lentement */ if (this.emT > 0) this.emT -= dt; const E = this.em, on = this.emT > 0 ? 1 : 0, n = (Math.sin(this.parT*.9+this.id)+Math.sin(this.parT*2.3+this.id*2))*.06; for (let k = 0; k < 3; k++) { const c = on*E[k]*(1+n); f[8+k] += (c-f[8+k])*Math.min(1, dt*(c > f[8+k] ? 9 : 1.6)); } f[3] += ((on && E[3] ? E[3] : this.hum*(1-Math.min(1, (f[8]+f[9]+f[10])*1.4)))-f[3])*Math.min(1, dt*3); f[0] *= 1-.6*Math.min(1, f[10]); } f[4] += ((this.par ? .25+.35*Math.sin(this.parT*1.7) : 0)-f[4])*Math.min(1, dt*5);
    const e = this.eg; e[2] -= dt; if (e[2] < 0) { e[2] = .7+Math.random()*2.6; const c = Math.random() < .6; e[0] = c ? 0 : (Math.random()-.5)*.7; e[1] = c ? 0 : (Math.random()-.5)*.35; } const q = Math.min(1, dt*22); f[5] += (e[0]-f[5])*q; f[6] += (e[1]-f[6])*q; }
  /* emo('colere', force, durée) : colere, triste, peur, joie, dur (mélange) */
  emo(n, k = 1, d = 4) { const E = { colere: [1, .25, 0, 0], triste: [0, 1, .1, 0], peur: [0, .35, 1, 0], surprise: [0, 0, .9, .1], joie: [0, 0, .12, 1], agace: [.6, .45, 0, 0], inquiet: [.15, .55, .35, 0] }[n]; if (!E) return; for (let i = 0; i < 4; i++) this.em[i] = E[i]*k; this.emT = d; }
  play(clip, fade = .18, t = 0, rate = 1) {
    if (this.clip === clip && this.crowd.anims.clips[clip].loop) { this.rate = rate; return; }
    this.F.set(this.Q); this.FH.set(this.H); this.fade = this.fadeT = Math.max(fade, 1e-4);
    this.clip = clip; this.t = t; this.rate = rate;
  }
  /* enchaîne deux clips dont la racine se déplace, sans saut */
  root(clip, fade = .2, rate = 1) { const h = new Float32Array(3), q = new Float32Array(NB*4); this.crowd.anims.sample(clip, 0, q, h); const hr = this.rest[1] / this.crowd.anims.rest.hero[1], a = new Float32Array(3); this.crowd.anims.sample(this.clip, this.t, q, a); const dx = (a[0]-h[0])*hr*this.scale, dz = (a[2]-h[2])*hr*this.scale, co = Math.cos(this.yaw), s = Math.sin(this.yaw); this.pos.x += co*dx+s*dz; this.pos.z += -s*dx+co*dz; this.play(clip, fade, 0, rate); this.FH[0] = h[0]; this.FH[2] = h[2]; }
  upper(clip, w = 1) { if (clip) { if (this.up !== clip) { this.up = clip; this.upT = 0; } this.upGoal = w; } else this.upGoal = 0; }
  get dur() { return this.crowd.anims.clips[this.clip].n / 30; }
  get done() { const c = this.crowd.anims.clips[this.clip]; return !c.loop && this.t * 30 >= c.n - 1; }
  tick(dt) {
    this.t += dt * this.rate; if (this.fade > 0) this.fade -= dt;
    this.lv = (this.lv ?? 1)+((LEVEL.has(this.clip) ? 1 : 0)-(this.lv ?? 1))*Math.min(1, dt*6);
    if (this.dist < 14) this.visage(dt);
    this.upW += Math.max(-dt*6, Math.min(dt*6, this.upGoal - this.upW)); if (this.up) this.upT += dt;
  }
  pose() {
    const A = this.crowd.anims, Q = this.Q, H = this.H; A.sample(this.clip, this.t, Q, H);
    if (this.up && this.upW > .01) { A.sample(this.up, this.upT, tQ, tH); blendQ(Q, tQ, this.upW, A.upper); }
    if (this.fade > 0) { const u = this.fade / this.fadeT, w = u*u*(3 - 2*u); blendQ(Q, this.F, w); for (let k = 0; k < 3; k++) H[k] = H[k]*(1-w) + this.FH[k]*w; }
    if (this.lv > .02) { const h = B.head*4; qrot(v, Q, 0, 0, 1, h); const a = -Math.max(-.3, Math.min(.8, Math.atan2(-v[1], Math.hypot(v[0], v[2]))-.05))*.9*this.lv; for (const [b, f] of [['neck_01', .45], ['head', 1]]) { q1.set(qaxis(1, 0, 0, a*f)); const i = B[b]*4; qmul(q2, q1, Q, 0, i, 0); Q.set(q2, i); } }
    if (this.look) { // tête et buste tournés vers une cible
      const a = Math.max(-1.1, Math.min(1.1, this.look));
      for (const [b, f] of [['spine_03', .2], ['neck_01', .5], ['head', .85]]) { q1.set(qaxis(0, 1, 0, a*f)); const i = B[b]*4; qmul(q2, q1, Q, 0, i, 0); Q.set(q2, i); }
    }
    if (this.torso) for (const [b, f] of [['spine_01', .5], ['spine_02', .3], ['spine_03', .2], ['neck_01', -.4], ['head', -.35]]) { q1.set(qaxis(1, 0, 0, this.torso*f)); const i = B[b]*4; qmul(q2, q1, Q, 0, i, 0); Q.set(q2, i); }
    const hr = this.rest[1] / this.crowd.anims.rest.hero[1]; H[0] *= hr; H[1] *= hr; H[2] *= hr;
    this.fk();
    if (this.ik) this.ik(this);
  }
  fk() {
    const R = this.rest, P = this.P, Q = this.Q, par = this.crowd.anims.par, E = this.E; P[0] = this.H[0]; P[1] = this.H[1]; P[2] = this.H[2];
    for (let i = 1; i < NB; i++) { const p = par[i]; if (E) qrot(v, Q, R[i*3]-R[p*3]+E[i*3], R[i*3+1]-R[p*3+1]+E[i*3+1], R[i*3+2]-R[p*3+2]+E[i*3+2], p*4); else qrot(v, Q, R[i*3]-R[p*3], R[i*3+1]-R[p*3+1], R[i*3+2]-R[p*3+2], p*4); P[i*3] = P[p*3]+v[0]; P[i*3+1] = P[p*3+1]+v[1]; P[i*3+2] = P[p*3+2]+v[2]; }
  }
  /* IK 2 os en repère local : membre 'arm'|'leg', côté l|r, cible [x,y,z], pôle */
  /* tourne un os sur place (axe x, y, z) */
  tourne(b, x, y, z, a) { const i = B[b]*4; q1.set(qaxis(x, y, z, a)); qmul(q2, q1, this.Q, 0, i, 0); this.Q.set(q2, i); }
  limb(kind, s, tgt, pole, suit) {
    const [a, b, c] = kind === 'arm' ? [B['upperarm_'+s], B['lowerarm_'+s], B['hand_'+s]] : [B['thigh_'+s], B['calf_'+s], B['foot_'+s]];
    const R = this.rest, P = this.P, Q = this.Q, L = (i, j) => Math.hypot(R[i*3]-R[j*3], R[i*3+1]-R[j*3+1], R[i*3+2]-R[j*3+2]);
    const l1 = L(a, b), l2 = L(b, c), A = [P[a*3], P[a*3+1], P[a*3+2]], d = [tgt[0]-A[0], tgt[1]-A[1], tgt[2]-A[2]];
    let D = Math.hypot(...d); const m = (l1+l2)*.995; const n = d.map(x => x/D); D = Math.min(D, m);
    const ca = Math.max(-1, Math.min(1, (l1*l1 + D*D - l2*l2)/(2*l1*D))), sa = Math.sqrt(1-ca*ca), dp = pole[0]*n[0]+pole[1]*n[1]+pole[2]*n[2];
    let u = [pole[0]-dp*n[0], pole[1]-dp*n[1], pole[2]-dp*n[2]]; const lu = Math.hypot(...u) || 1; u = u.map(x => x/lu);
    const E = [0,1,2].map(k => A[k] + n[k]*ca*l1 + u[k]*sa*l1), T = [0,1,2].map(k => A[k] + n[k]*D);
    if (suit) { const i = b*4; cj[0] = -Q[i]; cj[1] = -Q[i+1]; cj[2] = -Q[i+2]; cj[3] = Q[i+3]; }
    for (const [i, j, from, to] of [[a, b, A, E], [b, c, E, T]]) {
      qrot(v, Q, R[j*3]-R[i*3], R[j*3+1]-R[i*3+1], R[j*3+2]-R[i*3+2], i*4);
      q1.set(qfromTo(v, [to[0]-from[0], to[1]-from[1], to[2]-from[2]])); qmul(q2, q1, Q, 0, i*4, 0); Q.set(q2, i*4);
    }
    if (suit) { // la main prolonge l’avant-bras
      const i = b*4, d = lq; qmul(q1, Q, cj, i, 0, 0); for (const n of ['hand_', 'fingA_', 'fingB_', 'thumb_']) { const j = B[n+s]*4; qmul(d, q1, Q, 0, j, 0); Q.set(d, j); } }
    this.fk();
  }
  bone(name, out) { // position monde
    const i = B[name]*3, s = this.scale, c = Math.cos(this.yaw), n = Math.sin(this.yaw), x = this.P[i]*s, y = this.P[i+1]*s, z = this.P[i+2]*s;
    return (out || new V3()).set(this.pos.x + c*x + n*z, this.pos.y + y, this.pos.z - n*x + c*z);
  }
}

/* ---------- distribution : têtes, corps, coiffures et accessoires combinables ---------- */
/* teints bronzés : bruns chauds et dorés, du bronze profond au bronze clair */
const TON = G.TON = { ebene: [.205, .142, .084], nuit: [.245, .172, .102], cacao: [.292, .207, .124], noix: [.338, .242, .146], ambre: [.375, .270, .165], miel: [.415, .300, .185] };
const TONS = [TON.ebene, TON.nuit, TON.nuit, TON.cacao, TON.cacao, TON.cacao, TON.noix, TON.noix, TON.ambre];
const pick = a => a[Math.random()*a.length|0];
/* s : squelette, h : tête, b : corps, x : pièces ajoutées, t : teint, k : taille, v : variantes tirées au sort */
/* têtes modelées sur des relevés de vrais visages : peau peinte pore par pore, poils posés un à un */
const VRAIS = new Set(['isaac']);
const MECHES = { isaac: 'c_isaac', dread: 'c_dread', junior: 'c_junior', fafro: 'c_fafro', fbun: 'c_fbun', flong: 'c_flong', f01: 'c_f01', fvoile: 'c_fvoile' };
const GARS = ['m12', 'm18', 'mm1', 'mm6', 'mix1', 'dread', 'junior', 'cap17', 'jr'], FEMMES = ['f01', 'fafro', 'fbun', 'flong'], T3 = [TON.nuit, TON.cacao, TON.noix];
const CAST = G.CAST = {
  kevin: { s: 'm', h: 'isaac', b: 'isaac', x: ['k_casquette', 'x_cristal', 'x_foulard', 'x_poches'], t: [.190, .112, .063], k: 1.0, f: [1.0, .8] }, aicha: { s: 'f', h: 'aicha', b: 'aicha', x: ['x_creoles', 'x_tresses'], t: TON.noix, k: 1.0 },
  abigael: { s: 'f', h: 'f01', b: 'tailleur', x: ['x_creoles'], t: TON.noix, k: 1.0 }, emmanuelle: { s: 'f', h: 'flong', b: 'ftee2', x: ['x_creoles'], t: TON.cacao, k: .98 },
  moussa: { pau: .24, s: 'm', h: 'cap17', b: 'chemise', t: TON.cacao }, junior: { s: 'm', h: 'jr', b: 'cuir', x: ['x_or', 'x_lunettes'], t: TON.cacao }, dago: { s: 'm', h: 'dago', b: 'boubou', x: ['k_chapeau'], t: TON.nuit, k: .98, poil: [.74, .72, .69] },
  bigsam: { s: 'm', h: 'sam', b: 'costume', t: TON.nuit, k: 1.08 }, zadi: { s: 'f', h: 'f01', b: 'tailleur', t: TON.cacao }, capi: { s: 'm', h: 'mm1', b: 'bureau', x: ['k_capitaine'], t: TON.nuit }, buzz: { s: 'm', h: 'dread', b: 'veste', t: TON.noix }, yacou: { s: 'm', h: 'mix1', b: 'foot', t: TON.cacao, k: .97 },
  aude: { s: 'f', h: 'flong', b: 'aicha', x: ['x_creoles', 'x_tresses'], t: TON.ambre, k: 1.0, poil: [.30, .19, .08] }, eli: { s: 'm', h: 'm12', b: 'chemisette', t: TON.noix, k: 1.01 },
  serge: { s: 'm', h: 'mm6', b: 'cuir', x: ['x_or', 'x_lunettes'], t: TON.cacao, k: 1.05 }, armand: { s: 'm', h: 'mm1', b: 'costume', x: ['x_lunettes'], t: TON.nuit, k: 1.02, poil: [.62, .61, .59] },
  /* seconds rôles : la même personne d'une scène à l'autre */
  desire: { s: 'm', h: 'm18', b: 'costume', x: ['x_or'], t: TON.noix, k: 1.03 }, kouame: { s: 'm', h: 'mm1', b: 'bureau', x: ['x_lunettes'], t: TON.nuit, k: 1.02, poil: [.40, .39, .37] }, demarcheur: { s: 'm', h: 'm12', b: 'chemise', t: TON.ambre, k: .98 }, nanan: { s: 'f', h: 'fbun', b: 'robe', x: ['k_foulard', 'x_creoles'], t: TON.nuit, k: 1.0 },
  fatou: { s: 'f', h: 'flong', b: 'tailleur', t: TON.miel }, prisca: { s: 'f', h: 'fafro', b: 'fete', x: ['x_creoles'], t: TON.cacao }, kader: { s: 'm', h: 'mix1', b: 'jean', t: TON.noix }, rokia: { s: 'f', h: 'fvoile', b: 'voile', t: TON.cacao }, lili: { s: 'f', h: 'fafro', b: 'ftee', x: ['x_creoles'], t: TON.cacao, k: .98 }, steph: { s: 'f', h: 'flong', b: 'ftee2', t: TON.miel },
  caissier: { s: 'm', h: ['m18', 'm12'], b: 'chemisette' }, gardien: { s: 'm', h: 'mm6', b: 'garde', t: TON.nuit }, banquiere: { s: 'f', h: 'f01', b: 'tailleur' }, infirm: { s: 'f', h: ['fbun', 'f01'], b: 'infirm' },
  cop: { s: 'm', h: 'mm1', b: 'police', x: ['k_beret', 'x_equip'], t: TON.nuit, k: 1.04 }, pm: { s: 'm', h: ['mm6', 'm12', 'mix1'], b: 'police', x: ['k_beret', 'x_equip'], k: 1.02 }, pmv: { s: 'm', h: ['mm6', 'm18', 'm12'], b: 'police', x: ['k_beret', 'x_equip'], k: 1.03 },
  man: { s: 'm', h: GARS, b: ['tee', 'chemisette', 'jean', 'pull', 'bureau', 'chemise', 'tee', 'chemisette'], v: [{}, {}, {}, {}, {}, {}, { h: 'dago', b: 'boubou', x: ['k_kufi'], poil: [.30, .29, .27] }, { h: ['mm1', 'm12'], b: 'boubou', x: ['k_kufi'] }, { h: ['m12', 'mm6'], b: 'costume' }, { h: ['m12', 'm18', 'mm6'], b: 'ouvrier', x: ['k_chantier'] }] },
  manS: { s: 'm', h: GARS, b: ['foot', 'sport', 'veste', 'tee', 'cuir'] },
  lady: { s: 'f', h: FEMMES, b: ['ftee', 'ftee2', 'ftee', 'ftee~pagne', 'ftee~pagne', 'fete~pagne', 'fete'] }, ladyD: { s: 'f', h: FEMMES, b: ['robe', 'fete'], v: [{ b: 'robe' }, { h: 'fbun', b: 'robe', x: ['k_foulard'] }, { h: 'fbun', b: 'robe', x: ['k_foulard'] }, { h: 'fvoile', b: 'voile' }, { b: 'fete~pagne' }, { h: 'f01', b: 'tailleur' }, { h: 'fbun', b: 'ftee~pagne', x: ['k_foulard'] }, { h: ['fbun', 'fafro'], b: 'ftee~pagne' }] },
  cadre: { s: 'm', h: ['m12', 'mm6', 'mm1', 'm18'], b: ['costume', 'bureau', 'bureau', 'chemise'] }, cadreF: { s: 'f', h: ['f01', 'fbun'], b: ['tailleur', 'tailleur', 'fete~pagne'] }, boubou: { s: 'm', h: ['mm1', 'm12', 'mm6'], b: 'boubou', x: ['k_kufi'] }, vieux: { s: 'm', h: 'dago', b: 'boubou', x: ['k_kufi'], poil: [.42, .41, .39], k: .98 }, voilee: { s: 'f', h: 'fvoile', b: 'voile' }, tantie: { s: 'f', h: 'fbun', b: 'robe', x: ['k_foulard'], v: [{}, {}, { b: 'ftee~pagne' }] },
  dur: { s: 'm', h: ['m12', 'm18', 'mm6', 'mix1', 'dread', 'junior', 'cap17'], b: ['tee', 'chemisette', 'jean', 'pull', 'tee', 'chemise'], k: 1.02 },
  jeune: { s: 'm', h: GARS, b: ['foot', 'foot', 'sport'], k: .97 }, fille: { s: 'f', h: FEMMES, b: ['ftee', 'ftee2'] }, ouvrier: { s: 'm', h: ['m12', 'm18', 'mm6'], b: 'ouvrier', x: ['k_chantier'] },
  moto: { s: 'm', h: ['m12', 'm18', 'mm6'], b: ['tee', 'jean', 'chemisette'], x: ['k_casque'] } };

/* ---------- foule ---------- */
const VERT_PARS = `
attribute vec4 aBI; attribute vec4 aBW; attribute float aSlot; attribute float aRow;
uniform highp sampler2D uPose; varying vec3 vTint; varying vec3 vTon; varying float vSlot; varying vec2 vWax; varying vec4 vEt; varying float vAge; varying float vHaut;
#ifdef MORPH
attribute vec4 aM0; attribute vec4 aM1; attribute vec4 aM2; attribute vec4 aM3; attribute vec4 aM4; attribute vec4 aM5;
#endif
mat4 boneM(float b){ int x=int(b)*3, y=int(aRow); vec4 r0=texelFetch(uPose,ivec2(x,y),0), r1=texelFetch(uPose,ivec2(x+1,y),0), r2=texelFetch(uPose,ivec2(x+2,y),0);
 return mat4(r0.x,r1.x,r2.x,0., r0.y,r1.y,r2.y,0., r0.z,r1.z,r2.z,0., r0.w,r1.w,r2.w,1.); }`;
const SKIN = `
#ifdef FAR
mat4 sm = (boneM(aBI.x)*aBW.x + boneM(aBI.y)*aBW.y)/(aBW.x + aBW.y);
#else
mat4 sm = (boneM(aBI.x)*aBW.x + boneM(aBI.y)*aBW.y + boneM(aBI.z)*aBW.z + boneM(aBI.w)*aBW.w)/(aBW.x + aBW.y + aBW.z + aBW.w); /* la somme doit faire exactement 1 : à 20 km de l’origine, le moindre écart se voit */
#endif
`;
const FRAG_PARS = ` uniform vec3 uMoy, uCou; uniform vec2 uYc; varying float vHaut; /* accord des peaux : visage, cou et corps viennent de textures différentes */ uniform float uNet; uniform vec4 uKey; uniform float uAmbK;
varying vec3 vTint; varying vec3 vTon; varying float vSlot; varying vec2 vWax; uniform sampler2D uDet, uFur, uWax, uPrint; uniform vec4 uPrR; varying vec4 vEt; varying float vAge; float gSkin = 0., gGou = 0., gBou = 0.; vec2 gGn = vec2(0.); vec4 gN = vec4(.5, .5, 0., 1.); float gRough = .85; float gEye = 0.; float gCou = 0.;
float tram(){ return fract(52.9829189*fract(dot(floor(gl_FragCoord.xy), vec2(.06711056, .00583715)))); }
float h21(vec2 p){ p = fract(p*vec2(127.1, 311.7)); p += dot(p, p+34.5); return fract(p.x*p.y); }
float vno(vec2 p){ vec2 i = floor(p), f = fract(p); f = f*f*(3.-2.*f); return mix(mix(h21(i), h21(i+vec2(1., 0.)), f.x), mix(h21(i+vec2(0., 1.)), h21(i+vec2(1., 1.)), f.x), f.y); }
/* gouttes de sueur ou de pluie : une bille par case, présente selon la quantité */
void gouttes(vec2 u, float q){ vec2 i = floor(u), f = u-i-.5; float a = h21(i), b = h21(i+17.3); vec2 d = f-(vec2(a, b)-.5)*.5; d.y *= .8; float r = .12+.20*h21(i+5.1), l = length(d), k = step(1.-q, h21(i+31.7))*smoothstep(r, r*.55, l); gGou = max(gGou, k); gGn += d/r*k; }
/* la peau vraie : nuances, grains de beauté, front et joues qui brillent, sueur */
void peau(inout vec3 c, float sk, vec2 uv){ float e = vEt.w*37.; c *= 1.+(vno(uv*vec2(23., 21.)+e)-.5)*.16*sk+(vno(uv*vec2(90., 84.)+e)-.5)*.10*sk;
 #if defined(HEAD) && !defined(FAR)
 vec2 q = uv*vec2(15., 14.)+e, i = floor(q); if (h21(i+3.7) > .90) { vec2 d = q-i-.5-(vec2(h21(i), h21(i+9.1))-.5)*.6; float r = .028+.035*h21(i+2.2); c *= 1.-.55*sk*smoothstep(r, r*.5, length(d)); }
 c *= 1.-vAge*.10*sk*smoothstep(.45, .8, vno(uv*vec2(9., 70.)+e));
 #endif
 }`;
const MAPF = `
vec4 tc = texture2D(map, vMapUv);
#ifdef NMAP
gN = texture2D(normalMap, vNormalMapUv);
#endif
#if defined(HEAD)
 if (vSlot > 8.5) { // œil : iris, pupille, blanc, ombre des paupières
  vec2 e = vMapUv*2.-1.; float r = length(e), a = atan(e.y, e.x); float st = .5+.5*sin(a*37.+sin(a*11.)*2.5+r*30.); vec3 ir = mix(vec3(.018, .007, .004), vec3(.070, .028, .012), smoothstep(.09, .19, r)*(.45+.55*st)); ir *= 1.-.85*smoothstep(.175, .215, r);
  vec3 sc = vec3(.34, .30, .27)*(1.-.35*smoothstep(.22, .55, r)); sc = mix(sc, vec3(.26, .13, .10), smoothstep(.34, .72, r)*.6); vec3 c = mix(ir, sc, smoothstep(.200, .232, r)); c *= smoothstep(.066, .088, r); c *= 1.-.62*smoothstep(.02, -.34, e.y); c *= 1.-.25*smoothstep(.12, .4, e.y); tc = vec4(c, 1.); gEye = 1.; gRough = .07;
 } else if (vSlot > 6.5) { gRough = .42; gBou = 1.;
  #ifdef VRAI
  tc.rgb *= .62;
  #else
  tc.rgb = pow(tc.rgb, vec3(.86))*vec3(1.12, .92, .84); // dents claires, gencives chaudes : le bleu du ciel n’entre pas dans la bouche
  #endif
 }
 else if (vSlot > 2.5) { tc.rgb *= vTint; gRough = .85; }
 #ifndef FAR
 else if (!gl_FrontFacing) { /* l’envers du visage, vu par la bouche ouverte : chair sombre */ tc = vec4(.060, .016, .013, 1.); gRough = .6; }
 #endif

 #ifdef VRAI
 else { gSkin = 1.; tc.rgb *= vTon; float ly = dot(tc.rgb, vec3(.3, .6, .1)); tc.rgb = mix(vec3(ly), tc.rgb, .78)*.95; tc.rgb *= 1.-vAge*.10*smoothstep(.45, .8, vno(vMapUv*vec2(9., 70.)+vEt.w*37.)); gRough = mix(.66, .30, gN.b); float mo = max(vEt.x*.9, vEt.y); gRough = mix(gRough, .24, mo*.62); if (mo > .05) { gouttes(vMapUv*vec2(150., 112.), mo*.55); gouttes(vMapUv*vec2(251., 190.)+4.3, mo*.7); gRough = mix(gRough, .06, gGou); tc.rgb *= 1.-.10*mo; } }
 #else
 else { gSkin = 1.; { float ba = smoothstep(uYc.x, uYc.y, vHaut); tc.rgb *= mix(uCou, uMoy, ba); tc.rgb = mix(vec3(.467, .244, .149), tc.rgb, .12+.88*smoothstep(uYc.x-.02, uYc.y, vHaut)); gCou = 1.-ba; gN.xy = mix(vec2(.5), gN.xy, ba); } float l = dot(tc.rgb, vec3(.3, .6, .1)); float poil = 1.-smoothstep(.06, .20, l); tc.rgb *= vTon; { float ly = dot(tc.rgb, vec3(.3, .6, .1)); tc.rgb = mix(vec3(ly), tc.rgb, .70)*.95; } poil *= 1.-gCou; gSkin = 1.-poil; peau(tc.rgb, gSkin*(1.-gCou), vMapUv); gRough = mix(mix(mix(.64, .40, gN.b), .60, gCou), .85, poil); { float mo = max(vEt.x*.9, vEt.y); gRough = mix(gRough, .27, mo*.62*gSkin); if (mo > .05) { gouttes(vMapUv*vec2(74., 82.), mo*.55); gouttes(vMapUv*vec2(121., 131.)+4.3, mo*.7); gGou *= gSkin; gRough = mix(gRough, .06, gGou); tc.rgb *= 1.-.10*mo; } } }
 #endif
#elif defined(FUR)
 { float h = fract(vSlot), l = dot(tc.rgb, vec3(.3, .6, .1)), dens = max(1.-smoothstep(.07, .17, l), (1.-smoothstep(.16, .42, (tc.r-tc.b)/max(tc.r, .01)))*step(.3, vTint.r)); float f = texture2D(uFur, vMapUv*vec2(11., 12.)).r, gris = step(.3, vTint.r), cov = smoothstep(0., .16, f*dens*mix(1., .70, gris)-h*.92-.05); if (cov < mix(.06+.50*tram()*(1.-h), .06, uNet)) discard; tc = vec4(vTint*mix(vec3(1.), vec3(1.06, .97, .86), gris)*(mix(.18, .26, gris)+1.1*h)*(.6+.8*f)*mix(1., mix(.75, 1.15, h21(floor(vMapUv*vec2(420., 210.)))), gris), cov); gRough = .8; }
#elif defined(CARD)
 { float al = tc.a;
 #ifdef VRAI
 { vec2 q = vMapUv*2048.; float mp = .5*log2(max(1., max(dot(dFdx(q), dFdx(q)), dot(dFdy(q), dFdy(q))))); al *= 1.+mp*.30; }
 /* sans lissage matériel (réglage léger), un tramage fin remplace la coupe nette : barbe et sourcils gardent leurs pointes */ if (al < mix(.16+.62*tram(), .10, uNet)) discard; tc.rgb *= vTint; tc.a = clamp(al*1.15, 0., 1.); gRough = .46;
 #else
 if (al < mix(.16+.40*tram(), .34, uNet)) discard; tc.rgb *= vTint; tc.a = smoothstep(.30, .72, al); gRough = .58;
 #endif
 }
#else
 #ifdef LUSTRE
 { float sk = 0.; vec3 ti = vTint;
 #else
 { float sk = smoothstep(.25, .75, gN.b); vec3 ti = vTint;
 #endif
 #ifdef WAX
 if (vSlot > 4.5 && vSlot < 5.5) { vec2 w = vMapUv*vec2(3.6, 3.6), k = (fract(w)*.985+.0075+vWax)*.5; ti *= textureGrad(uWax, k, dFdx(w)*.5, dFdy(w)*.5).rgb*1.25; }
 #endif
 tc.rgb *= mix(ti, vTon*uMoy, sk); { float ly = dot(tc.rgb, vec3(.3, .6, .1)); tc.rgb = mix(tc.rgb, mix(vec3(ly), tc.rgb, .70)*.95, sk); } gSkin = sk; peau(tc.rgb, sk, vMapUv); gRough = mix(vSlot > 3.5 && vSlot < 4.5 ? .55 : .88, .60, sk);
 #ifdef LUSTRE
 gRough = mix(.88, .30, gN.b);
 #endif
 #ifdef CRISTAL
 gRough = vMapUv.y < .25 ? .06 : vMapUv.y < .5 ? .20 : .12;
 #endif
 { /* latérite sur les chaussures et le bas ; tissu trempé plus sombre et brillant ; auréoles de sueur */ float po = vEt.z*(vSlot > 3.5 && vSlot < 4.5 ? .75 : vSlot > 1.5 && vSlot < 2.5 ? .42 : .20)*(.45+.9*vno(vMapUv*31.))*(1.-.6*sk); tc.rgb = mix(tc.rgb, vec3(.30, .175, .095), clamp(po, 0., .8)); float su = (1.-sk)*vEt.x*step(vSlot, 1.5)*smoothstep(.50, .74, vno(vMapUv*vec2(7., 6.)+vEt.w*9.))*.75, mo = max(vEt.y, su); tc.rgb *= 1.-mix(.46, .08, sk)*mo; gRough = mix(gRough, mix(.60, .27, sk), max(vEt.y, sk*vEt.x*.7)); }
 #ifdef PRINT
 if (vSlot < 1.5) { vec2 q = (vMapUv-uPrR.xy)/uPrR.zw; if (abs(q.x-.5) < .5 && abs(q.y-.5) < .5) { float p = texture2D(uPrint, q).r; vec3 enc = dot(vTint, vec3(.33)) > .22 ? vec3(.03) : vec3(.72, .70, .66); tc.rgb = mix(tc.rgb, enc*(.55+.6*tc.r/max(vTint.r, .01)*.7), p*.92); } }
 #endif
 }
#endif
diffuseColor *= tc;
`;
const NORF = `
#if defined(NMAP) && !defined(FUR)
 if (gEye < .5) { vec2 nq = gN.xy*2.-1.; nq.y = -nq.y;
 #ifdef HEAD
 if (gSkin > .1) {
 #ifdef VRAI
 vec2 d = texture2D(uDet, vMapUv*vec2(150., 112.)).xy*2.-1.; nq += d*(.10+.25*vAge)+gGn*.55*gGou;
 #else
 vec2 d = texture2D(uDet, vMapUv*vec2(34., 38.)).xy*2.-1.; nq += d*mix(.34+.34*vAge, .20, gCou)*gSkin+gGn*.55*gGou;
 #endif
 }
 #elif !defined(FAR)
 { vec2 d = texture2D(uDet, vMapUv*vec2(118., 118.)).xy*2.-1.; nq += d*mix(.42*(1.-.6*vEt.y), .20, gSkin); }
 #endif
 vec3 mapN = vec3(nq*normalScale, 0.); mapN.z = sqrt(max(.08, 1.-dot(mapN.xy, mapN.xy))); normal = normalize(tbn*mapN); }
#endif`;
const LPH = THREE.ShaderChunk.lights_physical_pars_fragment.replace('vec3 irradiance = dotNL * directLight.color;', 'float ndl = dot(geometryNormal, directLight.direction); vec3 ww = vec3(.28, .14, .09)*gSkin; vec3 sk = clamp((ndl+ww)/(1.+ww), 0., 1.); sk = mix(vec3(dotNL), sk*sk*(1.+ww*.6)+sk*(1.-sk)*.55*gSkin+sk*(1.-gSkin)*0., gSkin*.75); vec3 irradiance = dotNL * directLight.color;').replace('reflectedLight.directDiffuse += irradiance * BRDF_Lambert( material.diffuseColor );', 'reflectedLight.directDiffuse += sk * directLight.color * BRDF_Lambert( material.diffuseColor );');
const patch = (mat, D, U) => {
  mat.defines = mat.defines || {}; for (const k of D) mat.defines[k] = 1; const depth = mat.isMeshDepthMaterial;
  mat.onBeforeCompile = s => {
    Object.assign(s.uniforms, U);
    s.vertexShader = s.vertexShader.replace('#include <common>', '#include <common>\n' + VERT_PARS)
      .replace('#include <uv_vertex>', `#include <uv_vertex>
        vec4 xt = texelFetch(uPose, ivec2(${NB*3+7}, int(aRow)), 0); vSlot = aSlot; vTon = texelFetch(uPose, ivec2(${NB*3}, int(aRow)), 0).rgb; vWax = vec2(mod(xt.x, 2.), floor(xt.x*.5));
        { float w0 = texelFetch(uPose, ivec2(${NB*3}, int(aRow)), 0).w, w1 = texelFetch(uPose, ivec2(${NB*3+1}, int(aRow)), 0).w; vEt = vec4(xt.z, xt.w, w1, w0); vAge = texelFetch(uPose, ivec2(${NB*3+2}, int(aRow)), 0).w; } vTint = aSlot > 7.5 ? texelFetch(uPose, ivec2(${NB*3+6}, int(aRow)), 0).rgb : aSlot > 5.5 ? vec3(1.) : texelFetch(uPose, ivec2(${NB*3} + int(aSlot + .5), int(aRow)), 0).rgb;`)
      .replace('#include <beginnormal_vertex>', SKIN + '\nvec3 objectNormal = normalize(mat3(sm) * normal);')
      .replace('#include <begin_vertex>', (depth ? SKIN : '') + `
        vHaut = position.y;
        vec3 pm = position;
        #ifdef MORPH
        { vec4 f1 = texelFetch(uPose, ivec2(${NB*3+8}, int(aRow)), 0), f2 = texelFetch(uPose, ivec2(${NB*3+9}, int(aRow)), 0); if (aSlot > 8.5 && aSlot < 9.5) pm += (aM0.xyz*f2.y + aM1.xyz*f2.z)*.03; else { vec4 f3 = texelFetch(uPose, ivec2(${NB*3+10}, int(aRow)), 0); pm += (aM0.xyz*f1.x + aM1.xyz*f1.y + aM2.xyz*f1.z + aM3.xyz*f1.w + aM4.xyz*f2.x + vec3(aM0.w, aM1.w, aM2.w)*f3.x + vec3(aM3.w, aM4.w, aM5.x)*f3.y + aM5.yzw*f3.z)*.03; } }
        #endif
        vec3 transformed = (sm * vec4(pm, 1.)).xyz; if (aSlot > 5.5 && aSlot < 6.5 && texelFetch(uPose, ivec2(${NB*3+7}, int(aRow)), 0).y < .5) transformed = vec3(0., -99., 0.);`);
    if (depth) { if (mat.defines.CARD) s.fragmentShader = s.fragmentShader.replace('#include <map_fragment>', 'if (texture2D(map, vMapUv).a < .4) discard;'); return; }
    s.fragmentShader = s.fragmentShader.replace('#include <common>', '#include <common>\n' + FRAG_PARS)
      .replace('#include <map_fragment>', MAPF).replace('#include <roughnessmap_fragment>', 'float roughnessFactor = gRough;').replace('#include <metalnessmap_fragment>', '#ifdef METAL\nfloat metalnessFactor = .92; roughnessFactor = .24;\n#elif defined(LISSE)\nfloat metalnessFactor = 0.; roughnessFactor = .14;\n#else\nfloat metalnessFactor = 0.;\n#endif').replace('#include <normal_fragment_maps>', NORF).replace('#include <lights_physical_pars_fragment>', LPH).replace('#include <lights_physical_fragment>', '#include <lights_physical_fragment>\n#if defined(FUR) || defined(CARD)\n#ifdef VRAI\nmaterial.specularColor *= .3; material.specularF90 = .08;\n#else\nmaterial.specularColor *= .22; material.specularF90 = .10;\n#endif\n#else\nif (gSkin > .01 && gEye < .5) { material.specularColor *= mix(.25, .85, gSkin); material.specularF90 = mix(.12, .8, gSkin); } if (gBou > .5) { material.specularColor *= .35; material.specularF90 = .12; }\n#endif')
      .replace('#include <opaque_fragment>', `float vn = clamp(dot(normalize(vViewPosition), normal), 0., 1.), rim = pow(1.-vn, 3.5); outgoingLight += diffuseColor.rgb*rim*mix(.35, .55, gSkin)*uAmbK;
        if (uKey.x > 0.) { vec3 kd = normalize(vec3(uKey.y, .42, .78)), vv = normalize(vViewPosition); float a = dot(normal, kd), ka = clamp((a+.35)/1.35, 0., 1.); float oc = clamp(.35+.65*smoothstep(-.6, .35, normal.y), 0., 1.); vec3 kc = mix(vec3(1., .95, .88), vec3(1., .90, .80), gSkin); outgoingLight += diffuseColor.rgb*kc*ka*ka*uKey.x*oc; float hs = pow(max(0., dot(normal, normalize(kd+vv))), mix(18., 46., gSkin)); outgoingLight += kc*hs*uKey.x*mix(.006, .055, gSkin)*step(gEye, .5); vec3 rd = normalize(vec3(-uKey.y*1.6, .55, -.75)); outgoingLight += (diffuseColor.rgb*.9+.03)*vec3(.95, .98, 1.)*pow(max(0., dot(normal, rd)*.5+.5), 3.)*pow(1.-vn, 1.6)*uKey.x*1.5; }
        #if defined(FUR) || defined(CARD)
        outgoingLight *= mix(.45, 1., clamp(vSlot >= 10. ? fract(vSlot) : 1., 0., 1.));
        #endif
        if (gEye > .5) { vec3 rr = inverseTransformDirection(reflect(-normalize(vViewPosition), normal), viewMatrix); outgoingLight += vec3(.85, .93, 1.)*smoothstep(.50, .68, rr.y)*(1.-smoothstep(.86, .95, rr.y))*.16*envMapIntensityK; }
        #include <opaque_fragment>
        #if defined(FUR) || defined(CARD)
        gl_FragColor.a = tc.a;
        #endif
        #ifdef CRISTAL
        { vec3 sp = reflectedLight.directSpecular+reflectedLight.indirectSpecular; float bo = pow(1.-vn, 1.6), a = vMapUv.y < .25 ? .93 : vMapUv.y < .5 ? 1. : .10+.50*bo; gl_FragColor.a = clamp(a+min(dot(sp, vec3(.4)), .45), 0., 1.); }
        #endif`).replace('envMapIntensityK', '1.');
  };
  mat.customProgramCacheKey = () => 'gens2' + D.join('') + (depth ? 'D' : 'C');
  return mat;
};
/* petites textures calculées : grain de peau, poils */
const tile = (n, f) => { const d = new Uint8Array(n*n*4); f(d, n); const t = new THREE.DataTexture(d, n, n); t.wrapS = t.wrapT = THREE.RepeatWrapping; t.magFilter = THREE.LinearFilter; t.minFilter = THREE.LinearMipmapLinearFilter; t.generateMipmaps = true; t.anisotropy = 4; t.needsUpdate = true; return t; };
const mkDet = () => tile(256, (d, n) => { const h = new Float32Array(n*n), R = () => Math.random(); for (let i = 0; i < 1500; i++) { const x = R()*n, y = R()*n, r = 1.4+R()*2.6, a = .3+R()*.7; for (let v = -6; v <= 6; v++) for (let u = -6; u <= 6; u++) { const q = Math.hypot(u, v)/r; if (q < 1.6) h[((y+v|0)+n)%n*n+((x+u|0)+n)%n] -= a*Math.exp(-q*q*2); } } for (let y = 0; y < n; y++) for (let x = 0; x < n; x++) { const g = (i, j) => h[(y+j+n)%n*n+(x+i+n)%n], k = (y*n+x)*4; d[k] = 127.5+Math.max(-1, Math.min(1, g(-1, 0)-g(1, 0)))*110; d[k+1] = 127.5+Math.max(-1, Math.min(1, g(0, -1)-g(0, 1)))*110; d[k+2] = 128; d[k+3] = 255; } });
const mkFur = () => tile(256, (d, n) => { const R = () => Math.random(), h = new Float32Array(n*n); for (let i = 0; i < 900; i++) { const x = R()*n, y = R()*n, r = 3+R()*7, a0 = R()*6.28, L = 1.6+R()*4, H = .45+R()*.55; for (let a = 0; a < L; a += .7/r) { const X = x+Math.cos(a0+a)*r, Y = y+Math.sin(a0+a)*r, hh = H*(1-.35*a/L); for (let v = -2; v <= 2; v++) for (let u = -2; u <= 2; u++) { const q = Math.hypot(X-Math.floor(X)-u, Y-Math.floor(Y)-v), k = ((Math.floor(Y)+v)%n+n)%n*n+((Math.floor(X)+u)%n+n)%n; h[k] = Math.max(h[k], hh*Math.max(0, 1-q*.42)); } } } for (let i = 0; i < n*n; i++) { d[i*4] = d[i*4+1] = d[i*4+2] = Math.min(255, h[i]*255+10); d[i*4+3] = 255; } });

/* géométrie prête à lisser : lit une partie du fichier */
/* huit déformations par sommet, rangées dans six attributs : clignement, a, o, sourire, sourcils, colère, tristesse, frayeur */
const NM = 8, NM3 = NM*3, MOR = [[0, 1, 2, 15], [3, 4, 5, 16], [6, 7, 8, 17], [9, 10, 11, 18], [12, 13, 14, 19], [20, 21, 22, 23]];
const ech = (a, k) => { const o = new Float32Array(a.length); for (let i = 0; i < o.length; i++) o[i] = a[i]/k; return o; };
const lit = (b, l) => { const P = new Int16Array(b, l.p, l.v*4), N = new Int8Array(b, l.n, l.v*4), g = { v: l.v, pos: new Float32Array(l.v*3), nor: new Float32Array(l.v*3), slot: new Float32Array(l.v), len: new Float32Array(l.v), uv: ech(new Uint16Array(b, l.uv, l.v*2), 65535), bi: Array.from(new Uint8Array(b, l.bi, l.v*4)), bw: ech(new Uint8Array(b, l.bw, l.v*4), 255), ix: Array.from(new Uint16Array(b, l.ix, l.i)), mo: l.mo !== undefined ? new Float32Array(l.v*NM3) : null }; for (let i = 0; i < l.v; i++) { for (let c = 0; c < 3; c++) { g.pos[i*3+c] = P[i*4+c]/32767*2.5; g.nor[i*3+c] = N[i*4+c]/127; } g.slot[i] = P[i*4+3]; g.len[i] = N[i*4+3]/127*.03; } if (g.mo) { const M = new Int8Array(b, l.mo, l.v*NM*4); for (let i = 0; i < l.v*NM; i++) for (let c = 0; c < 3; c++) g.mo[i*3+c] = M[i*4+c]/127; } return g; };
/* arrondit une tête : chaque triangle en donne quatre, posés sur la courbure (Phong) */
const arrondi = g => { const K = new Map(), rep = new Int32Array(g.v), sn = []; for (let i = 0; i < g.v; i++) { const k = Math.round(g.pos[i*3]*2e4)+'_'+Math.round(g.pos[i*3+1]*2e4)+'_'+Math.round(g.pos[i*3+2]*2e4); let r = K.get(k); if (r === undefined) { r = sn.length/3; K.set(k, r); sn.push(0, 0, 0); } rep[i] = r; for (let c = 0; c < 3; c++) sn[r*3+c] += g.nor[i*3+c]; } for (let i = 0; i < sn.length; i += 3) { const l = Math.hypot(sn[i], sn[i+1], sn[i+2]) || 1; sn[i] /= l; sn[i+1] /= l; sn[i+2] /= l; }
  const max = g.v+g.ix.length, pr = (a, k) => { const t = new Float32Array(max*k); t.set(a); return t; }, pos = pr(g.pos, 3), nor = pr(g.nor, 3), slot = pr(g.slot, 1), len = pr(g.len, 1), uv = pr(g.uv, 2), bw = pr(g.bw, 4), bi = new Uint8Array(max*4), mo = g.mo ? pr(g.mo, NM3) : null, ix = new Uint32Array(g.ix.length*4), E = new Map(), B = [0, 0, 0, 0, 0, 0, 0, 0], X = [0, 0, 0, 0, 0, 0, 0, 0]; bi.set(g.bi); let n = g.v;
  const mid = (a, b) => { const k = a < b ? a*65536+b : b*65536+a; let m = E.get(k); if (m !== undefined) return m; m = n++; E.set(k, m); const na = rep[a]*3, nb = rep[b]*3, p = g.pos; let da = 0, db = 0; for (let c = 0; c < 3; c++) { const q = (p[a*3+c]+p[b*3+c])/2; da += (q-p[a*3+c])*sn[na+c]; db += (q-p[b*3+c])*sn[nb+c]; } const dt = sn[na]*sn[nb]+sn[na+1]*sn[nb+1]+sn[na+2]*sn[nb+2], f = dt > .2 ? .62 : 0; for (let c = 0; c < 3; c++) pos[m*3+c] = (p[a*3+c]+p[b*3+c])/2-f*.5*(da*sn[na+c]+db*sn[nb+c]); const x = g.nor[a*3]+g.nor[b*3], y = g.nor[a*3+1]+g.nor[b*3+1], z = g.nor[a*3+2]+g.nor[b*3+2], l = Math.hypot(x, y, z) || 1; nor[m*3] = x/l; nor[m*3+1] = y/l; nor[m*3+2] = z/l; slot[m] = g.slot[a]; len[m] = (g.len[a]+g.len[b])/2; uv[m*2] = (g.uv[a*2]+g.uv[b*2])/2; uv[m*2+1] = (g.uv[a*2+1]+g.uv[b*2+1])/2;
    let w = 0; for (let s = a, t = 0; t < 2; s = b, t++) for (let c = 0; c < 4; c++) { const e = g.bi[s*4+c], v = g.bw[s*4+c]/2; if (!(v > 0)) continue; let j = 0; while (j < w && B[j] !== e) j++; if (j < w) X[j] += v; else { B[w] = e; X[w++] = v; } } for (let i = 1; i < w; i++) { const e = B[i], v = X[i]; let j = i-1; for (; j >= 0 && X[j] < v; j--) { B[j+1] = B[j]; X[j+1] = X[j]; } B[j+1] = e; X[j+1] = v; } let S = 0; if (w > 4) w = 4; for (let i = 0; i < w; i++) S += X[i]; for (let i = 0; i < w; i++) { bi[m*4+i] = B[i]; bw[m*4+i] = X[i]/S; } if (mo) for (let c = 0; c < NM3; c++) mo[m*NM3+c] = (g.mo[a*NM3+c]+g.mo[b*NM3+c])/2; return m; };
  for (let i = 0, j = 0; i < g.ix.length; i += 3) { const a = g.ix[i], b = g.ix[i+1], c = g.ix[i+2], x = mid(a, b), y = mid(b, c), z = mid(c, a); ix[j++] = a; ix[j++] = x; ix[j++] = z; ix[j++] = x; ix[j++] = b; ix[j++] = y; ix[j++] = z; ix[j++] = y; ix[j++] = c; ix[j++] = x; ix[j++] = y; ix[j++] = z; } return { pos: pos.slice(0, n*3), nor: nor.slice(0, n*3), slot: slot.slice(0, n), len: len.slice(0, n), uv: uv.slice(0, n*2), bi: bi.slice(0, n*4), bw: bw.slice(0, n*4), mo: mo && mo.slice(0, n*NM3), ix, v: n }; };
/* coques de cheveux ou de barbe */
const coques = (g, signe, nb) => { const T = []; for (let i = 0; i < g.ix.length; i += 3) { const a = g.ix[i], b = g.ix[i+1], c = g.ix[i+2]; if ((g.len[a]*signe > .0006 || g.len[b]*signe > .0006 || g.len[c]*signe > .0006) && g.slot[a] < 1 && g.slot[b] < 1 && g.slot[c] < 1) T.push(a, b, c); } if (!T.length) return null; const M = new Map(); for (const v of T) if (!M.has(v)) M.set(v, M.size); const n = M.size, N = n*nb, o = { pos: new Float32Array(N*3), nor: new Float32Array(N*3), slot: new Float32Array(N), uv: new Float32Array(N*2), bi: new Uint8Array(N*4), bw: new Float32Array(N*4), mo: g.mo ? new Float32Array(N*NM3) : null, ix: new Uint32Array(T.length*nb), v: N }; let i = 0, k = 0; for (let s = 1; s <= nb; s++) { const h = s/nb; for (const v of M.keys()) { const L = Math.max(0, g.len[v]*signe), e = L*h; for (let c = 0; c < 3; c++) { o.pos[i*3+c] = g.pos[v*3+c]+g.nor[v*3+c]*e; o.nor[i*3+c] = g.nor[v*3+c]; } o.slot[i] = 10+Math.min(.985, L > .0006 ? h*.98 : .98); o.uv[i*2] = g.uv[v*2]; o.uv[i*2+1] = g.uv[v*2+1]; for (let c = 0; c < 4; c++) { o.bi[i*4+c] = g.bi[v*4+c]; o.bw[i*4+c] = g.bw[v*4+c]; } if (o.mo) for (let c = 0; c < NM3; c++) o.mo[i*NM3+c] = g.mo[v*NM3+c]; i++; } for (const v of T) o.ix[k++] = M.get(v)+(s-1)*n; } return o; };
const serre = (a, k, T) => { const o = new T(a.length); for (let i = 0; i < o.length; i++) o[i] = Math.round(a[i]*k); return o; };
const geo = (o, mo) => { const g = new THREE.InstancedBufferGeometry(), M = o.att ||= {}, A = (n, a, c, T = Float32Array, nz) => g.setAttribute(n, M[n] ||= new THREE.BufferAttribute(a instanceof T ? a : T.from(a), c, !!nz)); /* les niveaux de détail d’une même partie partagent leurs sommets */ A('position', o.pos, 3); A('normal', o.nor, 3); A('uv', o.uv, 2); A('aSlot', o.slot, 1); A('aBI', o.bi, 4, Uint8Array); A('aBW', M.aBW ? 0 : serre(o.bw, 65535, Uint16Array), 4, Uint16Array, true); if (mo && o.mo) MOR.forEach((Q, k) => { if (M['aM'+k]) return A('aM'+k); const a = new Int8Array(o.v*4); for (let i = 0; i < o.v; i++) for (let c = 0; c < 4; c++) a[i*4+c] = Math.round(o.mo[i*NM3+Q[c]]*127); A('aM'+k, a, 4, Int8Array, true); }); g.setIndex(new THREE.BufferAttribute(o.v > 65535 ? Uint32Array.from(o.ix) : Uint16Array.from(o.ix), 1)); const row = new THREE.InstancedBufferAttribute(new Float32Array(MAXP), 1); row.setUsage(THREE.DynamicDrawUsage); g.setAttribute('aRow', row); g.instanceCount = 0; G.libre(g); return [g, row]; };

/* pagne long : l’enveloppe du bassin et des jambes, relevée sur le corps, tombe jusqu’aux chevilles ; chaque côté suit sa jambe */
const PAG = { y0: .985, y1: .085 };
const pagne = (g, k) => { const [nt, ny] = [[40, 22], [20, 11], [12, 6]][k], o = { pos: [], nor: [], slot: [], len: [], uv: [], bi: [], bw: [], mo: null, ix: [], v: 0 }, R = [], sm = (a, b, x) => { x = Math.max(0, Math.min(1, (x-a)/(b-a))); return x*x*(3-2*x); };
  for (let j = 0; j <= ny; j++) { const y = PAG.y0+(PAG.y1-PAG.y0)*j/ny, S = [], r = []; for (let a = 0; a < 64; a++) { const t = a/64*2*Math.PI, c = Math.cos(t), s = Math.sin(t); let m = .05; for (let i = 0; i < g.v; i++) { const Y = g.pos[i*3+1], X = g.pos[i*3]; if (Math.abs(Y-y) < .045 && Math.abs(X) < .275) m = Math.max(m, X*c+g.pos[i*3+2]*s); } S.push(m); } for (let i = 0; i <= nt; i++) { const t = i/nt*2*Math.PI; let m = 9; for (let a = 0; a < 64; a++) { const c = Math.cos(a/64*2*Math.PI-t); if (c > .15) m = Math.min(m, S[a]/c); } r.push(m); } R.push(r); }
  for (let j = 1; j <= ny; j++) for (let i = 0; i <= nt; i++) { const y = j/ny; R[j][i] = Math.max(R[j][i], R[j-1][i]*(1-.035*22/ny)); if (y < .3) R[j][i] = Math.max(R[j][i], R[0][i]); }
  const P = (i, j) => { const t = i/nt*2*Math.PI, y = j/ny, pli = (.0042*Math.sin(t*9+1.3)+.003*Math.sin(t*17+y*2))*sm(.12, .9, y), rab = .009*sm(1.18, 1.24, t)*(1-sm(1.9, 3.6, t)), q = R[j][i]+.010+pli+rab+.006*y; return [Math.cos(t)*q, PAG.y0+(PAG.y1-PAG.y0)*y, Math.sin(t)*q]; };
  for (let j = 0; j <= ny; j++) for (let i = 0; i <= nt; i++) { const c = P(i, j), I = i % nt, a = P((I+1) % nt, j), b = P((I-1+nt) % nt, j), u = P(i, Math.max(0, j-1)), d = P(i, Math.min(ny, j+1)), A = [a[0]-b[0], a[1]-b[1], a[2]-b[2]], D = [d[0]-u[0], d[1]-u[1], d[2]-u[2]], n = [A[1]*D[2]-A[2]*D[1], A[2]*D[0]-A[0]*D[2], A[0]*D[1]-A[1]*D[0]], sg = n[0]*c[0]+n[2]*c[2] < 0 ? -1 : 1, l = Math.hypot(...n)*sg || 1; o.pos.push(...c); o.nor.push(n[0]/l, n[1]/l, n[2]/l); o.slot.push(5); o.len.push(0); o.uv.push(i/nt*.80, j/ny*.60);
    const w = c[0]/Math.max(.05, Math.abs(P(0, j)[0])), L = sm(-1.25, 1.25, w), y = c[1], h = sm(.985, .74, y)*.96, m = sm(.60, .40, y); o.bi.push(B.pelvis, 0, 0, 0); const W = [['pelvis', 1-h], ['thigh_l', h*(1-m)*L], ['thigh_r', h*(1-m)*(1-L)], ['calf_l', h*m*L], ['calf_r', h*m*(1-L)]].sort((a, b) => b[1]-a[1]).slice(0, 4), S = W.reduce((s, x) => s+x[1], 0); o.bi.length -= 4; for (const [n, x] of W) { o.bi.push(B[n]); o.bw.push(x/S); } }
  for (let j = 0; j < ny; j++) for (let i = 0; i < nt; i++) { const a = j*(nt+1)+i, b = a+nt+1; o.ix.push(a, a+1, b, a+1, b+1, b); } o.v = o.slot.length; return o; };
/* étoffe tombante : plis doux creusés d’ombre, bordure en bas, rabat devant */
const toile = () => { const n = 512, c = document.createElement('canvas'), k = document.createElement('canvas'); c.width = c.height = k.width = k.height = n; const x = c.getContext('2d'), z = k.getContext('2d'), I = x.createImageData(n, n), J = z.createImageData(n, n), h = new Float32Array(n*n), W = n/.80; for (let j = 0; j < n; j++) { const y = j/n/.60, f = .25+.75*Math.min(1, Math.max(0, y)); for (let i = 0; i < n; i++) { const t = i/W*2*Math.PI, q = t+.10*Math.sin(y*5+t*3)*y; h[j*n+i] = (Math.sin(q*9+1.3)*.5+Math.sin(q*17+y*3)*.32+Math.sin(q*31+2+y*2)*.18)*f+(t > 1.2 && t < 1.23 ? -1.2 : 0)+(y > .972 && y < .980 ? -.7 : 0)+.25*Math.sin(y*26+Math.sin(t*3)*2.2)*(y < .35 ? 1 : .35); } }
  const H = (i, j) => h[Math.max(0, Math.min(n-1, j))*n+(i+n)%n]; for (let j = 0; j < n; j++) for (let i = 0; i < n; i++) { const o = (j*n+i)*4, v = 214+30*Math.max(-1.6, Math.min(1, h[j*n+i])); I.data[o] = I.data[o+1] = I.data[o+2] = v; I.data[o+3] = 255; const dx = (H(i+2, j)-H(i-2, j))*1.15, dy = (H(i, j+2)-H(i, j-2))*1.15, l = Math.hypot(dx, dy, 1); J.data[o] = 127.5-dx/l*127; J.data[o+1] = 127.5+dy/l*127; J.data[o+2] = 0; J.data[o+3] = 255; } x.putImageData(I, 0, 0); z.putImageData(J, 0, 0); return [c, k].map((e, i) => { const t = new THREE.CanvasTexture(e); t.flipY = false; t.wrapS = t.wrapT = THREE.RepeatWrapping; t.anisotropy = 4; if (!i) t.colorSpace = THREE.SRGBColorSpace; return t; }); };
/* sous le pagne, les jambes n’ont pas à être dessinées */
const sansJambes = g => { const ix = []; for (let i = 0; i < g.ix.length; i += 3) { let d = 1; for (let c = 0; c < 3; c++) { const v = g.ix[i+c], y = g.pos[v*3+1]; if (y < .125 || y > .80 || Math.abs(g.pos[v*3]) > .29) { d = 0; break; } } if (!d) ix.push(g.ix[i], g.ix[i+1], g.ix[i+2]); } return { ...g, ix }; };
const LUSTRE = /^(x_foulard|k_casquette|x_poches)$/, DOUBLE = /^x_(foulard|pagne)$/;
class Crowd {
  constructor(scene, A) {
    A.animMeta.rest = { hero: A.animMeta.rest.hero, ...A.gens.rest }; this.anims = new Anims(A.animMeta, A.anim); A.gens.parts.x_pagne = { wax: 1, t: [0, 1], lods: [0, 1, 2] }; this.list = []; this.scene = scene; this.A = A; this.parts = {}; this.mats = []; this.deps = {};
    this.types = {}; for (const k in CAST) this.types[k] = { rest: CAST[k].s };
    this.data = new Float32Array(W * MAXP * 4); this.tex = new THREE.DataTexture(this.data, W, MAXP, THREE.RGBAFormat, THREE.FloatType); this.tex.needsUpdate = true;
    this.u = { uPose: { value: this.tex }, uDet: { value: mkDet() }, uFur: { value: mkFur() }, uWax: { value: A.wax || null }, uKey: { value: new THREE.Vector4(0, .55, 0, 0) }, uAmbK: { value: 1 }, uNet: { value: 1 }, uPrint: { value: null }, uPrR: { value: new THREE.Vector4(.375, .535, .27, .135) } };
    this.frame = 0; this.fr = new THREE.Frustum(); this.pm = new THREE.Matrix4(); this.sp = new THREE.Sphere(new V3(), 1.4); this.lodDist = 7.5; this.lod2 = 21; this.maxDist = 95;
  }
  /* une partie du corps n'est préparée qu'à son premier emploi */
  part(n) {
    if (this.parts[n]) return this.parts[n]; const A = this.A, [n0, sous] = n.split('~'), d = A.gens.parts[n0]; if (!d) { console.warn('partie', n); return this.parts[n] = { lods: [], all: [] }; } const kind = n[0] === 'h' ? 'HEAD' : n[0] === 'c' ? 'CARD' : 'BODY', T = this.parts[n] = { lods: [], kind };
    const pg = n === 'x_pagne', to = pg && toile(), tx = pg ? to[0] : sous ? this.part(n0).tx : A.tex(n0+'_c', true), nx = pg ? to[1] : sous ? this.part(n0).nx : d.t[1] ? A.tex(n0+'_n', false) : null, v3 = a => new V3(...(a || [1, 1, 1])), uP = { ...this.u, uMoy: { value: v3(d.moy) }, uCou: { value: v3(d.cou || d.moy) }, uYc: { value: new THREE.Vector2(...(d.ycou || [0, 1])) } }, mk = D => { const m = (G.lit || (x => x))(patch(new THREE.MeshStandardMaterial({ map: tx, normalMap: nx, roughness: .86, metalness: 0, side: kind === 'CARD' || DOUBLE.test(n) || kind === 'HEAD' && !D.includes('FUR') && !D.includes('FAR') ? 2 : 0 }), D, uP)); if (D.includes('FUR') || D.includes('CARD')) m.alphaToCoverage = true; if (D.includes('CRISTAL')) m.transparent = true; m.envMapIntensity = this.mats[0]?.envMapIntensity ?? 1; this.mats.push(m); return m; };
    const base = [kind, ...(d.vrai ? ['VRAI'] : []), ...(nx ? ['NMAP'] : []), ...(d.wax ? ['WAX'] : []), ...(d.print ? ['PRINT'] : []), ...(/^x_(chaine|or|creoles)$/.test(n) ? ['METAL'] : /^x_(lunettes|soleil)$/.test(n) ? ['LISSE'] : n === 'x_cristal' ? ['CRISTAL'] : LUSTRE.test(n) ? ['LUSTRE'] : [])], m0 = mk([...base, ...(kind === 'HEAD' || d.vrai ? ['MORPH'] : [])]), m2 = mk([...base.filter(x => x !== 'NMAP' || kind === 'BODY'), 'FAR']);
    const dep = far => { const k = kind === 'CARD' ? n+far : 'x'+far; return this.deps[k] = this.deps[k] || patch(new THREE.MeshDepthMaterial({ depthPacking: THREE.RGBADepthPacking, ...(kind === 'CARD' ? { map: tx, side: 2 } : {}) }), [...(kind === 'CARD' ? ['CARD'] : []), ...(d.vrai && kind === 'CARD' && !far ? ['MORPH'] : []), ...(far ? ['FAR'] : [])], this.u); };
    const mesh = (o, mat, far, mo, ombre = true) => { const [g, row] = geo(o, mo), m = new THREE.Mesh(g, mat); m.frustumCulled = false; m.castShadow = ombre; m.receiveShadow = true; m.customDepthMaterial = dep(far); m.visible = false; this.scene.add(m); return { m, row, n: 0 }; };
    T.tx = tx; T.nx = nx; const L = pg ? d.lods.map(k => pagne(lit(A.people, A.gens.parts.b_ftee.lods[1]), k)) : d.lods.map(l => lit(A.people, l)); if (sous === 'pagne') for (let i = 0; i < L.length; i++) L[i] = sansJambes(L[i]); if (sous && kind === 'HEAD') for (const g of L) for (let i = 0; i < g.v; i++) { const y = g.pos[i*3+1], z = g.pos[i*3+2], u = 1.6645+.40*(z+.091)-y; if (g.len[i] > 0) g.len[i] *= Math.max(.10, Math.min(1, u/.012)); } if (d.vrai && kind === 'CARD') { /* mèches vraies : sous un couvre-chef, celles qui le traverseraient sont retirées ; de loin, on n’en garde qu’une partie */ const g = L[0], ix = []; for (let i = 0; i < g.ix.length; i += 3) { const v = g.ix[i], y = g.pos[v*3+1], z = g.pos[v*3+2]; if (!sous || i < d.cils*3 || y < 1.6605+.40*(z+.091)-.002) ix.push(g.ix[i], g.ix[i+1], g.ix[i+2]); } const part = f => ({ ...g, ix: ix.slice(0, d.cils*3).concat(ix.slice(d.cils*3, Math.round((ix.length/3-d.cils)*f/4)*12+d.cils*3)) }); T.lods.push(mesh(part(1), m0, 0, true), mesh(part(.45), m0, 0, true), mesh(part(.18), m2, 1)); } else if (d.vrai) { T.lods.push(mesh(L[0], m0, 0, true), mesh(L[1], m0, 0, true)); } else if (kind === 'HEAD') { const f = arrondi(L[0]); T.lods.push(mesh(f, m0, 0, true)); if (L[0].len.some(v => v)) { const mf = mk(['HEADF', 'FUR', 'MORPH']); const a = coques(f, 1, 12), lm = -f.len.reduce((m, v) => Math.min(m, v), 0), b = coques(f, -1, Math.max(5, Math.min(16, Math.round(lm/.0014)))); if (a) T.fur = mesh(a, mf, 0, true, false); if (b) T.barbe = mesh(b, mf, 0, true, false); } T.lods.push(mesh(L[0], m0, 0, true)); } else { T.lods.push(mesh(n[0] === 'b' ? arrondi(L[0]) : L[0], m0, 0)); if (n[0] === 'b') T.lods.push(mesh(L[0], m0, 0)); else if (L[1]) T.lods.push(mesh(L[1], m0, 0)); } if (L[2] && T.lods.length < 3) T.lods.push(mesh(L[2], m2, 1)); while (T.lods.length < 3) T.lods.push(T.lods[T.lods.length-1]);
    T.all = [...new Set([...T.lods, T.fur, T.barbe].filter(Boolean))]; return T;
  }
  dist(t) { let d = CAST[t]; if (!d) { console.warn('type', t); d = CAST.kevin; } if (d.h instanceof Array || d.b instanceof Array || d.v) { const v = d.v ? pick(d.v) : d; d = { ...d, ...v, h: v.h instanceof Array ? pick(v.h) : v.h ?? pick([d.h].flat()), b: v.b instanceof Array ? pick(v.b) : v.b ?? pick([d.b].flat()) }; } return d; }
  /* prépare le reste de la distribution petit à petit, pendant l’écran d’accueil, pour éviter les à-coups */
  prepare(r) { if (!this.file) { this.file = Object.keys(this.A.gens.parts).filter(n => !this.parts[n]); this.tx = []; for (const n in this.parts) this.tx.push(n); } this.attente = this.file.length+this.tx.length; if (this.pas = !this.pas) return; const n = this.tx.shift(); if (n) { const m = this.parts[n]?.lods[0]?.m.material; for (const k of ['map', 'normalMap']) if (m?.[k]) r.initTexture(m[k]); return; } const k = this.file.shift(); if (k) { this.part(k); this.tx.push(k); } }
  add(type, o) { const p = new Person(this, type, o); this.list.push(p); return p; }
  remove(p) { const i = this.list.indexOf(p); if (i >= 0) this.list.splice(i, 1); }
  update(dt, cam) {
    this.frame++; this.pm.multiplyMatrices(cam.projectionMatrix, cam.matrixWorldInverse); this.fr.setFromProjectionMatrix(this.pm); const cp = cam.position, D = this.data; let row = 0;
    for (const T of Object.values(this.parts)) for (const l of T.all || []) l.n = 0;
    const L = this.list, zo = Math.max(1, .55/Math.tan(cam.fov*Math.PI/360)); for (const p of L) p.dist = p.pos.distanceTo(cp);
    if (L.length > MAXP) L.sort((a, b) => a.dist - b.dist);
    /* foule serrée : on réserve le détail aux plus proches */
    const n0 = this.n0 || 0, n1 = this.n1 || 0; this.lodDist = Math.max(3.6, Math.min(7.5, this.lodDist+(n0 > 7 ? -.12 : n0 < 6 ? .06 : 0))); this.lod2 = Math.max(9, Math.min(21, this.lod2+(n1 > 20 ? -.25 : n1 < 16 ? .12 : 0))); this.n0 = this.n1 = 0;
    for (const p of L) {
      p.tick(dt); if (p.hidden || p.voile >= this.frame) { p.visible = false; continue; }
      const dist = p.dist; this.sp.center.set(p.pos.x, p.pos.y + .9, p.pos.z); const near = dist < 22;
      p.visible = dist < this.maxDist && row < MAXP && !(dist < 2.2 && this.pres > 0 && !p.moi && (p.pos.x-cp.x)**2+(p.pos.z-cp.z)**2 < this.pres*this.pres) && (near || this.fr.intersectsSphere(this.sp)); if (!p.visible) continue;
      if (dist < 25 || p.ik && dist < 38 || (this.frame + p.stagger) % (dist < 45 ? 2 : 4) === 0 || !p.posed) { p.pose(); p.posed = true; }
      const de = dist/zo, k = de < this.lodDist ? 0 : de < this.lod2 ? 1 : 2, X = p.parts; p.lod = k; if (!k) this.n0++; else if (k === 1) this.n1++; for (const n of X.l) { if (p.sansTete && n[0] !== 'b') continue; const T = this.parts[n] || this.part(n), l = T.lods[k]; if (!l) continue; l.row.array[l.n++] = row; if (!k) { if (T.fur && !X.chapeau) T.fur.row.array[T.fur.n++] = row; if (T.barbe) T.barbe.row.array[T.barbe.n++] = row; } }
      // matrices de peau déjà placées dans le monde
      const c = Math.cos(p.yaw), s = Math.sin(p.yaw), S = p.scale, Q = p.Q, P = p.P, R = p.rest, fo = p.A; let o = row * W * 4;
      const cl = Math.cos(p.lean), sl = Math.sin(p.lean), cx = Math.cos(p.pitch), sx = Math.sin(p.pitch);
      // monde = T * Ry(yaw) * Rx(pitch) * Rz(lean) * S
      const m00 = (c*cl + s*sx*sl)*S, m01 = (-c*sl + s*sx*cl)*S, m02 = s*cx*S, m10 = cx*sl*S, m11 = cx*cl*S, m12 = -sx*S, m20 = (-s*cl + c*sx*sl)*S, m21 = (s*sl + c*sx*cl)*S, m22 = c*cx*S;
      for (let b = 0; b < NB; b++) {
        const i = b*4, x = Q[i], y = Q[i+1], z = Q[i+2], w = Q[i+3]; let a = 1-2*(y*y+z*z), d = 2*(x*y-z*w), e = 2*(x*z+y*w), f = 2*(x*y+z*w), g = 1-2*(x*x+z*z), h = 2*(y*z-x*w), j = 2*(x*z-y*w), kk = 2*(y*z+x*w), n = 1-2*(x*x+y*y), rx = R[b*3], ry = R[b*3+1], rz = R[b*3+2];
        const  _ = fo && (rx -= fo[b*12+9], ry -= fo[b*12+10], rz -= fo[b*12+11]), tx = P[b*3]-(a*rx+d*ry+e*rz), ty = P[b*3+1]-(f*rx+g*ry+h*rz), tz = P[b*3+2]-(j*rx+kk*ry+n*rz);
        if (fo) { const q = b*12, l0 = fo[q], l1 = fo[q+1], l2 = fo[q+2], l3 = fo[q+3], l4 = fo[q+4], l5 = fo[q+5], l6 = fo[q+6], l7 = fo[q+7], l8 = fo[q+8]; [a, d, e] = [a*l0+d*l3+e*l6, a*l1+d*l4+e*l7, a*l2+d*l5+e*l8]; [f, g, h] = [f*l0+g*l3+h*l6, f*l1+g*l4+h*l7, f*l2+g*l5+h*l8]; [j, kk, n] = [j*l0+kk*l3+n*l6, j*l1+kk*l4+n*l7, j*l2+kk*l5+n*l8]; }
        D[o++] = m00*a+m01*f+m02*j; D[o++] = m00*d+m01*g+m02*kk; D[o++] = m00*e+m01*h+m02*n; D[o++] = m00*tx+m01*ty+m02*tz+p.pos.x;
        D[o++] = m10*a+m11*f+m12*j; D[o++] = m10*d+m11*g+m12*kk; D[o++] = m10*e+m11*h+m12*n; D[o++] = m10*tx+m11*ty+m12*tz+p.pos.y;
        D[o++] = m20*a+m21*f+m22*j; D[o++] = m20*d+m21*g+m22*kk; D[o++] = m20*e+m21*h+m22*n; D[o++] = m20*tx+m21*ty+m22*tz+p.pos.z;
      }
      const t = p.tint, W1 = [1, 1, 1], sk = t.skin || W1, tn = p.ton; for (let c = 0; c < 3; c++) D[o++] = tn[c]*sk[c]**2.2; D[o++] = p.gr ??= Math.random();
      for (const C of [t.top||W1, t.bot||W1, t.head||W1, t.shoe||W1, t.wax||W1]) { D[o++] = C[0]**2.2; D[o++] = C[1]**2.2; D[o++] = C[2]**2.2; D[o++] = 1; } D[o-17] = p.sale || 0; D[o-13] = p.age ?? .15;
      const hc = p.poil; D[o++] = hc[0]; D[o++] = hc[1]; D[o++] = hc[2]; D[o++] = 1; D[o++] = p.wax; D[o++] = p.phone; D[o++] = p.sueur || 0; D[o++] = p.eau || 0; const f = p.face; for (let c = 0; c < 12; c++) D[o++] = f[c]; row++;
    }
    for (const T of Object.values(this.parts)) for (const l of T.all || []) { l.m.visible = l.n > 0; l.m.geometry.instanceCount = l.n; if (l.n) l.row.needsUpdate = true; }
    if (row) this.tex.needsUpdate = true; this.drawn = row;
  }
}
G.Crowd = Crowd; G.B = B;
})();
