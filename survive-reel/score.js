// THE SCORE: one source of truth for picture and sound.
// The narration timeline (timeline.js, built by tools/build_vo.py from the ElevenLabs takes) fixes every time;
// scenes, keyword hits and music sections are derived from it here, and both film.js and song.js read them.
(function () {
  const node = typeof require !== 'undefined';
  const U = node ? require('./engine/util') : globalThis.U;
  const MU = node ? require('./engine/music') : globalThis.MUSIC;
  const TL = node ? require('./timeline') : globalThis.TL;
  const { m, makeClock, makeChords } = MU;

  const FPS = 30;
  const FORMAT = U.pickFormat('9:16');
  const [W, H] = U.formatSize(FORMAT);
  const SAFE = U.safeArea(W, H);
  const WIDE = W / H > 1.2;
  const DURATION = TL.DUR;
  const LEAD = 0.2; // a scene appears just before its first word

  // chapter cards fill the long pauses after these scenes
  const CHAPTERS = {
    minds: { id: 'chapter', tag: 'పార్ట్ 1', text: 'ధైర్యం vs జాగ్రత్త', icon: '⚖️' },
    humble: { id: 'chapter', tag: 'పార్ట్ 2', text: 'సర్వైవల్ ఫస్ట్', icon: '🛡️' },
    stayin: { id: 'chapter', tag: 'పార్ట్ 3', text: 'సేఫ్టీ మార్జిన్', icon: '🌉' },
    float: { id: 'chapter', tag: 'ముగింపు', text: 'ప్రతిరోజూ జాగ్రత్త', icon: '💡' },
  };
  const SCENE_OPTS = { sub: { id: 'subscribe' } };

  const SCENES = [];
  for (const ln of TL.lines) {
    const last = SCENES[SCENES.length - 1];
    if (last && last.key === ln.scene) { last.lastLine = ln; continue; }
    const o = SCENE_OPTS[ln.scene] || {};
    SCENES.push(Object.assign({ key: ln.scene, id: ln.scene, t0: SCENES.length ? ln.t0 - LEAD : 0, firstLine: ln, lastLine: ln }, o));
  }
  // insert chapter cards
  for (let i = SCENES.length - 1; i >= 0; i--) {
    const ch = CHAPTERS[SCENES[i].key];
    if (ch && SCENES[i + 1] && SCENES[i + 1].t0 - SCENES[i].lastLine.t1 > 2.0) SCENES.splice(i + 1, 0, Object.assign({ key: 'ch_' + SCENES[i].key, t0: SCENES[i].lastLine.t1 + 0.6 }, ch));
  }
  SCENES.forEach((s, i) => { s.t1 = i + 1 < SCENES.length ? SCENES[i + 1].t0 : DURATION; });

  // music: 84 BPM, gentle and hopeful; quieter in the storm and the calm closing
  const clock = makeClock({ bpm: 84, offset: 0 });
  const { T, BEAT } = clock;
  const BARS = Math.ceil(DURATION / clock.BAR) + 1;
  const prog = ['C', 'G', 'Am', 'F'];
  const { chords, chordAt } = makeChords(clock, {
    C: { notes: ['E3', 'G3', 'C4'], bass: 'C2' }, G: { notes: ['D3', 'G3', 'B3'], bass: 'G1' },
    Am: { notes: ['E3', 'A3', 'C4'], bass: 'A1' }, F: { notes: ['F3', 'A3', 'C4'], bass: 'F1' },
  }, Array.from({ length: BARS }, (_, b) => [b, 0, 4, prog[b % 4]]));
  const sceneAt = (t) => SCENES.find((s) => t >= s.t0 && t < s.t1) || SCENES[SCENES.length - 1];
  const SAD = new Set(['fall', 'ego']);
  const markers = {};
  for (const [k, v] of Object.entries(TL.kw)) markers[k] = v;
  SCENES.forEach((s, i) => { markers['s' + i + '_' + s.key] = s.t0; });

  const SCORE = { FPS, FORMAT, W, H, SAFE, WIDE, DURATION, TL, SCENES, sceneAt, SAD, clock, T, BEAT, m, chords, chordAt, markers, S: { all: [0, DURATION] } };
  if (node) module.exports = SCORE; else globalThis.SCORE = SCORE;
})();
