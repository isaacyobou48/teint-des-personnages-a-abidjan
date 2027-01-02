/* Babi Libre — application Mac et Windows : une fenêtre qui affiche le jeu, sans connexion internet, sauf si le joueur choisit la station « Mes clips » (lecteur YouTube) ou met sa clé pour les conversations en ligne (ia.js) */
const { app, BrowserWindow, Menu, protocol, session, ipcMain, screen, shell } = require('electron');
const fs = require('fs'), path = require('path'), parole = require('./parole'), ia = require('./ia'), telephone = require('./telephone');
const JEU = path.join(__dirname, 'jeu'), ORIGINE = 'babi://jeu', MAC = process.platform === 'darwin';
const TYPES = { html: 'text/html; charset=utf-8', js: 'text/javascript; charset=utf-8', css: 'text/css; charset=utf-8', json: 'application/json', jpg: 'image/jpeg', png: 'image/png', webmanifest: 'application/manifest+json', webp: 'image/webp', svg: 'image/svg+xml', mp3: 'audio/mpeg', txt: 'text/plain; charset=utf-8', woff2: 'font/woff2' };
const CSP = "default-src 'none'; script-src 'self'; worker-src blob:; style-src 'self' 'unsafe-inline'; img-src 'self' blob: data:; font-src 'self'; connect-src 'self' blob:; media-src blob: data:; manifest-src 'self'; frame-src https://www.youtube-nocookie.com";
/* page prêtée à un téléphone par le Wi-Fi : mêmes règles, plus l’envoi de sa partie, au même endroit */
const CSP_TEL = CSP;
/* seuls serveurs joignables, et seulement depuis le cadre du lecteur : la page du jeu, elle, n’a aucun droit de connexion (CSP) */
const YT = /(^|\.)(youtube-nocookie\.com|youtube\.com|ytimg\.com|googlevideo\.com|ggpht\.com|gstatic\.com|googleapis\.com|google\.com|doubleclick\.net)$/, hote = u => { try { return new URL(u); } catch { return { protocol: '', hostname: '' }; } }, permis = u => { const h = hote(u); return h.protocol === 'https:' && YT.test(h.hostname); };

app.setName('Babi Libre');
app.setAboutPanelOptions({ applicationName: 'Babi Libre', applicationVersion: app.getVersion(), credits: 'Un jeu conçu par Isaac Yobou', copyright: '© 2026 Isaac Yobou' });
app.commandLine.appendSwitch('autoplay-policy', 'no-user-gesture-required');
app.commandLine.appendSwitch('force_high_performance_gpu');
app.commandLine.appendSwitch('js-flags', '--expose-gc'); /* le jeu fait le ménage lui-même à la fin des chargements */
app.commandLine.appendSwitch('disable-component-update');
app.commandLine.appendSwitch('disable-background-networking');
protocol.registerSchemesAsPrivileged([{ scheme: 'babi', privileges: { standard: true, secure: true, supportFetchAPI: true } }]);

let win = null;
const memo = () => path.join(app.getPath('userData'), 'fenetre.json');
const lire = () => { try { return JSON.parse(fs.readFileSync(memo(), 'utf8')); } catch { return { plein: true }; } };
const ecrire = () => { try { fs.writeFileSync(memo(), JSON.stringify({ plein: win.isFullScreen() })); } catch { /* sans gravité */ } };
const basculer = () => { if (win) win.setFullScreen(!win.isFullScreen()); };

const servir = async req => {
  const u = new URL(req.url), f = path.normalize(path.join(JEU, decodeURIComponent(u.pathname === '/' ? '/index.html' : u.pathname)));
  if (u.host !== 'jeu' || !f.startsWith(JEU + path.sep)) return new Response('', { status: 403 });
  try { return new Response(await fs.promises.readFile(f), { headers: { 'content-type': TYPES[path.extname(f).slice(1)] || 'application/octet-stream', 'content-security-policy': CSP } }); }
  catch { return new Response('', { status: 404 }); }
};

const ouvrir = () => {
  const { width, height } = screen.getPrimaryDisplay().workAreaSize;
  win = new BrowserWindow({
    width: Math.min(1440, width), height: Math.min(900, height), minWidth: 800, minHeight: 500, title: 'Babi Libre', backgroundColor: '#120a22', show: false,
    fullscreen: lire().plein, fullscreenable: true, autoHideMenuBar: true,
    webPreferences: { preload: path.join(__dirname, 'preload.js'), contextIsolation: true, sandbox: true, nodeIntegration: false, backgroundThrottling: true, spellcheck: false, devTools: !app.isPackaged },
  });
  win.once('ready-to-show', () => { win.show(); win.focus(); });
  win.on('enter-full-screen', ecrire); win.on('leave-full-screen', ecrire); win.on('closed', () => { win = null; });
  const w = win.webContents;
  w.setWindowOpenHandler(({ url }) => { const h = hote(url); if (h.protocol === 'https:' && /^(www\.)?(youtube\.com|youtu\.be)$/.test(h.hostname)) shell.openExternal(url); return { action: 'deny' }; }); w.on('will-navigate', (e, u) => { if (!u.startsWith(ORIGINE)) e.preventDefault(); });
  w.on('before-input-event', (e, i) => { if (i.type === 'keyDown' && !i.isAutoRepeat && i.key === 'F11') { e.preventDefault(); basculer(); } });
  win.loadURL(ORIGINE + '/index.html');
};

if (!app.requestSingleInstanceLock()) app.quit();
else {
  app.on('second-instance', () => { if (win) { if (win.isMinimized()) win.restore(); win.focus(); } });
  app.on('window-all-closed', () => app.quit());
  app.whenReady().then(() => {
    protocol.handle('babi', servir); session.defaultSession.setSpellCheckerDictionaryDownloadURL('babi://jeu/aucun/'); session.defaultSession.setSpellCheckerEnabled(false); if (!MAC) session.defaultSession.setSpellCheckerLanguages([]);
    session.defaultSession.webRequest.onBeforeRequest({ urls: ['http://*/*', 'https://*/*', 'ws://*/*', 'wss://*/*'] }, (d, cb) => cb({ cancel: d.resourceType === 'mainFrame' || !permis(d.url) }));
    /* YouTube demande qu’une application de bureau se présente par son identifiant */
    session.defaultSession.webRequest.onBeforeSendHeaders({ urls: ['https://www.youtube-nocookie.com/embed/*'] }, (d, cb) => cb({ requestHeaders: { ...d.requestHeaders, Referer: 'https://ci.babilibre.jeu/' } }));
    const ok = new Set(['pointerLock', 'fullscreen']);
    /* le micro ne s’ouvre que pour la page du jeu, et seulement le son */
    const jeu = u => String(u || '').startsWith(ORIGINE), son = d => d.mediaTypes ? d.mediaTypes.length > 0 && d.mediaTypes.every(t => t === 'audio') : d.mediaType === 'audio';
    session.defaultSession.setPermissionRequestHandler((_, p, cb, d) => cb(ok.has(p) || p === 'media' && jeu(d.requestingUrl) && son(d))); session.defaultSession.setPermissionCheckHandler((_, p, o, d) => ok.has(p) || p === 'media' && jeu(o) && son(d));
    const permis = e => jeu(e.senderFrame?.url); parole.branche(permis); ia.branche(permis); telephone.branche(permis, { JEU, TYPES, CSP: CSP_TEL });
    Menu.setApplicationMenu(MAC ? Menu.buildFromTemplate([
      { label: 'Babi Libre', submenu: [{ role: 'about', label: 'À propos de Babi Libre' }, { type: 'separator' }, { role: 'hide', label: 'Masquer Babi Libre' }, { type: 'separator' }, { role: 'quit', label: 'Quitter Babi Libre' }] },
      { label: 'Présentation', submenu: [{ label: 'Plein écran', accelerator: 'Ctrl+Command+F', click: basculer }, { role: 'minimize', label: 'Placer dans le Dock' }] },
    ]) : null);
    ipcMain.on('quitter', () => app.quit()); ipcMain.on('plein', basculer);
    ouvrir();
  });
}
