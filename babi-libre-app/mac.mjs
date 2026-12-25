/* application Mac : node mac.mjs app zips sortie arch icone versionElectron version */
import { packager } from '@electron/packager';
const [, , dir, electronZipDir, out, arch, icon, electronVersion, appVersion] = process.argv;
await packager({ dir, electronZipDir, out, arch, icon, electronVersion, tmpdir: out+'-tmp', appVersion, buildVersion: appVersion, platform: 'darwin', name: 'Babi Libre', appBundleId: 'ci.babilibre.jeu', appCategoryType: 'public.app-category.action-games', appCopyright: '© 2026 Isaac Yobou', asar: true, prune: false, overwrite: true, quiet: true,
  extendInfo: { CFBundleDevelopmentRegion: 'fr', LSSupportsGameMode: true, GCSupportsControllerUserInteraction: true, NSMicrophoneUsageDescription: 'Pour parler aux habitants avec votre voix. Rien n’est enregistré ni envoyé.' } });
console.log('application', arch);
