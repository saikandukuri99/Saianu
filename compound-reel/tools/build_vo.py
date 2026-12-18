#!/usr/bin/env python3
"""Assemble the narration from the ElevenLabs takes into one timeline.

Each line is cut from its take at the quietest point between sentences, placed on the timeline with
a pause after it, and written out as:
  out/voice.wav         the narration alone (48 kHz stereo)
  timeline.js           line times, subtitles, keyword hit times, scene ids and a mouth (loudness) track
Usage: python3 tools/build_vo.py lines_long.py   (run from the project folder)
"""
import json, subprocess, sys, os, runpy
import numpy as np

SR = 48000
spec = runpy.run_path(sys.argv[1])
LINES, START, END_HOLD, OUT_JS = spec['LINES'], spec['START'], spec['END_HOLD'], spec['OUT_JS']
TARGET = spec.get('TARGET')
VO_DIR = spec.get('VO_DIR', 'vo')
EXTRA = spec.get('EXTRA', 0.0)
SPEED = spec.get('SPEED', 1.0)        # narration tempo (pitch-preserving)
GAP_SCALE = spec.get('GAP_SCALE', 1.0)  # shorten every pause by this factor
for L in LINES:  # take times -> times in the sped-up take
    L['a'] /= SPEED; L['b'] /= SPEED
    if L.get('subs'): L['subs'] = [[ct / SPEED, tx] for ct, tx in L['subs']]
    if L.get('kw'): L['kw'] = {k: v / SPEED for k, v in L['kw'].items()}
    if 'gap' in L: L['gap'] *= GAP_SCALE
spec['GAP'] *= GAP_SCALE
for L in LINES[:-1]: L['gap'] = L.get('gap', spec['GAP']) + EXTRA

def load(name):
    r = subprocess.run(['ffmpeg', '-v', 'error', '-i', os.path.join(VO_DIR, name + '.mp3'), '-af', f'atempo={SPEED}', '-f', 'f32le', '-ac', '1', '-ar', str(SR), '-'],
                       capture_output=True, check=True)
    return np.frombuffer(r.stdout, dtype=np.float32).copy()

clips = {}
for L in LINES:
    if L['clip'] not in clips: clips[L['clip']] = load(L['clip'])

def rms_min(x, a, b):
    """time (s) of the quietest 10 ms window between a and b"""
    a, b = max(0, int(a * SR)), min(len(x), int(b * SR))
    if b - a < 480: return (a + b) / 2 / SR
    w = 480
    e = np.convolve(x[a:b] ** 2, np.ones(w) / w, mode='same')
    return (a + int(np.argmin(e))) / SR

# cut points: between consecutive lines of the same clip, at the quietest point of the gap
for i, L in enumerate(LINES):
    x = clips[L['clip']]
    prev = LINES[i - 1] if i > 0 and LINES[i - 1]['clip'] == L['clip'] else None
    nxt = LINES[i + 1] if i + 1 < len(LINES) and LINES[i + 1]['clip'] == L['clip'] else None
    if prev is None: L['cin'] = max(0.0, L['a'] - 0.06)
    else: L['cin'] = prev['cout']
    if nxt is None: L['cout'] = len(x) / SR
    else: L['cout'] = rms_min(x, L['b'] - 0.04, max(nxt['a'] + 0.04, L['b'] + 0.08))

total_vo = sum(L['cout'] - L['cin'] + L.get('gap', spec['GAP']) for L in LINES)
end_hold = END_HOLD
if TARGET: end_hold = max(END_HOLD, TARGET - START - total_vo)
DUR = START + total_vo + end_hold
N = int(np.ceil(DUR * SR))
voice = np.zeros(N, dtype=np.float32)

out_lines, subs, kw = [], [], {}
t = START
F = int(0.006 * SR)
for L in LINES:
    x = clips[L['clip']]
    seg = x[int(L['cin'] * SR):int(L['cout'] * SR)].copy()
    ramp = np.linspace(0, 1, F, dtype=np.float32)
    seg[:F] *= ramp; seg[-F:] *= ramp[::-1]
    o = int(t * SR); voice[o:o + len(seg)] += seg
    off = t - L['cin']  # clip time -> film time
    rec = {'id': L['id'], 'scene': L['scene'], 't0': round(t, 3), 't1': round(t + len(seg) / SR, 3),
           'speak0': round(L['a'] + off, 3), 'speak1': round(L['b'] + off, 3)}
    out_lines.append(rec)
    parts = L.get('subs') or [[L['a'], L['text']]]
    for j, (ct, text) in enumerate(parts):
        s0 = ct + off
        s1 = (parts[j + 1][0] + off) if j + 1 < len(parts) else L['b'] + off + 0.25
        subs.append({'t': round(s0 - 0.05, 3), 'end': round(s1 - 0.02, 3), 'text': text})
    for k, ct in (L.get('kw') or {}).items(): kw[k] = round(ct + off, 3)
    t += len(seg) / SR + L.get('gap', spec['GAP'])

# mouth track: voice loudness per frame (30 fps), 0..1
FPS = 30
hop = SR // FPS
nfr = int(DUR * FPS) + 1
env = np.zeros(nfr)
for i in range(nfr):
    s = voice[i * hop:(i + 1) * hop]
    env[i] = np.sqrt(np.mean(s ** 2)) if len(s) else 0
env = np.clip(env / (np.percentile(env[env > 0.002], 90) if (env > 0.002).any() else 1), 0, 1)
mouth = ''.join(chr(48 + int(round(v * 9))) for v in env)  # one digit per frame

os.makedirs('out', exist_ok=True)
st = np.stack([voice, voice], 1).astype('<f4')
import wave, struct
def write_f32(path, a):
    data = a.tobytes()
    with open(path, 'wb') as f:
        f.write(b'RIFF' + struct.pack('<I', 36 + len(data)) + b'WAVE')
        f.write(b'fmt ' + struct.pack('<IHHIIHH', 16, 3, 2, SR, SR * 8, 8, 32))
        f.write(b'data' + struct.pack('<I', len(data)) + data)
write_f32('out/voice.wav', st)

js = '(function(){const TL=' + json.dumps({'DUR': round(DUR, 3), 'lines': out_lines, 'subs': subs, 'kw': kw, 'mouth': mouth}, ensure_ascii=False) + \
     ';if(typeof module!=="undefined")module.exports=TL;else globalThis.TL=TL;})();\n'
open(OUT_JS, 'w').write(js)
print(f'voice {total_vo:.1f}s placed, film {DUR:.2f}s ({len(out_lines)} lines, {len(subs)} subtitles, end hold {end_hold:.1f}s)')
for r in out_lines: print(f"  {r['id']:>4} {r['scene']:<12} {r['t0']:7.2f} - {r['t1']:7.2f}")
