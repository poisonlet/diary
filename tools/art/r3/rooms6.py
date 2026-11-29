# 로망의 방 v3 — 밝고 맑은 분홍 · 큰 스테인드글라스 창 · 대리석 반사 · 꽃 · 베이비블루
import sys, math, json, time
sys.path.insert(0, '/home/claude/art/r3')
import numpy as np
from engine import *
from mats import *
from env import env
from teal import teal_arr
from trees import tuft as tuft_mat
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
    s.palette = make_palette(pinkramp + [(186, 222, 250), (146, 196, 240), (166, 210, 246), (206, 232, 252), (214, 196, 244), (236, 222, 250), (255, 236, 200), (240, 206, 150), (255, 250, 240), (250, 238, 220), (236, 210, 160), (214, 176, 110), (190, 150, 90), (176, 64, 104)],
                             keys='pk lp pp ro wi cr mi gr lg mo'.split(), md=60, shades=False)
    s.camera((0, 3.1, 8.8), (0, 2.95, -8), fov=49)
    s.lstep, s.bandd = .1, .6
    s.olA, s.olB, s.olS = .5, .2, 1.45
    s.sky = e['sky']; s.skyglow = True; s.skyk = 1.0
    sd = e['sdir']
    s.mats.update({
        'back': holo_wall([SB2, mixc('lp', 'pk', .3), LAV * .95, mixc('mi', 'pp', .2), mixc('pk', 'lp', .3), SB2 * .5 + LAV * .5], np.array([226, 190, 120]) / 255, .9, .22), 'side': holo_wall([SB2, mixc('lp', 'pk', .3), LAV * .95, mixc('mi', 'pp', .2), mixc('pk', 'lp', .3), SB2 * .5 + LAV * .5], np.array([226, 190, 120]) / 255, .9, .22),
        'floor': floor_mat(sd, e['sk']), 'ceil': sky_ceiling(),
        'wains': panels(mixc('pp', 'lp', .3), mixc('sa', 'cr', .4)), 'gold': solid(mixc('sa', 'cr', .5), .1, 6), 'goldL': solid(mixc('cr', 'pp', .3), .05, 6),
        'stain': stain_mat(.42 if t != 'night' else .2), 'sheer': solid(mixc('pp', 'lp', .3), .02), 'curt': stripes('pk', mixc('pk', 'lp', .4), .2, 0),
        'pp': solid('pp', .02), 'lpink': solid('lp', .02), 'pink': solid(mixc('pk', 'lp', .45), .03, 4), 'rose': solid(mixc('pk', 'ro', .35), .04, 4),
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
    # ---- 앤티크 가구 ----
    s.mats.update({'gold': solid(np.array([226, 186, 110]) / 255, .1, 6), 'goldL': solid(np.array([240, 210, 140]) / 255, .06, 6), 'tuft': tufted(mixc('pk', 'lp', .35), mixc('ro', 'pk', .4)), 'tuftL': tufted(mixc('lp', 'pp', .35), mixc('pk', 'lp', .4)),
                   'ivory': emit(np.array([255, 250, 238]) / 255, .2, alb=np.array([255, 250, 238]) / 255), 'ivoryD': emit(np.array([248, 234, 214]) / 255, .15, alb=np.array([248, 234, 214]) / 255), 'quilt': stripes(mixc('pk', 'lp', .2), mixc('lp', 'pp', .4), .16, 2),
                   'ruffle': solid(mixc('lp', 'pp', .25), .03), 'perf1': emit(LAV, .3, alb=LAV), 'perf2': emit(C('pk'), .3, alb=C('pk')), 'perf3': emit(SB, .3, alb=SB),
                   'globe': solid(SB2, .25, 4, c2=mixc('mi', 'gr', .3)), 'harp': solid(mixc('sa', 'cr', .55), .06, 6), 'string': solid('pp', 0)})
    def leg(x, z, h, dx, dz, m='goldL', r=.06, g=None):
        R = rot('y', math.atan2(dx, dz)) @ rot('x', -.18)
        s.add('cyl', m, (x, .08, z), R=R, r=r, hgt=h - .08, oid=g)
        s.add('ell', m, (x + dx * .05, .07, z + dz * .05), rad=(r * 1.5, .07, r * 1.5), oid=g)
        s.add('ell', m, (x - dx * .06, h * .78, z - dz * .06), rad=(r * 1.4, r * 2, r * 1.4), oid=g)
    def crest(x, y, z, w, m='gold', ax='z'):
        R = rot('x', math.pi / 2) if ax == 'z' else rot('z', math.pi / 2) @ rot('x', math.pi / 2)
        s.add('tor', m, (x, y, z), R=R, RR=w, r=.06)
        s.add('ell', m, (x, y + w + .1, z), rad=(.1, .16, .1))
        for sg in (-1, 1):
            off = np.array([sg * w * 1.1, -.05, 0]) if ax == 'z' else np.array([0, -.05, sg * w * 1.1])
            s.add('ell', m, tuple(np.array([x, y, z]) + off), rad=(.09, .09, .09))
    # 침대: 왕관 캐노피 + 단추 누빔 머리판 (왼쪽 벽)
    bx, bz = -5.0, -4.0
    g = s.group()
    B(s, 'tuft', (bx - 1.62, 1.9, bz), (.1, 1.2, 1.35), oid=g, tag='bed')
    s.add('ell', 'tuft', (bx - 1.62, 3.0, bz), rad=(.1, .7, 1.35), oid=g, tag='bed')
    s.add('tor', 'gold', (bx - 1.55, 3.0, bz), R=rot('z', math.pi / 2), RR=1.38, r=.06)
    crest(bx - 1.55, 3.75, bz, .32, ax='x')
    B(s, 'ivoryD', (bx, .45, bz), (1.55, .25, 1.3), tag='bed')
    B(s, 'ivory', (bx, .78, bz), (1.5, .14, 1.26), tag='bed')
    B(s, 'quilt', (bx + .45, .98, bz), (1.15, .1, 1.34), tag='bed')
    for k in range(13): s.add('ell', 'ruffle', (bx - .7 + k * .2, .82, bz + 1.36), rad=(.13, .14, .06), tag='bed')
    for dz in (-.6, .6): s.add('ell', 'tuftL', (bx - 1.15, 1.2, bz + dz), rad=(.3, .3, .5), tag='bed')
    s.add('ell', 'rose', (bx - .8, 1.2, bz), rad=(.2, .24, .3), tag='bed')
    B(s, 'tuft', (bx + 1.62, 1.0, bz), (.08, .55, 1.3), oid=g, tag='bed'); crest(bx + 1.6, 1.62, bz, .18, ax='x')
    for dx in (-1.55, 1.55):
        for dz in (-1.25, 1.25): s.add('cyl', 'goldL', (bx + dx, 0, bz + dz), r=.07, hgt=.4 if dx > 0 else 3.2)
    # 왕관 캐노피 (천장에서)
    s.add('cyl', 'gold', (bx - .9, RY - .9, bz), r=.03, hgt=.9)
    s.add('cone', 'pink', (bx - .9, RY - 1.6, bz), r=.75, hgt=.7); s.add('tor', 'gold', (bx - .9, RY - 1.6, bz), RR=.75, r=.07)
    s.add('ell', 'gold', (bx - .9, RY - .85, bz), rad=(.12, .14, .12))
    for k in range(10):
        a = k * 2 * math.pi / 10
        if math.cos(a) > .55 or math.sin(a) > -.2: continue
        s.add('cyl', 'curt' if k % 2 else 'sheer', (bx - .9 + math.cos(a) * .72, 1.3, bz + math.sin(a) * 1.1), r=.13, hgt=RY - 2.9, tag='bed')
    # 화장대: 곡선 다리 + 금테 타원 거울 (뒷벽 왼쪽)
    vx = -4.1
    g = s.group()
    B(s, 'ivory', (vx, 1.3, RZ0 + .6), (1.0, .07, .42), oid=g, tag='mirror')
    B(s, 'ivoryD', (vx, 1.05, RZ0 + .55), (.95, .2, .38), oid=g, tag='mirror')
    for dx in (-.5, 0, .5): s.add('ell', 'gold', (vx + dx, 1.05, RZ0 + .94), rad=(.05, .05, .03))
    for dx, dz in ((-.85, -.3), (.85, -.3), (-.85, .3), (.85, .3)): leg(vx + dx, RZ0 + .55 + dz, .85, dx, dz, g=g)
    s.add('ell', 'goldL', (vx, 2.65, RZ0 + .2), rad=(.62, .95, .08), tag='mirror')
    s.add('ell', 'mirror', (vx, 2.65, RZ0 + .26), rad=(.5, .82, .05), tag='mirror')
    crest(vx, 3.62, RZ0 + .2, .22)
    for k, (dx, m) in enumerate([(-.7, 'perf1'), (-.5, 'perf2'), (.55, 'perf3'), (.75, 'perf1')]):
        s.add('ell', m, (vx + dx, 1.5, RZ0 + .62), rad=(.09, .14, .09)); s.add('ell', 'goldL', (vx + dx, 1.67, RZ0 + .62), rad=(.04, .05, .04))
    g2 = s.group()
    s.add('cyl', 'tuftL', (vx, .5, RZ0 + 1.5), r=.38, hgt=.2, oid=g2); s.add('ell', 'tuftL', (vx, .72, RZ0 + 1.5), rad=(.38, .1, .38), oid=g2)
    for a in range(4): leg(vx + math.cos(a * 1.57 + .78) * .3, RZ0 + 1.5 + math.sin(a * 1.57 + .78) * .3, .5, math.cos(a * 1.57 + .78), math.sin(a * 1.57 + .78), r=.04, g=g2)
    # 옷장 (오른쪽 뒤): 둥근 지붕 장식 + 금테
    g = s.group()
    wxx, wzz = 5.7, -6.5; Rw = rot('y', -.5)
    B(s, 'ivory', (wxx, 2.5, wzz), (1.2, 2.2, .55), R=Rw, oid=g, tag='wardrobe')
    s.add('ell', 'ivory', (wxx, 4.7, wzz), R=Rw, rad=(1.2, .45, .55), oid=g, tag='wardrobe')
    crest(wxx, 5.15, wzz + .1, .3)
    for dx in (-.58, .58):
        c = np.array([wxx, 2.7, wzz]) + Rw @ np.array([dx, 0, .57])
        B(s, 'lpink', tuple(c), (.5, 1.65, .03), R=Rw, tag='wardrobe')
        c2 = np.array([wxx, 2.9, wzz]) + Rw @ np.array([dx, 0, .6])
        B(s, 'mirror', tuple(c2), (.32, 1.0, .02), R=Rw, tag='wardrobe')
        c3 = np.array([wxx, 2.6, wzz]) + Rw @ np.array([dx * .15, 0, .64]); s.add('ell', 'gold', tuple(c3), rad=(.05, .1, .05))
    for dx in (-1.0, 1.0):
        c = np.array([wxx, 0, wzz]) + Rw @ np.array([dx, 0, .3]); leg(c[0], c[2], .32, dx, .5, r=.08)
    # 흰 그랜드 피아노 + 하프 (오른쪽 가운데, 둥근 러그 위)
    px_, pz = 4.5, -2.2
    s.add('ell', 'rug', (px_ - .2, .012, pz + .2), rad=(2.2, .02, 1.7))
    g = s.group()
    B(s, 'ivory', (px_, 1.3, pz), (.8, .28, 1.2), oid=g, tag='piano')
    s.add('ell', 'ivory', (px_ + .1, 1.3, pz - 1.1), rad=(.75, .28, .75), oid=g, tag='piano')
    B(s, 'gold', (px_, 1.04, pz), (.82, .04, 1.22))
    B(s, 'ivoryD', (px_ + .25, 2.1, pz - .4), (.6, .04, 1.2), R=rot('z', -.55), oid=g, tag='piano')
    s.add('cyl', 'gold', (px_ - .2, 1.58, pz - .4), r=.025, hgt=.7, R=rot('z', -.3))
    B(s, 'key', (px_ - .9, 1.42, pz + .2), (.14, .06, 1.0), tag='piano')
    B(s, 'ivoryD', (px_ - .75, 1.75, pz + .2), (.04, .2, .5), tag='piano')
    for dx, dz in ((-.6, .9), (-.6, -.7), (.6, -1.3)): leg(px_ + dx, pz + dz, 1.02, dx, dz, r=.08)
    B(s, 'tuft', (px_ - 1.9, .6, pz + .2), (.35, .1, .55)); [leg(px_ - 1.9 + ddx, pz + .2 + ddz, .5, ddx, ddz, r=.04) for ddx in (-.25, .25) for ddz in (-.4, .4)]
    hx, hz = px_ - .6, pz + 1.9
    s.add('cyl', 'harp', (hx, 0, hz), r=.06, hgt=2.2); s.add('cyl', 'harp', (hx + .2, 1.95, hz), r=.05, hgt=.9, R=rot('z', -1.2))
    s.add('tor', 'harp', (hx + .45, 1.2, hz), R=rot('x', math.pi / 2), RR=.55, r=.04)
    for k in range(5): s.add('cyl', 'string', (hx + .1 + k * .12, .25 + k * .05, hz), r=.008, hgt=1.6 - k * .2, noline=True)
    s.add('ell', 'gold', (hx, .1, hz), rad=(.22, .1, .2))
    # 지구본 · 작은 탁자
    s.add('cyl', 'goldL', (-2.6, 0, -6.6), r=.05, hgt=.9); s.add('cyl', 'ivory', (-2.6, .9, -6.6), r=.4, hgt=.06)
    s.add('ell', 'globe', (-2.6, 1.3, -6.6), rad=(.28, .28, .28)); s.add('tor', 'gold', (-2.6, 1.3, -6.6), R=rot('z', .4) @ rot('x', math.pi / 2), RR=.32, r=.025)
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
    # 티 트롤리 (오른쪽 앞) + 안락의자
    tx, tz = 4.6, 2.2
    g = s.group()
    for y in (.55, 1.3): B(s, 'ivory', (tx, y, tz), (.75, .05, .45), oid=g, tag='tea')
    for dx in (-.7, .7):
        for dz in (-.4, .4): s.add('cyl', 'goldL', (tx + dx, .12, tz + dz), r=.04, hgt=1.25, oid=g)
    for dx in (-.7, .7): s.add('tor', 'gold', (tx + dx, .12, tz + .4), R=rot('z', math.pi / 2), RR=.12, r=.03)
    s.add('cyl', 'goldL', (tx + .78, 1.3, tz - .45), r=.03, hgt=.9, R=rot('x', math.pi / 2))
    s.add('cyl', 'cake', (tx - .3, 1.35, tz), r=.3, hgt=.35, tag='tea'); s.add('cyl', 'pp', (tx - .3, 1.7, tz), r=.32, hgt=.04, tag='tea'); s.add('ell', 'berry', (tx - .3, 1.82, tz), rad=(.08, .08, .08), tag='tea')
    s.add('ell', 'ivory', (tx + .3, 1.55, tz - .1), rad=(.24, .22, .24), tag='tea'); s.add('ell', 'gold', (tx + .3, 1.8, tz - .1), rad=(.07, .06, .07), tag='tea')
    s.add('cyl', 'ivory', (tx + .62, 1.5, tz - .1), r=.04, hgt=.25, R=rot('z', -.9), tag='tea')
    for dx in (-.4, .3):
        s.add('cyl', 'goldL', (tx + dx, .6, tz + .15), r=.18, hgt=.02); s.add('cyl', 'ivory', (tx + dx, .62, tz + .15), r=.1, hgt=.12)
    s.add('cyl', 'goldL', (tx + .35, 1.35, tz + .25), r=.2, hgt=.02, tag='tea'); s.add('cyl', 'ivory', (tx + .35, 1.37, tz + .25), r=.11, hgt=.13, tag='tea')
    g3 = s.group(); cx_ = tx - 1.9
    B(s, 'tuft', (cx_, .7, tz), (.5, .14, .5), oid=g3)
    s.add('ell', 'tuft', (cx_ + .45, 1.5, tz), rad=(.1, .7, .5), oid=g3); s.add('tor', 'goldL', (cx_ + .45, 1.5, tz), R=rot('z', math.pi / 2), RR=.52, r=.04)
    for sg in (-1, 1): s.add('ell', 'pink', (cx_, 1.0, tz + sg * .5), rad=(.5, .1, .09), oid=g3)
    for dx, dz in ((-.4, -.4), (-.4, .4), (.4, -.4), (.4, .4)): leg(cx_ + dx, tz + dz, .6, dx, dz, r=.04, g=g3)
    # ---- 빈 곳 채우기: 옷 행거 · 구두 상자 · 구두 · 로망 초상화 · 벚꽃 화분 · 꽃 병풍 ----
    s.mats.update({'portrait': picture('/home/claude/app6/img/pink-c.png'), 'dress1': solid(mixc('pk', 'lp', .3), .05, 5), 'dress2': solid(LAV, .05, 5), 'dress3': solid(SB, .05, 5), 'dress4': solid(mixc('pp', 'lp', .3), .05, 5), 'dress5': solid(mixc('ro', 'pk', .5), .05, 5),
                   'sbox': stripes(mixc('lp', 'pp', .3), mixc('pk', 'lp', .3), .12, 0), 'shoe': solid(mixc('ro', 'pk', .4), .05, 6), 'shoeG': solid(np.array([236, 200, 130]) / 255, .05, 6),
                   'scr': crown_panel(mixc('lp', 'pk', .15), np.array([236, 200, 130]) / 255, 'ro'),
                   'sak': tuft_mat(mixc('pk', 'lp', .3), mixc('lp', 'pp', .3), 'pp')})
    # 로망 초상화 (왼쪽 벽)
    g = s.group()
    B(s, 'goldL', (-RX + .1, 4.3, -.4), (.08, .9, .75), oid=g)
    B(s, 'portrait', (-RX + .16, 4.3, -.4), (.04, .78, .62), oid=g, noline=True)
    crest(-RX + .14, 5.35, -.4, .18, ax='x')
    for dz in (-.85, .85): s.add('ell', 'fp', (-RX + .2, 5.1, -.4 + dz), rad=(.1, .14, .14))
    # 분홍 옷 행거 (왼쪽 벽 앞)
    hx0, hz0, hz1 = -RX + .7, -1.6, .6
    for z in (hz0, hz1): s.add('cyl', 'goldL', (hx0, 0, z), r=.05, hgt=3.0); s.add('ell', 'goldL', (hx0, 3.05, z), rad=(.09, .09, .09))
    s.add('cyl', 'goldL', (hx0, 2.95, hz0), R=rot('x', math.pi / 2), r=.035, hgt=hz1 - hz0)
    for z in (hz0, hz1): s.add('cyl', 'goldL', (hx0 - .35, .05, z), R=rot('z', math.pi / 2), r=.03, hgt=.7)
    for k, m in enumerate(['dress1', 'dress3', 'dress4', 'dress2', 'dress5', 'dress1']):
        z = hz0 + .3 + k * .38
        s.add('cyl', 'goldL', (hx0, 2.82, z), R=rot('x', math.pi / 2), r=.015, hgt=.3)
        B(s, m, (hx0, 2.45, z), (.16, .35, .1))
        s.add('cone', m, (hx0, 1.05, z), r=.32, hgt=1.15)
        s.add('ell', m, (hx0, 2.05, z), rad=(.17, .12, .12))
    # 구두 상자 + 구두
    for k, (x, z, y) in enumerate([(-5.9, 1.6, 0), (-5.9, 1.6, .42), (-5.3, 2.3, 0), (-5.9, 1.6, .84), (-5.3, 2.3, .42)]):
        B(s, 'sbox', (x, y + .2, z), (.42, .2, .3)); B(s, 'lpink', (x, y + .41, z), (.44, .02, .32))
    for k, (x, z, m) in enumerate([(-4.6, 2.6, 'shoe'), (-4.35, 2.65, 'shoe'), (-4.0, 1.9, 'shoeG'), (-3.8, 2.0, 'shoeG')]):
        s.add('ell', m, (x, .1, z), rad=(.09, .08, .2)); s.add('cyl', m, (x, 0, z - .14), r=.025, hgt=.18); s.add('ell', 'fp', (x, .18, z + .1), rad=(.05, .04, .04))
    # 벚꽃 화분 나무 (왼쪽 안쪽)
    tx2, tz2 = -2.4, -6.8
    s.add('cyl', 'lpink', (tx2, 0, tz2), r=.38, hgt=.6); s.add('tor', 'goldL', (tx2, .6, tz2), RR=.38, r=.05)
    s.add('cyl', 'shoeG', (tx2, .6, tz2), r=.07, hgt=1.4, R=rot('z', .1))
    rng2 = np.random.default_rng(31)
    for k in range(26):
        a = rng2.uniform(0, 6.28); r = rng2.uniform(0, .75); y = 2.2 + rng2.uniform(-.4, .5)
        s.add('ell', 'sak' if k % 3 else 'fw', (tx2 + math.cos(a) * r, y, tz2 + math.sin(a) * r * .7), rad=(.2, .17, .18))
    # 왕관 무늬 병풍 (침대 발치 앞)
    for k in range(3):
        a = .35 * (1 if k % 2 else -1)
        B(s, 'scr', (-3.0 + k * .02, 1.25, .2 + k * .78), (.04, 1.2, .38), R=rot('y', a))
        B(s, 'goldL', (-3.0 + k * .02, 2.48, .2 + k * .78), (.05, .05, .4), R=rot('y', a))
    # 둥근 러그 (가운데) + 쿠션
    s.add('ell', 'rug', (-.2, .01, 2.3), rad=(3.2, .04, 1.8))
    s.add('ell', 'tuftL', (-4.0, .3, 3.6), rad=(.55, .28, .45)); s.add('ell', 'rose', (-3.4, .25, 4.1), rad=(.45, .23, .4))
    vase(-5.8, 4.4, .7, 'ivory')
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
