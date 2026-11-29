# 2.5D 픽셀아트 렌더러: 간단한 도형을 광선으로 찍고, 배너 팔레트 + 바이어 디더 + 검은 외곽선 + 빛 번짐으로 마무리
import numpy as np, math, sys
from scipy.ndimage import gaussian_filter
sys.path.insert(0, '/home/claude/art')
from px import P as PAL

INF = 1e9


def C(c):
    if isinstance(c, str): c = PAL[c]
    a = np.array(c, dtype=np.float64)
    return a / 255.0 if a.max() > 1.0001 else a


def mixc(a, b, t): return C(a) * (1 - t) + C(b) * t


def rot(ax, a):
    c, s = math.cos(a), math.sin(a)
    if ax == 'y': return np.array([[c, 0, s], [0, 1, 0], [-s, 0, c]])
    if ax == 'x': return np.array([[1, 0, 0], [0, c, -s], [0, s, c]])
    return np.array([[c, -s, 0], [s, c, 0], [0, 0, 1]])


def norm(v): return v / np.maximum(1e-9, np.linalg.norm(v, axis=-1, keepdims=True))


# ---------- 노이즈 ----------
def _h(ix, iy, iz):
    n = (ix * 374761393 + iy * 668265263 + iz * 1274126177) & 0xffffffff
    n = ((n ^ (n >> 13)) * 1274126177) & 0xffffffff
    return ((n ^ (n >> 16)) & 0xffff) / 65535.0


def noise3(p):
    p = np.asarray(p, dtype=np.float64)
    i = np.floor(p).astype(np.int64); f = p - i
    u = f * f * (3 - 2 * f)
    out = 0
    for dx in (0, 1):
        for dy in (0, 1):
            for dz in (0, 1):
                w = (u[..., 0] if dx else 1 - u[..., 0]) * (u[..., 1] if dy else 1 - u[..., 1]) * (u[..., 2] if dz else 1 - u[..., 2])
                out = out + w * _h(i[..., 0] + dx, i[..., 1] + dy, i[..., 2] + dz)
    return out


def fbm(p, o=3):
    a, s, t = .5, 1.0, 0
    for _ in range(o):
        t = t + a * noise3(p * s); s *= 2.03; a *= .5
    return t / (1 - .5 ** o)


def hash1(*a):
    return _h(*[np.asarray(np.floor(x), dtype=np.int64) for x in a])


# ---------- 도형 ----------
class Prim:
    def __init__(s, kind, mat, pos=(0, 0, 0), R=None, oid=None, **k):
        s.kind, s.mat, s.pos = kind, mat, np.array(pos, float)
        s.R = np.eye(3) if R is None else R
        s.k = k; s.oid = oid; s.tag = k.pop('tag', None)
        s.cast = k.pop('cast', True)
        if kind == 'box': ext = np.linalg.norm(k['h'])
        elif kind == 'cyl': ext = math.hypot(k['r'], k['hgt']) + .01;
        elif kind == 'cone': ext = math.hypot(k['r'], k['hgt']) + .01
        elif kind == 'ell': ext = max(k['rad'])
        elif kind == 'tor': ext = k['RR'] + k['r']
        s.bc = s.pos + (s.R @ np.array([0, k['hgt'] / 2, 0]) if kind in ('cyl', 'cone') else 0)
        s.br = ext * (1.0 if kind not in ('cyl', 'cone') else .75) + .02

    def local(s, O, D):
        return (O - s.pos) @ s.R, D @ s.R

    def hit(s, O, D):
        o, d = s.local(O, D); k = s.k; n = len(o)
        t = np.full(n, INF); nl = np.zeros((n, 3))
        if s.kind == 'box':
            h = np.array(k['h'])
            with np.errstate(divide='ignore', invalid='ignore'):
                inv = 1 / np.where(np.abs(d) < 1e-12, 1e-12, d)
                t1 = (-h - o) * inv; t2 = (h - o) * inv
            tn = np.minimum(t1, t2).max(1); tf = np.maximum(t1, t2).min(1)
            ok = (tf >= tn) & (tf > 1e-4)
            tt = np.where(tn > 1e-4, tn, tf)
            t = np.where(ok, tt, INF)
            lp = o + d * t[:, None]
            q = np.abs(lp) / h
            ax = q.argmax(1)
            nl[np.arange(n), ax] = np.sign(lp[np.arange(n), ax])
        elif s.kind == 'ell':
            r = np.array(k['rad']); oo = o / r; dd = d / r
            a = (dd * dd).sum(1); b = (oo * dd).sum(1); c = (oo * oo).sum(1) - 1
            disc = b * b - a * c
            ok = disc > 0; sq = np.sqrt(np.maximum(disc, 0))
            t0 = (-b - sq) / a; t1 = (-b + sq) / a
            tt = np.where(t0 > 1e-4, t0, t1)
            t = np.where(ok & (tt > 1e-4), tt, INF)
            lp = o + d * t[:, None]; nl = lp / (r * r)
        elif s.kind in ('cyl', 'cone'):
            r, hg = k['r'], k['hgt']
            if s.kind == 'cyl':
                a = d[:, 0] ** 2 + d[:, 2] ** 2; b = o[:, 0] * d[:, 0] + o[:, 2] * d[:, 2]; c = o[:, 0] ** 2 + o[:, 2] ** 2 - r * r
            else:
                kk = (r / hg) ** 2; yy = hg - o[:, 1]
                a = d[:, 0] ** 2 + d[:, 2] ** 2 - kk * d[:, 1] ** 2
                b = o[:, 0] * d[:, 0] + o[:, 2] * d[:, 2] + kk * yy * d[:, 1]
                c = o[:, 0] ** 2 + o[:, 2] ** 2 - kk * yy ** 2
            disc = b * b - a * c; sq = np.sqrt(np.maximum(disc, 0))
            with np.errstate(divide='ignore', invalid='ignore'):
                ts = [(-b - sq) / a, (-b + sq) / a]
            best = np.full(n, INF); side = np.zeros(n, bool)
            for tc in ts:
                y = o[:, 1] + d[:, 1] * tc
                okc = (disc > 0) & (tc > 1e-4) & (y >= 0) & (y <= hg) & (tc < best)
                best = np.where(okc, tc, best); side |= okc
            # 뚜껑
            capn = np.zeros(n)
            caps = [(0, -1)] + ([(hg, 1)] if s.kind == 'cyl' else [])
            for cy, sgn in caps:
                with np.errstate(divide='ignore', invalid='ignore'):
                    tc = (cy - o[:, 1]) / np.where(np.abs(d[:, 1]) < 1e-12, 1e-12, d[:, 1])
                x = o[:, 0] + d[:, 0] * tc; z = o[:, 2] + d[:, 2] * tc
                okc = (tc > 1e-4) & (x * x + z * z <= r * r) & (tc < best)
                best = np.where(okc, tc, best); capn = np.where(okc, sgn, capn)
            t = best
            lp = o + d * t[:, None]
            if s.kind == 'cyl':
                nl = np.stack([lp[:, 0], np.zeros(n), lp[:, 2]], 1)
            else:
                rr = np.sqrt(lp[:, 0] ** 2 + lp[:, 2] ** 2) + 1e-9
                nl = np.stack([lp[:, 0] / rr * hg, np.full(n, r), lp[:, 2] / rr * hg], 1)
            nl = np.where(capn[:, None] != 0, np.stack([np.zeros(n), capn, np.zeros(n)], 1), nl)
        elif s.kind == 'tor':  # 납작한 고리: 여러 구로 근사하지 않고 세그먼트 원통 대신 마칭
            R0, r0 = k['RR'], k['r']
            tt = np.full(n, 0.0); alive = np.ones(n, bool); t = np.full(n, INF)
            for _ in range(48):
                p = o + d * tt[:, None]
                q = np.stack([np.sqrt(p[:, 0] ** 2 + p[:, 2] ** 2) - R0, p[:, 1]], 1)
                dist = np.linalg.norm(q, axis=1) - r0
                hitm = alive & (dist < 1e-3)
                t = np.where(hitm, tt, t); alive &= ~hitm
                tt = tt + np.where(alive, dist, 0); alive &= tt < 60
            lp = o + d * np.where(t < INF, t, 0)[:, None]
            rr = np.sqrt(lp[:, 0] ** 2 + lp[:, 2] ** 2) + 1e-9
            cpt = np.stack([lp[:, 0] / rr * R0, np.zeros(n), lp[:, 2] / rr * R0], 1)
            nl = lp - cpt
        nw = norm(nl @ s.R.T)
        return t, nw, lp


class Scene:
    def __init__(s, W=320, H=180):
        s.W, s.H = W, H; s.prims = []; s.lights = []; s.mats = {}
        s.sky = lambda D: np.tile(C('pp'), (len(D), 1))
        s.amb_up, s.amb_dn = C('pp') * .5, C('pk') * .3
        s.fog, s.fogd = C('pp'), 0.0
        s.oidn = 0
        s.vol = None; s.levels = 1; s.lstep = .2; s.bandd = .5; s._pix = None; s.skyglow = False; s.skyk = 3.0; s.tm = (.68, 3.0); s.knee = .72; s.expo = 1.0; s.fog0 = 0; s.olfar = (1e8, 2e8); s.ink = (24, 16, 24); s.olL = (.45, 1.1); s.olk = .62; s.olsat = 1.6; s.olmix = .25; s.inkmix = .3
        s.palette = make_palette([(24, 16, 24), (44, 30, 40), (30, 40, 38)])

    def add(s, kind, mat, pos=(0, 0, 0), R=None, oid=None, **k):
        if oid is None: s.oidn += 1; oid = s.oidn
        p = Prim(kind, mat, pos, R, oid, **k); s.prims.append(p); return p

    def group(s):
        s.oidn += 1; return s.oidn

    def trace(s, O, D, shadow=False, maxt=None):
        n = len(O); t = np.full(n, INF); pi = np.full(n, -1); nw = np.zeros((n, 3)); lp = np.zeros((n, 3))
        for i, p in enumerate(s.prims):
            if shadow and not p.cast: continue
            oc = O - p.bc; b = (oc * D).sum(1); c = (oc * oc).sum(1) - p.br ** 2
            m = (b * b - c > 0) & ((b < 0) | (c < 0))
            if maxt is not None: m &= (-b - np.sqrt(np.maximum(b * b - c, 0))) < maxt
            m &= ~(shadow & (t < INF)) if shadow else m
            idx = np.nonzero(m)[0]
            if not len(idx): continue
            tt, nn, ll = p.hit(O[idx], D[idx])
            better = tt < t[idx]
            if maxt is not None: better &= tt < (maxt[idx] if np.ndim(maxt) else maxt)
            j = idx[better]
            t[j] = tt[better]; pi[j] = i; nw[j] = nn[better]; lp[j] = ll[better]
        return t, pi, nw, lp

    def occluded(s, O, D, maxt):
        t, _, _, _ = s.trace(O, D, shadow=True, maxt=maxt)
        return t < maxt

    def camera(s, eye, look, fov=40, up=(0, 1, 0), shift=(0, 0)):
        s.eye = np.array(eye, float)
        f = norm(np.array(look, float) - s.eye); r = norm(np.cross(f, up)); u = np.cross(r, f)
        th = math.tan(math.radians(fov) / 2); asp = s.W / s.H
        ys, xs = np.mgrid[0:s.H, 0:s.W]
        px = ((xs + .5) / s.W * 2 - 1) * th * asp + shift[0]
        py = (1 - (ys + .5) / s.H * 2) * th + shift[1]
        s.D = norm(f[None, None] + px[..., None] * r + py[..., None] * u).reshape(-1, 3)
        s.cam = (f, r, u, th, asp)

    def project(s, P3):
        f, r, u, th, asp = s.cam
        v = np.array(P3) - s.eye; z = v @ f
        x = (v @ r) / z / th / asp; y = (v @ u) / z / th
        return ((x + 1) / 2 * s.W, (1 - y) / 2 * s.H)

    def shade(s, O, D, t, pi, nw, lp, full=True):
        n = len(O); P = O + D * np.minimum(t, 1e4)[:, None]
        alb = np.zeros((n, 3)); emi = np.zeros((n, 3)); wet = np.zeros(n)
        hit = pi >= 0
        for i in np.unique(pi[hit]):
            m = pi == i; p = s.prims[i]
            r = s.mats[p.mat](P[m], lp[m], nw[m], p)
            alb[m] = r[0]
            if len(r) > 1 and r[1] is not None: emi[m] = r[1]
            if len(r) > 2 and r[2] is not None: wet[m] = r[2]
        s._alb, s._emi = alb, emi
        col = np.zeros((n, 3))
        hemi = (.5 + .5 * nw[:, 1:2])
        amb = s.amb_up * hemi + s.amb_dn * (1 - hemi)
        ao = np.ones(n)
        Pn = P + nw * 2e-3
        if full and s.ao_n:
            rng = np.random.default_rng(1)
            acc = np.zeros(n)
            for k in range(s.ao_n if n == s.W * s.H else 0):
                v = norm(rng.normal(size=(n, 3))); v = np.where(((v * nw).sum(1) < 0)[:, None], -v, v)
                v = norm(v + nw * .6)
                occ = np.zeros(n, bool); hm = np.nonzero(hit)[0]
                occ[hm] = s.occluded(Pn[hm], v[hm], s.ao_r)
                acc += occ
            ao = 1 - .6 * acc / s.ao_n
            if n == s.W * s.H:
                ao = gaussian_filter(ao.reshape(s.H, s.W), 1.1).reshape(-1)
        light = amb * ao[:, None]
        for L in s.lights:
            if L['type'] == 'dir':
                Ld = norm(np.array(L['dir'], float))[None].repeat(n, 0); dist = np.full(n, 1e3)
                fall = np.ones(n)
            else:
                v = L['pos'] - P; dist = np.linalg.norm(v, axis=1); Ld = v / dist[:, None]
                fall = np.clip(1 - dist / L['range'], 0, 1) ** 2
            ndl = np.clip((nw * Ld).sum(1), 0, 1)
            if L.get('wrap'): ndl = np.clip(((nw * Ld).sum(1) + L['wrap']) / (1 + L['wrap']), 0, 1)
            sh = np.ones(n)
            if full and L.get('shadow', True):
                cand = np.nonzero(hit & (ndl * fall > 1e-3))[0]
                occ = s.occluded(Pn[cand], Ld[cand], dist[cand] - 1e-3)
                sh[cand[occ]] = L.get('shade', 0.0)
            light += (ndl * fall * sh)[:, None] * C(L['col'])[None] * L['k']
        if s.levels is not None:
            lum = light.mean(1) + 1e-6
            pix = s._pix if s._pix is not None and len(s._pix) == n else np.arange(n) % (s.W * s.H)
            b = BAY4[(pix // s.W) % 4, (pix % s.W) % 4]
            st = s.lstep
            lq = np.floor(lum / st + (b - .5) * s.bandd + .5) * st
            lq = np.maximum(lq, st * .6)
            light = light * (lq / lum)[:, None]
        col = alb * light + emi
        s._light, s._ao = light, ao
        return col, wet

    def render(s, ao_n=6, ao_r=.6, refl=True, outline=True, bloom=(.55, 2.2, 7.0, .9), dither=.11, vol=None):
        s.ao_n, s.ao_r = ao_n, ao_r
        n = s.W * s.H; O = np.tile(s.eye, (n, 1)); D = s.D
        t, pi, nw, lp = s.trace(O, D)
        s._pix = np.arange(n)
        col, wet = s.shade(O, D, t, pi, nw, lp)
        lightP = s._light.copy()
        miss = pi < 0
        col[miss] = s.sky(D[miss])
        emi = s._emi.copy(); emi[miss] = np.maximum(s.sky(D[miss]) - .82, 0) * s.skyk if s.skyglow else 0
        # 젖은 바닥 반사
        if refl and (wet > 0).any():
            m = np.nonzero((wet > 0) & ~miss)[0]
            P = O[m] + D[m] * t[m, None]
            R = D[m] - 2 * (D[m] * nw[m]).sum(1)[:, None] * nw[m]
            jit = (noise3(P * np.array([2, 0, 6])) - .5) * .06
            R = norm(R + np.stack([jit, np.zeros_like(jit), jit * .3], 1))
            O2 = P + nw[m] * 2e-3
            s._pix = m
            t2, pi2, nw2, lp2 = s.trace(O2, R)
            c2, _ = s.shade(O2, R, t2, pi2, nw2, lp2, full=False)
            mm = pi2 < 0; c2[mm] = s.sky(R[mm])
            e2 = s._emi; c2 = c2 + e2 * 1.5
            col[m] = col[m] * (1 - wet[m, None]) + c2 * wet[m, None]
        # 안개 (원근)
        dist = np.where(miss, 1e3, t)
        if s.fogd > 0:
            f = 1 - np.exp(-np.maximum(dist - s.fog0, 0) * s.fogd)
            f = np.where(miss, 0, f)
            col = col * (1 - f[:, None]) + s.fog[None] * f[:, None]
        # 빛기둥 (부피)
        if vol:
            acc = np.zeros(n); steps = vol['steps']
            rng = np.random.default_rng(3)
            for k in range(steps):
                tt = np.minimum(dist, vol['maxd']) * (k + rng.random(n)) / steps
                Pp = O + D * tt[:, None]
                inside = vol['region'](Pp)
                idx = np.nonzero(inside)[0]
                if not len(idx): continue
                Ld = norm(np.array(vol['dir'], float))[None].repeat(len(idx), 0)
                occ = s.occluded(Pp[idx], Ld, 50)
                lit = np.zeros(n); lit[idx[~occ]] = 1
                acc += lit * np.minimum(dist, vol['maxd']) / steps
            s.volacc = acc
            v = acc * vol['k']; bq = BAY4[(np.arange(n) // s.W) % 4, (np.arange(n) % s.W) % 4]
            v = np.floor(v / .07 + bq * .9) * .07
            col = col + v[:, None] * C(vol['col'])[None]
        s.t, s.pi, s.nw, s.miss = t, pi, nw, miss
        img = col.reshape(s.H, s.W, 3)
        # 접힌 모서리 어둡게 (같은 물체 안 면 바뀜)
        N = nw.reshape(s.H, s.W, 3); OID = np.array([p.oid for p in s.prims] + [-1])[pi].reshape(s.H, s.W)
        crease = np.zeros((s.H, s.W), bool)
        for dy, dx in ((0, 1), (1, 0)):
            a = N[:s.H - dy, :s.W - dx]; b = N[dy:, dx:]
            same = OID[:s.H - dy, :s.W - dx] == OID[dy:, dx:]
            c = same & ((a * b).sum(2) < .55) & (OID[dy:, dx:] >= 0)
            crease[:s.H - dy, :s.W - dx] |= c
        img = np.where(crease[..., None], img * .72, img)
        # 빛 번짐
        if bloom:
            thr, s1, s2, kb = bloom
            src = np.maximum(img - thr, 0) + emi.reshape(s.H, s.W, 3) * .6
            b1 = np.stack([gaussian_filter(src[..., i], s1) for i in range(3)], 2)
            b2 = np.stack([gaussian_filter(src[..., i], s2) for i in range(3)], 2)
            img = img + (b1 * .8 + b2 * 1.2) * kb
        if s.knee < 1:
            k = s.knee; over = np.maximum(img - k, 0)
            img = np.where(img > k, k + over / (1 + over / (1 - k + 1e-6) * 1.0), img)
        img = img * s.expo
        s.float_img = img
        out = quantize(img, s.palette, dither)
        s.OID = OID
        if outline:
            dep = dist.reshape(s.H, s.W); ol = np.zeros((s.H, s.W), bool)
            for dy, dx in ((0, 1), (1, 0), (0, -1), (-1, 0)):
                q = np.roll(np.roll(dep, -dy, 0), -dx, 1); qo = np.roll(np.roll(OID, -dy, 0), -dx, 1)
                e = (OID >= 0) & (qo != OID) & (q > dep * 1.06 + .05) & (OID[...] != -2)
                if dy == 1: e[-1] = False
                if dy == -1: e[0] = False
                if dx == 1: e[:, -1] = False
                if dx == -1: e[:, 0] = False
                ol |= e
            noline = np.array([p.k.get('noline', False) for p in s.prims] + [True])[pi].reshape(s.H, s.W)
            ol &= ~noline
            far = np.clip((dep - s.olfar[0]) / (s.olfar[1] - s.olfar[0]), 0, 1)
            ink = np.array(s.ink, float)
            L = lightP.mean(1).reshape(s.H, s.W)
            bright = np.clip((L - s.olL[0]) / (s.olL[1] - s.olL[0]), 0, 1)
            for y, x in zip(*np.nonzero(ol)):
                f = max(far[y, x], bright[y, x])
                loc = out[y, x] * (.3 + .34 * f)
                m_ = loc.mean(); loc = m_ + (loc - m_) * 1.35
                c = np.clip(loc * (1 - s.inkmix) + ink * s.inkmix * (1 - f * .5), 0, 255)
                out[y, x] = nearest(c, s.palette)
        s.out = out.astype(np.uint8)
        return s.out


BAY8 = np.array([[0, 32, 8, 40, 2, 34, 10, 42], [48, 16, 56, 24, 50, 18, 58, 26], [12, 44, 4, 36, 14, 46, 6, 38], [60, 28, 52, 20, 62, 30, 54, 22],
                 [3, 35, 11, 43, 1, 33, 9, 41], [51, 19, 59, 27, 49, 17, 57, 25], [15, 47, 7, 39, 13, 45, 5, 37], [63, 31, 55, 23, 61, 29, 53, 21]]) / 64.0
BAY4 = np.array([[0, 8, 2, 10], [12, 4, 14, 6], [3, 11, 1, 9], [15, 7, 13, 5]]) / 16.0


def _w(c):  # 지각 가중
    return c * np.array([.30, .59, .11]) ** .5


def nearest(c, pal):
    d = ((_w(pal[None] / 255.0) - _w(np.asarray(c)[None, None] / 255.0)) ** 2).sum(-1)
    return pal[d.argmin()]


def quantize(img, pal, spread):
    H, W, _ = img.shape
    b = np.tile(BAY4, (H // 4 + 1, W // 4 + 1))[:H, :W] - .5
    x = np.clip(img + b[..., None] * spread, 0, 1)
    pw = _w(pal / 255.0)
    flat = _w(x.reshape(-1, 3))
    out = np.empty((H * W, 3))
    for i in range(0, len(flat), 8192):
        d = ((flat[i:i + 8192, None] - pw[None]) ** 2).sum(-1)
        out[i:i + 8192] = pal[d.argmin(1)]
    return out.reshape(H, W, 3)


def make_palette(extra=(), keys=None, md=150, shades=True):
    base = [k for k in PAL if keys is None or k in keys]
    cols = [np.array(PAL[k], float) for k in base]
    out = list(cols)
    for i in range(len(cols)):
        for j in range(i + 1, len(cols)):
            if np.linalg.norm(cols[i] - cols[j]) < md: out.append((cols[i] + cols[j]) / 2)
    if shades:
        for c in cols:
            out.append(c * .65 + np.array(PAL['dk'], float) * .35)
            out.append(c * .82)
            out.append(c * .62)
            out.append(c * .42)
            out.append(c * .26)
    for e in extra: out.append(np.array(e, float))
    return np.array(out)
