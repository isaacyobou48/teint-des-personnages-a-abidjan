/* Babi Libre — les proches qu’on croise en ville : chacun a ses heures et ses endroits ; et le nom au-dessus de la tête des gens que l’on connaît */
(() => {
const G = window.G, g = G.game, W = G.W, U = G.UI, VIE = G.VIE, H = G.HAB, PA = G.PARLE, D = G.DUO, hyp = Math.hypot, PI = Math.PI, { cl, ang, turn } = G.ut, pl = () => g.player, vers = (a, b) => Math.atan2(b.x-a.x, b.z-a.z), dist = (a, b) => hyp(a.x-b.x, a.z-b.z);
if (g.opt.noms === undefined) g.opt.noms = 1;
/* emploi du temps : [de, à, x, z, orientation, posture] ; hors de ces heures la personne est chez elle ou au travail */
const EDT = {
  kevin: [[6.5, 9, 652, -1211.9, 1.2, 'attend'], [9, 13, 688, -1211.9, -1.4, 'attend'], [15, 19.5, 676, -1211.9, .2, 'phone'], [19.5, 23, 640.5, -1211.9, 1.7, 'attend']],
  abigael: [[7, 9.5, 662, -1211.9, .1, 'note'], [9.5, 12, 633, -1211.9, 2.9, 'note'], [16, 19, 611, -1211.9, .4, 'phone']],
  emmanuelle: [[6, 7.5, 600, -1211.9, 1.5, 'attend'], [12, 14.5, 624, -1211.9, .2, 'phone'], [17.5, 21, 655, -1211.9, -.6, 'attend']]
};
const PR = G.PRES = { EDT, l: {}, off: 0, gens: () => Object.values(PR.l).map(e => e.p) };
const poste = id => { const h = g.heureJ ?? 12; return EDT[id].find(e => h >= e[0] && h < e[1]); };
const permis = id => id !== g.perso && !(D.p && D.id === id) && !G.MI.npcs.some(p => p.npc === id) && !(G.MI.cur && id === 'kevin');
/* place libre la plus proche : ni mur, ni voiture, ni étal */
const libre = (x, z) => { for (let r = 0; r < 6; r += .7) for (let a = 0; a < (r ? 8 : 1); a++) { const o = { x: x+Math.sin(a*PI/4)*r, z: z+Math.cos(a*PI/4)*r }, q = { ...o }; if (!W.collide(o, .45).n && dist(o, q) < .02) return o; } return null; };
const vient = (id, e) => { const o = libre(e[2], e[3]); if (!o) return; const p = g.crowd.add(H.proches[id].t, { x: o.x, y: W.ground(o.x, o.z), z: o.z, yaw: e[4], clip: 'idle' }); p.npc = id; p.pres = 1; if (id === 'kevin') g.vetir(p, id); PR.l[id] = { p, e, y: e[4], vu: 0, t: 0 }; if (e[5] === 'phone') p.upper('phone'); };
const part = id => { const p = PR.l[id]?.p; if (!p) return; delete PR.l[id]; if (PA.c?.p === p) PA.ferme(1); g.crowd.remove(p); };
let t = 0;
PR.update = dt => {
  const P = pl().pos, dehors = !g.int && g.state === 'jeu';
  if ((t -= dt) <= 0) { t = .8; for (const id in EDT) { const c = PR.l[id], e = poste(id), q = H.proches[id]; if (!q) continue;
    if (c) { const d = dist(c.p.pos, P), vue = d < 26 || d < 90 && Math.abs(ang(vers(g.camera.position, c.p.pos)-Math.atan2(-g.camera.matrixWorld.elements[8], -g.camera.matrixWorld.elements[10]))) < .9; if (!permis(id) || PR.off || d > 130 || e !== c.e && !vue && PA.c?.p !== c.p) part(id); }
    else if (e && dehors && !PR.off && permis(id)) { const d = hyp(e[2]-P.x, e[3]-P.z); if (d < 105 && (d > 24 || g.cam.snap || g.time < 4)) vient(id, e); } } }
  for (const id in PR.l) { const c = PR.l[id], p = c.p, d = dist(p.pos, P), cause = PA.c?.p === p; if (cause) { c.t = g.time+4; continue; } if (g.busy) continue;
    /* tourne la tête, puis le corps, vers le joueur qui arrive ; salue une fois quand on se connaît */
    const a = ang(vers(p.pos, P)-p.yaw); if (d < 6 && !pl().car) { if (Math.abs(a) > .9 && d < 3.6) p.yaw = turn(p.yaw, vers(p.pos, P), dt*3); VIE.regarde(p, P, dt, 1.5); if (d < 4.6 && g.time > c.vu) { c.vu = g.time+90; p.upper(null); const q = H.proches[id]; if ((q.r || 0) > 15) G.REN?.geste(p, 'salut', 1.4); } } else { VIE.regarde(p, null, dt); if (g.time > c.t && Math.abs(ang(c.y-p.yaw)) > .05) p.yaw = turn(p.yaw, c.y, dt*1.5); }
    if (d > 9 && c.e[5] === 'phone' && g.time > c.vu-60) p.upper('phone'); p.pos.y = W.ground(p.pos.x, p.pos.z); }
  noms();
};
/* ◇ Isaac Yobou : le nom des personnes connues, à quelques pas ; se règle dans les options */
const B = document.createElement('div'); B.id = 'noms'; document.body.append(B); const N = [0, 1, 2, 3, 4].map(() => { const e = document.createElement('span'); e.hidden = true; e.innerHTML = '<i></i><b></b>'; B.append(e); return e; }), v0 = new THREE.Vector3();
const nomDe = p => { const q = p.npc && H.proches[p.npc] || p.hab; return q && (q.cast || q.dit_nom && q.me?.length) ? `${q.p} ${q.n || ''}`.trim() : null; };
const noms = () => { let k = 0; if (g.opt.noms && g.state === 'jeu' && !g.busy && !g.cine) { const P = pl().pos, L = []; for (const p of [...PR.gens(), ...G.MI.npcs, ...(D.p && !D.v ? [D.p] : []), ...g.peds.list.filter(e => e.p.hab?.dit_nom).map(e => e.p)]) { if (p.hidden || L.some(l => l[1] === p)) continue; const d = dist(p.pos, P); if (d > 13 || Math.abs(p.pos.y-P.y) > 4) continue; const n = nomDe(p); if (n) L.push([d, p, n]); }
    L.sort((a, b) => a[0]-b[0]); for (const [d, p, n] of L.slice(0, N.length)) { p.bone('head', v0); v0.y += .40; v0.project(g.camera); if (v0.z > 1 || Math.abs(v0.x) > .97 || Math.abs(v0.y) > .95) continue; const e = N[k++]; e.hidden = false; e.style.left = (v0.x*.5+.5)*100+'%'; e.style.top = (.5-v0.y*.5)*100+'%'; e.style.opacity = cl((13-d)/3, 0, 1); if (e.lastChild.textContent !== n) e.lastChild.textContent = n; } }
  for (; k < N.length; k++) N[k].hidden = true; };
g.on((e, d) => { if (e === 'perso') for (const id in PR.l) if (!permis(id)) part(id); });
})();
