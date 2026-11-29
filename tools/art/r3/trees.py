# 다양한 나무: 침엽수 · 솜털 활엽수 · 벚꽃 · 사과 · 수양버들 · 측백
import math
import numpy as np
from engine import C, mixc, fbm, hash1, rot


def tuft(dark, mid, light, spot=None):
    D, M, L = C(dark), C(mid), C(light); S = C(spot) if spot is not None else None
    def f(P, lp, n, p):
        q = fbm(P * 6.5 + p.pos * .37)
        up = n[:, 1]
        t = q + up * .22
        alb = np.where((t > .64)[:, None], L[None], np.where((t < .42)[:, None], D[None], M[None]))
        if S is not None:
            sp = (hash1(P[:, 0] * 14, P[:, 1] * 14, P[:, 2] * 14) > .965) & (n[:, 2] > -.2)
            alb = np.where(sp[:, None], S[None], alb)
        return (alb, alb * .14)
    return f


SPECIES = {
    'teal':    ('fo', 'mo', mixc('gr', 'mi', .3)),
    'lime':    ('mo', mixc('lg', 'gr', .3), mixc('cr', 'lg', .55)),
    'deep':    (mixc('fo', 'dp', .3), 'fo', 'mo'),
    'blossom': (mixc('du', 'pk', .4), 'pk', mixc('pp', 'lp', .4)),
    'apple':   ('mo', 'gr', mixc('lg', 'cr', .35)),
    'willow':  (mixc('sg', 'du', .3), mixc('pa', 'lp', .35), mixc('pp', 'mi', .3)),
}


def setup(s, wrap):
    for k, (d, m, l) in SPECIES.items():
        s.mats['t_' + k] = wrap(tuft(d, m, l, 'ro' if k == 'apple' else None))
    s.mats['t_bark'] = s.mats.get('bark') or wrap(lambda P, lp, n, p: (np.tile(mixc('br', 'dk', .2), (len(P), 1)),))


def crown(s, center, R, H, n, mat, rng, g, rr=(.28, .45)):
    """둥근 수관을 작은 덩어리로 (껍데기만 촘촘히)"""
    for i in range(n):
        u = rng.uniform(-1, 1); a = rng.uniform(0, 2 * math.pi)
        y = u
        r = math.sqrt(max(0, 1 - y * y)) * rng.uniform(.85, 1.0)
        p = np.array(center) + np.array([math.cos(a) * r * R, y * H * (1 if y > 0 else .7), math.sin(a) * r * R * .9])
        k = rng.uniform(*rr) * (R / 1.2)
        s.add('ell', mat, tuple(p), rad=(k * 1.2, k * .85, k * 1.1), oid=g)


def add_tree(s, x, z, sc, seed, sp):
    rng = np.random.default_rng(seed)
    g = s.group()
    if sp == 'pine':
        s.add('cyl', 't_bark', (x, 0, z), r=.13 * sc, hgt=1.0 * sc, oid=g)
        tiers = 5
        for k in range(tiers):
            y0 = (.6 + k * .75) * sc; r0 = (1.45 - k * .25) * sc
            s.add('cone', 't_' + ('deep' if k % 2 else 'teal'), (x, y0, z), r=r0, hgt=1.25 * sc, oid=g)
            for j in range(9):
                a = j * 2 * math.pi / 9 + k * .3
                s.add('ell', 't_deep', (x + math.cos(a) * r0 * .92, y0 + .05 * sc, z + math.sin(a) * r0 * .92), rad=(.22 * sc, .16 * sc, .22 * sc), oid=g)
        return
    if sp == 'cypress':
        s.add('cyl', 't_bark', (x, 0, z), r=.1 * sc, hgt=.6 * sc, oid=g)
        for k in range(6):
            s.add('ell', 't_' + ('deep' if k % 2 else 'teal'), (x + rng.uniform(-.08, .08), (.9 + k * .55) * sc, z), rad=((.55 - k * .07) * sc, .45 * sc, (.5 - k * .06) * sc), oid=g)
        return
    H = rng.uniform(1.3, 1.7) * sc
    lean = rng.uniform(-.1, .1)
    s.add('cyl', 't_bark', (x, 0, z), R=rot('z', lean), r=.14 * sc, hgt=H, oid=g)
    top = np.array([x - math.sin(lean) * H, H, z])
    for k in range(3):
        a = k * 2.1 + rng.uniform(-.3, .3)
        R = rot('y', a) @ rot('z', .75)
        s.add('cyl', 't_bark', tuple(top - np.array([0, .3 * sc, 0])), R=R, r=.06 * sc, hgt=.9 * sc, oid=g)
    if sp == 'willow':
        crown(s, top + np.array([0, .5 * sc, 0]), 1.2 * sc, .8 * sc, 22, 't_willow', rng, g)
        for k in range(26):
            a = k * 2 * math.pi / 26 + rng.uniform(-.1, .1); r = rng.uniform(.9, 1.35) * sc
            L = rng.uniform(1.2, 2.0) * sc
            s.add('cyl', 't_willow', (x + math.cos(a) * r, top[1] + .5 * sc - L, z + math.sin(a) * r * .9), r=.07 * sc, hgt=L, oid=g)
        return
    mat = {'fluffy': 't_teal', 'lime': 't_lime', 'blossom': 't_blossom', 'apple': 't_apple', 'deep': 't_deep'}.get(sp, 't_teal')
    crown(s, top + np.array([0, .9 * sc, 0]), rng.uniform(1.3, 1.6) * sc, rng.uniform(1.2, 1.5) * sc, 34, mat, rng, g, (.4, .6))
    if sp == 'blossom':
        for k in range(10):
            a = rng.uniform(0, 6.28); r = rng.uniform(.2, 1.2) * sc
            s.add('ell', 't_blossom', (x + math.cos(a) * r, rng.uniform(.03, .08), z + math.sin(a) * r), rad=(.12 * sc, .03, .1 * sc))
