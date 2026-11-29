# 픽셀아트 그리기 도구 (배너 색 + 그 사이 섞은 색만 사용)
from PIL import Image
import math, random

def H(s): return tuple(int(s[i:i+2], 16) for i in (1, 3, 5))
P = {k: H(v) for k, v in dict(
    pk='#fdb2bf', lp='#febfd1', pp='#fff5f8', ro='#c86675', du='#d39c9e', wi='#960b45',
    mi='#afecc3', gr='#7ec59d', lg='#98dd9c', bg2='#45b453', sg='#a8bb9c', mo='#629069',
    fo='#2c5849', dp='#13332d', cr='#fffcda', cr2='#f9e3ce', sa='#d9c5ab', ol='#a3a783',
    br='#736954', pa='#d2ceb2', g='#534f4c', dk='#413b2f').items()}

def mix(a, b, t):
    a = P.get(a, a) if isinstance(a, str) else a
    b = P.get(b, b) if isinstance(b, str) else b
    return tuple(int(round(a[i] + (b[i] - a[i]) * t)) for i in range(3))

def C(c): return P[c] if isinstance(c, str) else c

BAYER = [[0, 8, 2, 10], [12, 4, 14, 6], [3, 11, 1, 9], [15, 7, 13, 5]]
def bay(x, y): return (BAYER[y & 3][x & 3] + .5) / 16

class Canvas:
    def __init__(s, w, h, bg='pp'):
        s.w, s.h = w, h
        s.im = Image.new('RGB', (w, h), C(bg))
        s.px = s.im.load()
    def put(s, x, y, c):
        if 0 <= x < s.w and 0 <= y < s.h: s.px[int(x), int(y)] = C(c)
    def get(s, x, y): return s.px[int(x), int(y)]
    def rect(s, x0, y0, x1, y1, c):
        for y in range(max(0, int(y0)), min(s.h, int(y1) + 1)):
            for x in range(max(0, int(x0)), min(s.w, int(x1) + 1)): s.px[x, y] = C(c)
    def poly(s, pts, c, dither=None, lvl=1.0):
        ys = [p[1] for p in pts]
        for y in range(max(0, int(min(ys))), min(s.h, int(math.ceil(max(ys))) + 1)):
            xs = []
            n = len(pts)
            for i in range(n):
                (x1, y1), (x2, y2) = pts[i], pts[(i + 1) % n]
                if (y1 <= y + .5 < y2) or (y2 <= y + .5 < y1):
                    xs.append(x1 + (y + .5 - y1) * (x2 - x1) / (y2 - y1))
            xs.sort()
            for i in range(0, len(xs) - 1, 2):
                for x in range(max(0, int(math.ceil(xs[i] - .5))), min(s.w, int(xs[i + 1] - .5) + 1)):
                    if dither is None or bay(x, y) < (lvl(x, y) if callable(lvl) else lvl):
                        s.px[x, y] = C(c)
    def ellipse(s, cx, cy, rx, ry, c, lvl=1.0):
        for y in range(int(cy - ry - 1), int(cy + ry + 2)):
            for x in range(int(cx - rx - 1), int(cx + rx + 2)):
                if ((x + .5 - cx) / rx) ** 2 + ((y + .5 - cy) / ry) ** 2 <= 1:
                    if lvl >= 1 or bay(x, y) < lvl: s.put(x, y, c)
    def line(s, x0, y0, x1, y1, c):
        n = int(max(abs(x1 - x0), abs(y1 - y0))) + 1
        for i in range(n + 1):
            t = i / max(1, n); s.put(round(x0 + (x1 - x0) * t), round(y0 + (y1 - y0) * t), c)
    def vgrad(s, x0, y0, x1, y1, stops):
        # stops: [(t, color)] 세로 그라데이션, 바이어 디더
        for y in range(max(0, int(y0)), min(s.h, int(y1) + 1)):
            t = (y - y0) / max(1, (y1 - y0))
            for i in range(len(stops) - 1):
                if stops[i][0] <= t <= stops[i + 1][0]:
                    a, b = stops[i], stops[i + 1]; f = (t - a[0]) / max(1e-6, b[0] - a[0]); break
            for x in range(max(0, int(x0)), min(s.w, int(x1) + 1)):
                s.px[x, y] = C(b[1] if bay(x, y) < f else a[1])
    def glow(s, cx, cy, r, c, strength=.6, ry=None, mask=None):
        ry = ry or r
        for y in range(int(cy - ry), int(cy + ry) + 1):
            for x in range(int(cx - r), int(cx + r) + 1):
                d = math.sqrt(((x - cx) / r) ** 2 + ((y - cy) / ry) ** 2)
                if d < 1 and bay(x, y) < strength * (1 - d) ** 1.6:
                    if mask is None or mask(x, y): s.put(x, y, c)
    def beam(s, pts, c, strength, fall=None):
        ys = [p[1] for p in pts]; y0, y1 = min(ys), max(ys)
        def lv(x, y):
            f = (y - y0) / max(1, y1 - y0)
            return strength * (1 - .55 * f) if fall is None else fall(x, y)
        s.poly(pts, c, dither=True, lvl=lv)
    def save(s, path, scale=1):
        im = s.im if scale == 1 else s.im.resize((s.w * scale, s.h * scale), Image.NEAREST)
        im.save(path, optimize=True)

def _blend(a, b, t): return tuple(int(round(a[i] + (b[i] - a[i]) * t)) for i in range(3))
def _q(a, step=.12): return round(a / step) * step

def light(s, cx, cy, r, col, alpha=.5, ry=None, step=.12, mask=None):
    """빛 번짐: 진짜로 섞고, 몇 단계로 끊어서 픽셀아트처럼 띠가 지게"""
    ry = ry or r; col = C(col)
    for y in range(int(cy - ry), int(cy + ry) + 1):
        for x in range(int(cx - r), int(cx + r) + 1):
            if not (0 <= x < s.w and 0 <= y < s.h): continue
            d = math.sqrt(((x + .5 - cx) / r) ** 2 + ((y + .5 - cy) / ry) ** 2)
            if d >= 1: continue
            a = _q(alpha * (1 - d) ** 1.4, step)
            if a <= 0 or (mask and not mask(x, y)): continue
            s.px[x, y] = _blend(s.px[x, y], col, min(1, a))
Canvas.light = light

def shine(s, pts, col, alpha=.3, fall=.6, step=.08):
    """빛줄기: 다각형 안을 섞기 (아래로 갈수록 옅게)"""
    col = C(col); ys = [p[1] for p in pts]; y0, y1 = min(ys), max(ys)
    tmp = Canvas(s.w, s.h); tmp.im.paste((0, 0, 0), (0, 0, s.w, s.h))
    tmp.poly(pts, (255, 255, 255))
    for y in range(max(0, int(y0)), min(s.h, int(y1) + 1)):
        a = _q(alpha * (1 - fall * (y - y0) / max(1, y1 - y0)), step)
        if a <= 0: continue
        for x in range(s.w):
            if tmp.px[x, y][0]: s.px[x, y] = _blend(s.px[x, y], col, a)
Canvas.shine = shine

def bands(s, x0, y0, x1, y1, cols, seam=1):
    """띠 그라데이션: 색 띠 사이에 한두 줄만 체크 무늬"""
    n = len(cols); hh = (y1 - y0 + 1) / n
    for y in range(int(y0), int(y1) + 1):
        f = (y - y0) / hh; i = min(n - 1, int(f)); fr = f - i
        for x in range(max(0, int(x0)), min(s.w, int(x1) + 1)):
            col = cols[i]
            if i + 1 < n and fr > 1 - seam * 2 / hh and (x + y) % 2 == 0: col = cols[i + 1]
            if i + 1 < n and fr > 1 - seam / hh: col = cols[i + 1] if (x + y) % 2 == 0 else cols[i]
            s.px[x, y] = C(col)
Canvas.bands = bands
