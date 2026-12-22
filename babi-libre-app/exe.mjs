/* icône et informations de version de l’exécutable Windows : node exe.mjs entrée sortie icone.ico version */
import fs from 'fs'; import * as PE from 'pe-library'; import * as R from 'resedit';
const [, , e, s, ico, v] = process.argv, exe = PE.NtExecutable.from(fs.readFileSync(e), { ignoreCert: true }), res = PE.NtExecutableResource.from(exe);
const G = R.Resource.IconGroupEntry.fromEntries(res.entries), I = R.Data.IconFile.from(fs.readFileSync(ico)).icons.map(i => i.data);
for (const g of G) R.Resource.IconGroupEntry.replaceIconsForResource(res.entries, g.id, g.lang, I);
const V = R.Resource.VersionInfo.fromEntries(res.entries)[0], n = v.split('.').map(Number); V.setFileVersion(n[0], n[1], n[2], 0); V.setProductVersion(n[0], n[1], n[2], 0);
for (const l of V.getAllLanguagesForStringValues()) V.setStringValues(l, { ProductName: 'Babi Libre', FileDescription: 'Babi Libre', InternalName: 'Babi Libre', OriginalFilename: 'Babi Libre.exe', CompanyName: 'Isaac Yobou', LegalCopyright: '© 2026 Isaac Yobou', FileVersion: v, ProductVersion: v });
V.outputToResourceEntries(res.entries); res.outputResource(exe); fs.writeFileSync(s, Buffer.from(exe.generate())); console.log('icônes', G.length, 'version', v);
