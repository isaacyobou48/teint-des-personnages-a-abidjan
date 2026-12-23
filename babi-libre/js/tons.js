/* Babi Libre — le ton d’une réplique : ce que le visage et les mains disent pendant que le personnage parle (missions, appels, rencontres) */
(() => {
const G = window.G, plat = s => ' '+String(s).toLowerCase().normalize('NFD').replace(/[\u0300-\u036f]/g, '').replace(/[’'`]/g, ' ').replace(/\s+/g, ' ')+' ';
/* [émotion, force, geste, motif] : le motif le plus lourd l’emporte */
const R = [
  ['joie', 1, 'main', /mon frere est rentre|on a reussi|on l a fait|on a gagne|champion|felicitations|bienvenue|akwaba|quelle joie|on fete|c est la fete|youpi|on est libre|vive /],
  ['joie', .85, 'rire', /\b(ha ha|haha|hahaha|hi hi)\b|laisse moi rire|tu me fais rire/],
  ['joie', .8, 'coeur', /merci|je t aime|tu m as manque|vous m avez manque|je suis (si |tres |trop )?(fier|fiere|content|contente|heureu)|ca fait plaisir|mon frere, |on est ensemble/],
  ['joie', .7, 'oui', /\b(bravo|parfait|super|excellent|magnifique|formidable|genial|enfin|voila)\b.*!|bien joue|beau travail|ma mere vous adore|le plus beau|je le savais|ca marche|c est bon !/],
  ['joie', .55, 'hausse', /comme un sac de riz|j ai connu des|meme le chat|meme les oiseaux|la carrosserie|plus fort que l avion|rouiller|ne se couche pas|perruque|pas a l heure d abidjan|mariage/],
  ['colere', 1, 'montre', /degage|menteur|sale voleur|comme un voleur|traitre|il nous a vendus|trahi|imbecile|idiot|espece de|je vais te|tu vas payer|vous allez payer|ils vont payer|personne ne les touche|ne me touche|la ferme|tais toi|tu mens|ordure|vengeance|il a brule|ils ont brule/],
  ['colere', .8, 'non', /(ne|n) [^.?!]{0,30}\bjamais\b[^?.]*!|ne m appelle plus|ne remettez plus|sors d ici|sortez|hors de question|tu m as menti|vous avez pris|je ne repars pas|rends|rendez|ca suffit|assez !|arrete ca|repete un peu|frappe moi|coupe ca/],
  ['peur', 1, 'tete', /au secours|a l aide|au voleur|ils arrivent !|ils sont la !|cours !|courez !|fuis|fuyez|couche toi|a terre|c est un piege !|commandant, c est un piege|feu partout|attention !|vite, vite|on nous suit|on va mourir|reponds, reponds|ils nous ont trouves|y a foye|y a drap/],
  ['inquiet', .9, 'pense', /j ai peur|c est dangereux|danger|prudent|mefie|mefiez|je n aime pas ca|un piege|c est risque|gros probleme|c est bien ca, le probleme|ou est il|ou est elle|disparu|enlev(e|ement)|reponds|il a appele la police|un flic|la moitie de la ville nous|inquiet|ils attaquent|d autres arrivent|vont le tuer|colle toi|depeche|vite !|presse toi|ca tourne mal|quoi qu il arrive|si je ne ressors/],
  ['inquiet', .5, 'pense', /la police|surveille|recherche|\brisque|marchandise|mauvaise direction/],
  ['triste', 1, 'tete', /est mort|sont morts|(sa|ta|ma|la) mort\b|deces|enterre|pleur|larme|je suis seul|toute seule|perdu mon|perdu ma|adieu|il ne reviendra|prison|malade|hopital|trois ans/],
  ['triste', .75, 'main', /pardon|desole|excuse moi|excusez|j aurais du|c est ma faute|la semaine a ete dure|je n ai pas pu|depuis ton depart|ton pere|mon pere|ne me demande pas|je regrette|la veille de son depart/],
  ['surprise', .95, 'hausse', /\?!|!\?|^ quoi \?|comment ca|pas possible|c est toi \?|incroyable|serieux \?|hein \?|c est lui !|laisse moi regarder|vous etiez la depuis|je reve|ah bon|tu plaisantes|ca alors|mais\.\.\./],
  ['agace', .8, 'hanches', /\bpfff*\b|encore toi|toujours en retard|tu m ecoutes|j attends que|ca commence|n importe quoi|arrete de|tu exageres|ne crie pas|combien de fois|on ne (va|vend|donne) pas|trop cher|tu te moques/],
  ['agace', .45, 'non', /^ non\b|^ pas question|je ne veux pas|je n ai pas le temps|c est non/]
];
const POIDS = { peur: 1.2, colere: 1.15, triste: 1.1, joie: 1, surprise: .95, inquiet: .9, agace: .85 };
/* t : la réplique → { e: émotion, k: force, g: geste, d: durée } */
G.ton = t => { const s = plat(t); let b = null, bp = 0; for (const [e, k, ge, m] of R) if (m.test(s)) { const p = k*POIDS[e]; if (p > bp) { bp = p; b = { e, k, g: ge }; } }
  const cri = (t.match(/!/g) || []).length, q = /\?\s*$/.test(t), sus = /…\s*$/.test(t); if (!b) b = cri > 1 ? { e: 'joie', k: .6, g: 'montre' } : cri ? { e: 'joie', k: .42, g: 'main' } : q ? { e: 'surprise', k: .32, g: 'hausse' } : sus ? { e: 'inquiet', k: .4, g: 'pense' } : { e: 'joie', k: .16, g: /^(oui|d accord|ok|bien sur)/.test(s.trim()) ? 'oui' : t.length > 46 ? 'main' : '' };
  else if (cri > 1) b.k = Math.min(1, b.k*1.15); return { ...b, d: 2.4+t.length*.062 }; };
/* pose le ton sur un personnage ; ceux qui écoutent réagissent plus doucement */
const ECOUTE = { joie: ['joie', .5], colere: ['inquiet', .5], peur: ['peur', .45], triste: ['triste', .5], surprise: ['surprise', .35], inquiet: ['inquiet', .4], agace: ['agace', .25] };
G.joueTon = (p, t, o = {}) => { if (!p) return; const n = G.ton(t); p.emo(n.e, n.k, n.d); if (n.g && !o.sansGeste) setTimeout(() => G.REN?.geste(p, n.g, Math.min(3.2, n.d*.6)), 140); if (o.ecoute) { const [e, k] = ECOUTE[n.e]; if (n.k > .3) setTimeout(() => o.ecoute.emo(e, k*n.k, n.d*.9), 420); } return n; };
})();
