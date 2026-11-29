# 로망의 방 v3 — 밝고 맑은 분홍 · 큰 스테인드글라스 창 · 대리석 반사 · 꽃 · 베이비블루
import sys, math, json, time
sys.path.insert(0, '/home/claude/art/r3')
import numpy as np
from engine import *
from mats import *
from env import env
from teal import teal_arr
from rooms4 import B, shell, outside, finish, dust, lights_common, RX, RY, RZ0, RZ1

SB, SB2, LAV = np.array([186, 222, 250]) / 255, np.array([146, 196, 240]) / 255, np.array([214, 196, 244]) / 255
GLASS = [C('pk'), SB2, LAV, C('mi'), C('cr'), C('ro'), SB2 * .9, mixc('pk', 'cr', .3)]
WX = 4.3; WY0, WY1 = 4.25, 6.0; WZ = RZ0 - .3


def diamond(x, y):
    u = (x + y) / .55; v = (x - y) / .55
    iu, iv = np.floor(u), np.floor(v)
    col = np.array(GLASS)[(hash1(iu, iv, 5) * len(GLASS)).astype(int) % len(GLASS)]
    lead = ((u - iu) < .09) | ((v - iv) < .09)
    return col, lead


def stain_mat(k):
    def f(P, lp, n, p):
        col, lead = diamond(P[:, 0], P[:, 1])
        alb = np.where(lead[:, None], mixc('du', 'wi', .3)[None], col)
        emi = np.where(lead[:, None], 0, col * k)
        return (alb, emi)
    return f


def floor_mat(sdir, sk):
    base = checker(mixc('pp', 'lp', .3), mixc('pk', 'lp', .3), 1.2, .4)
    def f(P, lp, n, p):
        alb, _, wet = base(P, lp, n, p)
        emi = np.zeros_like(alb)
        if sk > .25 and sdir[2] < -.05:
            t = (WZ - P[:, 2]) / sdir[2]
            Q = P + sdir[None] * t[:, None]
            inside = (np.abs(Q[:, 0]) < WX) & (Q[:, 1] > WY0) & (Q[:, 1] < WY1) & (t > 0)
            col, lead = diamond(Q[:, 0], Q[:, 1])
            m = inside & ~lead & (n[:, 1] > .5)
            emi = np.where(m[:, None], col * .55 * sk, 0)
        return (alb, emi, wet)
    return f


def sky_ceiling():
    def f(P, lp, n, p):
        u = P[:, 0] * .25; v = P[:, 2] * .25
        cl = fbm(np.stack([u * 1.4, v * 2.2, np.zeros_like(u)], 1) + 7)
        alb = np.tile(SB, (len(P), 1))
        alb = np.where((cl > .52)[:, None], mixc('lp', 'pp', .4)[None], alb)
        alb = np.where((cl > .6)[:, None], mixc('pk', 'lp', .4)[None], alb)
        alb = np.where((cl < .38)[:, None], SB2[None], alb)
        st = hash1(P[:, 0] * 9, P[:, 2] * 9, 2) > .985
        alb = np.where(st[:, None], C('cr')[None], alb)
        emi = np.where(st[:, None], C('cr')[None] * .4, alb * .32)
        return (alb, emi)
    return f


def roman(t, w):
    e = env(t, w)
    e['amb'] = max(e['amb'], .95)
    s = Scene(320, 180)
    pinkramp = [(255, 246, 249), (255, 232, 240), (255, 218, 230), (252, 200, 216), (248, 182, 202), (242, 160, 186), (232, 136, 168), (218, 112, 150), (196, 88, 130), (170, 70, 112)]
    s.palette = make_palette(pinkramp + [(186, 222, 250), (146, 196, 240), (166, 210, 246), (206, 232, 252), (214, 196, 244), (236, 222, 250), (255, 236, 200), (240, 206, 150)],
                             keys='pk lp pp ro wi cr mi gr lg mo'.split(), md=60, shades=False)
    s.camera((0, 3.1, 8.8), (0, 2.95, -8), fov=49)
    s.lstep, s.bandd = .1, .6
    s.olA, s.olB, s.olS = .6, .2, 1.35
    s.sky = e['sky']; s.skyglow = True; s.skyk = 1.0
    sd = e['sdir']
    s.mats.update({
        'back': stripes(mixc('lp', 'pk', .25), mixc('lp', 'pp', .25), .45, 0), 'side': stripes(mixc('lp', 'pk', .25), mixc('lp', 'pp', .25), .45, 2),
        'floor': floor_mat(sd, e['sk']), 'ceil': sky_ceiling(),
        'wains': panels(mixc('pp', 'lp', .3), mixc('sa', 'cr', .4)), 'gold': solid(mixc('sa', 'cr', .5), .1, 6), 'goldL': solid(mixc('cr', 'pp', .3), .05, 6),
        'stain': stain_mat(.42 if t != 'night' else .2), 'sheer': solid(mixc('pp', 'lp', .3), .02), 'curt': stripes('pk', mixc('pk', 'lp', .4), .2, 0),
        'pp': solid('pp', .02), 'lpink': solid('lp', .02), 'pink': solid('pk', .03, 4), 'rose': solid('ro', .04, 4),
        'blue': emit(SB, .22, alb=SB), 'blue2': emit(SB2, .22, alb=SB2), 'lav': solid(LAV, .03),
        'mirror': emit(mixc('mi', 'pp', .4), .55), 'crys': emit(SB, .9, alb='pp'), 'crysP': emit(C('lp'), .9, alb='pp'),
        'flame': emit('cr', 2.4), 'wax': solid('pp', .02),
        'fw': solid('pp', .12, 9, c2=mixc('pp', 'cr', .4)), 'fp': solid('pk', .12, 9, c2='lp'), 'fr': solid('ro', .1, 9, c2='pk'), 'leaf': solid('gr', .25, 6, c2='lg'),
        'blanket': damask(SB, mixc('pp', 'lp', .4), .38), 'cake': stripes('pp', 'pk', .12, 1), 'berry': solid('wi', .05),
        'key': stripes('pp', mixc('du', 'wi', .3), .12, 0), 'glassv': emit(SB, .35, alb=SB), 'rug': rings(['pk', 'lp', 'pp', SB, 'lp', 'pk'], 1.0),
    })
    wx0, wx1, wy0, wy1 = -WX, WX, 0.0, WY1
    shell(s, 'back', 'side', 'floor', 'ceil', (wx0, wx1, wy0, wy1))
    outside(s, 'r', t, w)
    g = s.prims[0].oid
    # 반원 아치 (가장자리 채우기)
    Rr = WX; cy = WY1 - Rr
    for k in range(15):
        a = math.pi * (k + .5) / 15
        B(s, 'back', (math.cos(a) * (Rr + 1.0), cy + math.sin(a) * (Rr + 1.0), RZ0 - .4), (.8, 1.0, .4), R=rot('z', a - math.pi / 2), oid=g, noline=True)
    # 스테인드글라스 (아치 윗부분) + 창살
    B(s, 'stain', (0, (WY0 + WY1) / 2, WZ), (WX, (WY1 - WY0) / 2, .02), cast=False, noline=True, tag='win')
    g2 = s.group()
    B(s, 'gold', (0, WY0, WZ + .05), (WX, .07, .07), oid=g2)
    for x in (-1.7, 0, 1.7): B(s, 'gold', (x, WY0 / 2, WZ + .05), (.06, WY0 / 2, .06), oid=g2)
    s.add('tor', 'gold', (0, cy, WZ + .05), R=rot('x', math.pi / 2), RR=Rr - .05, r=.09, oid=g2)
    s.add('tor', 'gold', (0, WY0 + .75, WZ + .06), R=rot('x', math.pi / 2), RR=.6, r=.06, oid=g2)
    for x in (wx0 - .2, wx1 + .2):
        s.add('cyl', 'pp', (x, 0, RZ0 + .2), r=.28, hgt=WY1 - .2); s.add('box', 'gold', (x, WY1 - .1, RZ0 + .2), h=(.4, .14, .4)); s.add('box', 'gold', (x, .12, RZ0 + .2), h=(.38, .12, .38))
    # 발코니
    g = s.group()
    B(s, 'pp', (0, 1.3, RZ0 - 2.8), (WX + .4, .1, .14), oid=g)
    for k in range(-12, 13): s.add('cyl', 'pp', (k * .28, 0, RZ0 - 2.8), r=.07, hgt=1.25, oid=g)
    B(s, 'pp', (0, -.05, RZ0 - 1.7), (WX + .5, .05, 1.3), noline=True)
    for k in range(-6, 7): s.add('ell', 'fp' if k % 2 else 'fw', (k * .55, 1.5, RZ0 - 2.8), rad=(.28, .22, .2))
    # 얇은 커튼 + 리본 묶음
    for sg in (-1, 1):
        g = s.group()
        for k in range(5): s.add('cyl', 'sheer' if k % 2 else 'curt', (sg * (WX + .55 + k * .2), 0, RZ0 + .6 + (k % 2) * .08), r=.15, hgt=RY - .3, oid=g)
        s.add('ell', 'blue', (sg * (WX + .9), 2.5, RZ0 + .85), rad=(.6, .14, .2)); s.add('ell', 'blue2', (sg * (WX + .5), 2.5, RZ0 + .9), rad=(.2, .2, .12))
        for k in range(3): s.add('cyl', 'sheer', (sg * (WX - .2 - k * .2), 0, RZ0 + .4), r=.1, hgt=RY - .3, noline=True)
    # 꽃 덩굴: 창 아치 따라 흰·분홍 꽃 가득
    rng = np.random.default_rng(12)
    for k in range(70):
        a = math.pi * rng.random(); r_ = Rr + .3 + rng.uniform(-.15, .35)
        x = math.cos(a) * r_; y = cy + math.sin(a) * r_
        s.add('ell', ['fw', 'fp', 'fw', 'fr', 'leaf'][k % 5], (x, y, RZ0 + .45), rad=(.2, .18, .14))
    for sg in (-1, 1):
        for k in range(22):
            s.add('ell', ['fw', 'fp', 'leaf', 'fw'][k % 4], (sg * (WX + .35 + rng.uniform(-.2, .25)), cy - k * .2, RZ0 + .55), rad=(.17, .15, .12))
    # 천장 몰딩 + 벽 장식
    B(s, 'wains', (-(RX + WX + .5) / 2, .85, RZ0 + .05), ((RX - WX - .5) / 2, .85, .08), noline=True)
    B(s, 'wains', ((RX + WX + .5) / 2, .85, RZ0 + .05), ((RX - WX - .5) / 2, .85, .08), noline=True)
    for sg in (-1, 1): B(s, 'wains', (sg * (RX - .05), .85, (RZ0 + RZ1) / 2), (.08, .85, (RZ1 - RZ0) / 2), noline=True)
    B(s, 'gold', (0, 1.75, RZ0 + .12), (RX, .06, .12)); B(s, 'goldL', (0, RY - .12, RZ0 + .15), (RX, .14, .16))
    for sg in (-1, 1):
        B(s, 'gold', (sg * (RX - .12), 1.75, (RZ0 + RZ1) / 2), (.12, .06, (RZ1 - RZ0) / 2))
        B(s, 'goldL', (sg * (RX - .15), RY - .12, (RZ0 + RZ1) / 2), (.16, .14, (RZ1 - RZ0) / 2))
    # 큰 크리스탈 샹들리에
    cz_ = -1.6
    s.add('cyl', 'gold', (0, RY - .9, cz_), r=.03, hgt=.9)
    s.add('cyl', 'goldL', (0, RY - .03, cz_), r=1.2, hgt=.03, noline=True); s.add('tor', 'gold', (0, RY - .06, cz_), RR=1.2, r=.07)
    g = s.group()
    for lv, (y, R0, nn) in enumerate([(RY - 1.7, 1.3, 12), (RY - 1.3, .85, 8), (RY - 1.0, .45, 5)]):
        s.add('tor', 'gold', (0, y, cz_), RR=R0, r=.05, oid=g)
        for k in range(nn):
            a = k * 2 * math.pi / nn; x, z = math.cos(a) * R0, cz_ + math.sin(a) * R0
            s.add('cyl', 'wax', (x, y + .02, z), r=.04, hgt=.22)
            s.add('ell', 'flame', (x, y + .32, z), rad=(.03, .07, .03), cast=False, noline=True)
            for j in range(2): s.add('ell', 'crys' if (k + j) % 2 else 'crysP', (math.cos(a + .25) * (R0 - .05), y - .22 - j * .2, cz_ + math.sin(a + .25) * (R0 - .05)), rad=(.045, .09, .045), cast=False, noline=True)
    s.add('ell', 'crys', (0, RY - 2.1, cz_), rad=(.2, .32, .2), cast=False)
    s.lights.append(dict(type='pt', pos=np.array([0, RY - 1.5, cz_]), col=C('cr'), range=11, k=.8 * (.5 + .5 * e['lamp']), shadow=False))
    s.lights.append(dict(type='pt', pos=np.array([0, RY - 2.2, cz_ + 1]), col=SB, range=6, k=.35, shadow=False))
    # 캐노피 침대 (왼쪽 벽, 안쪽으로)
    bx, bz = -4.9, -4.2
    g = s.group()
    for dx in (-1.6, 1.6):
        for dz in (-1.3, 1.3): s.add('cyl', 'goldL', (bx + dx, 0, bz + dz), r=.09, hgt=4.8, oid=g, tag='bed')
    B(s, 'pink', (bx, 4.9, bz), (1.8, .16, 1.55), oid=g, tag='bed')
    for k in range(9): s.add('ell', 'lpink', (bx - 1.6 + k * .4, 4.65, bz + 1.55), rad=(.24, .24, .1), tag='bed')
    for k in range(9): s.add('ell', 'fw' if k % 2 else 'fp', (bx - 1.6 + k * .4, 4.95, bz + 1.6), rad=(.16, .14, .1), tag='bed')
    for sg in (-1, 1):
        for k in range(3): s.add('cyl', 'sheer' if k % 2 else 'curt', (bx + 1.65 - k * .14, .3, bz + sg * 1.4), r=.12, hgt=4.5, tag='bed')
        s.add('ell', 'blue', (bx + 1.6, 2.3, bz + sg * 1.4), rad=(.3, .1, .2))
    B(s, 'pp', (bx, .55, bz), (1.55, .3, 1.25), tag='bed')
    B(s, 'blanket', (bx + .35, .92, bz), (1.25, .14, 1.3), tag='bed')
    for dz in (-.55, .55): s.add('ell', 'pp', (bx - 1.15, 1.15, bz + dz), rad=(.28, .27, .5), tag='bed')
    s.add('ell', 'pink', (bx - .85, 1.1, bz), rad=(.24, .22, .34), tag='bed')
    B(s, 'pp', (bx - 1.65, 1.9, bz), (.1, 1.3, 1.3), tag='bed'); s.add('ell', 'goldL', (bx - 1.62, 3.2, bz), rad=(.12, .38, .7), tag='bed')
    B(s, 'blue', (bx + 2.3, .45, bz), (.34, .2, .9), tag='bed')
    # 화장대 + 둥근 거울 (뒷벽 왼쪽)
    vx = -5.3
    g = s.group()
    s.add('ell', 'goldL', (vx + 1.0, 3.2, RZ0 + .12), rad=(.75, .9, .1), oid=g, tag='mirror')
    s.add('ell', 'mirror', (vx + 1.0, 3.2, RZ0 + .18), rad=(.62, .76, .06), oid=g, tag='mirror')
    B(s, 'pp', (vx + 1.0, 1.35, RZ0 + .6), (1.0, .08, .45), tag='mirror'); B(s, 'lpink', (vx + 1.0, .95, RZ0 + .6), (.95, .32, .42), tag='mirror')
    for dx in (-.85, .85): s.add('cyl', 'gold', (vx + 1.0 + dx, 0, RZ0 + .8), r=.06, hgt=.65)
    s.add('cyl', 'glassv', (vx + .5, 1.43, RZ0 + .6), r=.1, hgt=.3, tag='mirror'); s.add('ell', 'crysP', (vx + .5, 1.8, RZ0 + .6), rad=(.08, .08, .08))
    s.add('cyl', 'blue', (vx + 1.0, 0, RZ0 + 1.5), r=.38, hgt=.62); s.add('ell', 'blue2', (vx + 1.0, .65, RZ0 + 1.5), rad=(.4, .12, .4))
    # 옷장 (오른쪽 뒤, 비스듬히)
    g = s.group()
    wxx, wzz = 5.6, -6.4; Rw = rot('y', -.5)
    B(s, 'pp', (wxx, 2.5, wzz), (1.2, 2.5, .55), R=Rw, oid=g, tag='wardrobe')
    B(s, 'gold', (wxx, 5.05, wzz), (1.3, .12, .62), R=Rw, oid=g, tag='wardrobe')
    s.add('ell', 'pink', (wxx, 5.35, wzz), rad=(.45, .32, .2), tag='wardrobe')
    for dx in (-.58, .58):
        c = np.array([wxx, 2.8, wzz]) + Rw @ np.array([dx, 0, .57])
        B(s, 'lpink', tuple(c), (.5, 1.6, .03), R=Rw, tag='wardrobe')
        c2 = np.array([wxx, 3.2, wzz]) + Rw @ np.array([dx, 0, .6])
        B(s, 'mirror', tuple(c2), (.3, .8, .02), R=Rw, tag='wardrobe')
    # 피아노 (오른쪽 가운데, 베이비블루)
    px_, pz = 4.6, -2.4
    g = s.group()
    B(s, 'blue', (px_, 1.35, pz), (.75, .3, 1.5), oid=g, tag='piano')
    B(s, 'blue', (px_ + .2, 2.1, pz - .6), (.5, .06, .9), R=rot('x', -.5), oid=g, tag='piano')
    B(s, 'key', (px_ - .85, 1.5, pz), (.14, .06, 1.3), tag='piano')
    for dz in (-1.2, 1.2): s.add('cyl', 'goldL', (px_ - .4, 0, pz + dz), r=.08, hgt=1.05, oid=g)
    B(s, 'pink', (px_ - 1.7, .55, pz), (.35, .1, .6), tag='piano')
    for k in range(3):
        s.add('cyl', 'wax', (px_ + .3, 1.65, pz + .6 + k * .2), r=.04, hgt=.3 + k * .08); s.add('ell', 'flame', (px_ + .3, 2.03 + k * .08, pz + .6 + k * .2), rad=(.03, .07, .03), cast=False, noline=True)
    # 꽃 무더기 (흰·분홍 가득)
    def bouquet(x, y, z, r, n, tag=None):
        for k in range(n):
            a = rng.uniform(0, 2 * math.pi); rr = r * math.sqrt(rng.random())
            s.add('ell', ['fw', 'fp', 'fw', 'fr', 'leaf', 'fw'][k % 6], (x + math.cos(a) * rr, y + rng.uniform(-r * .5, r * .6), z + math.sin(a) * rr * .6), rad=(.16, .15, .15), tag=tag)
    def vase(x, z, sc=1.0, m='blue', tag=None):
        s.add('cyl', m, (x, 0, z), r=.3 * sc, hgt=1.2 * sc, tag=tag); s.add('cyl', 'gold', (x, 1.2 * sc, z), r=.42 * sc, hgt=.08, tag=tag)
        s.add('ell', 'glassv', (x, 1.6 * sc, z), rad=(.28 * sc, .35 * sc, .28 * sc), tag=tag)
        bouquet(x, 2.25 * sc, z, .7 * sc, int(26 * sc), tag)
    vase(WX + 1.6, RZ0 + 1.3, 1.0, 'blue', 'flower'); vase(-WX - 1.6, RZ0 + 2.6, .85, 'lpink')
    bouquet(vx + 1.6, 1.75, RZ0 + .55, .45, 16)
    # 구석 꽃 벽 (오른쪽 앞 기둥 위로 쏟아지는 꽃)
    for k in range(60):
        y = rng.uniform(1.9, RY - .3) - max(0, (k - 40)) * .05; z = rng.uniform(-.8, 1.6)
        s.add('ell', ['fw', 'fp', 'fw', 'leaf', 'fr'][k % 5], (RX - .2, y, z), rad=(.1, .13, .13))
    # 티 테이블 + 의자 (오른쪽 앞)
    tx, tz = 4.4, 1.4
    g = s.group()
    s.add('cyl', 'goldL', (tx, 0, tz), r=.12, hgt=1.25, oid=g, tag='tea'); s.add('cyl', 'pp', (tx, 1.25, tz), r=1.05, hgt=.08, oid=g, tag='tea')
    s.add('cyl', 'lpink', (tx, 1.33, tz), r=.98, hgt=.03, oid=g, tag='tea')
    s.add('cyl', 'cake', (tx - .25, 1.36, tz - .15), r=.36, hgt=.42, tag='tea'); s.add('cyl', 'pp', (tx - .25, 1.78, tz - .15), r=.38, hgt=.05, tag='tea')
    s.add('ell', 'berry', (tx - .25, 1.92, tz - .15), rad=(.09, .09, .09), tag='tea')
    for dx, dz in ((.45, .4), (.55, -.4), (-.35, .6)):
        s.add('cyl', 'goldL', (tx + dx, 1.36, tz + dz), r=.22, hgt=.02, tag='tea'); s.add('cyl', 'pp', (tx + dx, 1.38, tz + dz), r=.12, hgt=.15, tag='tea')
        s.add('cyl', 'rose', (tx + dx, 1.5, tz + dz), r=.09, hgt=.02, noline=True)
    s.add('ell', 'glassv', (tx + .3, 1.62, tz - .25), rad=(.22, .26, .22), tag='tea'); bouquet(tx + .3, 2.0, tz - .25, .3, 10, 'tea')
    for sg in (-1, 1):
        cx_ = tx + sg * 1.6
        g3 = s.group()
        B(s, 'blue' if sg > 0 else 'pink', (cx_, .75, tz), (.5, .14, .5), oid=g3)
        B(s, 'blue' if sg > 0 else 'pink', (cx_ + sg * .45, 1.45, tz), (.08, .6, .48), oid=g3)
        s.add('ell', 'goldL', (cx_ + sg * .48, 2.05, tz), rad=(.1, .12, .45), oid=g3)
        for dx in (-.4, .4):
            for dz in (-.4, .4): s.add('cyl', 'goldL', (cx_ + dx, 0, tz + dz), r=.04, hgt=.62, oid=g3)
    # 러그 + 긴 의자 (왼쪽 앞)
    s.add('ell', 'rug', (-.2, .01, 2.3), rad=(3.2, .04, 1.8))
    g = s.group()
    B(s, 'pink', (-4.4, .6, 2.4), (1.2, .22, .55), oid=g); B(s, 'pink', (-5.45, 1.1, 2.4), (.15, .55, .55), oid=g)
    s.add('ell', 'blue', (-4.0, .95, 2.4), rad=(.35, .18, .3)); s.add('ell', 'lpink', (-4.7, .95, 2.3), rad=(.32, .2, .3))
    for dx in (-1.0, 1.0):
        for dz in (-.4, .4): s.add('cyl', 'goldL', (-4.4 + dx, 0, 2.4 + dz), r=.05, hgt=.4, oid=g)
    vase(-5.8, 4.4, .7, 'pp')
    # 빛: 밝고 맑게
    vol = lights_common(s, e, 0, mixc('lp', 'pp', .45) * .98, mixc('lp', 'pk', .3) * .88, mixc('cr', 'pk', .25), .03, k=.55)
    s.lights.append(dict(type='dir', dir=(.1, .5, 1), col=mixc('pp', 'lp', .3), k=.14, shadow=False))
    s.render(ao_n=6, ao_r=.7, bloom=(.84, 1.6, 6.0, .38), dither=.04, vol=vol)
    dust(s, C('cr'), 18)
    s.out = teal_arr(s.out, 26)
    return s


if __name__ == '__main__':
    T = sys.argv[1].split(','); Wt = sys.argv[2].split(',')
    hot = None
    for t in T:
        for w in Wt:
            t0 = time.time(); s = roman(t, w)
            hot = finish(s, f'room-r-{t}-{w}', ['mirror', 'wardrobe', 'piano', 'tea', 'flower', 'bed', 'win'])
            print(t, w, round(time.time() - t0, 1), flush=True)
    json.dump(hot, open('/tmp/hot-r5.json', 'w')); print(hot)
