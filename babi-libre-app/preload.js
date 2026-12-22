/* Le jeu ne reçoit que deux commandes : quitter et plein écran */
const { contextBridge, ipcRenderer } = require('electron');
contextBridge.exposeInMainWorld('babiApp', { quitter: () => ipcRenderer.send('quitter'), plein: () => ipcRenderer.send('plein') });
