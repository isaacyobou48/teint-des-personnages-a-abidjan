/* Babi Libre — moteur de parole : tourne à part du jeu, sans connexion. Rôle « voix » : fait parler les habitants ; rôle « oreille » : comprend le micro. */
const path = require('path'), role = process.argv[2], M = path.join(__dirname, 'modeles'), P = process.parentPort;
const s = require('sherpa-onnx-node'), f = (d, n) => path.join(M, d, n);
let V = null, O = null; const n = Math.max(1, Math.min(3, Math.floor(require('os').cpus().length/2)));
if (role === 'voix') { const v = x => f('voix', x); V = new s.OfflineTts({ model: { supertonic: { durationPredictor: v('duration_predictor.int8.onnx'), textEncoder: v('text_encoder.int8.onnx'), vectorEstimator: v('vector_estimator.int8.onnx'), vocoder: v('vocoder.int8.onnx'), ttsJson: v('tts.json'), unicodeIndexer: v('unicode_indexer.bin'), voiceStyle: v('voix30.bin') }, numThreads: n, provider: 'cpu' } }); }
else { const o = x => f('oreille', x); O = new s.OnlineRecognizer({ featConfig: { sampleRate: 16000, featureDim: 80 }, modelConfig: { transducer: { encoder: o('encoder.onnx'), decoder: o('decoder.onnx'), joiner: o('joiner.onnx') }, tokens: o('tokens.txt'), numThreads: n, provider: 'cpu', debug: 0 }, decodingMethod: 'modified_beam_search', maxActivePaths: 4 }); }
P.on('message', ({ data: m }) => { let r = {}; try {
  if (V && m.t) { const a = V.generate({ text: m.t, enableExternalBuffer: false, generationConfig: { sid: m.v, speed: m.s, numSteps: 5, extra: { lang: 'fr' } } }); r = { e: a.samples, f: a.sampleRate }; }
  /* un enregistrement trop court ferait échouer la reconnaissance */
  else if (O && m.pcm?.length > 6400) { const k = O.createStream(); k.acceptWaveform({ sampleRate: 16000, samples: m.pcm }); k.acceptWaveform({ sampleRate: 16000, samples: new Float32Array(16000) }); k.inputFinished(); while (O.isReady(k)) O.decode(k); r = { t: O.getResult(k).text }; } } catch (e) { r = { err: String(e).slice(0, 200) }; } P.postMessage({ n: m.n, ...r }); });
P.postMessage({ pret: 1 });
