// THE SOUNDTRACK: an original gentle bed (pads, marimba arpeggio, soft pulse) built from score.js,
// sound effects on the same scene and keyword times the picture uses, ducked under the narration.
//   node song.js   ->  out/music.wav (music + voice, the file mux uses)
const path = require('path');
const { SR, Bus, reverb, pingpong } = require('./engine/audio/dsp');
const I = require('./engine/audio/instruments');
const MIX = require('./engine/audio/mix');
const sc = require('./score');
const { DURATION, clock, BEAT, TL, SCENES } = sc;

const N = Math.ceil(DURATION * SR);
const bus = () => new Bus(N);
const pad = bus(), keys = bus(), drums = bus(), bass = bus(), fx = bus(), verb = bus(), dly = bus();
const voice = MIX.loadAudio(path.join(__dirname, 'out', 'voice.wav'), { length: DURATION });

const sceneAt = sc.sceneAt;
const CALM = new Set(['survival', 'storm', 'stayin', 'bridge', 'reserve', 'final']); // low-passed bed under 'survival first' and 'safety margin'
const calm = (t) => CALM.has(sceneAt(t).key);
const big = (t) => { const s = sceneAt(t).id; return s === 'episode' || s === 'chapter' || s === 'thanks' || s === 'subscribe'; };
const bars = Math.ceil(DURATION / clock.BAR);

// pads
for (const c of sc.chords) {
  if (c.t0 >= DURATION) continue;
  const d = Math.min(c.t1, DURATION) - c.t0;
  for (const n of c.notes) { const { L, R } = I.padNote(n, d, { cutoff: calm(c.t0) ? 520 : 1100, attack: 0.6, release: 1.4 }); pad.addStereo(L, R, c.t0, calm(c.t0) ? 0.06 : 0.08); }
}
// marimba / music-box arpeggio on 8ths (music box in the calm part)
const ARP = [0, 1, 2, 1, 2, 3, 2, 1];
clock.eachStep(0, bars, 8, (t, b, s) => {
  if (t > DURATION - 2) return;
  const c = sc.chordAt(t); if (!c) return;
  const notes = [...c.notes, c.notes[0] + 12];
  const midi = notes[ARP[s]] + 12;
  if (calm(t)) { if (s % 2 === 0) { const x = I.musicBox(midi + 12); keys.addMono(x, t, 0.07, 0.2); verb.addMono(x, t, 0.12); } return; }
  const x = I.marimba(midi, { thock: 0.1 });
  keys.addMono(x, t, s % 4 === 0 ? 0.2 : 0.13, (s % 2 ? 0.25 : -0.25));
  verb.addMono(x, t, 0.06); dly.addMono(x, t, 0.04);
});
// soft pulse: kick on 1 and 3, shaker on 8ths, bass on the root (not in the calm part, not in the opening bars)
const K = I.kick({ punch: 0.6, tail: 0.25 }), SH = [I.shaker(1, 15), I.shaker(1, 16)];
const kicks = [];
clock.eachStep(2, bars, 8, (t, b, s) => {
  if (t > DURATION - 3 || calm(t)) return;
  if (s === 0 || s === 4) { drums.addMono(K, t, big(t) ? 0.45 : 0.32); kicks.push(t); }
  if (s % 2 === 1) drums.addMono(SH[s % 4 === 1 ? 0 : 1], t, 0.07, 0.3);
  const c = sc.chordAt(t);
  if (c && (s === 0 || s === 3 || s === 6)) bass.addMono(I.bass(c.bass + 12, BEAT * 0.9, { sub: 0.7 }), t, 0.3);
});

// ---------- sound effects on the picture's events ----------
SCENES.forEach((s, i) => { if (i) fx.addMono(I.noiseSweep(0.5, 600, 3600, { q: 0.8, pink: true, seed: i }), s.t0 - 0.25, 0.09, i % 2 ? 0.3 : -0.3); });
const kw = TL.kw;
const popAt = (t, p = 1800, g = 0.18) => { if (t !== undefined) fx.addMono(I.pop(p, Math.round(t * 10)), t, g); };
['win', 'keep', 'risk', 'hope', 'courage', 'guess', 'push', 'humble', 'caution', 'fear', 'health', 'job', 'p100', 'margin', 'full', 'liquid', 'patience', 'once', 'stay', 'debt', 'onemistake', 'less', 'peak'].forEach((k, i) => popAt(kw[k], 1500 + (i % 4) * 300));
if (kw.check) fx.addMono(I.ting(91), kw.check, 0.12);
for (const k of ['lost', 'ego', 'slip', 'never', 'crash', 'hit', 'all', 'dont', 'flood']) if (kw[k] !== undefined) { fx.addMono(I.thud(70, 0.12), kw[k], 0.5); fx.addMono(I.subBoom(1.2), kw[k], 0.3); verb.addMono(I.thud(70, 0.12), kw[k], 0.2); }
for (const k of ['earnmind', 'keepmind', 'art', 'strength', 'survival', 'withstand', 'rise', 'save', 'daily']) if (kw[k] !== undefined) { fx.addMono(I.ting(91), kw[k], 0.14); fx.addMono(I.ting(96), kw[k] + 0.18, 0.1); verb.addMono(I.ting(91), kw[k], 0.12); }
for (const k of ['test', 'why', 'anytime']) if (kw[k] !== undefined) { const p = I.padNote(sc.m('A2'), 3, { cutoff: 500, attack: 0.4 }); fx.addStereo(p.L, p.R, kw[k] - 0.1, 0.12); fx.addMono(I.thud(55, 0.2), kw[k] + 0.1, 0.4); }
if (kw.sub !== undefined) { fx.addMono(I.tvClick(), kw.sub, 0.35); fx.addMono(I.ting(93), kw.sub + 0.25, 0.14); fx.addMono(I.ting(96), kw.sub + 0.45, 0.1); }
for (const k of ['enough', 'opposite']) if (kw[k] !== undefined) fx.addMono(I.noiseSweep(1.4, 300, 2400, { q: 0.7, pink: true, seed: 5 }), kw[k], 0.12);
for (const k of ['stay', 'rise']) if (kw[k] !== undefined) { fx.addMono(I.ting(84), kw[k], 0.1); }

// ---------- mix ----------
MIX.sidechain([pad, bass], kicks, { depth: 0.25 });
const music = { pad, keys, drums, bass, verb: reverb(verb, { room: 0.86, damp: 0.35 }), dly: pingpong(dly, BEAT * 0.75, 0.3, 3000) };
const GAIN = { pad: 2.2, keys: 0.9, drums: 0.5, bass: 0.6, verb: 1, dly: 1 };
const out = path.join(__dirname, 'out');
const bed = MIX.mixdown(music, GAIN);
MIX.duck([bed], voice, { depth: 0.62, release: 0.45, threshold: 0.03 });
const mix = MIX.mixdown({ bed, fx, voice }, { bed: 0.3, fx: 0.75, voice: 1.0 }, { stemDir: process.env.STEMS ? out : null });
MIX.highpass(mix, 30);
MIX.fadeOut(mix, DURATION - 2.5, DURATION);
const M = MIX.master(mix, 0.8, undefined, { lufs: parseFloat(process.env.LUFS || '-14') });
MIX.writeWav(path.join(out, 'music.wav'), mix);
console.log(`wrote out/music.wav (${DURATION.toFixed(2)}s, ${M.lufs.toFixed(1)} LUFS)`);
