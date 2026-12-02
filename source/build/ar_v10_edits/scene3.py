"""Scene 3 text edits (26.6 s - 44.4 s):
   - kicker 'SOLIX APPLICATION RETIREMENT' -> 'APPLICATION RETIREMENT' (moved to the left margin)
   - panel header: the 'SOLIX' line removed, 'APPLICATION RETIREMENT' kept
   - pill 'Retained' -> 'Retention'
Each edit is a delta between the fully visible element and its edited version, applied per frame
scaled by the element's current opacity and shifted by its current rise offset."""
import numpy as np
from PIL import Image, ImageDraw, ImageFont

F_START, F_END = 798, 1328
REF_FRAME = 1200
plate = np.load('plate_full.npy')


def _rowfill(P, x0, x1, y0, y1, xl, xr):
    """Replace P[y0:y1, x0:x1] by a per-row linear blend between columns xl and xr."""
    out = P.copy()
    L = np.median(P[y0:y1, xl - 2:xl + 1], 1)
    Rr = np.median(P[y0:y1, xr:xr + 3], 1)
    t = (np.arange(x0, x1) - xl) / float(xr - xl)
    out[y0:y1, x0:x1] = L[:, None, :] * (1 - t[None, :, None]) + Rr[:, None, :] * t[None, :, None]
    return out


def _text_alpha(txt, font, size, x, baseline, w, h, S=8):
    f = ImageFont.truetype(font, size * S)
    img = Image.new('L', (w * S, h * S))
    ImageDraw.Draw(img).text((x * S, baseline * S), txt, font=f, fill=255, anchor='ls')
    return np.asarray(img.resize((w, h), Image.LANCZOS), np.float32) / 255.0


class Scene3Edits:
    def __init__(self, ref):
        ref = ref.astype(np.float32)
        self.edits = []
        # pill: Retained -> Retention
        x0, y0, x1, y1 = 1500, 676, 1745, 750
        P = ref[y0:y1, x0:x1].copy()
        Q = _rowfill(P, 1566 - x0, 1714 - x0, 697 - y0, 730 - y0, 1565 - x0, 1715 - x0)
        a = _text_alpha('Retention', '/usr/share/fonts/opentype/inter/Inter-Bold.otf', 26.25, 1571 - x0, 722 - y0, x1 - x0, y1 - y0)
        col = np.array([128, 244, 215], np.float32)
        Q = Q * (1 - a[..., None]) + col * a[..., None]
        self.edits.append(self._mk('pill', (x0, y0, x1, y1), P, Q, rise=True, zoom=True))
        self.edits[-1].update(erase=(1566, 697, 1714, 730, 1565, 1716), text=a, color=col)
        # kicker: drop 'SOLIX ' and move the rest to x=97
        x0, y0, x1, y1 = 88, 806, 690, 850
        P = ref[y0:y1, x0:x1].copy()
        B = plate[y0:y1, x0:x1]
        D = P - B
        m = (np.abs(D).max(-1) > 10)
        import cv2
        m = cv2.dilate(m.astype(np.uint8), np.ones((5, 5), np.uint8)) > 0
        D = D * m[..., None]
        shift = 211 - 97
        Dn = np.zeros_like(D)
        Dn[:, :D.shape[1] - shift] = D[:, shift:]
        # keep only the part that came from 'APPLICATION RETIREMENT' (source x >= 205)
        src_cols = np.arange(D.shape[1]) + shift + x0
        Dn[:, src_cols < 205] = 0
        Q = B + Dn
        self.edits.append(self._mk('kicker', (x0, y0, x1, y1), P, Q, rise=True, zoom=True))
        self.edits[-1].update(static=True, rise_max=26)
        # panel header: remove 'SOLIX'
        x0, y0, x1, y1 = 540, 122, 700, 160
        P = ref[y0:y1, x0:x1].copy()
        Q = _rowfill(P, 549 - x0, 650 - x0, 126 - y0, 157 - y0, 548 - x0, 652 - x0)
        self.edits.append(self._mk('header', (x0, y0, x1, y1), P, Q, rise=False, zoom=True))
        self.edits[-1].update(erase=(549, 126, 650, 157, 547, 653), text=None)
        import json, os
        z = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'tc', 's3zoom.json')))
        self.zoom = {int(k): v for k, v in z.items()}

    def _mk(self, name, box, P, Q, rise, zoom):
        x0, y0, x1, y1 = box
        B = plate[y0:y1, x0:x1]
        tpl = (P - B)
        return dict(name=name, box=box, P=P, delta=(Q - P), tpl=tpl, base=(Q - B), rise=rise, zoom=zoom)

    def _apply_kicker(self, img, out):
        # lower third is static: move this frame's own 'APPLICATION RETIREMENT' pixels to the left margin
        x0, x1, y0, y1, src0, shift = 88, 690, 798, 860, 205, 211 - 97
        B = plate[y0:y1, x0:x1]
        d = img[y0:y1, x0:x1] - B
        nd = np.zeros_like(d)
        cols = np.arange(x0, x1)
        dst = cols[(cols + shift >= src0) & (cols + shift < x1)]
        nd[:, dst - x0] = d[:, dst + shift - x0]
        out[y0:y1, x0:x1] = B + nd

    def _apply_zoom(self, f, e, img, out):
        import cv2
        fz = min(max(f, min(self.zoom)), max(self.zoom))
        a, tx, ty = (0.0, 0.0, 0.0) if e.get('static') else self.zoom[fz]
        x0, y0, x1, y1 = e['box']
        mg = 30 if e.get('static') else 18
        X0, Y0, X1, Y1 = max(0, x0 - mg), max(0, y0 - mg), min(1920, x1 + mg), min(1080, y1 + mg)
        cur = img[Y0:Y1, X0:X1] - plate[Y0:Y1, X0:X1]
        sz = (X1 - X0, Y1 - Y0)
        def trial(ox, oy):
            M = np.array([[1 + a, 0, (1 + a) * x0 + tx + ox - X0], [0, 1 + a, (1 + a) * y0 + ty + oy - Y0]], np.float32)
            t1 = cv2.warpAffine(e['base'], M, sz, flags=cv2.INTER_CUBIC).ravel()    # element without the removed text
            t2 = cv2.warpAffine(-e['delta'], M, sz, flags=cv2.INTER_CUBIC).ravel()  # the removed text itself
            A = np.stack([t1, t2], 1)
            if not np.isfinite(A).all() or (t2 * t2).sum() <= 0: return None
            kk, *_ = np.linalg.lstsq(A, cur.ravel(), rcond=None)
            r = cur.ravel() - A @ kk
            return (float((r * r).sum()), M, float(kk[1]), ox, oy)
        cands = [trial(0.0, dy) for dy in (np.arange(-2, e.get('rise_max', 12) + 0.01, 0.5) if e['rise'] else [0.0])]
        best = min([c for c in cands if c], key=lambda c: c[0])
        for step in (0.5, 0.25, 0.125):
            bx, by = best[3], best[4]
            for ox in (-step, 0, step):
                for oy in (-step, 0, step):
                    c = trial(bx + ox, by + oy)
                    if c and c[0] < best[0]: best = c
        _, M, k, ox, oy = best
        k = float(np.clip(k, 0, 1.05))
        if k < 0.01:
            return
        if 'erase' not in e:
            d = cv2.warpAffine(e['delta'], M, sz, flags=cv2.INTER_CUBIC)
            out[Y0:Y1, X0:X1] += k * d
            return
        s_ = 1 + a
        X = lambda x: s_ * x + tx + ox
        Y = lambda y: s_ * y + ty + oy
        ex0, ey0, ex1, ey1, xl, xr = e['erase']
        fx0, fx1 = int(np.floor(X(ex0))), int(np.ceil(X(ex1)))
        fy0, fy1 = int(np.floor(Y(ey0))), int(np.ceil(Y(ey1)))
        out[:] = _rowfill(out, fx0, fx1, fy0, fy1, int(round(X(xl))), int(round(X(xr))))
        if e.get('text') is not None:
            Mf = np.array([[s_, 0, s_ * x0 + tx + ox - X0], [0, s_, s_ * y0 + ty + oy - Y0]], np.float32)
            al = cv2.warpAffine(e['text'], Mf, sz, flags=cv2.INTER_CUBIC).clip(0, 1)[..., None] * min(k, 1.0)
            reg = out[Y0:Y1, X0:X1]
            reg[:] = reg * (1 - al) + e['color'] * al

    def apply(self, f, img):
        if not (F_START <= f <= F_END):
            return img
        out = img
        for e in self.edits:
            if e['name'] == 'kicker':
                self._apply_kicker(img, out)
                continue
            if e['zoom']:
                self._apply_zoom(f, e, img, out)
                continue
            x0, y0, x1, y1 = e['box']
            best = None
            for dy in (range(-2, 13) if e['rise'] else range(0, 1)):
                if y0 + dy < 0 or y1 + dy > 1080:
                    continue
                cur = img[y0 + dy:y1 + dy, x0:x1] - plate[y0 + dy:y1 + dy, x0:x1]
                t = e['tpl']
                den = float((t * t).sum())
                a = float((t * cur).sum()) / den
                err = float(((cur - a * t) ** 2).sum())
                if best is None or err < best[0]:
                    best = (err, dy, a)
            _, dy, a = best
            a = float(np.clip(a, 0, 1.05))
            if a < 0.01:
                continue
            out[y0 + dy:y1 + dy, x0:x1] += a * e['delta']
        return out
