/* Babi Libre — « Jouer sur téléphone » : l’ordinateur prête le jeu aux téléphones du même Wi-Fi, seulement quand le joueur l’allume.
   L’adresse contient un code tiré au hasard : sans lui, rien ne répond. Un téléphone ne peut que lire les fichiers du jeu et ranger sa propre partie. */
const http = require('http'), os = require('os'), fs = require('fs'), path = require('path'), crypto = require('crypto'), { app, ipcMain, powerSaveBlocker } = require('electron'), qrcode = require('./tiers/qrcode');
const PORT = 8247, MAX = 3e6, memo = n => path.join(app.getPath('userData'), n), lit = f => { try { return JSON.parse(fs.readFileSync(f, 'utf8')); } catch { return null; } };
let srv = null, code = '', port = 0, veille = 0, vus = new Map();
/* le code reste le même d’une fois à l’autre : l’icône posée sur l’écran d’accueil du téléphone continue de marcher */
const leCode = () => { const m = lit(memo('telephone.json')); if (m && /^[a-z2-9]{10}$/.test(m.code)) return m.code; const A = 'abcdefghjkmnpqrstuvwxyz23456789', c = Array.from({ length: 10 }, () => A[crypto.randomInt(A.length)]).join(''); try { fs.writeFileSync(memo('telephone.json'), JSON.stringify({ code: c })); } catch { /* le code changera la prochaine fois */ } return c; };
/* adresses de l’ordinateur sur le réseau de la maison ; celles des machines virtuelles et des VPN passent après */
const adresses = () => { const L = []; for (const [n, a] of Object.entries(os.networkInterfaces())) for (const i of a || []) if (i.family === 'IPv4' && !i.internal && !i.address.startsWith('169.254.')) L.push({ a: i.address, p: (/^(en|wl|wi-?fi|eth)/i.test(n) ? 0 : 3)+(/^192\.168\./.test(i.address) ? 0 : /^10\.|^172\.(1[6-9]|2\d|3[01])\./.test(i.address) ? 1 : 2)+(/vmware|virtual|vethernet|utun|tun|tap|docker|bridge|zero|tail/i.test(n) ? 10 : 0) }); return L.sort((x, y) => x.p-y.p).map(x => x.a); };

const repond = (JEU, TYPES, CSP, V) => async (q, r) => {
  const fin = (s, t = '', h = {}) => { r.writeHead(s, { 'content-type': 'text/plain; charset=utf-8', 'cache-control': 'no-store', 'x-content-type-options': 'nosniff', ...h }); r.end(t); };
  try {
    const u = new URL(q.url, 'http://jeu'), m = decodeURIComponent(u.pathname).match(/^\/([^/]+)(\/.*)?$/); if (!m || m[1].length !== code.length || !crypto.timingSafeEqual(Buffer.from(m[1].padEnd(64).slice(0, 64)), Buffer.from(code.padEnd(64)))) return fin(404);
    if (!m[2]) return fin(302, '', { location: `/${code}/` }); vus.set(q.socket.remoteAddress, Date.now());
    if (m[2] === '/partie') {
      if (q.method === 'GET') { let t = ''; try { t = await fs.promises.readFile(memo('partie-telephone.json'), 'utf8'); } catch { /* pas encore de partie */ } return t ? fin(200, t, { 'content-type': 'application/json' }) : fin(204); }
      if (q.method !== 'POST') return fin(405); const B = []; let n = 0; for await (const b of q) { n += b.length; if (n > MAX) return fin(413, '', { connection: 'close' }); B.push(b); }
      const o = JSON.parse(Buffer.concat(B).toString('utf8')); if (!o || typeof o.t !== 'number' || typeof o.k !== 'object' || !o.k || Object.entries(o.k).some(([k, v]) => !/^babilibre1(\.s[1-3])?$/.test(k) || typeof v !== 'string')) return fin(400);
      const f = memo('partie-telephone.json'); await fs.promises.writeFile(f+'.neuf', JSON.stringify({ t: o.t, k: o.k })); await fs.promises.rename(f+'.neuf', f); return fin(204);
    }
    if (q.method !== 'GET' && q.method !== 'HEAD') return fin(405);
    const f = path.normalize(path.join(JEU, m[2] === '/' ? '/index.html' : m[2])); if (!f.startsWith(JEU+path.sep)) return fin(403);
    const tag = `"${V}"`, h = { 'content-type': TYPES[path.extname(f).slice(1)] || 'application/octet-stream', 'cache-control': 'no-cache', etag: tag, 'content-security-policy': CSP, 'x-content-type-options': 'nosniff', 'referrer-policy': 'strict-origin-when-cross-origin' };
    let d; try { d = await fs.promises.readFile(f); } catch { return fin(404); } if (q.headers['if-none-match'] === tag) { r.writeHead(304, h); return r.end(); }
    if (f.endsWith('index.html')) d = Buffer.from(d.toString('utf8').replace('<head>', '<head>\n<meta name="babi-wifi" content="1">')); r.writeHead(200, { ...h, 'content-length': d.length }); r.end(q.method === 'HEAD' ? undefined : d);
  } catch { try { fin(400); } catch { r.destroy(); } }
};
const ecoute = (s, p) => new Promise((ok, ko) => { const e = x => { s.off('listening', l); ko(x); }, l = () => { s.off('error', e); ok(s.address().port); }; s.once('error', e); s.once('listening', l); s.listen(p, '0.0.0.0'); });
const carre = t => { const q = qrcode(0, 'M'); q.addData(t); q.make(); const n = q.getModuleCount(); let d = ''; for (let y = 0; y < n; y++) for (let x = 0; x < n; x++) if (q.isDark(y, x)) { let k = 1; while (x+k < n && q.isDark(y, x+k)) k++; d += `M${x} ${y}h${k}v1h-${k}z`; x += k-1; } return { n, d }; };
const etat = () => { if (!srv) return { on: false }; const A = adresses(), L = A.map(a => `http://${a}:${port}/${code}/`), t = Date.now(); let n = 0; for (const v of vus.values()) if (t-v < 90000) n++; return { on: true, url: L[0] || '', autres: L.slice(1, 3), qr: L[0] ? carre(L[0]) : null, vus: n }; };
const ouvre = async o => { if (!srv) { code = leCode(); const s = http.createServer({ requestTimeout: 30000 }, repond(o.JEU, o.TYPES, o.CSP, app.getVersion())); for (let i = 0; i < 12 && !port; i++) try { port = await ecoute(s, i < 11 ? PORT+i : 0); } catch (e) { if (e.code !== 'EADDRINUSE' && e.code !== 'EACCES') break; } if (!port) return { on: false, souci: true }; srv = s; s.on('error', () => {}); veille = powerSaveBlocker.start('prevent-app-suspension'); } return etat(); };
const ferme = () => { if (!srv) return { on: false }; srv.close(); srv.closeAllConnections?.(); srv = null; port = 0; vus.clear(); try { powerSaveBlocker.stop(veille); } catch { /* déjà arrêté */ } return { on: false }; };
exports.branche = (permis, o) => { const r = (n, f) => ipcMain.handle(n, e => permis(e) ? f() : { on: false }); r('tel:ouvre', () => ouvre(o)); r('tel:ferme', ferme); r('tel:etat', etat); app.on('will-quit', ferme); };
