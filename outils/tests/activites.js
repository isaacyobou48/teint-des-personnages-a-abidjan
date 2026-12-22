const DEPOT = require('path').join(__dirname, '../..'), TRAVAIL = process.env.BABI_TRAVAIL || DEPOT+'/travail'; require('fs').mkdirSync(TRAVAIL+'/it', { recursive: true });
const D=TRAVAIL+'/it/a2_';
module.exports = async (p, shot, ev) => {
 console.log(await ev(() => JSON.stringify(Object.entries(G.TOIT).map(([k,o]) => [k, o.x && +o.x.toFixed(1), o.z && +o.z.toFixed(1)]))));
 await ev(() => { const g = G.game; g.money = 9e7; G.UI.ingame = 1; G.UI.close(); });
 for (const k of ['plateau','bing','cocody','treich']) { const ok = await ev(async k => { const o = G.TOIT[k], q = G.INT.PO.find(p => p.toit === k); if (!q) return 0; await play(q.x+Math.sin(q.yaw)*4.2, q.z+Math.cos(q.yaw)*4.2, q.yaw+Math.PI, 'jour'); await run(6); const g = G.game; g.cine = c => { c.position.set(q.x+Math.sin(q.yaw)*9+Math.cos(q.yaw)*3, G.W.ground(q.x,q.z)+3.2, q.z+Math.cos(q.yaw)*9-Math.sin(q.yaw)*3); c.up.set(0,1,0); c.lookAt(q.x, G.W.ground(q.x,q.z)+1.7, q.z); c.fov = 50; c.updateProjectionMatrix(); c.updateMatrixWorld(); }; await run(3); return 1; }, k); if (ok) await shot(D+k); await ev(() => { G.game.cine = null; }); }
 // achat puis entrée
 await ev(async () => { const g = G.game; g.toits = { cocody: 1 }; const q = G.INT.PO.find(p => p.toit === 'cocody'); g.player.tp(q.x, q.z, 0); G.INT.pose(q, 1); await run(12); });
 await shot(D+'v1'); 
 for (const [i, a] of [[2, [5.5, 2.6, 4.2, -2, .8, -2]], [3, [-1.2, 2.4, 4.2, -5.5, .8, -3]]]) { await ev(async a => { const g = G.game, r = g.int; g.cine = c => { c.position.set(r.X+a[0], a[1], r.Z+a[2]); c.up.set(0,1,0); c.lookAt(r.X+a[3], a[4], r.Z+a[5]); c.fov = 62; c.updateProjectionMatrix(); c.updateMatrixWorld(); }; await run(3); }, a); await shot(D+'v'+i); }
 await ev(async () => { const g = G.game; g.cine = null; G.INT.quitte(); g.biz = { transport: { e: 1, c: 210000 }, evenement: { e: 0, c: 3000 } }; g.own = { moto: 1, golf: 1, range: { c: '#16285e', m: 2 } }; G.UI.open('affaires'); }); await p.waitForTimeout(500); await shot(D+'biz');
 await ev(() => { document.querySelector('[data-a="ong:logis"]').click(); }); await p.waitForTimeout(300); await shot(D+'log');
 await ev(() => { G.UI.open('inventaire'); }); await p.waitForTimeout(300); await shot(D+'gar'); console.log(await ev(() => { const b = [...document.querySelectorAll('[data-a^="auto:"]')]; b.at(-1)?.click(); return b.length; })); await p.waitForTimeout(300); await shot(D+'ate');
 await ev(() => { G.UI.open('generique', 1); }); await p.waitForTimeout(400); await shot(D+'fin');
 await ev(() => { G.game.done['01'] = 1; G.UI.open('persos'); }); await p.waitForTimeout(700); await shot(D+'per'); };
