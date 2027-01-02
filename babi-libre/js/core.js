/* Babi Libre — socle : ciel, brume, ombres statiques, matériau du décor, constructeur de géométrie */
(() => {
const G = window.G = window.G || {}, T = THREE, V3 = T.Vector3;
const SUN = G.SUN = new V3(-.62, .52, .56).normalize(), sv = `vec3(${SUN.x.toFixed(5)},${SUN.y.toFixed(5)},${SUN.z.toFixed(5)})`;
/* direction de la lumière : même azimut que le soleil du ciel, hauteur propre à chaque ambiance (degrés) */
const EL0 = Math.asin(SUN.y)*180/Math.PI, LUM = G.LUM = SUN.clone(), uEl = G.uEl = { value: EL0/90 }; G.hauteur = (d, az = 0) => { const e = d*Math.PI/180, h = Math.cos(e)/Math.hypot(SUN.x, SUN.z), a = az*Math.PI/180, c = Math.cos(a), s = Math.sin(a); LUM.set((SUN.x*c+SUN.z*s)*h, Math.sin(e), (SUN.z*c-SUN.x*s)*h); uEl.value = d/90; }; G.hauteur(49);
G.time = { value: 0 }; G.night = { value: 0 }; G.skyMode = { value: 0 }; G.skyT = { value: new T.Vector3(1, 1, 1) }; G.eau = { value: 0 }; G.nuees = { value: 0 }; G.averse = { value: 0 }; G.uLu = { value: LUM }; { const t = new T.DataTexture(new Uint8Array([0, 0, 0, 255]), 1, 1); t.needsUpdate = true; G.ABR = { map: { value: t }, b: { value: new T.Vector4(0, 0, 1, 0) } }; }

/* ---------- brume accordée au ciel ---------- */
const HAZE = `
uniform vec3 uLu;
vec3 gHaze(vec3 d){ float s = max(dot(d, uLu), 0.), y = max(d.y, 0.); vec3 k = mix(vec3(.50,.66,.86), vec3(.085,.22,.52), 1.-exp(-y*3.1)); float w = s*.5+.5*s;
 k = mix(k, vec3(1.,.80,.60), exp(-y*7.)*(.16+.70*w*w*w)); return k*.92 + vec3(1.,.72,.44)*pow(s,8.)*.16; }`;
G.HAZE = HAZE; const SKYG = G.SKYG = `vec3 skyGrade(vec3 c, vec3 d){ float l = dot(c, vec3(.35,.5,.15)), y = clamp(d.y, 0., 1.), s = max(dot(normalize(vec3(d.x, .0, d.z)), normalize(vec3(uLu.x, 0., uLu.z) + vec3(1e-4, 0., 0.))), 0.); vec3 dk = l * mix(mix(mix(vec3(1.12,.72,.56), vec3(1.85,1.02,.46), s*s), mix(vec3(.98,.74,.60), vec3(1.34,.86,.52), s*s), smoothstep(.02, .24, y)), vec3(.42,.50,.66), smoothstep(.16, .70, y)) * 1.05; dk = mix(dk, c*vec3(1.04,.90,.86), .55*smoothstep(.05, .34, y)*(1. - .5*s*s)); vec3 nt = l * vec3(.030,.042,.105) + mix(vec3(.050,.034,.052), vec3(.006,.008,.022), smoothstep(0., .35, y)); return uMode < 1. ? mix(c, dk, uMode) : mix(dk, nt, uMode - 1.); }`;
const SC = T.ShaderChunk;
SC.fog_pars_vertex = '#ifdef USE_FOG\n varying vec3 vFogV;\n#endif';
SC.fog_vertex = '#ifdef USE_FOG\n vFogV = mvPosition.xyz;\n#endif';
SC.fog_pars_fragment = `#ifdef USE_FOG
 uniform vec3 fogColor; varying vec3 vFogV; uniform float fogDensity; ${HAZE}
#endif`;
SC.fog_fragment = `#ifdef USE_FOG
 { float fd = length(vFogV); vec3 fw = (vec4(vFogV, 0.) * viewMatrix).xyz / fd; float hf = exp(-max(cameraPosition.y + fw.y*fd, 0.) * .0007);
 gl_FragColor.rgb = mix(gl_FragColor.rgb, gHaze(vec3(fw.x, fw.y*.35, fw.z)) * fogColor, (1. - exp(-fd * fogDensity)) * hf); }
#endif`;

/* ---------- ombre statique du décor (une seule carte, calculée une fois) ---------- */
const SS = G.SS = { map: { value: null }, mat: { value: new T.Matrix4() }, on: { value: 0 }, px: { value: 1 / 4096 } };
SC.lights_pars_begin = `uniform highp sampler2DShadow uSS; uniform mat4 uSM; uniform float uSSon, uSSpx;
float staticSun(vec3 vp, vec3 vn){ if (uSSon < .5) return 1.; vec3 w = cameraPosition + (vec4(-vp, 0.) * viewMatrix).xyz, n = (vec4(vn, 0.) * viewMatrix).xyz;
 vec3 q = (uSM * vec4(w + n*.10 + ${sv}*.07, 1.)).xyz; if (q.x < 0. || q.y < 0. || q.x > 1. || q.y > 1. || q.z > 1.) return 1.;
 float e = uSSpx*1.1; return (texture(uSS, q)*2. + texture(uSS, q+vec3(e,e*.4,0.)) + texture(uSS, q+vec3(-e*.4,e,0.)) + texture(uSS, q+vec3(-e,-e*.4,0.)) + texture(uSS, q+vec3(e*.4,-e,0.))) / 6.; }
` + SC.lights_pars_begin;
/* lumière d’une maison ouverte : le jour entre par chaque fenêtre, les ampoules éclairent leur pièce */
const NM = 12, MA = G.MA = { b0: { value: new T.Vector3() }, b1: { value: new T.Vector3() }, s: { value: Array.from({ length: NM }, () => new T.Vector4()) }, t: { value: Array.from({ length: NM }, () => new T.Vector4()) }, r: { value: Array.from({ length: NM }, () => new T.Vector4()) }, c: { value: Array.from({ length: NM }, () => new T.Vector3()) } };
/* lampadaires : les plus proches éclairent pour de vrai le sol, les murs, les gens et les voitures ; les autres gardent leur tache de lumière */
const NL = 8, LP = { s: { value: Array.from({ length: NL }, () => new T.Vector4()) }, c: { value: Array.from({ length: NL }, () => new T.Vector3()) } }, LC = new Float32Array(300*6), LI = []; let ln = 0;
G.RAMPE = { u: LP, begin() { ln = 0; }, add(x, y, z, sol, d, k) { if (ln < 300) { LC[ln*6] = x; LC[ln*6+1] = y; LC[ln*6+2] = z; LC[ln*6+3] = sol; LC[ln*6+4] = d; LC[ln*6+5] = k; LI[ln] = ln; ln++; } },
  fin(L, nt, max) { LI.length = ln; LI.sort((a, b) => LC[a*6+4]-LC[b*6+4]); const R = Math.min(58, ln > max ? Math.sqrt(LC[LI[max]*6+4]) : 58); for (let i = 0; i < Math.max(ln, NL); i++) { let w = 0; if (i < ln) { const o = LI[i]*6, d = Math.sqrt(LC[o+4]); if (i < max) { w = Math.min(1, Math.max(0, (R-d)/(R*.3))); const h = Math.abs(Math.sin(LC[o]*12.9898+LC[o+2]*78.233)*43758.5453) % 1; LP.s.value[i].set(LC[o], LC[o+1], LC[o+2], w*nt*LC[o+5]); h < .3 ? LP.c.value[i].set(.92, .90, .84) : LP.c.value[i].set(1, .66, .33); } if (d < 95 && w < 1) L.pool(LC[o], LC[o+3], LC[o+2], 0, 16, 16, [1, .62, .28], nt*.5*(1-w)); } else if (i < NL) LP.s.value[i].w = 0; } for (let i = max; i < NL; i++) LP.s.value[i].w = 0; }, noir() { for (const v of LP.s.value) v.w = 0; } };
SC.lights_pars_begin = `uniform vec4 uLp[${NL}]; uniform vec3 uLq[${NL}];\n` + SC.lights_pars_begin;
SC.lights_fragment_end += `
if (uLp[0].w > 0.) { vec3 wP = cameraPosition + (vec4(-vViewPosition, 0.)*viewMatrix).xyz, wN = normalize((vec4(normal, 0.)*viewMatrix).xyz), wV = normalize(cameraPosition - wP), E = vec3(0.), Sp = vec3(0.); float a2 = pow(max(material.roughness, .16), 4.);
  for (int i = 0; i < ${NL}; i++) { if (uLp[i].w <= 0.) break; vec3 D = uLp[i].xyz - wP; float d2 = dot(D, D); if (d2 > 700.) continue; vec3 l = D/sqrt(d2); float k = uLp[i].w*smoothstep(700., 120., d2)/(d2 + 6.)*smoothstep(.02, .50, l.y), nl = dot(wN, l), nh = max(dot(wN, normalize(l + wV)), 0.), q = nh*nh*(a2 - 1.) + 1.; E += uLq[i]*k*clamp(nl*.92 + .08, 0., 1.); Sp += uLq[i]*k*max(nl, 0.)*min(a2/(q*q), 60.)*.25; }
  reflectedLight.directDiffuse += diffuseColor.rgb*(1. - metalnessFactor)*E; reflectedLight.directSpecular += material.specularColor*Sp; }`;
SC.lights_pars_begin = `uniform vec3 uMb0, uMb1, uMc[${NM}]; uniform vec4 uMs[${NM}], uMt[${NM}], uMr[${NM}];
` + SC.lights_pars_begin;
SC.lights_fragment_end += `
if (uMb1.y > uMb0.y) { vec3 wP = cameraPosition + (vec4(-vViewPosition, 0.)*viewMatrix).xyz; if (all(greaterThan(wP, uMb0)) && all(lessThan(wP, uMb1))) { vec3 wN = normalize((vec4(normal, 0.)*viewMatrix).xyz), E = vec3(.030);
  for (int i = 0; i < ${NM}; i++) { if (uMs[i].w <= 0.) continue; vec3 Dv = uMs[i].xyz - wP; float d2 = dot(Dv, Dv) + .06; vec3 dn = Dv/sqrt(d2); float k = uMs[i].w/(d2 + .7), fe = uMt[i].w; if (fe > .5) k *= .10 + .90*max(0., dot(uMt[i].xyz, -dn)); k *= clamp(dot(wN, dn)*.74 + .26, 0., 1.) + .05; vec2 o2 = max(uMr[i].xy - wP.xz, wP.xz - uMr[i].zw); float hs = max(max(o2.x, o2.y), 0.); k *= exp(-hs*2.4); E += uMc[i]*k; }
  reflectedLight.indirectDiffuse = reflectedLight.indirectDiffuse*.05 + diffuseColor.rgb*(1. - metalnessFactor*.8)*E; reflectedLight.indirectSpecular *= .16 + .5*clamp(dot(E, vec3(.333)), 0., 1.); } }`;
SC.lights_fragment_begin = SC.lights_fragment_begin.replace('getDirectionalLightInfo( directionalLight, directLight );', 'getDirectionalLightInfo( directionalLight, directLight );\n directLight.color *= gStatic;')
  .replace(/^/, '\nfloat gStatic = staticSun(vViewPosition, normalize(vNormal));\n');
/* tout matériau éclairé passe par ici */
const COMMUN = s => { s.uniforms.uSS = SS.map; s.uniforms.uSM = SS.mat; s.uniforms.uSSon = SS.on; s.uniforms.uSSpx = SS.px; s.uniforms.uTime = G.time; s.uniforms.uNight = G.night; s.uniforms.uEau = G.eau; s.uniforms.uAverse = G.averse; s.uniforms.uLu = G.uLu; s.uniforms.tAb = G.ABR.map; s.uniforms.uAbB = G.ABR.b; s.uniforms.uMb0 = MA.b0; s.uniforms.uMb1 = MA.b1; s.uniforms.uMs = MA.s; s.uniforms.uMt = MA.t; s.uniforms.uMr = MA.r; s.uniforms.uMc = MA.c; s.uniforms.uLp = LP.s; s.uniforms.uLq = LP.c; };
T.MeshStandardMaterial.prototype.onBeforeCompile = function (s) { COMMUN(s); }; /* même un matériau tout simple reçoit ces réglages : sans eux la carte graphique refuse de le dessiner */
G.lit = (mat, fn) => { const prev = mat.onBeforeCompile; mat.onBeforeCompile = (s, r) => { COMMUN(s); if (prev) prev.call(mat, s, r); if (fn) fn(s); }; return mat; };

/* ---------- couches de texture ---------- */
const L = G.L = { flat:0, asphalt:1, lava:2, dirt:3, walk:4, brick:5, plaster:6, block:7, tin:8, fabric:9, grass:10, wood:11, camo:12, roof:13, tw1:14, tw2:15 };
const TS = [.5, .2, .2, .25, .3333, .62, .25, .5, .8, .33, .25, .9, .62, .66, .0385, .0385], RG = [.8, .88, .82, .97, .9, .9, .92, .88, .55, .95, 1, .85, .9, .6, .55, .55];

/* ---------- constructeur de géométrie ---------- */
const tv = new V3(), tn = new V3(), e1 = new V3(), e2 = new V3(), e3 = new V3(), VF = new Float32Array(0), VI = new Int8Array(0), VU = new Uint8Array(0), plus = (a, n) => { const b = new a.constructor(n); b.set(a); return b; };
/* les sommets vont droit dans des tableaux compacts qui grandissent : aucun petit tableau jetable, la mémoire reste légère au chargement */
/* une fois la forme confiée à la carte graphique, la copie du processeur est rendue (sur un Mac Intel, c’est la même mémoire) */
const libre = G.libre = g => { const f = function () { if (g.attributes.position === this) { if (!g.boundingSphere) g.computeBoundingSphere(); if (!g.boundingBox) g.computeBoundingBox(); } this.array = null; }; for (const k in g.attributes) if (!g.attributes[k].isInstancedBufferAttribute) g.attributes[k].onUpload(f); g.index?.onUpload(f); return g; };
/* images décodées à part, puis rendues dès qu’elles sont sur la carte graphique */
const enImage = b => new Promise((r, j) => { const i = new Image(), u = URL.createObjectURL(b); i.onload = () => { URL.revokeObjectURL(u); r(i); }; i.onerror = () => { URL.revokeObjectURL(u); j(Error('image')); }; i.src = u; });
/* téléphone ou tablette : même jeu, images réduites dès la lecture (la mémoire d’un téléphone est partagée et comptée), deux à la fois */
G.poche = /[?&]poche\b/.test(location.search) || matchMedia('(hover: none) and (pointer: coarse)').matches ? 1 : 0;
/* application Android : la voix française du téléphone lit les conversations, par les mêmes fonctions qu’un navigateur */
if (window.babiPont?.dire) { const P = window.babiPont, A = new Map(), V = [{ lang: 'fr-FR', name: 'Android', localService: true }]; let n = 0; window.babiDit = id => { const u = A.get(id); A.delete(id); u?.onend?.(); }; window.SpeechSynthesisUtterance = function (t) { this.text = String(t); this.rate = this.pitch = this.volume = 1; }; Object.defineProperty(window, 'speechSynthesis', { configurable: true, value: { getVoices: () => P.voix() ? V : [], speak(u) { const id = 'u'+(++n); A.set(id, u); P.dire(id, u.text, u.pitch, u.rate, u.volume); }, cancel() { P.tais(); } } }); }
/* téléphone relié à l’ordinateur par Wi-Fi : la partie est aussi rangée sur l’ordinateur, car l’adresse peut changer d’un jour à l’autre */
if (document.querySelector('meta[name="babi-wifi"]')) { const K = ['babilibre1', 'babilibre1.s1', 'babilibre1.s2', 'babilibre1.s3']; let to = 0, der = ''; const photo = () => { const k = {}; for (const c of K) { const v = localStorage.getItem(c); if (v) k[c] = v; } return k; }, rend = () => { to = 0; try { const k = photo(), j = JSON.stringify(k); if (j === der || j === '{}') return; der = j; const t = Date.now(); localStorage.setItem('babi_t', t); fetch('partie', { method: 'POST', body: JSON.stringify({ t, k }), keepalive: j.length < 60000 }).catch(() => { der = ''; }); } catch { /* mémoire du navigateur fermée */ } };
  G.wifi = { rend: () => { to ||= setTimeout(rend, 1500); }, vite: () => { clearTimeout(to); rend(); }, async prend() { try { const r = await fetch('partie', { cache: 'no-store' }); if (r.status !== 200) return; const o = await r.json(); if (!(o.t > +(localStorage.getItem('babi_t') || 0))) return; for (const c of K) o.k[c] ? localStorage.setItem(c, o.k[c]) : localStorage.removeItem(c); localStorage.setItem('babi_t', o.t); der = JSON.stringify(photo()); } catch { /* l’ordinateur ne répond pas : la partie du téléphone suffit */ } } }; }
/* un visage garde de quoi être regardé de près ; un tissu, sur six pouces, se contente de moins */
/* page refermée par le téléphone faute de mémoire (rien ne l’a annoncé) : la fois d’après, les images sont plus légères */
const TOMBE = (() => { if (!G.poche || window.babiPont) return 0; try { const k = 'babi_vivant', vit = () => sessionStorage.setItem(k, 1); if (sessionStorage.getItem(k)) localStorage.setItem('babi_leger', 1); vit(); addEventListener('pagehide', () => sessionStorage.removeItem(k)); addEventListener('pageshow', vit); return +localStorage.getItem('babi_leger') || 0; } catch { return 0; } })();
const MINI = G.poche && ((navigator.deviceMemory || 8) <= 4 || TOMBE || /[?&]poche=2/.test(location.search)) ? 2 : 1, LIM = u => (/gens\/h_isaac/.test(u) ? 2048 : /gens\/(._isaac|h_[a-z0-9]+_c)/.test(u) ? 1024 : /gens\//.test(u) ? 512 : /sky/.test(u) ? 4096 : 2560)/(MINI > 1 && !/mat_/.test(u) ? 2 : 1), PUR = { premultiplyAlpha: 'none', colorSpaceConversion: 'none' }; let enC = 0; const fileI = [];
const tour = () => enC < 2 ? (enC++, null) : new Promise(r => fileI.push(r)), rend1 = () => { const f = fileI.shift(); f ? f() : enC--; };
const reduit = async (i, u) => { let k = 1; while (Math.max(i.width, i.height)/k > LIM(u)) k *= 2; if (k === 1) return i; const w = i.width/k, h = i.height/k, r = await createImageBitmap(i, { ...PUR, resizeWidth: w, resizeHeight: h, resizeQuality: 'high' }); i.close(); return r; };
G.image = async u => { const q = await fetch(u); if (!q.ok) throw Error(u); const b = await q.blob(); if (G.poche) { await tour(); try { return await reduit(await createImageBitmap(b, PUR), u); } catch { return enImage(b); } finally { rend1(); } } try { return await createImageBitmap(b, PUR); } catch { return enImage(b); } };
G.rend = t => { t.onUpdate = () => { const i = t.image, d = i?.data !== undefined || t.isDataArrayTexture; t.onUpdate = null; if (i) t.source.data = d ? { data: null, width: i.width, height: i.height, depth: i.depth } : { width: i.width, height: i.height }; if (G.poche && !d) i?.close?.(); }; return t; };
G.menage = () => { try { window.gc?.(); } catch { /* seulement dans l’application */ } };
class GB {
  constructor(signs) { this.cap = 0; this.n = 0; this.I = new Uint32Array(96); this.ni = 0; this.P = this.U = VF; this.N = VI; this.C = this.M = VU; this.m = new T.Matrix4(); this.st = []; this.s = signs === false ? null : new GB(false); if (this.s) this.s.m = this.m; this.mat(0); this.ao = 1; }
  mat(layer, c = [1, 1, 1], o = {}) { this.l = layer; this.c = c; this.r = o.r ?? RG[layer]; this.me = o.m ?? 0; this.k = o.k ?? 0; this.ts = o.s ?? TS[layer]; this.b = o.b ?? 0; return this; }
  push(x = 0, y = 0, z = 0, yaw = 0, s = 1, rx = 0, rz = 0) { this.st.push(this.m.clone()); const q = new T.Quaternion().setFromEuler(new T.Euler(rx, yaw, rz, 'YXZ')); this.m.multiply(new T.Matrix4().compose(new V3(x, y, z), q, typeof s === 'number' ? new V3(s, s, s) : new V3(...s))); return this; }
  pop() { this.m.copy(this.st.pop()); return this; }
  v(x, y, z, nx, ny, nz, u, v, ao = 1) {
    const i = this.n++; if (i >= this.cap) this.place(i+1); tv.set(x, y, z).applyMatrix4(this.m); tn.set(nx, ny, nz).transformDirection(this.m); const { P, N, U, C, M, c } = this, i3 = i*3, i4 = i*4, a = Math.sqrt(ao*this.ao)*255;
    P[i3] = tv.x; P[i3+1] = tv.y; P[i3+2] = tv.z; N[i4] = tn.x*127; N[i4+1] = tn.y*127; N[i4+2] = tn.z*127; U[i*2] = u; U[i*2+1] = v; C[i4] = Math.min(255, c[0]*a); C[i4+1] = Math.min(255, c[1]*a); C[i4+2] = Math.min(255, c[2]*a); C[i4+3] = this.k*255; M[i4] = this.l; M[i4+1] = this.r*255; M[i4+2] = this.me*255; M[i4+3] = this.b*255; return i;
  }
  place(n) { const k = this.cap = Math.max(n, this.cap < 64 ? 64 : this.cap < 60000 ? this.cap*2 : Math.round(this.cap*1.5)); this.P = plus(this.P, k*3); this.N = plus(this.N, k*4); this.U = plus(this.U, k*2); this.C = plus(this.C, k*4); this.M = plus(this.M, k*4); }
  tri(a, b, c) { const n = this.ni; if (n+3 > this.I.length) this.I = plus(this.I, Math.round(n*1.8)+96); const I = this.I; I[n] = a; I[n+1] = b; I[n+2] = c; this.ni = n+3; }
  /* quadrilatère a,b,c,d (sens trigo vu de face) ; uv en mètres × échelle */
  quad(a, b, c, d, o = {}) {
    e1.set(b[0]-a[0], b[1]-a[1], b[2]-a[2]); e2.set(d[0]-a[0], d[1]-a[1], d[2]-a[2]); const w = e1.length(), h = e2.length(), n = e3.copy(e1).cross(e2).normalize(), x = n.x, y = n.y, z = n.z, A = o.ao, q = o.uv, R = o.rot; let u0, v0, u1, v1, u2, v2, u3, v3;
    if (q) { u0 = q[0][0]; v0 = q[0][1]; u1 = q[1][0]; v1 = q[1][1]; u2 = q[2][0]; v2 = q[2][1]; u3 = q[3][0]; v3 = q[3][1]; } else { const t = this.ts; u0 = u3 = o.u || 0; v2 = v3 = o.v || 0; u1 = u2 = u0+w*t; v0 = v1 = v2+h*t; }
    const i = this.v(a[0], a[1], a[2], x, y, z, R ? v0 : u0, R ? u0 : v0, A ? A[0] : 1); this.v(b[0], b[1], b[2], x, y, z, R ? v1 : u1, R ? u1 : v1, A ? A[1] : 1); this.v(c[0], c[1], c[2], x, y, z, R ? v2 : u2, R ? u2 : v2, A ? A[2] : 1); this.v(d[0], d[1], d[2], x, y, z, R ? v3 : u3, R ? u3 : v3, A ? A[3] : 1); this.tri(i, i+1, i+2); this.tri(i, i+2, i+3); return this;
  }
  /* boîte [x0,x1]×[y0,y1]×[z0,z1] ; f : faces à garder parmi 'xXyYzZ' ; ab : assombrissement du bas */
  box(x0, y0, z0, x1, y1, z1, o = {}) {
    const f = o.f || 'xXyYzZ', b = o.ab ?? 1, ao = [b, b, 1, 1], q = { ao, rot: o.rot, u: o.u, v: o.v };
    if (f.includes('Z')) this.quad([x0,y0,z1], [x1,y0,z1], [x1,y1,z1], [x0,y1,z1], q);
    if (f.includes('z')) this.quad([x1,y0,z0], [x0,y0,z0], [x0,y1,z0], [x1,y1,z0], q);
    if (f.includes('X')) this.quad([x1,y0,z1], [x1,y0,z0], [x1,y1,z0], [x1,y1,z1], q);
    if (f.includes('x')) this.quad([x0,y0,z0], [x0,y0,z1], [x0,y1,z1], [x0,y1,z0], q);
    if (f.includes('Y')) this.quad([x0,y1,z1], [x1,y1,z1], [x1,y1,z0], [x0,y1,z0], { rot: o.rot });
    if (f.includes('y')) this.quad([x0,y0,z0], [x1,y0,z0], [x1,y0,z1], [x0,y0,z1], { rot: o.rot, ao: [b*.8, b*.8, b*.8, b*.8] });
    return this;
  }
  /* cylindre / cône vertical */
  cyl(x, y, z, r0, r1, h, seg = 8, o = {}) {
    const t = this.ts, i0 = this.n, sl = (r0-r1)/h; for (let i = 0; i <= seg; i++) { const a = i/seg*Math.PI*2, c = Math.cos(a), s = Math.sin(a), u = o.u1 ? i/seg*o.u1 : i/seg*Math.PI*2*Math.max(r0, r1)*t; this.v(x+c*r0, y, z+s*r0, c, sl, s, u, h*t, o.ab ?? 1); this.v(x+c*r1, y+h, z+s*r1, c, sl, s, u, 0); }
    for (let i = 0; i < seg; i++) { const k = i0+i*2; this.tri(k, k+1, k+2); this.tri(k+2, k+1, k+3); }
    if (o.cap !== 0 && r1 > .001) { const c0 = this.v(x, y+h, z, 0, 1, 0, 0, 0); for (let i = 0; i <= seg; i++) { const a = i/seg*Math.PI*2; this.v(x+Math.cos(a)*r1, y+h, z+Math.sin(a)*r1, 0, 1, 0, Math.cos(a)*r1*t, Math.sin(a)*r1*t); } for (let i = 0; i < seg; i++) this.tri(c0, c0+i+2, c0+i+1); }
    return this;
  }
  /* tube entre deux points */
  tube(a, b, r, seg = 6, r2 = r, caps = false) {
    e1.set(b[0]-a[0], b[1]-a[1], b[2]-a[2]); const h = e1.length(); this.st.push(this.m.clone()); this.m.multiply(new T.Matrix4().compose(new V3(...a), new T.Quaternion().setFromUnitVectors(new V3(0, 1, 0), e1.normalize()), new V3(1, 1, 1)));
    this.cyl(0, 0, 0, r, r2, h, seg, { cap: caps ? 1 : 0 }); if (caps) { this.push(0, 0, 0, 0, 1, Math.PI); this.cyl(0, 0, 0, r, r, .0005, seg); this.pop(); } return this.pop();
  }
  path(pts, r, seg = 6) { for (let i = 1; i < pts.length; i++) this.tube(pts[i-1], pts[i], r, seg); return this; }
  /* ellipsoïde ; bump : irrégularités (pierres) */
  sph(x, y, z, rx, ry = rx, rz = rx, su = 7, sv2 = 5, o = {}) {
    const i0 = this.n, t = this.ts, v0 = o.v0 ?? 0, v1 = o.v1 ?? 1; for (let j = 0; j <= sv2; j++) { const p = (v0+(v1-v0)*j/sv2)*Math.PI, sp = Math.sin(p), cp = Math.cos(p); for (let i = 0; i <= su; i++) { const a = i/su*Math.PI*2, c = Math.cos(a)*sp, s = Math.sin(a)*sp; let k = 1; if (o.bump) { const h = Math.sin((i%su)*12.9+j*78.2+o.bump)*43758.5; k = 1+((h-Math.floor(h))-.5)*(o.amp ?? .4)*(sp > .01 ? 1 : 0); }
      const l = Math.hypot(c/rx, cp/ry, s/rz); this.v(x+c*rx*k, y+cp*ry*k, z+s*rz*k, c/rx/l, cp/ry/l, s/rz/l, i/su*Math.PI*2*rx*t, j/sv2*Math.PI*ry*t, .62+.38*(cp*.5+.5)); } }
    for (let j = 0; j < sv2; j++) for (let i = 0; i < su; i++) { const a = i0+j*(su+1)+i, b = a+su+1; if (j > 0 || v0 > 0) this.tri(a, a+1, b); if (j < sv2-1 || v1 < 1) this.tri(a+1, b+1, b); } return this;
  }
  /* solide de révolution : profil [[r,y],…] */
  lathe(x, y, z, pr, seg = 10, o = {}) {
    const i0 = this.n, t = this.ts; for (let j = 0; j < pr.length; j++) { const a = pr[Math.max(0, j-1)], b = pr[Math.min(pr.length-1, j+1)], dr = b[0]-a[0], dy = b[1]-a[1], l = Math.hypot(dr, dy) || 1; for (let i = 0; i <= seg; i++) { const q = i/seg*Math.PI*2, c = Math.cos(q), s = Math.sin(q); this.v(x+c*pr[j][0], y+pr[j][1], z+s*pr[j][0], c*dy/l, -dr/l, s*dy/l, i/seg*(o.u1 || 4)*t, pr[j][1]*t); } }
    for (let j = 0; j < pr.length-1; j++) for (let i = 0; i < seg; i++) { const a = i0+j*(seg+1)+i, b = a+seg+1; this.tri(a, b, a+1); this.tri(a+1, b, b+1); } return this;
  }
  /* surface réglée : grille de points [ligne][colonne] ; normales lissées ensuite */
  grid(rows, o = {}) { const nr = rows.length, nc = rows[0].length, i0 = this.n, t = this.ts; for (let j = 0; j < nr; j++) for (let i = 0; i < nc; i++) { const p = rows[j][i], a = rows[j][Math.max(0, i-1)], b = rows[j][Math.min(nc-1, i+1)], c = rows[Math.max(0, j-1)][i], d = rows[Math.min(nr-1, j+1)][i]; e1.set(b[0]-a[0], b[1]-a[1], b[2]-a[2]); e2.set(d[0]-c[0], d[1]-c[1], d[2]-c[2]); e1.cross(e2); if (e1.lengthSq() < 1e-14) e1.set(0, o.flip ? 1 : -1, 0); else { e1.normalize(); if (o.flip) e1.negate(); } this.v(...p, e1.x, e1.y, e1.z, o.uv ? o.uv(i, j)[0] : i*t, o.uv ? o.uv(i, j)[1] : j*t); }
    for (let j = 0; j < nr-1; j++) for (let i = 0; i < nc-1; i++) { const a = i0+j*nc+i, b = a+nc; if (o.flip) { this.tri(a, b, a+1); this.tri(a+1, b, b+1); } else { this.tri(a, a+1, b); this.tri(a+1, b+1, b); } } return this; }
  /* recalcul des normales (seuil d’arête) depuis le triangle i0 */
  smooth(i0 = 0, crease = .6) {
    const I = this.I, n3 = this.ni, nf = (n3-i0)/3, F = new Float32Array(nf*3), H = new Float32Array(nf*3), map = new Map(), P0 = this.P, cle = q => (Math.round(P0[q]*400)+65536)*17179869184+(Math.round(P0[q+1]*400)+65536)*131072+Math.round(P0[q+2]*400)+65536;
    for (let k = i0, f = 0; k < n3; k += 3, f++) { const a = I[k]*3, b = I[k+1]*3, c = I[k+2]*3; e1.set(P0[b]-P0[a], P0[b+1]-P0[a+1], P0[b+2]-P0[a+2]); e2.set(P0[c]-P0[a], P0[c+1]-P0[a+1], P0[c+2]-P0[a+2]); e1.cross(e2); F[f*3] = e1.x; F[f*3+1] = e1.y; F[f*3+2] = e1.z; e1.normalize(); H[f*3] = e1.x; H[f*3+1] = e1.y; H[f*3+2] = e1.z; for (let j = 0; j < 3; j++) { const q = cle(I[k+j]*3), l = map.get(q); if (l) l.push(f); else map.set(q, [f]); } }
    const L = []; for (let k = i0; k < n3; k++) L.push(map.get(cle(I[k]*3)));
    for (let k = i0; k < n3; k++) { const f = ((k-i0)/3 | 0)*3, s = I[k], i = this.n++; if (i >= this.cap) this.place(i+1); tn.set(0, 0, 0); for (const g of L[k-i0]) { const h = g*3; if (H[h]*H[f]+H[h+1]*H[f+1]+H[h+2]*H[f+2] > crease) { tn.x += F[h]; tn.y += F[h+1]; tn.z += F[h+2]; } } tn.normalize(); const { P, N, U, C, M } = this; P[i*3] = P[s*3]; P[i*3+1] = P[s*3+1]; P[i*3+2] = P[s*3+2]; N[i*4] = tn.x*127; N[i*4+1] = tn.y*127; N[i*4+2] = tn.z*127; U[i*2] = U[s*2]; U[i*2+1] = U[s*2+1]; for (let c = 0; c < 4; c++) { C[i*4+c] = C[s*4+c]; M[i*4+c] = M[s*4+c]; } I[k] = i; } return this;
  }
  /* panneau de l’atlas : centré en (x,y,z), face +z locale */
  sign(id, x, y, z, w, h, o = {}) {
    const r = G.signs[id]; if (!r) throw Error('panneau ' + id); const s = this.s || this, W = w, H = h ?? w/r[4]; s.push(x, y, z, o.yaw || 0, 1, o.rx || 0, o.rz || 0); s.c = o.c || [1, 1, 1]; s.k = o.k || 0; s.ao = o.ao || 1; s.l = 0; s.r = .8; s.me = 0; s.b = 0;
    const e = .0004, [u0, v0, uw, vh] = r, a = o.crop || [0, 0, 1, 1], U0 = u0+e+(uw-2*e)*a[0], V0 = v0+e+(vh-2*e)*a[1], U1 = u0+e+(uw-2*e)*a[2], V1 = v0+e+(vh-2*e)*a[3];
    s.quad([-W/2, -H/2, 0], [W/2, -H/2, 0], [W/2, H/2, 0], [-W/2, H/2, 0], { uv: [[U0, V1], [U1, V1], [U1, V0], [U0, V0]] }); s.pop(); return this;
  }
  geo() { const n = this.n; if (!n) return null; const g = new T.BufferGeometry(), I = this.I; g.setAttribute('position', new T.BufferAttribute(this.P.slice(0, n*3), 3)); g.setAttribute('normal', new T.BufferAttribute(this.N.slice(0, n*4), 4, true)); g.setAttribute('uv', new T.BufferAttribute(this.U.slice(0, n*2), 2)); g.setAttribute('aC', new T.BufferAttribute(this.C.slice(0, n*4), 4, true)); g.setAttribute('aM', new T.BufferAttribute(this.M.slice(0, n*4), 4, false)); g.setIndex(new T.BufferAttribute(n > 65535 ? I.slice(0, this.ni) : Uint16Array.from(I.subarray(0, this.ni)), 1)); return libre(g); }
}
G.GB = GB;

/* ---------- matériaux ---------- */
G.makeMaterials = (albedo, normal, signTex) => {
  const vs = s => { s.vertexShader = s.vertexShader.replace('#include <common>', `#include <common>
attribute vec4 aC, aM; varying vec4 vC; varying vec4 vM; varying vec2 vW; varying vec3 vWp; varying vec3 vNn;`).replace('#include <uv_vertex>', `#include <uv_vertex>
 vW = uv; vM = aM; vec3 cc = pow(aC.rgb, vec3(2.2));
#ifdef USE_INSTANCING_COLOR
 cc = mix(cc, cc*instanceColor, aC.a);
#endif
 vC = vec4(cc, 1.);`).replace('#include <color_vertex>', '').replace('#include <worldpos_vertex>', `#include <worldpos_vertex>
 vec4 wq = vec4(transformed, 1.);
#ifdef USE_INSTANCING
 wq = instanceMatrix * wq;
#endif
 vWp = (modelMatrix * wq).xyz; vNn = objectNormal;`); };
  const world = G.lit(new T.MeshStandardMaterial({ roughness: 1, metalness: 1 }), s => {
    s.uniforms.tA = { value: albedo }; s.uniforms.tN = { value: normal }; vs(s);
    s.fragmentShader = s.fragmentShader.replace('#include <common>', `#include <common>
precision highp sampler2DArray; uniform float uNight, uTime, uEau, uAverse; uniform sampler2D tAb; uniform vec4 uAbB; uniform sampler2DArray tA, tN; varying vec4 vC; varying vec4 vM; varying vec2 vW; varying vec3 vWp; varying vec3 vNn;
vec3 gN; float gR, gMt;`)
      .replace('#include <map_fragment>', `
 float ly = floor(vM.x + .5); vec3 tx = texture(tA, vec3(vW, ly)).rgb, tn = texture(tN, vec3(vW, ly)).xyz; gR = vM.y/255.; gMt = vM.z/255.; float fg = ly > 2.5 && ly < 3.5 ? step(.5, gMt) : 0.; gMt *= 1. - fg;
 if (vM.w > 1. && vM.w < 235.) { float l2 = ly < 1.5 ? 2. : 1.; vec3 t2 = texture(tA, vec3(vW, l2)).rgb; if (ly > 2.5) t2 = mix(vec3(dot(t2, vec3(.333))), t2, .8)*vec3(1.72, 1.50, 1.26); float nz = texture(tA, vec3(vWp.xz*.071, 9.)).r + texture(tA, vec3(vWp.zx*.23, 3.)).r*.6; float bl = smoothstep(-.15, .15, vM.w/255. - mix(1.02, .50, fg) + (nz - .95)*.9 + (dot(tx,vec3(.33)) - .3)*.25); tx = mix(tx, t2, bl); tn = mix(tn, texture(tN, vec3(vW, l2)).xyz, bl); }
 if (ly > .5 && ly < 4.5 || ly > 9.5 && ly < 10.5) { float mc = texture(tA, vec3(vWp.xz*.0131, 9.)).r; tx *= (.78 + .40*mc) * (ly < 2.5 ? 1. : 1.12); if (ly < 2.5) { float dv = 1. - smoothstep(3., 16., length(vViewPosition)); vec3 fx = texture(tA, vec3(vWp.xz*1.37, 1.)).rgb; tx *= mix(1., clamp(dot(fx, vec3(.333))/.231, .55, 1.6), dv*.55); tx = mix(vec3(dot(tx, vec3(.333))), tx, .8) * vec3(1.30, 1.27, 1.22); } if (ly < 2.5) { float wet = smoothstep(.62, .50, texture(tA, vec3(vWp.xz*.037+.3, 9.)).r); gR -= .25*wet; tx *= 1. - .25*wet; } }
 vec3 pt = vC.rgb; float mur = 1. - smoothstep(.25, .6, abs(vNn.y));
 if (ly > 5.5 && ly < 6.5) { /* peinture vieillie : soleil, coulures, bas de mur sali par la latérite */ float lp = dot(pt, vec3(.3, .59, .11)); vec2 wq = vec2(vWp.x + vWp.z, vWp.y); float n1 = texture(tA, vec3(wq*vec2(.043, .021), 9.)).r, n2 = texture(tA, vec3(wq*vec2(.31, .035)+.4, 9.)).r; pt = mix(vec3(lp), pt, .80 - .10*n1); pt = pt*(.80 + .30*n1) + .012; float co = smoothstep(.98, .72, n2) * mur; pt *= 1. - .13*co; float bas = mur * smoothstep(1.5 + n2*.6, .05, vWp.y) ; pt = mix(pt, pt*vec3(.66, .52, .40), bas*.75); }
 if (ly > 6.5 && ly < 8.5 || ly > 10.5 && ly < 11.5 || ly > 12.5 && ly < 13.5) pt = mix(vec3(dot(pt, vec3(.3, .59, .11))), pt, .72);
 diffuseColor.rgb = tx * pt; gN = vec3(tn.xy*2. - 1., 0.); gN.z = sqrt(max(.04, 1. - dot(gN.xy, gN.xy))); gR = clamp(gR * mix(1., tn.z*2., .75), .05, 1.);
 float eau = uEau; if (uEau > .004 && uAbB.w > .5) { /* à l’abri d’un toit, le sol reste sec */ vec2 ab = (vWp.xz - uAbB.xy)*uAbB.z; if (ab.x > 0. && ab.y > 0. && ab.x < 1. && ab.y < 1.) { vec4 tb = texture2D(tAb, vec2(ab.x, 1. - ab.y)); eau *= 1. - .92*smoothstep(.35, .9, (tb.r + tb.g/255.)*64. - 4. - vWp.y); } }
 if (eau > .004 && ly < 13.5) { /* sol mouillé, flaques, ronds de gouttes */ float ha = smoothstep(.55, .9, vNn.y), so = step(.5, ly)*step(ly, 4.5), fl = ha*so*smoothstep(.66, .56, texture(tA, vec3(vWp.xz*.043+.37, 9.)).r + (1.-eau)*.28); diffuseColor.rgb *= 1. - eau*(ha*.38 + (1.-ha)*.16); gR = mix(gR, mix(.34, .62, 1.-ha), eau*.85); gR = mix(gR, .045, fl); diffuseColor.rgb *= 1. - fl*.35; gN = normalize(mix(gN, vec3(0., 0., 1.), fl*.94));
  if (uAverse > .02 && eau > .3 && fl > .05) { vec2 cp = vWp.xz*5., ci = floor(cp); float hh = fract(sin(dot(ci, vec2(12.9898, 78.233)))*43758.5453), ph = fract(uTime*1.3 + hh); vec2 dv = cp - ci - .5 - (vec2(hh, fract(hh*57.3)) - .5)*.5; float rd = length(dv), on = exp(-pow((rd - ph*.42)*22., 2.))*(1. - ph); gN.xy += dv/(rd + .01)*on*.26*uAverse*fl*clamp(1.4 - length(vWp - cameraPosition)*.05, 0., 1.); } } if (ly > 7.5 && ly < 8.5) gMt *= 1. - smoothstep(.12, .3, tx.r - tx.b);`)
      .replace('#include <emissivemap_fragment>', `{ if (ly < .5 && vM.w > 235.) { float e = mix(.06, 4.2, uNight); if (vM.w > 250. ) { float ph = fract(uTime*2.2 + (vM.w > 252.5 ? .5 : 0.)); e = ph < .5 ? 5. : .3; } totalEmissiveRadiance += pow(vC.rgb, vec3(1.)) * e; }
 else if (ly > 13.5 && uNight > .01) { vec2 wc = floor(vW * vec2(ly < 14.5 ? 8. : 8., 8.)); float h = fract(sin(dot(wc, vec2(12.9898, 78.233)) + floor(vWp.x*.02)*3.1) * 43758.5453); float dk = smoothstep(.42, .20, dot(tx, vec3(.333))); totalEmissiveRadiance += mix(vec3(1., .72, .38), vec3(.75, .88, 1.), step(.72, fract(h*7.))) * step(.52, h) * dk * uNight * 1.15; } }`)
      .replace('#include <color_fragment>', '').replace('#include <roughnessmap_fragment>', 'float roughnessFactor = clamp(gR, .04, 1.);').replace('#include <metalnessmap_fragment>', 'float metalnessFactor = gMt;')
      .replace('#include <normal_fragment_maps>', `{ vec3 q0 = dFdx(-vViewPosition), q1 = dFdy(-vViewPosition); vec2 s0 = dFdx(vW), s1 = dFdy(vW); vec3 p1 = cross(q1, normal), p0 = cross(normal, q0); vec3 tt = p1*s0.x + p0*s1.x, bb = p1*s0.y + p0*s1.y; float dt = max(dot(tt,tt), dot(bb,bb)); float k = dt == 0. ? 0. : inversesqrt(dt); float fade = 1. - smoothstep(25., 90., length(vViewPosition)); normal = normalize(tt*(gN.x*k*fade) + bb*(gN.y*k*fade) + normal*max(gN.z, .2)); }`);
  });
  const sign = G.lit(new T.MeshStandardMaterial({ map: signTex, roughness: .82, metalness: 0, alphaTest: .45, side: T.DoubleSide }), s => { vs(s);
    s.fragmentShader = s.fragmentShader.replace('#include <common>', '#include <common>\nvarying vec4 vC;').replace('#include <color_fragment>', 'diffuseColor.rgb *= vC.rgb;').replace('#include <common>', '#include <common>\nuniform float uNight;').replace('#include <emissivemap_fragment>', 'totalEmissiveRadiance += diffuseColor.rgb * uNight * .55;'); });
  world.customProgramCacheKey = () => 'world'; sign.customProgramCacheKey = () => 'sign';
  return { world, sign };
};
/* rendu unique de la carte d’ombre du décor */
G.bakeStatic = (renderer, scene, group, size, signTex, box) => {
  const c = new T.OrthographicCamera(-1, 1, 1, -1, 1, 900), by = G.solBase || 0, ctr = new V3((box[0]+box[1])/2, by, (box[2]+box[3])/2); c.position.copy(ctr).addScaledVector(LUM, 450); c.lookAt(ctr); c.updateMatrixWorld();
  let x0 = 1e9, x1 = -1e9, y0 = 1e9, y1 = -1e9; for (const x of [box[0], box[1]]) for (const z of [box[2], box[3]]) for (const y of by ? [by-6, by+22] : [0, 14]) { const p = new V3(x, y, z).applyMatrix4(c.matrixWorldInverse); x0 = Math.min(x0, p.x); x1 = Math.max(x1, p.x); y0 = Math.min(y0, p.y); y1 = Math.max(y1, p.y); }
  Object.assign(c, { left: x0, right: x1, bottom: y0, top: y1 }); c.updateProjectionMatrix();
  const rt = new T.WebGLRenderTarget(size, size, { generateMipmaps: false, minFilter: T.NearestFilter, magFilter: T.NearestFilter }), d = new T.DepthTexture(size, size, T.UnsignedIntType); d.minFilter = d.magFilter = T.LinearFilter; d.compareFunction = T.LessEqualCompare; rt.depthTexture = d;
  const mW = new T.MeshBasicMaterial({ colorWrite: false, side: T.DoubleSide }), mS = new T.MeshBasicMaterial({ colorWrite: false, side: T.DoubleSide, map: signTex, alphaTest: .4 }); mW.fog = mS.fog = false; mW.polygonOffset = mS.polygonOffset = true; mW.polygonOffsetFactor = mS.polygonOffsetFactor = 1.5; mW.polygonOffsetUnits = mS.polygonOffsetUnits = 2;
  const sc = new T.Scene(), old = [], par = group.parent; sc.add(group); group.traverse(o => { if (o.isMesh && !o.userData.loin) { old.push([o, o.material, o.frustumCulled]); o.material = o.userData.sign ? mS : o.userData.omb || mW; if (o.isInstancedMesh) o.frustumCulled = false; } });
  const au = renderer.shadowMap.autoUpdate; renderer.shadowMap.autoUpdate = false; renderer.setRenderTarget(rt); renderer.clear(); renderer.render(sc, c); renderer.setRenderTarget(null); renderer.shadowMap.autoUpdate = au;
  for (const [o, m, f] of old) { o.material = m; o.frustumCulled = f; } par.add(group);
  SS.mat.value.set(.5,0,0,.5, 0,.5,0,.5, 0,0,.5,.5, 0,0,0,1).multiply(c.projectionMatrix).multiply(c.matrixWorldInverse); SS.map.value = d; SS.px.value = 1/size; SS.on.value = 1; G.ssRT = rt;
};
/* ciel */
G.makeSky = (tex) => {
  const DEC = `uniform sampler2D tS; uniform float uE, uEl; uniform vec3 uL; vec3 skyc(vec3 d){ float a = atan(d.z, d.x)/6.2831853 + .5, e = asin(clamp(d.y, -1., 1.))/1.5707963; vec3 c = textureLod(tS, vec2(a, 1. - clamp(e, .004, .998)), 0.).rgb; c = pow(c, vec3(2.2)); return -log(max(1. - c, .012))/1.15; }`;
  const m = new T.ShaderMaterial({ side: T.BackSide, depthWrite: false, uniforms: { tS: { value: tex }, uE: { value: 1 }, uB: { value: 0 }, uMode: G.skyMode, uEl, uL: { value: LUM }, uLu: G.uLu, uPl: G.nuees }, vertexShader: 'varying vec3 vD; void main(){ vD = position; vec4 p = projectionMatrix * mat4(mat3(modelViewMatrix)) * vec4(position, 1.); gl_Position = p.xyww; }',
    fragmentShader: `varying vec3 vD; uniform float uB, uMode, uPl; ${DEC}${HAZE} ${SKYG} float hs(vec3 p){ return fract(sin(dot(p, vec3(12.9898, 78.233, 37.7))) * 43758.5453); } void main(){ vec3 d = normalize(vD); vec3 c = skyc(d); if (uB > .5) { c = min(c, 2.2); c = mix(vec3(dot(c, vec3(.3, .59, .11))), c, mix(.70, 1., min(uMode, 1.))); c = mix(vec3(.23,.20,.165), c, smoothstep(-.03, .03, d.y)); } else { c = mix(gHaze(d), c, smoothstep(.0, .055, d.y)); float s = dot(d, uL); c += vec3(14.,11.,7.5)*smoothstep(.99982, .99993, s); s = max(s, 0.); c += (vec3(1., .84, .60)*pow(s, 420.)*1.1 + vec3(1., .90, .74)*pow(s, 26.)*.16)*step(uMode, 1.); } if (uB < .5) { float bl = clamp((c.b - c.r)*1.6, 0., 1.)*(1. - min(uMode, 1.)); c = mix(c, c*vec3(.80, .95, 1.10), bl); /* nuages de beau temps : le dessous reste lumineux */ float nu = (1. - clamp((c.b - c.r)*3.2, 0., 1.))*smoothstep(.03, .16, d.y)*(1. - min(uMode, 1.)); c = mix(c, c*.80 + vec3(.17, .185, .21), nu*.55); if (uPl > .01) { /* ciel bouché : nappe grise à gros plis, plus claire vers l’horizon */ vec2 q = d.xz/(abs(d.y) + .16)*1.1; float a = 0., k = .5; for (int i = 0; i < 4; i++) { vec2 j = floor(q), f = fract(q); f = f*f*(3. - 2.*f); a += k*mix(mix(hs(vec3(j, 1.)), hs(vec3(j + vec2(1., 0.), 1.)), f.x), mix(hs(vec3(j + vec2(0., 1.), 1.)), hs(vec3(j + 1., 1.)), f.x), f.y); q = q*2.03 + 7.1; k *= .5; } vec3 gr = vec3(.47, .505, .55)*(.56 + .62*a)*mix(1.16, .86, smoothstep(0., .6, d.y)); gr = mix(gr, gr*(.72 + .5*clamp(dot(c, vec3(.33)), 0., 1.2)), .5); c = mix(c, gr, uPl); } } if (uMode > .001) { c = skyGrade(c, d); if (uMode > 1.) { vec3 q = floor(d*210.); float st = step(.9985, hs(q)) * smoothstep(.05, .35, d.y); c += vec3(.8,.85,1.) * st * (uMode-1.) * .7; } } gl_FragColor = vec4(c, 1.); }` });
  const sky = new T.Mesh(new T.SphereGeometry(10, 48, 32), m); sky.frustumCulled = false; sky.renderOrder = 50; return sky;
};
G.rng = seed => { let s = seed >>> 0 || 1; const f = () => { s = Math.imul(s ^ (s >>> 15), 2246822507) + 0x9e3779b9 >>> 0; let t = s; t = Math.imul(t ^ (t >>> 13), 3266489909) >>> 0; return ((t ^ (t >>> 16)) >>> 0) / 4294967296; }; f.r = (a, b) => a + (b-a)*f(); f.i = n => Math.floor(f()*n); f.p = a => a[Math.floor(f()*a.length)]; f.s = v => v === undefined ? s : (s = v); return f; };
})();
