# 바깥 무대: 노란 벽돌 길 끝의 성 (oz 에메랄드 시티 / gl 분홍 궁전) — 시간 4 × 날씨 3
import sys, math, time
sys.path.insert(0, '/home/claude/art/r3')
import numpy as np
from engine import *
from mats import *
from env import env
import trees
from teal import teal_arr
from PIL import Image


def roadtile():
    A, B2, G, HI = mixc('cr', 'pp', .3), mixc('cr2', 'sa', .25), mixc('sa', 'br', .35), C('pp')
    def f(P, lp, n, p):
        u = (P[:, 0] - np.sin(P[:, 2] * .05) * 1.2) / 1.05; v = P[:, 2] / 1.05
        iu, iv = np.floor(u), np.floor(v); fu, fv = u - iu, v - iv
        k = ((iu + iv) % 2)[:, None]
        h = hash1(iu, iv, 3)[:, None]
        alb = A[None] * (1 - k) + B2[None] * k
        alb = alb * (.95 + h * .08)
        inner = (np.abs(fu - .5) < .3) & (np.abs(fv - .5) < .3)
        alb = np.where(inner[:, None] & (k > .5), alb * 1.04, alb)
        hi = (fu < .08) | (fv > .92)
        alb = np.where(hi[:, None], np.minimum(alb * 1.08, 1), alb)
        gr = (fu > .95) | (fv < .05)
        alb = np.where(gr[:, None], G[None], alb)
        return (alb, None, np.full(len(P), .12))
    return f


def roadx(z): return math.sin(z * .05) * 1.2


def scene(kind, t, w):
    e = env(t, w)
    s = Scene(320, 180)
    s.palette = make_palette([(24, 16, 24), (36, 44, 40), (142, 190, 234), (164, 204, 240), (188, 218, 246), (212, 232, 250), (234, 244, 252), (214, 228, 246), (250, 252, 255), (120, 170, 220)], md=110, shades=True)
    s.camera((0, 2.4, 12), (0, 4.4, -40), fov=46)
    s.lstep, s.bandd = .12, .6
    s.ink = (30, 22, 30); s.olL = (.5, 1.2); s.olk = .6
    s.sky = e['sky']; s.skyglow = True; s.skyk = 1.0
    s.fog, s.fogd, s.fog0 = e['hz'], .0025, 30
    s.olfar = (45, 140)
    snow, rain = w == 'snow', w == 'rain'
    def M(f):
        if snow: f = snowtop(f)
        if rain: f = wetter(f)
        return f
    def MS(f): return snowtop(f) if snow else f
    em = kind == 'oz'
    wall, wall2, roof, roof2 = ((mixc('lg', 'bg2', .3), 'lg', 'fo', 'mo') if em else (mixc('lp', 'pk', .3), 'lp', 'ro', 'wi'))
    lampon = e['lamp'] > .3
    s.mats.update({
        'grass': M(solid('bg2', .3, .6, c2='lg')), 'grass2': MS(solid('gr', .3, 1.5, c2='mo')),
        'hill': MS(solid(mixc('lg', 'gr', .3), .2, .15, c2='mi')), 'hillf': MS(solid(mixc('mi', 'gr', .3), .15, .1)),
        'road': M(roadtile()),
        'wall': MS(solid(wall, .05, 1, c2=wall2)), 'roof': MS(solid(roof, .05, 1, c2=roof2)), 'gold': solid(mixc('sa', 'cr', .4), .05),
        'win': emit('cr', .9 if lampon or e['night'] else .0, alb=mixc(roof2, 'dp', .3)),
        'trunk': solid(mixc('br', 'sa', .2), .2, 4, c2='br'), 'leaf': MS(solid('mo', .35, 1.6, c2='gr')), 'leaf2': MS(solid('gr', .35, 1.6, c2='lg')),
        'leafd': MS(solid('fo', .3, 1.6, c2='mo')),
        'post': MS(solid(mixc('br', 'sa', .35), .15, 3)), 'iron': solid(mixc('fo', 'dp', .4), .1, 3),
        'lamp': emit('cr', 1.6 if lampon else .25, alb='cr'),
        'fl1': solid('wi', .1, 5), 'fl2': solid('ro', .1, 5), 'fl3': solid('pk', .1, 5), 'fl4': solid('cr', .1, 5),
        'cloud': solid('pp', .02),
    })
    # 땅
    s.add('box', 'grass', (0, -.5, -100), h=(300, .5, 120), noline=True)
    # 길 (짧은 상자들을 이어서 굽은 길)
    for k in range(60):
        z = 12 - k * 1.2
        s.add('box', 'road', (roadx(z), .01, z), h=(1.6 + max(0, (z + 20) * .015), .02, .65), noline=True, oid=1)
    # 울타리
    for sg in (-1, 1):
        for k in range(14):
            z = 6 - k * 2.6; x = roadx(z) + sg * (2.6 + max(0, (z + 20) * .015))
            s.add('cyl', 'post', (x, 0, z), r=.08, hgt=.9)
            if k < 13: s.add('box', 'post', (x, .62, z - 1.3), h=(.04, .05, 1.3), R=rot('y', 0))
    # 언덕들
    for x, z, r, h, m in [(-30, -62, 18, 5, 'hill'), (30, -66, 20, 5.5, 'hill'), (-60, -110, 40, 12, 'hillf'), (55, -120, 45, 13, 'hillf'), (0, -150, 70, 9, 'hillf'),
                          (-12, -26, 7, 1.6, 'grass2'), (13, -30, 8, 1.8, 'grass2'), (0, -60, 16, 2.0, 'hill')]:
        s.add('ell', m, (x, 0, z), rad=(r, h, r * .7))
    rng = np.random.default_rng(3 if em else 4)
    # 성 (화려하게: 테라스 · 유리 돔 · 첨탑 · 날개 건물 · 정원)
    cz = -40.0; base = .0
    wl, wl2, gl1, gl2 = (mixc('lg', 'bg2', .25), mixc('mi', 'lg', .4), 'mi', mixc('lg', 'gr', .4)) if em else (mixc('lp', 'pk', .25), mixc('lp', 'cr2', .4), 'lp', mixc('pk', 'ro', .3))
    winon = lampon or e['night']
    def winpat(c, c2, ww=.9, wh=1.5, gx=1.6, gy=2.6):
        A, Bc = C(c), C(c2)
        def f(P, lp, n, p):
            a = np.abs(n).argmax(1)
            u = np.where(a == 0, P[:, 2], P[:, 0])
            if p.kind == 'cyl': u = np.arctan2(lp[:, 0], lp[:, 2]) * p.k['r']
            v = P[:, 1]
            fu = (u / gx) % 1 - .5; fv = (v / gy) % 1
            win = (np.abs(fu) < ww / gx / 2) & (fv > .25) & (fv < .25 + wh / gy) & (np.abs(n[:, 1]) < .5)
            top = win & (fv > .25 + wh / gy - .12) & (np.abs(fu) > ww / gx / 3)
            win &= ~top
            frame = (~win) & (np.abs(fu) < ww / gx / 2 + .06) & (fv > .2) & (fv < .3 + wh / gy) & (np.abs(n[:, 1]) < .5)
            alb = np.tile(A, (len(P), 1)); alb = np.where(frame[:, None], C('cr2')[None] * .9, alb)
            wc = C('cr') if winon else Bc
            alb = np.where(win[:, None], wc[None] * (1 if winon else .8), alb)
            emi = np.where(win[:, None], C('cr')[None] * (.9 if winon else 0), 0)
            return (alb, emi)
        return f
    def glass(c, c2):
        A, Bc = C(c), C(c2)
        def f(P, lp, n, p):
            ang = np.arctan2(lp[:, 0], lp[:, 2]); rib = ((ang * 12 / np.pi) % 1 < .12)
            ring = ((lp[:, 1] / p.k['rad'][1] * 5) % 1 < .1)
            alb = np.where((rib | ring)[:, None], C('cr2')[None] * .95, A[None] * (.85 + .3 * (lp[:, 1:2] / p.k['rad'][1])))
            emi = np.where((rib | ring)[:, None], 0, Bc[None] * (.25 if winon else .1))
            return (alb, emi)
        return f
    s.mats.update({'cwall': MS(winpat(wl, mixc(gl2, 'dp', .3))), 'cwall2': MS(solid(wl2, .04)), 'cglass': glass(gl1, gl2),
                   'groof': MS(solid(roof, .04, 1, c2=roof2)), 'flag': solid('ro' if em else 'wi', .05), 'stair': MS(solid(mixc(wl2, 'sa', .3), .05)),
                   'topi': MS(solid('mo', .25, 2, c2='gr')), 'bed1': solid('ro', .15, 4, c2='pk'), 'bed2': solid(mixc('du', 'wi', .2), .15, 4, c2='lp'), 'cyp': MS(solid('fo', .25, 2, c2='mo'))})
    # 테라스와 계단
    s.add('box', 'stair', (0, .5, cz + 2), h=(14, .5, 6))
    for k in range(4): s.add('box', 'stair', (0, .12 + k * .25, cz + 8.6 - k * .5), h=(2.4, .125, .3 + k * .02), noline=True)
    for x in np.arange(-13.5, 13.6, .7):
        if abs(x) > 2.6: s.add('cyl', 'cwall2', (x, 1.0, cz + 7.8), r=.12, hgt=.6, noline=True)
    s.add('box', 'cwall2', (-8, 1.65, cz + 7.8), h=(5.5, .06, .16)); s.add('box', 'cwall2', (8, 1.65, cz + 7.8), h=(5.5, .06, .16))
    b0 = 1.0
    # 날개 건물
    for sg in (-1, 1):
        g = s.group()
        s.add('box', 'cwall', (sg * 7.5, b0 + 2.6, cz + 1), h=(4.2, 2.6, 2.6), oid=g)
        s.add('box', 'cwall2', (sg * 7.5, b0 + 5.3, cz + 1), h=(4.4, .15, 2.8), oid=g)
        for k in range(-3, 4): s.add('box', 'cwall2', (sg * 7.5 + k * 1.2, b0 + 5.65, cz + 3.6), h=(.15, .2, .08))
        s.add('box', 'groof', (sg * 7.5, b0 + 6.2, cz + 1), h=(3.8, .8, 2.2), oid=g)
        for dx in (-3.6, 3.6):
            tx = sg * 7.5 + dx
            s.add('cyl', 'cwall', (tx, b0, cz + 3.4), r=.8, hgt=7.5)
            s.add('tor', 'gold', (tx, b0 + 7.5, cz + 3.4), RR=.85, r=.1)
            s.add('cone', 'groof', (tx, b0 + 7.5, cz + 3.4), r=1.0, hgt=4.2)
            s.add('ell', 'gold', (tx, b0 + 11.9, cz + 3.4), rad=(.14, .3, .14))
            s.add('box', 'flag', (tx + .35, b0 + 12.5, cz + 3.4), h=(.35, .18, .02), noline=True)
            s.add('cyl', 'gold', (tx, b0 + 11.7, cz + 3.4), r=.03, hgt=1.0)
    # 가운데 본관 + 유리 돔
    g = s.group()
    s.add('cyl', 'cwall', (0, b0, cz), r=3.6, hgt=6.0, oid=g)
    s.add('tor', 'gold', (0, b0 + 6.0, cz), RR=3.65, r=.16)
    s.add('cyl', 'cwall2', (0, b0 + 6.0, cz), r=3.3, hgt=.5)
    s.add('ell', 'cglass', (0, b0 + 6.5, cz), rad=(3.2, 3.4, 3.2))
    s.add('cyl', 'cwall', (0, b0 + 9.6, cz), r=1.0, hgt=1.4); s.add('tor', 'gold', (0, b0 + 11.0, cz), RR=1.05, r=.08)
    s.add('cone', 'groof', (0, b0 + 11.0, cz), r=1.2, hgt=2.4); s.add('ell', 'gold', (0, b0 + 13.6, cz), rad=(.2, .4, .2)); s.add('cyl', 'gold', (0, b0 + 13.4, cz), r=.04, hgt=1.6)
    # 정문 아치
    s.add('box', 'cwall2', (0, b0 + 2.2, cz + 3.8), h=(2.2, 2.2, .5))
    s.add('tor', 'gold', (0, b0 + 3.0, cz + 4.35), R=rot('x', math.pi / 2), RR=1.25, r=.14)
    s.add('box', 'win', (0, b0 + 1.6, cz + 4.32), h=(1.0, 1.6, .02), noline=True)
    # 뒤쪽 높은 첨탑들
    for dx, dz, r, h in [(-3.6, -3.5, 1.0, 13), (3.6, -3.5, 1.0, 13), (-1.6, -5.5, .8, 17), (1.6, -5.5, .8, 17), (0, -7, 1.1, 20), (-6, -5, .7, 10), (6, -5, .7, 10)]:
        s.add('cyl', 'cwall', (dx, b0, cz + dz), r=r, hgt=h)
        s.add('tor', 'gold', (dx, b0 + h, cz + dz), RR=r * 1.05, r=.09)
        s.add('cone', 'groof', (dx, b0 + h, cz + dz), r=r * 1.2, hgt=h * .45)
        s.add('ell', 'gold', (dx, b0 + h * 1.45 + .2, cz + dz), rad=(.14, .3, .14))
        s.add('box', 'flag', (dx + .35, b0 + h * 1.45 + .9, cz + dz), h=(.35, .18, .02), noline=True)
        s.add('cyl', 'gold', (dx, b0 + h * 1.45, cz + dz), r=.03, hgt=1.2)
    # 정원: 동그란 나무 · 측백 · 꽃밭
    for x in (-11.5, -9.5, -4.2, 4.2, 9.5, 11.5):
        s.add('ell', 'topi', (x, 1.0 + .9, cz + 6.6), rad=(.8, .9, .8))
    for x in (-13, -5.5, 5.5, 13):
        s.add('cone', 'cyp', (x, 1.0, cz + 6.2), r=.6, hgt=3.2)
    for k in range(90):
        sg = -1 if k % 2 else 1
        x = sg * rng.uniform(2.8, 13.5); z = cz + rng.uniform(7.0, 10.5)
        s.add('ell', 'bed1' if k % 3 else 'bed2', (x, .25 if z > cz + 8.6 else 1.15, z), rad=(.22, .2, .22), noline=True)
    s.lights.append(dict(type='pt', pos=np.array([0, b0 + 6, cz + 8]), col=C('cr'), range=22, k=.9 * e['lamp'], shadow=False))
    # 가지가 뻗은 나무
    s.mats.update({'leafa': MS(solid('mo', .5, 5, c2='gr')), 'leafb': MS(solid('gr', .5, 5, c2='lg')), 'leafc': MS(solid('fo', .45, 5, c2='mo')),
                   'bark': solid(mixc('br', 'dk', .2), .3, 6, c2=mixc('br', 'sa', .3))})
    def tree(x, z, sc, seed, kind='round'):
        r2 = np.random.default_rng(seed)
        g = s.group(); lm = ['leafa', 'leafb', 'leafc']
        if kind == 'pine':
            s.add('cyl', 'bark', (x, 0, z), r=.12 * sc, hgt=1.2 * sc, oid=g)
            for k in range(4):
                s.add('cone', lm[(k + seed) % 3], (x, (.8 + k * .9) * sc, z), r=(1.3 - k * .25) * sc, hgt=1.6 * sc, oid=g)
            return
        H = r2.uniform(2.2, 2.8) * sc
        lean = r2.uniform(-.08, .08)
        s.add('cyl', 'bark', (x, 0, z), R=rot('z', lean), r=.13 * sc, hgt=H, oid=g)
        top = np.array([x - math.sin(lean) * H, H, z])
        nb = r2.integers(4, 6)
        tips = [top + np.array([0, .3 * sc, 0])]
        for k in range(nb):
            ay = k * 2 * math.pi / nb + r2.uniform(-.4, .4); tilt = r2.uniform(.5, .95); L = r2.uniform(.9, 1.4) * sc
            hb = H * r2.uniform(.55, .9)
            base = np.array([x - math.sin(lean) * hb, hb, z])
            R = rot('y', ay) @ rot('z', tilt)
            s.add('cyl', 'bark', tuple(base), R=R, r=.06 * sc, hgt=L, oid=g)
            tip = base + R @ np.array([0, L, 0]); tips.append(tip)
            # 잔가지
            R2 = rot('y', ay + .7) @ rot('z', tilt * .6)
            s.add('cyl', 'bark', tuple(base + R @ np.array([0, L * .5, 0])), R=R2, r=.035 * sc, hgt=L * .6, oid=g)
            tips.append(base + R @ np.array([0, L * .5, 0]) + R2 @ np.array([0, L * .6, 0]))
        for tp in tips:
            for j in range(3):
                off = r2.normal(0, .28 * sc, 3); rr = r2.uniform(.32, .52) * sc
                s.add('ell', lm[(j + seed) % 3], tuple(tp + off + np.array([0, .1 * sc, 0])), rad=(rr * 1.15, rr * .8, rr * 1.15), oid=g)
    trees.setup(s, MS)
    # 길 양쪽 가로수 (원근으로 줄지어, 종류 섞어서)
    k = 0; row = ['fluffy', 'blossom', 'lime', 'apple', 'fluffy', 'cypress', 'blossom']
    for z in np.arange(-6, -36, -4.2):
        for sg in (-1, 1):
            x = roadx(z) + sg * (4.2 + rng.uniform(-.3, .3))
            trees.add_tree(s, x, z, .95 - (abs(z) / 120), 100 + k, row[(k + (sg > 0)) % len(row)]); k += 1
    # 바깥쪽 숲 (겹겹이, 실루엣 다양하게)
    forest = ['pine', 'fluffy', 'deep', 'pine', 'willow', 'lime', 'cypress', 'blossom', 'pine', 'apple']
    for i in range(30):
        sg = -1 if i % 2 else 1
        z = rng.uniform(-44, -6); x = sg * (rng.uniform(6.2, 8.6) if i % 3 else rng.uniform(18, 28))
        trees.add_tree(s, x, z, rng.uniform(.9, 1.4), 200 + i, forest[i % len(forest)])
    # 마을: 고깔 지붕 집들 · 작은 탑 · 성벽 (양옆 중경)
    s.mats.update({'hwall': MS(winpat(wl2, mixc(gl2, 'dp', .3), .5, .8, 1.1, 1.6)), 'hroof': MS(solid(roof2 if em else 'ro', .05, 1, c2=roof)),
                   'swall': MS(bricks(mixc(wl2, 'sa', .25), mixc(wl, 'dp', .35), .8, .4, c2=wl2))})
    for sg in (-1, 1):
        # 성벽 + 망루
        s.add('box', 'swall', (sg * 16, 1.4, cz + 4), h=(7.5, 1.4, .5))
        for k in range(-7, 8): s.add('box', 'swall', (sg * 16 + k, 3.0, cz + 4), h=(.3, .25, .5))
        for dx in (-7.5, 0, 7.5):
            tx = sg * 16 + dx
            s.add('cyl', 'hwall', (tx, 0, cz + 4), r=.9, hgt=4.6); s.add('tor', 'gold', (tx, 4.6, cz + 4), RR=.95, r=.08)
            s.add('cone', 'hroof', (tx, 4.6, cz + 4), r=1.15, hgt=2.6); s.add('ell', 'gold', (tx, 7.3, cz + 4), rad=(.1, .2, .1))
        # 집들 (앞으로 올수록 크고 드문드문)
        for k in range(9):
            z = cz + 9 + k * 2.6; x = sg * (9.5 + rng.uniform(0, 7) + k * .4)
            sc = .8 + k * .06
            hh = rng.uniform(1.6, 2.6) * sc; rr = rng.uniform(.8, 1.2) * sc
            g = s.group()
            if k % 2:
                s.add('cyl', 'hwall', (x, 0, z), r=rr, hgt=hh, oid=g); s.add('cone', 'hroof', (x, hh, z), r=rr * 1.25, hgt=rr * 2.0, oid=g)
            else:
                s.add('box', 'hwall', (x, hh / 2, z), h=(rr * 1.2, hh / 2, rr), oid=g)
                for sg2 in (-1, 1): s.add('box', 'hroof', (x + sg2 * rr * .55, hh + rr * .45, z), h=(rr * .8, .1, rr * 1.1), R=rot('z', -sg2 * .75), oid=g)
            s.add('ell', 'gold', (x, hh + rr * (2.0 if k % 2 else 1.1) + .1, z), rad=(.07, .14, .07))
    # 오른쪽 앞 큰 나무 (가지 뻗은)
    r3 = np.random.default_rng(77)
    g = s.group()
    s.add('cyl', 'bark', (6.6, 0, 4.0), r=.42, hgt=5.2, R=rot('z', .05), oid=g)
    big_tips = []
    for ay, tilt, L, hb in [(0.3, .7, 2.6, 3.6), (2.0, .8, 2.4, 4.2), (3.4, .6, 2.8, 4.8), (4.6, .9, 2.2, 3.2), (5.5, .4, 2.6, 5.1)]:
        base = np.array([6.6 - .25, hb, 4.0]); R = rot('y', ay) @ rot('z', tilt)
        s.add('cyl', 'bark', tuple(base), R=R, r=.16, hgt=L, oid=g); tip = base + R @ np.array([0, L, 0]); big_tips.append(tip)
        R2 = rot('y', ay + .8) @ rot('z', tilt * .7); mid = base + R @ np.array([0, L * .55, 0])
        s.add('cyl', 'bark', tuple(mid), R=R2, r=.09, hgt=L * .7, oid=g); big_tips.append(mid + R2 @ np.array([0, L * .7, 0]))
    big_tips.append(np.array([6.35, 6.0, 4.0]))
    for i, tp in enumerate(big_tips):
        for j in range(9):
            off = r3.normal(0, .6, 3); rr = r3.uniform(.3, .55)
            s.add('ell', ['t_teal', 't_lime', 't_deep'][(i + j) % 3], tuple(tp + off + np.array([0, .3, 0])), rad=(rr * 1.2, rr * .8, rr * 1.2))
    # 왼쪽 가로등
    g = s.group()
    s.add('cyl', 'iron', (-5.2, 0, 3.0), r=.09, hgt=4.2, oid=g)
    s.add('box', 'iron', (-5.2, 4.25, 3.0), h=(.32, .06, .32), oid=g)
    s.add('box', 'lamp', (-5.2, 4.65, 3.0), h=(.24, .36, .24), oid=g, cast=False)
    s.add('cone', 'iron', (-5.2, 5.0, 3.0), r=.36, hgt=.35, oid=g)
    if lampon: s.lights.append(dict(type='pt', pos=np.array([-5.2, 4.6, 3.6]), col=C('cr'), range=8, k=1.4 * e['lamp'], shadow=False))
    # 꽃 무더기
    for x0, z0 in [(-4.0, 6.5), (4.3, 6.8), (-3.6, -2), (3.9, -3), (-6.2, 1), (5.8, .5)]:
        for k in range(9):
            m = ['fl1', 'fl2', 'fl3', 'fl4'][(k + int(x0)) % 4] if em else ['fl3', 'fl2', 'fl3', 'fl4'][k % 4]
            s.add('ell', m, (x0 + rng.uniform(-.8, .8), .2, z0 + rng.uniform(-.6, .6)), rad=(.14, .14, .14))
        for k in range(5): s.add('ell', 'leaf2', (x0 + rng.uniform(-.9, .9), .1, z0 + rng.uniform(-.7, .7)), rad=(.28, .14, .2))
    # 덤불 · 바위 · 풀포기 (밀도)
    for k in range(34):
        sg = -1 if k % 2 else 1
        z = rng.uniform(-30, 8); x = roadx(z) + sg * rng.uniform(5.0, 14)
        for j in range(5):
            r = rng.uniform(.22, .42)
            s.add('ell', ['t_teal', 't_lime', 't_blossom', 't_deep'][(k + j) % 4], (x + rng.uniform(-.5, .5), r * .7 + rng.uniform(0, .25), z + rng.uniform(-.4, .4)), rad=(r * 1.2, r * .85, r))
    for k in range(10):
        z = rng.uniform(-20, 9); x = roadx(z) + (1 if k % 2 else -1) * rng.uniform(3, 7)
        s.add('ell', 'hillf' if not snow else 'cloud', (x, .1, z), rad=(.4, .25, .35))
    for k in range(70):
        z = rng.uniform(-30, 10); x = roadx(z) + (1 if k % 2 else -1) * rng.uniform(2.9, 12)
        s.add('cone', 'grass2', (x, 0, z), r=.12, hgt=rng.uniform(.25, .5), noline=True)
    # 빛
    s.amb_up, s.amb_dn = (e['hz'] * .4 + .18) * e['amb'], (C('bg2') * .25 + .12) * e['amb']
    if e['night']: s.amb_up, s.amb_dn = s.amb_up * .8, s.amb_dn * .7
    if snow: s.amb_up, s.amb_dn = s.amb_up * 1.1, s.amb_dn * 1.2
    s.amb_up, s.amb_dn = s.amb_up * .88, s.amb_dn * .9
    if e['sk'] > .05: s.lights.append(dict(type='dir', dir=e['sdir'], col=e['scol'], k=.55 * e['sk'], shadow=True, wrap=.15))
    s.lights.append(dict(type='dir', dir=(.2, .6, 1), col=e['hz'] * .5 + .5, k=.3 * e['amb'], shadow=False))
    s.render(ao_n=4, ao_r=1.2, bloom=(.78, 1.6, 6.0, .35), dither=.045)
    s.out = teal_arr(s.out, 26)
    return s


if __name__ == '__main__':
    kind = sys.argv[1]
    for t in sys.argv[2].split(','):
        for w in sys.argv[3].split(','):
            t0 = time.time(); s = scene(kind, t, w)
            Image.fromarray(s.out).save(f'/home/claude/app6/img/sky2/{kind}-{t}-{w}.png')
            print(kind, t, w, round(time.time() - t0, 1), flush=True)
