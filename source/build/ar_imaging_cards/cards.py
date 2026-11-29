"""Places real medical images inside the MRI / X-RAY / CT / ECG cards of the Imaging history scene.
Card geometry per frame comes from track.json (1080p coordinates); drawing happens at the output scale."""
import json, os, numpy as np, cv2

SLOPE, HR = -0.215, 0.654
U0, U1, V0, V1 = 0.035, 0.965, 0.22, 0.955     # photo area inside the card (u along width, v along height)
ORDER = ['ECG', 'CT', 'XRAY', 'MRI']            # back to front
FILES = {'MRI': 'mri.png', 'XRAY': 'xray.png', 'CT': 'ct.png', 'ECG': 'ecg.png'}
CW, CH = 1240, int(round(1240 * (HR * (V1 - V0)) / (U1 - U0)))   # canvas matches the area's aspect


def _smooth(a, k):
    if k <= 1:
        return a
    p = k // 2
    ap = np.pad(a, p, mode='edge')
    return np.convolve(ap, np.ones(k) / k, mode='valid')


def _medfilt(a, k):
    p = k // 2
    ap = np.pad(a, p, mode='edge')
    return np.array([np.median(ap[i:i + k]) for i in range(len(a))])


FADE_IN_END, FADE_OUT_START = 2100, 2186


def load_params(track_path):
    d = json.load(open(track_path))['cards']
    fade = json.load(open(os.path.join(os.path.dirname(os.path.abspath(track_path)), 'fade.json')))
    params = {}
    for name, rows in d.items():
        fs = sorted(int(f) for f in rows)
        arr = np.array([rows[str(f)] for f in fs], float)   # x, y, w, match, edge
        x, y, w, mv, e = arr.T
        op = np.clip(_smooth(_medfilt(e, 7), 3), 0, 1)
        depth = op.copy()
        op[mv < 0.45] = 0
        if name == 'MRI':                    # MRI has left the frame by 2146; later matches are the X-RAY card
            op[np.array(fs) >= 2146] = 0
        op[op < 0.04] = 0
        op = np.minimum(1.0, op * 1.9)                # solid once the card is on screen
        # scene fade-in / fade-out: follow the scene's own crossfade
        fa = np.array([fade.get(str(f), 0.0) for f in fs])
        fsa = np.array(fs)
        i_in, i_out = fs.index(FADE_IN_END), fs.index(FADE_OUT_START)
        pre, post = fsa <= FADE_IN_END, fsa >= FADE_OUT_START
        op[pre] = fa[pre] * op[i_in]
        op[post] = np.clip(fa[post] / fa[i_out], 0, 1) * op[i_out]
        params[name] = {f: (xi, yi, wi, oi, di) for f, xi, yi, wi, oi, di in
                        zip(fs, _smooth(x, 3), _smooth(y, 3), _smooth(w, 9), op, depth)}
    return params


def _canvas(path, cover):
    im = cv2.imread(path, cv2.IMREAD_COLOR)
    c = np.full((CH, CW, 3), (13, 8, 5), np.uint8)            # very dark navy (BGR)
    h, w = im.shape[:2]
    s = max(CW / w, CH / h) if cover else min(CW / w, CH / h) * 0.96
    nw, nh = int(round(w * s)), int(round(h * s))
    r = cv2.resize(im, (nw, nh), interpolation=cv2.INTER_LANCZOS4 if s > 1 else cv2.INTER_AREA)
    x0, y0 = (CW - nw) // 2, (CH - nh) // 2
    sx0, sy0 = max(0, -x0), max(0, -y0)
    dx0, dy0 = max(0, x0), max(0, y0)
    ww, hh = min(nw - sx0, CW - dx0), min(nh - sy0, CH - dy0)
    c[dy0:dy0 + hh, dx0:dx0 + ww] = r[sy0:sy0 + hh, sx0:sx0 + ww]
    # recolour to the film's dark-blue theme: black -> deep navy, white -> light cyan-blue
    lum = cv2.cvtColor(c, cv2.COLOR_BGR2GRAY).astype(np.float32) / 255.0
    if path.endswith('ecg.png'):          # paper becomes navy, trace becomes bright
        lum = 1.0 - lum
        lum = np.clip((lum - 0.02) / 0.98, 0, 1)
    return _theme(lum)


THEME_STOPS = np.array([0.0, 0.30, 0.65, 1.0])
THEME_RGB = np.array([[5, 12, 30], [16, 46, 104], [62, 138, 214], [196, 230, 255]], np.float32)


def _theme(lum):
    out = np.empty(lum.shape + (3,), np.float32)
    for ch in range(3):
        out[..., ch] = np.interp(lum, THEME_STOPS, THEME_RGB[:, ch])
    return out


def _mask():
    m = np.zeros((CH, CW), np.uint8)
    r = 26
    cv2.rectangle(m, (r, 0), (CW - 1 - r, CH - 1), 255, -1)
    cv2.rectangle(m, (0, r), (CW - 1, CH - 1 - r), 255, -1)
    for cx, cy in ((r, r), (CW - 1 - r, r), (r, CH - 1 - r), (CW - 1 - r, CH - 1 - r)):
        cv2.circle(m, (cx, cy), r, 255, -1, lineType=cv2.LINE_AA)
    return m.astype(np.float32) / 255.0


class CardOverlay:
    def __init__(self, track_path, img_dir, scale):
        self.p = load_params(track_path)
        self.scale = scale
        self.can = {n: _canvas(os.path.join(img_dir, FILES[n]), cover=True) for n in FILES}
        self.mask = _mask()
        self.frames = set().union(*[set(f for f, v in d.items() if v[3] > 0) for d in self.p.values()])

    def apply(self, frame_idx, img):
        """img: float32 RGB HxWx3 at output scale; modified in place."""
        if frame_idx not in self.frames:
            return img
        H, W = img.shape[:2]
        k = self.scale
        for n in ORDER:
            v = self.p[n].get(frame_idx)
            if v is None or v[3] <= 0:
                continue
            x, y, w, op, depth = v
            x, y, w = x * k, y * k, w * k
            # card-local (u, v) -> image: P = TL + u*w*(1, SLOPE) + v*HR*w*(0, 1)
            o = np.array([x + U0 * w, y + U0 * w * SLOPE + V0 * HR * w])
            ex = np.array([(U1 - U0) * w, (U1 - U0) * w * SLOPE]) / CW
            ey = np.array([0.0, (V1 - V0) * HR * w]) / CH
            M = np.array([[ex[0], ey[0], o[0]], [ex[1], ey[1], o[1]]])
            corners = np.array([o, o + ex * CW, o + ey * CH, o + ex * CW + ey * CH])
            bx0, by0 = np.floor(corners.min(0)).astype(int) - 2
            bx1, by1 = np.ceil(corners.max(0)).astype(int) + 2
            bx0, by0, bx1, by1 = max(bx0, 0), max(by0, 0), min(bx1, W), min(by1, H)
            if bx1 <= bx0 or by1 <= by0:
                continue
            Mb = M.copy(); Mb[0, 2] -= bx0; Mb[1, 2] -= by0
            sz = (bx1 - bx0, by1 - by0)
            ph = cv2.warpAffine(self.can[n], Mb, sz, flags=cv2.INTER_LINEAR)
            a = op
            bright = 0.62 + 0.38 * min(1.0, depth)       # cards further back sit darker
            al = cv2.warpAffine(self.mask, Mb, sz, flags=cv2.INTER_LINEAR)[..., None] * a
            reg = img[by0:by1, bx0:bx1]
            reg *= (1 - al)
            reg += ph * (al * bright)
        return img
