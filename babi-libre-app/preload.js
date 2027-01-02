/* Ce que le jeu peut demander à l’application : quitter, plein écran, faire parler, écouter le micro, converser en ligne, prêter le jeu à un téléphone. Il ne voit jamais la clé enregistrée. */
const { contextBridge, ipcRenderer: i } = require('electron'), v = (n, x) => i.invoke(n, x);
contextBridge.exposeInMainWorld('babiApp', { quitter: () => i.send('quitter'), plein: () => i.send('plein'),
  parole: { etat: () => v('parole:etat'), prepare: () => v('parole:prepare'), dire: x => v('parole:dire', x), coupe: () => v('parole:coupe'), ecoute: pcm => v('parole:ecoute', pcm).then(r => r.t || ''), micro: () => v('parole:micro') },
  telephone: { ouvre: () => v('tel:ouvre'), ferme: () => v('tel:ferme'), etat: () => v('tel:etat') },
  ia: { etat: () => v('ia:etat'), regle: x => v('ia:regle', x), parle: x => v('ia:parle', x), teste: () => v('ia:teste') } });
