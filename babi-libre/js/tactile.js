/* Babi Libre — commandes tactiles : manche flottant à gauche, caméra du doigt à droite, boutons qui changent selon la situation.
   Chaque bouton envoie la vraie touche du clavier : rien n’existe ici que le clavier ne sache déjà faire. */
(() => {
const G = window.G, g = G.game, U = G.UI, I = G.in, $ = s => document.querySelector(s), hyp = Math.hypot, cl = (x, a, b) => Math.max(a, Math.min(b, x));
if (g.opt.tac === undefined) g.opt.tac = 'auto'; if (g.opt.tacs === undefined) g.opt.tacs = 1; if (g.opt.tact === undefined) g.opt.tact = 1;
const TA = G.TACTILE = { on: 0, ctx: '', bas: {} };

/* ================= envoyer une touche ================= */
const CLE = { Escape: 'Escape', Space: ' ', Enter: 'Enter', Tab: 'Tab', ArrowLeft: 'ArrowLeft', ArrowRight: 'ArrowRight', ArrowDown: 'ArrowDown', ArrowUp: 'ArrowUp' };
const envoie = (code, bas) => { if (bas) TA.bas[code] = 1; else { if (!TA.bas[code]) return; delete TA.bas[code]; } document.body.dispatchEvent(new KeyboardEvent(bas ? 'keydown' : 'keyup', { code, key: CLE[code] || code.slice(-1).toLowerCase(), bubbles: true, cancelable: true })); };
const coup = code => { envoie(code, 1); setTimeout(() => envoie(code, 0), 60); };
const leve = () => { for (const c of Object.keys(TA.bas)) envoie(c, 0); };
const vibre = ms => { if (g.opt.vib) try { navigator.vibrate?.(ms); } catch (e) {} };
TA.envoie = envoie; TA.coup = coup;

/* ================= dessin des boutons ================= */
const IC = {
  poing: '<path d="M5 12V8.500a1.700 1.700 0 0 1 3.400 0V7a1.700 1.700 0 0 1 3.400 0 1.700 1.700 0 0 1 3.400.300 1.700 1.700 0 0 1 3.300.700V14a6 6 0 0 1-6 6h-1.500A6 6 0 0 1 5 14zM8.400 8.500V12M11.800 7.500V12M15.200 7.500V12"/>',
  pied: '<path d="M8 3v8.500L4.500 16c-.8 1.200 0 2.700 1.500 2.700h12.500c1 0 1.500-.8 1.300-1.700-.4-1.800-1.600-2.800-3.300-3.200L13.500 13V3M8 7h5.500M6 21h13"/>',
  saut: '<path d="M12 19V5M6 11l6-6 6 6M6 21.500h12"/>', cours: '<circle cx="15" cy="4.500" r="1.900"/><path d="M7 9l4-2.500 3 1.500-2.500 5 3.500 2.500-1 5.500M11.500 13L9.500 17 5 18M14 8l2 3 3.500.5"/>',
  garde: '<path d="M12 2.500l8 3v6c0 5-3.500 8.300-8 10-4.500-1.700-8-5-8-10v-6z"/>', vise: '<circle cx="12" cy="12" r="6.500"/><path d="M12 2v6M12 16v6M2 12h6M16 12h6"/>',
  tir: '<path d="M12 2.500c2 2.300 3 4.700 3 7.500v6H9v-6c0-2.800 1-5.200 3-7.500zM9 19h6M9 21.500h6"/>', charge: '<path d="M19.500 12a7.500 7.500 0 1 1-2.300-5.400M19.500 3v4.500H15"/>',
  roue: '<circle cx="12" cy="12" r="9"/><circle cx="12" cy="12" r="3"/><path d="M12 3v6M4.300 16.500l5.100-3M19.700 16.500l-5.100-3"/>',
  gaz: '<path d="M8 2.500h8l1.500 17a2 2 0 0 1-2 2h-7a2 2 0 0 1-2-2zM8.500 8h7M8.200 12h7.600M7.800 16h8.400"/>', frein: '<path d="M4 7h16v9H4zM8 7v9M12 7v9M16 7v9M12 16v5"/>',
  main: '<circle cx="12" cy="12" r="7"/><path d="M12 8v5M12 15.800v.4M3.500 6a10 10 0 0 0 0 12M20.500 6a10 10 0 0 1 0 12"/>', turbo: '<path d="M13.500 2L5 13.500h5.500L9.500 22 19 9.800h-6z"/>',
  auto: '<path d="M3 17v-5l2.200-5.500A2 2 0 0 1 7 5.200h10a2 2 0 0 1 1.800 1.300L21 12v5zM4 11.500h16M5 17v2M19 17v2"/><circle cx="7" cy="14.300" r="1"/><circle cx="17" cy="14.300" r="1"/>',
  sort: '<path d="M13 4H4.500v16H13M9.500 12H21M17.500 8.200l3.800 3.800-3.800 3.800"/>', klaxon: '<path d="M3 9.500h4L14 5v14l-7-4.500H3zM17 9a4 4 0 0 1 0 6M19.500 6.500a8 8 0 0 1 0 11"/>', radio: '<path d="M9 18V5l11-2v13"/><circle cx="6.500" cy="18" r="2.500"/><circle cx="17.500" cy="16" r="2.500"/>',
  vue: '<path d="M3 7.500h12v10H3zM15 11l6-3.500v10L15 14"/>', soin: '<path d="M9.500 4h5v5.500H20v5h-5.500V20h-5v-5.500H4v-5h5.500z"/>', danse: '<circle cx="12" cy="4" r="2"/><path d="M5 6l4 3h6l4-4M9 9l.5 5-3 7M15 9l-.5 5 4 3-1 4"/>',
  duo: '<circle cx="8" cy="8" r="3"/><circle cx="16.500" cy="9" r="2.500"/><path d="M2.500 19a5.500 5.500 0 0 1 11 0M13.500 15.500A4.500 4.500 0 0 1 21.500 19"/>', agir: '<path d="M7 12V6a1.600 1.600 0 0 1 3.200 0V4a1.600 1.600 0 0 1 3.200 0v2a1.600 1.600 0 0 1 3.200 0v7c0 4.500-2.300 8-6 8-3 0-4.500-1.800-6.300-5.300L3 12.500c.9-1.300 2.500-1 3.300 0zM10.200 6v5M13.400 6v5"/>',
  pause: '<path d="M8 5v14M16 5v14"/>', carte: '<path d="M3 6.200l6-2.200 6 2.200 6-2.200v13.800l-6 2.200-6-2.200-6 2.200zM9 4v13.800M15 6.200V20"/>', tel: '<path d="M7 2.500h10v19H7zM10.500 18.700h3"/>', plus: '<circle cx="5" cy="12" r="1.600"/><circle cx="12" cy="12" r="1.600"/><circle cx="19" cy="12" r="1.600"/>',
  gauche: '<path d="M15 5l-7 7 7 7"/>', droite: '<path d="M9 5l7 7-7 7"/>', milieu: '<path d="M5 9l7 7 7-7"/>', cible: '<path d="M20.400 9.200A9.200 9.200 0 1 1 15.600 3.500M8 11.300l3.600 3.500L21 5.200"/>', bulle: '<path d="M4 4.500h16v11h-9L6.500 20v-4.500H4z"/>', garage: '<path d="M3 20.500V9.500L12 4l9 5.500v11M6.500 20.500v-8h11v8M6.500 15.200h11"/>', photo: '<path d="M3 7.500h4.500L9 5h6l1.500 2.500H21V19H3z"/><circle cx="12" cy="13" r="3.600"/>', moins: '<path d="M5 12h14"/>', zoom: '<path d="M12 5v14M5 12h14"/>', croix: '<path d="M6 6l12 12M18 6L6 18"/>', suite: '<path d="M5 5l7 7-7 7M13 5l7 7-7 7"/>' };
/* [icône, nom, touche, genre, droite, bas, taille] — genre : t appui, m maintenu, b bascule ; place en unités --u depuis le coin bas droit */
const B = {
  pied: [['poing', 'Frapper', 'KeyJ', 't', 5, 7, 20], ['pied', 'Pied', 'KeyK', 't', 28, 4, 15], ['saut', 'Sauter', 'Space', 't', 25.500, 22, 15], ['cours', 'Courir', 'ShiftLeft', 'b', 6, 31, 15], ['garde', 'Garde', 'KeyL', 'm', 45, 4, 12.500], ['roue', 'Armes', 'Tab', 'r', 23, 40, 12.500]],
  arme: [['poing', 'Frapper', 'KeyJ', 't', 5, 7, 20], ['pied', 'Pied', 'KeyK', 't', 28, 4, 15], ['saut', 'Sauter', 'Space', 't', 25.500, 22, 15], ['cours', 'Courir', 'ShiftLeft', 'b', 6, 31, 15], ['garde', 'Garde', 'KeyL', 'm', 45, 4, 12.500], ['roue', 'Armes', 'Tab', 'r', 23, 40, 12.500]],
  feu: [['tir', 'Tirer', 'KeyJ', 'm', 5, 7, 20], ['vise', 'Viser', 'KeyL', 'b', 28, 6, 16], ['charge', 'Recharger', 'KeyR', 't', 26, 25, 13.500], ['cours', 'Courir', 'ShiftLeft', 'b', 6, 31, 15], ['saut', 'Sauter', 'Space', 't', 47, 4, 12.500], ['roue', 'Armes', 'Tab', 'r', 23, 41, 12.500]],
  por: [['poing', 'Lancer', 'KeyJ', 't', 5, 7, 20], ['agir', 'Poser', 'KeyE', 'm', 28, 6, 16], ['cours', 'Courir', 'ShiftLeft', 'b', 6, 31, 15]],
  ded: [['agir', 'Agir', 'KeyE', 'm', 5, 7, 20], ['soin', 'Soigner', 'KeyG', 't', 28, 5, 13.500], ['duo', 'Perso', 'KeyX', 't', 26, 21, 13.500]],
  veh: [['gaz', 'Avancer', 'KeyW', 'm', 5, 7, 19], ['frein', 'Freiner', 'KeyS', 'm', 27, 5, 16], ['main', 'Frein à main', 'Space', 'm', 26, 24, 13.500], ['turbo', 'Turbo', 'ShiftLeft', 'm', 7, 29, 15], ['klaxon', 'Klaxon', 'KeyH', 'm', 45.500, 4, 12.500], ['radio', 'Radio', 'KeyR', 't', 25, 41, 11.500], ['vue', 'Vue', 'KeyV', 't', 10, 47, 11.500]],
  vtc: [['agir', 'Parler', 'KeyE', 'm', 5, 7, 18], ['sort', 'S’arrêter', 'KeyF', 't', 26, 5, 15], ['radio', 'Radio', 'KeyR', 't', 25, 23, 12.500], ['vue', 'Vue', 'KeyV', 't', 8, 28, 12.500]],
  pas: [['agir', 'Arriver', 'KeyE', 'm', 5, 7, 18], ['radio', 'Radio', 'KeyR', 't', 26, 6, 12.500], ['vue', 'Vue', 'KeyV', 't', 8, 28, 12.500]],
  foot: [['agir', 'Valider', 'KeyE', 't', 5, 7, 20]], plonge: [['droite', 'Droite', 'ArrowRight', 'm', 5, 8, 16], ['milieu', 'Milieu', 'ArrowDown', 'm', 23.500, 8, 16], ['gauche', 'Gauche', 'ArrowLeft', 'm', 42, 8, 16]],
  photo: [['photo', 'Photo', 'KeyE', 't', 5, 9, 20], ['zoom', 'Zoom +', 'KeyW', 'm', 29, 19, 13.500], ['moins', 'Zoom −', 'KeyS', 'm', 29, 4, 13.500], ['croix', 'Ranger', 'Space', 't', 8, 32, 13.500]],
  rythme: [], cause: [], rien: []
};
const PLUS = [['soin', 'Se soigner', 'KeyG'], ['danse', 'Danser', 'KeyN'], ['vue', 'Vue', 'KeyV'], ['duo', 'Changer de personnage', 'KeyX'], ['bulle', 'BabiBuzz', 'KeyB'], ['cible', 'Missions', 'KeyT'], ['garage', 'Garage', 'KeyI'], ['klaxon', 'Klaxon', 'KeyH']];
const svg = k => `<svg viewBox="0 0 24 24" aria-hidden="true">${IC[k]}</svg>`;
const E = document.createElement('div'); E.id = 'tac'; E.hidden = true;
E.innerHTML = `<div class="zone" aria-hidden="true"></div><div class="manche" aria-hidden="true"><i></i></div><div class="bts"></div><button class="inv" data-k="KeyE" hidden><b>${svg('agir')}</b><span></span></button><div class="haut"><button data-k="KeyO" aria-label="Téléphone">${svg('tel')}<em hidden></em></button><button data-k="KeyM" aria-label="Carte">${svg('carte')}</button><button data-plus aria-label="Plus d’actions">${svg('plus')}</button><button data-k="KeyP" aria-label="Pause">${svg('pause')}</button></div><div class="plus" hidden>${PLUS.map(([i, t, k]) => `<button data-k="${k}">${svg(i)}<span>${t}</span></button>`).join('')}</div>`;
$('#hud').after(E); const Z = E.querySelector('.zone'), MA = E.querySelector('.manche'), MI = MA.firstChild, BT = E.querySelector('.bts'), INV = E.querySelector('.inv'), HA = E.querySelector('.haut'), PL = E.querySelector('.plus'), NB = HA.querySelector('em');
const S = document.createElement('div'); S.id = 'tacd'; S.hidden = true; S.innerHTML = `<button data-k="Escape">Passer ${svg('suite')}</button>`; document.body.append(S);
const PO = document.createElement('div'); PO.id = 'tourne'; PO.innerHTML = `<svg viewBox="0 0 24 24"><path d="M8 2.500h8a1 1 0 0 1 1 1v17a1 1 0 0 1-1 1H8a1 1 0 0 1-1-1v-17a1 1 0 0 1 1-1zM10.500 18.700h3"/></svg><p>Tourne ton téléphone à l’horizontale</p>`; document.body.append(PO);

/* ================= allumer, éteindre ================= */
const poche = () => !!G.poche, voulu = () => g.opt.tac === 1 || g.opt.tac === 'auto' && (poche() || TA.vu);
const lock0 = g.lock; g.lock = () => { if (!TA.on) lock0(); };
TA.regle = () => { const v = voulu() ? 1 : 0; if (v === TA.on) return; TA.on = v; document.body.classList.toggle('tac', !!v); if (v) { g.unlock(); G.PARLE && (G.PARLE.libre = 0); } else { leve(); E.hidden = S.hidden = true; } };
const son1 = () => { if (G.sons?.deverrouille?.()) removeEventListener('touchend', son1, true); }; addEventListener('touchend', son1, true);
/* un écran tactile sur un ordinateur : les boutons n’arrivent que si l’on touche vraiment l’écran pendant le jeu, et repartent au clavier */
addEventListener('touchstart', () => { if (!TA.vu) { TA.vu = 1; TA.regle(); } }, { capture: true, passive: true });
addEventListener('keydown', e => { if (e.isTrusted && TA.vu && !poche() && g.opt.tac === 'auto' && e.target.tagName !== 'INPUT') { TA.vu = 0; TA.regle(); } }, true);

/* ================= les doigts ================= */
const st = { id: null, x: 0, y: 0, mx: 0, my: 0, f: 0 }, ca = { id: null, x: 0, y: 0, lx: 0, ly: 0 }, doigts = new Map(); TA.st = st;
const rayon = () => cl(Math.min(innerWidth, innerHeight)*.135, 38, 74)*g.opt.tact;
const repos = () => { st.id = null; st.mx = st.my = st.f = 0; MA.classList.remove('on', 'vite'); MA.style.left = MA.style.top = ''; MI.style.transform = ''; };
const pousse = (x, y) => { const R = rayon(); let dx = x-st.x, dy = y-st.y, d = hyp(dx, dy); if (d > R*1.7) { const k = (d-R*1.7)/d; st.x += dx*k; st.y += dy*k; dx = x-st.x; dy = y-st.y; d = R*1.7; MA.style.left = st.x+'px'; MA.style.top = st.y+'px'; } const k = d > R ? R/d : 1; MI.style.transform = `translate(${dx*k}px,${dy*k}px)`; const m = cl((d/R-.14)/.72, 0, 1); st.mx = d ? dx/d*m : 0; st.my = d ? -dy/d*m : 0; st.f = d/R; };
const fini = id => { if (st.id === id) repos(); if (ca.id === id) ca.id = null; };
Z.addEventListener('pointerdown', e => { if (e.pointerType === 'mouse' && e.button) return; G.audio?.start(); I.pad = 0; if (!PL.hidden) { PL.hidden = true; return; } try { Z.setPointerCapture(e.pointerId); } catch (x) {} if (e.clientX < innerWidth*.42 && st.id === null && !E.classList.contains('sanstick')) { st.id = e.pointerId; const R = rayon(); st.x = Math.max(R*1.15, e.clientX); st.y = Math.min(innerHeight-R*1.15, e.clientY); MA.style.left = st.x+'px'; MA.style.top = st.y+'px'; MA.classList.add('on'); pousse(e.clientX, e.clientY); } else if (ca.id === null) { ca.id = e.pointerId; ca.x = e.clientX; ca.y = e.clientY; } });
Z.addEventListener('pointermove', e => { if (e.pointerId === st.id) pousse(e.clientX, e.clientY); else if (e.pointerId === ca.id) camera(e); });
const camera = e => { const k = .0058*g.opt.tacs*g.opt.sens*(G.ARM?.but ? .45 : 1); ca.lx += (e.clientX-ca.x)*k; ca.ly += (e.clientY-ca.y)*k*.8*(g.opt.inv ? -1 : 1); ca.x = e.clientX; ca.y = e.clientY; };
for (const n of ['pointerup', 'pointercancel', 'lostpointercapture']) Z.addEventListener(n, e => fini(e.pointerId));
/* pas de faux clics de souris, de loupe ni de défilement pendant le jeu */
for (const n of ['touchstart', 'touchmove', 'touchend']) E.addEventListener(n, e => { if (e.cancelable) e.preventDefault(); }, { passive: false });
for (const n of ['contextmenu', 'gesturestart', 'dblclick']) document.addEventListener(n, e => { if (TA.on && e.target.tagName !== 'INPUT') e.preventDefault(); }, { passive: false });
/* boutons : le doigt peut aussi glisser dessus pour tourner la caméra (viser en tirant) */
const bascule = {}; const presse = (b, e) => { const k = b.dataset.k, t = b.dataset.t || 't'; vibre(9); b.classList.add('bas'); if (b.hasAttribute('data-plus')) { PL.hidden = !PL.hidden; G.sfx.ui?.(); return; } if (b.closest('.plus')) { PL.hidden = true; coup(k); return; } if (t === 'r') { G.ROUE?.on ? G.ROUE.ferme(false) : G.ROUE?.ouvre(); return; } if (t === 'b') { bascule[k] = !bascule[k]; envoie(k, bascule[k] ? 1 : 0); b.classList.toggle('sur', !!bascule[k]); return; } envoie(k, 1); if (e) doigts.set(e.pointerId, { b, k, t, x: e.clientX, y: e.clientY }); };
E.addEventListener('pointerdown', e => { const b = e.target.closest('button'); if (!b) return; e.stopPropagation(); G.audio?.start(); I.pad = 0; try { b.setPointerCapture(e.pointerId); } catch (x) {} if (!b.closest('.plus') && !b.hasAttribute('data-plus')) PL.hidden = true; presse(b, e); if (!doigts.has(e.pointerId)) doigts.set(e.pointerId, { b, x: e.clientX, y: e.clientY }); });
E.addEventListener('pointermove', e => { const d = doigts.get(e.pointerId); if (!d || !/KeyJ|KeyL/.test(d.b.dataset.k)) return; if (ca.id === null && hyp(e.clientX-d.x, e.clientY-d.y) > 12) { ca.id = e.pointerId; ca.x = e.clientX; ca.y = e.clientY; } if (ca.id === e.pointerId) camera(e); });
const lache = e => { const d = doigts.get(e.pointerId); if (!d) return; doigts.delete(e.pointerId); d.b.classList.remove('bas'); fini(e.pointerId); if (d.k) setTimeout(() => envoie(d.k, 0), 45); };
for (const n of ['pointerup', 'pointercancel']) E.addEventListener(n, lache, true);
E.addEventListener('lostpointercapture', lache, true);
addEventListener('blur', () => { repos(); leve(); raz(); }); const raz = () => { for (const k in bascule) { if (bascule[k]) envoie(k, 0); bascule[k] = false; } BT.querySelectorAll('.sur').forEach(b => b.classList.remove('sur')); };

/* ================= ce que lit le jeu à chaque image ================= */
TA.lit = dt => { if (!TA.on) return; I.pad = 0; const c = g.player?.car && !g.passager;
  if (st.id !== null) { if (c) { I.st = cl(Math.sign(st.mx)*Math.pow(Math.abs(st.mx), 1.35), -1, 1); I.mx = st.mx; I.my = st.my; } else { I.mx = st.mx; I.my = st.my; st.v = st.f > 1.32 ? (st.v || 0)+dt : 0; if (st.v > .18) I.run = 1; } MA.classList.toggle('vite', !c && !!I.run); }
  /* courir reste allumé tant que l’on avance ; on s’arrête : il s’éteint */
  if (bascule.ShiftLeft && !c) { st.a = st.id === null ? (st.a || 0)+dt : 0; if (st.a > 1.2) { bascule.ShiftLeft = false; envoie('ShiftLeft', 0); BT.querySelector('[data-k="ShiftLeft"]')?.classList.remove('sur'); } }
  I.lx += ca.lx; I.ly += ca.ly; ca.lx = ca.ly = 0; };

/* ================= invitation : le grand bouton jaune ================= */
let inv = null; const prompt0 = U.prompt; U.prompt = (k, t) => { prompt0(k, t); inv = { k, t, i: g.time, n: 0 }; }; const hold0 = U.hold; U.hold = (l, k = 0) => { if (TA.on && l) l = dit(l); hold0(l, k); TA.tient = l && /jaune|Maintenir/.test(l) ? performance.now() : 0; };
/* les consignes parlent de boutons, pas de touches */
const dit = TA.dit = t => !TA.on || typeof t !== 'string' ? t : t.replace(/Maintenir E\s?:/g, 'Maintenir le bouton jaune :').replace(/\bE\s?:\s?bloquer/g, 'Valider : bloquer').replace(/\bE\s?:\s?doser/g, 'Valider : doser').replace(/plongez avec ← ↓ →/g, 'plongez avec les flèches').replace(/Les flèches ← ↓ → suivent le rythme/g, 'Touche les trois colonnes en rythme').replace(/Touches ← ↓ → en rythme !/g, 'Touche les colonnes en rythme !').replace(/← ↓ → en rythme( \(ou J K L\))?/g, 'touche les colonnes en rythme').replace(/\(touche H\)/g, '(bouton klaxon)').replace(/\s*\(touche [A-Z][^)]*\)/g, '').replace(/maintenez le clic droit pour viser, (clic gauche|cliquez) pour tirer(, R pour recharger, 1 à 6 pour changer)?/g, 'bouton Viser, puis Tirer').replace(/clic gauche pour frapper/g, 'bouton Frapper').replace(/,? touche G\b/g, ', menu ⋯ puis Se soigner').replace(/\(Maj : courir\)/g, '(pousse le manche à fond pour courir)').replace(/avec la molette/g, 'avec les boutons Zoom').replace(/Réessaie avec V/g, 'Réessaie avec Parler');
const toast0 = U.toast; U.toast = (t, k) => toast0(dit(t), k); const choix0 = U.choix; U.choix = o => choix0({ ...o, d: dit(o.d) }); const cons0 = U.consigne; U.consigne = (t, i, s) => cons0(dit(t), i, s);
for (const q of ['#consigne span', '#rythme p', '#obj p']) { const p = $(q); if (p) new MutationObserver(() => { if (!TA.on) return; const t = p.textContent, n = dit(t); if (n !== t) p.textContent = n; }).observe(p, { childList: true, characterData: true, subtree: true }); }

/* ================= que montrer ================= */
const vois = (e, v) => { if (e.hidden === v) e.hidden = !v; };
const ctx = () => { const p = g.player, m = G.MI.cur?.mode, ar = G.ARM?.en; if (m === 'rythme') return 'rythme'; if (m === 'foot') return g.cine && G.MI.cur.obj === 1 ? 'plonge' : 'foot'; if (!$('#viseur')?.hidden) return 'photo'; if (G.COURSE?.ouvert) return 'rien'; if (g.passager) return G.COURSE?.c ? 'vtc' : 'pas'; if (p.car) return 'veh'; if (G.PARLE?.c) return 'cause'; if (g.int) return g.fighters.some(f => !f.out && f.st !== 'idle') ? ar?.t === 'f' ? 'feu' : 'pied' : 'ded'; if (G.PHY?.por) return 'por'; return ar ? ar.t === 'f' ? 'feu' : 'arme' : 'pied'; };
const montre = c => { leve(); raz(); doigts.clear(); BT.innerHTML = B[c].map(([i, t, k, ge, r, b, s]) => `<button data-k="${k}" data-t="${ge}" style="--r:${r};--b:${b};--s:${s}" aria-label="${t}" class="k-${i}">${svg(i)}<span>${t}</span></button>`).join(''); };
let tv = 0; TA.maj = () => { if (!TA.on) return; const jeu = g.state === 'jeu' && !g.noHud, dial = !$('#dial').hidden || !$('#film').hidden, choix = U.enChoix?.(), c = jeu ? ctx() : 'rien', special = c === 'photo' || c === 'foot' || c === 'plonge';
  const vu = jeu && !dial && !choix && !G.ROUE?.on && (!g.busy || special) && !$('#trajet')?.classList.contains('on'); if (E.hidden === vu) { E.hidden = !vu; if (!vu) { repos(); ca.id = null; leve(); raz(); PL.hidden = true; } }
  vois(S, jeu && dial || g.state === 'jeu' && $('#ouv')?.hidden === false); if (!vu) return; if (c !== TA.ctx) { TA.ctx = E.dataset.ctx = c; montre(c); } E.classList.toggle('sanstick', /^(foot|plonge|rythme|pas|vtc|photo)$/.test(c)); E.classList.toggle('special', special || c === 'rythme');
  /* invitation en cours : un seul grand bouton, avec la bonne touche */
  const iv = inv && inv.k !== '·' && ++inv.n < 4 && !special && c !== 'cause'; const tenir = TA.tient && performance.now()-TA.tient < 260; vois(INV, !!(iv || tenir)); if (iv) { const k = 'Key'+inv.k; if (INV.dataset.k !== k && !INV.classList.contains('bas')) INV.dataset.k = k; INV.dataset.t = 'm'; const s = INV.lastChild; if (s.textContent !== inv.t) s.textContent = inv.t; const ic = inv.k === 'F' ? 'gaz' : 'agir'; if (INV.ic !== ic+inv.t) { INV.ic = ic+inv.t; INV.firstChild.innerHTML = ic === 'gaz' ? svg(/Descend|terre/.test(inv.t) ? 'sort' : 'auto') : svg('agir'); } } else if (tenir) { if (!INV.classList.contains('bas')) INV.dataset.k = 'KeyE'; INV.lastChild.textContent = ''; }
  INV.classList.toggle('inter', !!(iv && inv.k === '·'));
  if ((tv = (tv+1)%20) === 0) { const b = $('#tel b'), n = b && !b.hidden ? b.textContent : ''; if (NB.textContent !== n) NB.textContent = n; vois(NB, !!n && n !== '0'); const so = $('#tac .k-soin'); if (so) so.classList.toggle('vide', !(g.inv?.trousse > 0)); } };
const tick0 = g.tick; g.tick = dt => { tick0(dt); TA.maj(); };

/* ================= descendre de voiture, roue des armes, rythme ================= */
/* au volant, « Descendre » prend la place de l’invitation quand le véhicule est presque arrêté */
const sort = () => { const h = g.player; if (TA.on && h?.car && !g.passager && !g.busy && !g.lockCar && g.state === 'jeu' && (Math.abs(h.car.v) < 3.2) && !(inv && inv.n < 2)) inv = { k: 'F', t: 'Descendre', i: g.time, n: 0 }; };
const maj0 = TA.maj; TA.maj = () => { sort(); maj0(); };
/* la roue : on touche une arme, elle est en main ; on touche le centre ou le vide, rien ne change */
const RO = $('#roue'); if (RO) { RO.addEventListener('pointerdown', e => { if (!TA.on || !G.ROUE.on) return; e.preventDefault(); e.stopPropagation(); const r = e.target.closest('g[data-i]'); vibre(9); if (r) { coup('Digit'+(+r.dataset.i+1)); setTimeout(() => G.ROUE.ferme(true), 70); } else G.ROUE.ferme(false); }); for (const n of ['touchstart', 'mousedown']) RO.addEventListener(n, e => { if (TA.on) { if (e.cancelable) e.preventDefault(); e.stopPropagation(); } }, { passive: false }); }
const RY = $('#rythme'); RY?.querySelectorAll('.l').forEach((l, i) => l.addEventListener('pointerdown', e => { if (!TA.on) return; e.preventDefault(); vibre(9); coup(['ArrowLeft', 'ArrowDown', 'ArrowRight'][i]); }));
/* « Passer » pendant les dialogues et les plans */
S.addEventListener('pointerdown', e => { e.preventDefault(); e.stopPropagation(); vibre(9); coup('Escape'); }); for (const n of ['touchstart', 'mousedown', 'click']) S.addEventListener(n, e => { if (e.cancelable) e.preventDefault(); e.stopPropagation(); }, { passive: false });
/* toucher le téléphone de l’affichage, ou une notification, l’ouvre */
document.addEventListener('pointerdown', e => { if (TA.on && e.target.closest?.('#notif') && g.state === 'jeu' && !g.busy) { e.preventDefault(); coup('KeyO'); } });

/* ================= réglages ================= */
TA.reglage = (R, seg, rg) => R('Boutons à l’écran', 'Automatique : ils apparaissent sur téléphone et tablette', seg('tac', [['auto', 'Automatique'], [1, 'Toujours'], [0, 'Jamais']]))+(voulu() ? R('Vitesse de la caméra au doigt', '', rg('tacs', .4, 2.2, .1))+R('Taille des boutons', '', seg('tact', [[.85, 'Petits'], [1, 'Normaux'], [1.18, 'Grands']])) : '');
const AID = [['Pouce gauche', 'Marcher ; à fond : courir. Au volant : tourner'], ['Pouce droit, dans le vide', 'Tourner la caméra'], ['Grand bouton jaune', 'Parler, entrer, ramasser, monter, descendre ; maintenir s’il le demande'], ['Armes', 'Ouvre la roue : toucher une arme pour la prendre'], ['Viser', 'Un appui vise, un autre relâche ; glisser sur Tirer pour suivre la cible'], ['⋯ en haut', 'Se soigner, danser, changer de vue ou de personnage, missions, garage'], ['Pendant un dialogue', 'Toucher l’écran : suite ; « Passer » : tout sauter']];
TA.aide = () => `<div><h3>Écran tactile</h3><table>${AID.map(a => `<tr><td><b>${a[0]}</b></td><td>${a[1]}</td></tr>`).join('')}</table></div>`;
const taille = () => document.documentElement.style.setProperty('--tk', g.opt.tact); U.apresOpt = k => { if (k === 'tac') TA.regle(); if (k === 'tact') taille(); }; taille(); TA.regle(); /* ouvert dans le navigateur d’un téléphone : plein écran à l’horizontale dès le premier appui (l’iPhone ne le permet qu’une fois le jeu posé sur l’écran d’accueil) */
if (!window.babiPont && !window.babiApp) { let fait = 0; addEventListener('touchend', () => { if (fait || document.fullscreenElement || navigator.standalone || matchMedia('(display-mode: fullscreen), (display-mode: standalone)').matches) return; fait = 1; document.documentElement.requestFullscreen?.({ navigationUI: 'hide' }).then(() => screen.orientation?.lock?.('landscape')).catch(() => {}); }, { passive: true }); document.addEventListener('visibilitychange', () => { if (!document.hidden) fait = 0; }); }
{ const a = $('#castuce'); if (a) a.textContent = dit(a.textContent); }
})();
