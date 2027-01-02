/* Babi Libre — les terrasses des maquis et la foule des gares d’Abidjan : tables sur le trottoir, voyageurs, apprentis, porteurs */
(() => {
const G = window.G, W = G.W, k = W.k, R = G.rng(77), PI = Math.PI, hyp = Math.hypot;
/* tables devant les maquis qui jouent de la musique, seulement là où le trottoir est libre et assez large */
const LN = [[150, -210, 150, -160], [-11.6, -136, -11.6, -26], [11.6, 26, 11.6, 118], [182, 474, 446, 474], [182, 468, 446, 468], ...(W.lignes || [])], M = [[-79, -1012], [34, -1086], [150, 22], [-585, -800], [300, -60], [462, 300], [60, -30], [304, 462], [-30, -1400], [30, -1400], [580, 14], [-320, -1070], [-540, -795], [-470, -800], [440, -660], [660, -690], [-900, -790], [70, -1750]], T0 = [];
const libre = (x, z, r) => W.inside(x, z) && W.ground(x, z) > .09 && W.ground(x, z) < .5 && !W.collide({ x, z }, r).n && !W.roads.some(q => x > q.x0-1.7 && x < q.x1+1.7 && z > q.z0-1.7 && z < q.z1+1.7) && !W.spots.some(s => hyp(s.x-x, s.z-z) < 2.1) && !W.park.some(q => hyp(q[1]-x, q[2]-z) < 3.2) && !(W.portes || []).some(p => hyp((p.x ?? p[0])-x, (p.z ?? p[1])-z) < 3) && !LN.some(l => { const dx = l[2]-l[0], dz = l[3]-l[1], n = dx*dx+dz*dz || 1, t = Math.max(0, Math.min(1, ((x-l[0])*dx+(z-l[1])*dz)/n)); return hyp(l[0]+dx*t-x, l[1]+dz*t-z) < 1.15; });
for (const [cx, cz] of M) { let n = 0; for (let i = 0; i < 260 && n < 7; i++) { const a = R()*2*PI, d = 2+Math.sqrt(R())*15, x = cx+Math.cos(a)*d, z = cz+Math.sin(a)*d; if (T0.some(t => hyp(t[0]-x, t[1]-z) < 2.9) || !libre(x, z, 1.25)) continue; T0.push([x, z]); W.stall(x, z, Math.round(R()*4)*PI/2+(R()-.5)*.3, 'maquis'); n++; } }
W.terrasses = T0;
/* les trottoirs des ponts */
W.lignes = [...(W.lignes || []), [-8.2, -246, -8.2, -432, .3], [8.2, -432, 8.2, -246, .3], [466.8, -262, 466.8, -404, .2], [483.4, -404, 483.4, -262, .2]];
/* les trois grandes gares : du monde entre les véhicules */
const gare = (nom, x0, x1, z0, z1, n, L, voies) => { W.lignes = [...(W.lignes || []), ...L]; W.serre = [...(W.serre || []), { nom, gare: 1, x0, x1, z0, z1, n, np: L.length, lignes: L, voies }]; };
gare('gare-adjame', -104, -16, -1184, -1114, 112, [[-100, -1155.4, -20, -1155.4], [-20, -1165.4, -100, -1165.4], [-98, -1139, -20, -1139], [-100, -1126, -20, -1126]], [{ ax: [-98, -22], bz: [-1157, -1152.6] }, { ax: [-98, -22], bz: [-1141, -1124] }]);
gare('gare-abobo', 12, 47, -1448, -1352, 78, [[21.6, -1444, 21.6, -1356], [32, -1356, 32, -1444], [42.4, -1444, 42.4, -1356]], [{ axe: 1, ax: [-1442, -1358], bz: [30.6, 34] }, { axe: 1, ax: [-1442, -1358], bz: [41, 44] }]);
gare('gare-anyama', 13, 62, -1778, -1720, 64, [[34, -1774, 34, -1724], [46.4, -1724, 46.4, -1774], [16, -1746, 58, -1746]], [{ axe: 1, ax: [-1772, -1726], bz: [32, 38] }, { axe: 1, ax: [-1772, -1726], bz: [44.6, 48] }]);
})();
