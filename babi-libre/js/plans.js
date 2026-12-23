/* Babi Libre — la mise en scène : film d’ouverture, caméra cinéma en véhicule, mouvements des scènes filmées */
(() => {
const G = window.G, g = G.game, W = G.W, U = G.UI, T = THREE, V3 = T.Vector3, { sin, cos, PI, hypot: hyp } = Math, PL = G.PLANS = {}, a = new V3(), b = new V3(), d = new V3(), o = new V3(), mix = (x, y, k) => x+(y-x)*k, sm = t => t*t*(3-2*t), pose = (cam, f) => { cam.up.set(0, 1, 0); cam.fov = f; cam.updateProjectionMatrix(); cam.updateMatrixWorld(); };
/* léger tremblé d’une caméra tenue à la main */
const main = (cam, t, k) => { if (g.opt.calme) return; cam.rotateY((sin(t*1.1)*.5+sin(t*2.7+1)*.3)*k); cam.rotateX((sin(t*1.4+2)*.5+sin(t*3.1)*.25)*k); };

/* ---------- scènes racontées : la caméra tourne doucement autour du sujet et s’en approche ---------- */
PL.scene = (cam, q, i, t) => { a.set(...q[2]); b.set(...q[3]); d.subVectors(a, b); const D = d.length(), k = Math.min(1.25, t/6.2), pr = D < 16, s = i%2 ? -1 : 1, an = s*(pr ? .10 : .17)*(k-.4), r = 1-(pr ? .13 : .16)*k, x = d.x*cos(an)+d.z*sin(an), z = d.z*cos(an)-d.x*sin(an); cam.position.set(b.x+x*r, b.y+d.y*(pr ? r : 1-.10*k*s), b.z+z*r); const y = W.ground(cam.position.x, cam.position.z)+.35; if (cam.position.y < y) cam.position.y = y; cam.lookAt(b); main(cam, t+i*3, pr ? .004 : .0016); pose(cam, pr ? 40 : 46-3*k); };

/* ---------- caméra cinéma : touche V jusqu’à « Cinéma » ---------- */
const ci = { n: -1, t: 99, p: new V3(), l: new V3(), s: 1 }, ORD = [0, 1, 2, 3, 1, 4], DUR = [5.2, 4.4, 4.2, 4.6, 5.4];
const loc = (v, x, y, z) => o.set(v.pos.x+x*cos(v.yaw)+z*sin(v.yaw), v.pos.y+y, v.pos.z-x*sin(v.yaw)+z*cos(v.yaw)), voit = (v, h) => { a.set(v.pos.x, v.pos.y+h, v.pos.z); return W.clear(a, ci.p, .2) > .93; };
const vise = (k, v, h, L) => { ci.k = k; ci.s = Math.random() < .5 ? -1 : 1; for (const s of [ci.s, -ci.s]) { ci.s = s; if (k === 0) ci.p.copy(loc(v, s*1.7, .75, L*.5+4.6)); else if (k === 1) { const av = Math.max(9, Math.min(30, Math.abs(v.v)*1.7)); ci.p.copy(loc(v, s*4.6, 0, av)); ci.p.y = W.ground(ci.p.x, ci.p.z)+.7; if (W.collide({ x: ci.p.x, z: ci.p.z }, .4).n) continue; } else if (k === 2) ci.p.copy(loc(v, s*(v.d.W*.5+.75), .5, -L*.5-1.1)); else if (k === 3) ci.p.copy(loc(v, s*(L*.7+3.2), 1.05, .6)); else ci.p.copy(loc(v, 0, 9, -14)); if (voit(v, h)) return true; } return false; };
PL.cinema = (cam, dt, v) => { const h = v.t.moto ? 1.0 : v.d.H*.55, L = v.d.L; ci.t += dt; if (ci.v !== v) { ci.v = v; ci.t = 99; } let coupe = ci.t > DUR[ci.k ?? 0];
  if (!coupe) { const D = ci.p.distanceTo(v.pos); if (ci.k === 1) coupe = D > 34 || ci.t > .6 && !voit(v, h); else { const s = ci.s, u = ci.t/DUR[ci.k]; const c = ci.k === 0 ? loc(v, s*mix(1.7, 2.5, u), mix(.75, 1.25, u), L*.5+mix(4.6, 3.2, u)) : ci.k === 2 ? loc(v, s*(v.d.W*.5+.75), .5+u*.25, -L*.5-1.1-u*.6) : ci.k === 3 ? loc(v, s*(L*.7+3.2), mix(1.05, 1.5, u), mix(-1.2, 1.6, u)) : loc(v, s*mix(-3, 5, u), mix(8, 13, u), -mix(12, 17, u)); ci.p.lerp(c, 1-Math.exp(-dt*(ci.k === 4 ? 4 : 13))); ci.b = voit(v, h) ? 0 : (ci.b || 0)+dt; coupe = ci.b > .25; } }
  if (coupe) { ci.b = 0; let ok = 0; for (let i = 0; i < ORD.length && !ok; i++) { ci.n = (ci.n+1)%ORD.length; ok = vise(ORD[ci.n], v, h, L); } if (!ok) return false; ci.t = 0; ci.l.set(v.pos.x, v.pos.y+h, v.pos.z); }
  const av = ci.k === 2 ? 6 : ci.k === 4 ? 5 : ci.k === 1 ? 0 : .3; loc(v, 0, ci.k === 2 ? h*.9 : h, av); ci.l.lerp(o, 1-Math.exp(-dt*(ci.k === 1 ? 14 : 18))); if (ci.l.distanceTo(o) > 4) ci.l.copy(o); const y = W.ground(ci.p.x, ci.p.z)+.3; if (ci.p.y < y) ci.p.y = y; cam.position.copy(ci.p); cam.up.set(0, 1, 0); cam.lookAt(ci.l); main(cam, g.time, .006); const D = ci.p.distanceTo(ci.l); pose(cam, ci.k === 1 ? Math.max(22, Math.min(46, 420/Math.max(7, D))) : ci.k === 2 ? 62 : ci.k === 4 ? 50 : 44); return true; };

/* ---------- film d’ouverture : la lagune, le pont, le marché, puis le héros ---------- */
const el = document.createElement('div'); el.id = 'ouv'; el.hidden = true; el.innerHTML = '<i></i><div class="c"></div><i></i><small>E · passer</small>'; document.body.append(el); const cart = h => { const c = el.querySelector('.c'); c.classList.remove('on'); if (h) setTimeout(() => { c.innerHTML = h; void c.offsetWidth; c.classList.add('on'); }, 260); };
/* [durée, caméra de → vers, regard de → vers, focale, texte] */
const OUV = PL.OUV = [
 [6.2, [-176, 20, -250], [-82, 66, -300], [-6, 22, -470], [30, 26, -640], 48, '<p>Abidjan, Côte d’Ivoire</p>'],
 [4.6, [-4.6, 1.5, -262, 1], [-1.6, 3.6, -340, 1], [1.5, 3, -400, 1], [2, 30, -640], 52, '<p>Un jeu conçu par <b>Isaac Yobou</b></p>'],
 [4.8, [26, 7.4, -971.4], [47, 2.5, -974.2], [58, 1.4, -974.6], [80, 1.7, -974.6], 50, '<p>Six millions d’histoires</p>'],
 [5.6, null, null, null, null, 40, '<h1><span>Babi</span> Libre</h1>']];
PL.ouverture = async () => { const pl = g.player; let i = -1, t = 99, fini; const F = new V3(), attend = new Promise(r => fini = r), amb = g.ambT; PL.on = 1; PL.passe = 0;
  await U.fadeP(() => { U.ingame = 1; U.close(); g.busy = 1; g.noHud = 1; pl.tp(-6, -12, PI*.92); G.sons.sc = ['babi_la_nuit', 16]; el.hidden = false; g.focusF = F.set(...OUV[0][1]).setY(0);
    g.cine = (cam, dt) => { t += dt; if (i < 0 || t > OUV[i][0]) { if (++i >= OUV.length) { i = OUV.length-1; PL.passe = 1; } else { t = 0; cart(OUV[i][6]); const h = i < 3 ? 'jour' : 'soir'; if (g.ambT !== h) { g.ambT = h; G.setAmb(h, 1); } if (i === 3) { pl.p.play('idle', .01); } } } const q = OUV[i], u = sm(Math.min(1, t/q[0])*.92+.04);
      if (q[1]) { for (const [v, m, n] of [[cam.position, 1, 2], [b, 3, 4]]) v.set(mix(q[m][0], q[n][0], u), mix(q[m][1], q[n][1], u), mix(q[m][2], q[n][2], u)); for (const [v, m] of [[cam.position, 1], [b, 3]]) if (q[m][3]) v.y += W.ground(v.x, v.z); F.set(mix(cam.position.x, b.x, .35), 0, mix(cam.position.z, b.z, .35)); }
      else { const p = pl.p, w = p.yaw+mix(1.15, .34, u), r = mix(3.3, 1.55, u); p.bone('head', b); b.y -= mix(.32, .03, u); cam.position.set(b.x+sin(w)*r, b.y+mix(-.35, .02, u), b.z+cos(w)*r); F.copy(pl.pos); }
      cam.up.set(0, 1, 0); cam.lookAt(b); if (!q[1]) cam.rotateY(mix(.10, .20, u)); main(cam, t, i === 3 ? .0035 : i === 2 ? .004 : .0012); pose(cam, q[5]); if (PL.passe) { PL.passe = 0; fini(); } }; });
  await attend; await U.fadeP(() => { g.cine = null; g.focusF = null; g.noHud = 0; g.busy = 0; el.hidden = true; G.sons.sc = null; g.ambT = amb || 'jour'; G.setAmb(g.ambT, 1); g.cam.snap = 1; }); PL.on = 0; g.opt.ouv = 1; g.save(); };
PL.update = () => { const I = G.in; if (PL.on && (I.p.has('agir') || I.p.has('saut') || I.p.has('pause') || I.p.has('poing') || I.p.has('veh'))) { PL.passe = 1; I.p.clear(); } };
})();
