import numpy as np
from engine import C, mixc, fbm, noise3, hash1


def _uv(P, n):
    a = np.abs(n).argmax(1)
    u = np.where(a == 0, P[:, 2], P[:, 0]); v = np.where(a == 1, P[:, 2], P[:, 1])
    return u, v, a


def solid(c, var=.08, sc=3.0, c2=None):
    base = C(c); alt = C(c2) if c2 is not None else None
    def f(P, lp, n, p):
        nz = fbm(P * sc)
        if alt is None: return (base[None] * (1 + (nz - .5)[:, None] * var * 2),)
        t = np.clip((nz - .35) / .3, 0, 1)[:, None]
        return (base[None] * (1 - t) + alt[None] * t,)
    return f


def emit(c, k=1.0, alb=None):
    e = C(c) * k; a = C(alb) if alb is not None else C(c)
    def f(P, lp, n, p):
        m = len(P); return (np.tile(a, (m, 1)), np.tile(e, (m, 1)))
    return f


def bricks(c, mortar, bw=.8, bh=.4, var=.18, c2=None, bevel=.18):
    base, mo = C(c), C(mortar); alt = C(c2) if c2 is not None else base
    def f(P, lp, n, p):
        u, v, a = _uv(P, n)
        row = np.floor(v / bh); uu = u / bw + row * .5
        col = np.floor(uu); fu = uu - col; fv = v / bh - row
        h = hash1(col, row, a * 7)
        b = base[None] * (1 - h[:, None] * .6) + alt[None] * (h[:, None] * .6)
        b = b * (1 + (h - .5)[:, None] * var)
        b = b * (1 + (fbm(P * 6) - .5)[:, None] * .25)
        top = (fv > 1 - bevel)[:, None]; bot = (fv < bevel * .8)[:, None]
        b = np.where(top, b * 1.18, np.where(bot, b * .8, b))
        m = (fu < .06) | (fv < .1)
        return (np.where(m[:, None], mo[None], b),)
    return f


def planks(c, gap, w=.45, L=2.2, var=.14, c2=None, axis=None):
    base, g = C(c), C(gap); alt = C(c2) if c2 is not None else base
    def f(P, lp, n, p):
        u, v, a = _uv(P, n)
        if axis == 'v': u, v = v, u
        row = np.floor(v / w); uu = u / L + hash1(row, a, row * 3) * 3
        col = np.floor(uu); fu = uu - col; fv = v / w - row
        h = hash1(col, row, 11)
        grain = noise3(np.stack([uu * 2, v * 30, h * 9], 1))
        b = base[None] * (1 - h[:, None] * .5) + alt[None] * h[:, None] * .5
        b = b * (1 + (grain - .5)[:, None] * var * 2)
        b = np.where((fv > .82)[:, None], b * 1.12, b)
        m = (fv < .08) | (fu < .015)
        return (np.where(m[:, None], g[None], b),)
    return f


def stripes(c1, c2, w=.3, axis=0):
    a, b = C(c1), C(c2)
    def f(P, lp, n, p):
        k = (np.floor(P[:, axis] / w) % 2)[:, None]
        return (a[None] * (1 - k) + b[None] * k,)
    return f


def rings(cols, scale=1.0):
    cs = [C(c) for c in cols]
    def f(P, lp, n, p):
        r = np.sqrt((lp[:, 0] / p.k['rad'][0]) ** 2 + (lp[:, 2] / p.k['rad'][2]) ** 2) if p.kind == 'ell' else np.sqrt(lp[:, 0] ** 2 + lp[:, 2] ** 2) / p.k['r']
        i = np.clip((r * len(cs) * scale).astype(int), 0, len(cs) - 1)
        return (np.array(cs)[i],)
    return f


def damask(c, c2, s=.55):
    a, b = C(c), C(c2)
    def f(P, lp, n, p):
        u, v, ax = _uv(P, n)
        uu = u / s; vv = v / s
        row = np.floor(vv); uu = uu + (row % 2) * .5
        fu = uu - np.floor(uu) - .5; fv = vv - row - .5
        d = np.abs(fu) * 1.3 + np.abs(fv)
        m = ((d < .32) & (d > .2)) | (d < .07) | ((np.abs(fu) < .03) & (np.abs(fv) < .42))
        return (np.where(m[:, None], b[None], a[None]),)
    return f


def snowtop(inner, snowc='pp', thr=.55):
    sc = C(snowc) * .9 + C('mi') * .04
    def f(P, lp, n, p):
        r = inner(P, lp, n, p); alb = r[0]
        nz = fbm(P * 5)
        m = (n[:, 1] > thr - (nz - .5) * .5)[:, None]
        alb = np.where(m, sc[None] * (1 + (nz - .5)[:, None] * .1), alb)
        return (alb,) + tuple(r[1:])
    return f


def wetter(inner, amt=.35, puddle=.55, dark=.7):
    def f(P, lp, n, p):
        r = inner(P, lp, n, p); alb = r[0]
        up = n[:, 1] > .7
        pz = fbm(P * np.array([.9, 0, .9]) + 3)
        pud = up & (pz > .56)
        wet = np.where(pud, puddle, np.where(up, amt * .4, 0))
        alb = alb * np.where(up, dark, .85)[:, None]
        alb = np.where(pud[:, None], alb * .55, alb)
        emi = r[1] if len(r) > 1 else None
        return (alb, emi, wet)
    return f


def checker(a, b, s=1.0, gloss=.18):
    A, Bc = C(a), C(b)
    def f(P, lp, n, p):
        k = ((np.floor(P[:, 0] / s) + np.floor(P[:, 2] / s)) % 2)[:, None]
        alb = A[None] * (1 - k) + Bc[None] * k
        alb = alb * (1 + (fbm(P * 3) - .5)[:, None] * .12)
        return (alb, None, np.full(len(P), gloss))
    return f


def panels(c, c2, pw=1.4, ph=1.2, y0=0):
    a, b = C(c), C(c2)
    def f(P, lp, n, p):
        u, v, ax = _uv(P, n)
        fu = (u / pw) % 1; fv = ((v - y0) / ph) % 1
        edge = (fu < .1) | (fu > .9) | (fv < .12) | (fv > .88)
        inner = (np.abs(fu - .5) < .32) & (np.abs(fv - .5) < .3)
        ring = (np.abs(np.abs(fu - .5) - .32) < .035) & (np.abs(fv - .5) < .33) | (np.abs(np.abs(fv - .5) - .3) < .04) & (np.abs(fu - .5) < .35)
        alb = np.where(ring[:, None], b[None], a[None])
        return (alb,)
    return f


def coffer(c, c2, gold, s=1.1):
    A, Bc, G = C(c), C(c2), C(gold)
    def f(P, lp, n, p):
        u = P[:, 0] / s; v = P[:, 2] / s
        fu = u - np.floor(u) - .5; fv = v - np.floor(v) - .5
        d = np.maximum(np.abs(fu), np.abs(fv))
        alb = np.where((d > .42)[:, None], G[None], np.where((d > .32)[:, None], A[None] * .82, Bc[None]))
        ros = (np.hypot(fu, fv) < .1)
        ros2 = (np.abs(np.hypot(fu, fv) - .2) < .03)
        alb = np.where((ros | ros2)[:, None], G[None], alb)
        return (alb,)
    return f


def banner(c, border, emb):
    A, Bd, E = C(c), C(border), C(emb)
    def f(P, lp, n, p):
        h = np.array(p.k['h']); x = lp[:, 0] / h[0]; y = lp[:, 1] / h[1]
        alb = np.tile(A, (len(P), 1))
        bd = (np.abs(x) > .82) | (y > .9) | (y < -.86)
        crown = (np.abs(x) < .45) & (y > .05) & (y < .3) | ((np.abs(x) < .45) & (y >= .3) & (y < .55) & ((np.floor((x + .45) / .3) % 2) == 0))
        heart = (x * x + (y + .35 - np.abs(x) * .6) ** 2 < .1)
        alb = np.where(bd[:, None], Bd[None], alb)
        alb = np.where((crown | heart)[:, None], E[None], alb)
        return (alb,)
    return f


def tufted(c, c2, s=.32):
    A, Bc = C(c), C(c2)
    def f(P, lp, n, p):
        a = np.abs(n).argmax(1)
        u = np.where(a == 0, P[:, 2], P[:, 0]); v = np.where(a == 1, P[:, 2], P[:, 1])
        uu = (u + v) / s; vv = (u - v) / s
        fu = uu - np.floor(uu); fv = vv - np.floor(vv)
        line = (fu < .1) | (fv < .1)
        btn = (np.abs(fu - .5) < .12) & (np.abs(fv - .5) < .12)
        alb = np.where(line[:, None], A[None] * .9, A[None])
        alb = np.where(btn[:, None], Bc[None], alb)
        sh = (np.minimum(np.minimum(fu, 1 - fu), np.minimum(fv, 1 - fv)) < .22)[:, None]
        alb = np.where(sh & ~line[:, None] & ~btn[:, None], alb * .95, alb)
        return (alb,)
    return f


def glinda_wall(base, band, flower, center, gold, s=.9):
    A, Bd, F, Ce, G = C(base), C(band), C(flower), C(center), C(gold)
    def f(P, lp, n, p):
        a = np.abs(n).argmax(1)
        u = np.where(a == 0, P[:, 2], P[:, 0]); v = P[:, 1]
        fu = (u / s) % 2
        onband = fu < 1
        alb = np.where(onband[:, None], Bd[None], A[None])
        line = (np.abs(fu - 1) < .035) | (fu < .035) | (np.abs(fu - 1.1) < .02) | (np.abs(fu - 1.9) < .02)
        # 벚꽃 모양 (띠 위에)
        cx = np.floor(u / s / 2) * 2 * s + s * .5; cy = np.floor(v / (s * 1.1)) * s * 1.1 + s * .55
        dx = (u - cx) / s; dy = (v - cy) / s
        r = np.hypot(dx, dy); th = np.arctan2(dy, dx)
        petal = r < (.2 + .14 * np.abs(np.cos(2.5 * th)))
        cen = r < .07
        # 작은 금 다이아 (바탕 위)
        ex = ((u / s) % 2) - 1.5; ey = ((v / (s * 1.1)) % 1) - .5
        dia = (np.abs(ex) + np.abs(ey) * 1.4 < .12) & ~onband
        alb = np.where((petal & onband)[:, None], F[None], alb)
        alb = np.where((cen & onband)[:, None], Ce[None], alb)
        alb = np.where(line[:, None] | dia[:, None], G[None], alb)
        return (alb,)
    return f


def picture(path, frame_w=.0):
    from PIL import Image as _I
    im = np.asarray(_I.open(path).convert('RGBA')).astype(np.float64) / 255
    H, W = im.shape[:2]
    bg = C('lp') * .55 + C('pp') * .45
    def f(P, lp, n, p):
        h = np.array(p.k['h'])
        u = (lp[:, 2] / h[2] * .5 + .5); v = 1 - (lp[:, 1] / h[1] * .5 + .5)
        x = np.clip((u * W).astype(int), 0, W - 1); y = np.clip((v * H).astype(int), 0, H - 1)
        px = im[y, x]
        alb = px[:, :3] * px[:, 3:4] + bg[None] * (1 - px[:, 3:4])
        return (alb, alb * .25)
    return f
