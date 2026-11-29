# 말런의 방 / 로망의 방 — 2.5D 픽셀
import sys, math, json, time
sys.path.insert(0, '/home/claude/art/r3')
import numpy as np
from engine import *
from mats import *
from PIL import Image

RX, RY, RZ0, RZ1 = 7.0, 6.4, -8.0, 9.0   # 방 크기


def B(s, mat, c, h, **k): return s.add('box', mat, c, h=h, **k)


def shell(s, back, side, floor, ceil, win, beam=None):
    wx0, wx1, wy0, wy1 = win
    t = .4
    # 뒷벽 (창 구멍)
    B(s, back, (0, RY / 2, RZ0 - t), (RX, RY / 2 + .2, t), tag='wall', oid=1, noline=True) if False else None
    g = s.group()
    B(s, back, ((-RX + wx0) / 2, RY / 2, RZ0 - t), ((wx0 + RX) / 2, RY / 2 + .2, t), oid=g, noline=True)
    B(s, back, ((RX + wx1) / 2, RY / 2, RZ0 - t), ((RX - wx1) / 2, RY / 2 + .2, t), oid=g, noline=True)
    B(s, back, ((wx0 + wx1) / 2, wy0 / 2, RZ0 - t), ((wx1 - wx0) / 2, wy0 / 2, t), oid=g, noline=True)
    B(s, back, ((wx0 + wx1) / 2, (wy1 + RY) / 2 + .1, RZ0 - t), ((wx1 - wx0) / 2, (RY - wy1) / 2 + .1, t), oid=g, noline=True)
    B(s, side, (-RX - t, RY / 2, (RZ0 + RZ1) / 2), (t, RY / 2 + .2, (RZ1 - RZ0) / 2 + .5), oid=g, noline=True)
    B(s, side, (RX + t, RY / 2, (RZ0 + RZ1) / 2), (t, RY / 2 + .2, (RZ1 - RZ0) / 2 + .5), oid=g, noline=True)
    B(s, floor, (0, -t, (RZ0 + RZ1) / 2), (RX + .5, t, (RZ1 - RZ0) / 2 + 1), oid=g, noline=True)
    B(s, ceil, (0, RY + t, (RZ0 + RZ1) / 2), (RX + .5, t, (RZ1 - RZ0) / 2 + 1), oid=g, noline=True)


def finish(s, name, hot):
    t0 = time.time()
    out = s.out
    Image.fromarray(out).save(f'/home/claude/app6/img/house/{name}.png')
    # 핫스팟 (태그별 화면 영역 %)
    tags = np.array([p.tag or '' for p in s.prims] + [''])[s.pi].reshape(s.H, s.W)
    res = {}
    for k in hot:
        ys, xs = np.nonzero(tags == k)
        if len(xs):
            x0, x1, y0, y1 = xs.min(), xs.max(), ys.min(), ys.max()
            res[k] = [round(x0 / s.W * 100, 1), round(y0 / s.H * 100, 1), round((x1 - x0 + 1) / s.W * 100, 1), round((y1 - y0 + 1) / s.H * 100, 1)]
    return res


def malrun():
    s = Scene(320, 180)
    s.camera((0, 3.0, 8.6), (0, 2.7, -8), fov=48)
    wall = mixc('fo', 'mo', .25); wallS = mixc('fo', 'dp', .3)
    s.mats.update({
        'back': bricks(mixc('mo', 'sg', .3), mixc('fo', 'dp', .4), .9, .42, c2=mixc('fo', 'mo', .5)),
        'side': planks(mixc('fo', 'mo', .2), mixc('dp', 'fo', .3), w=.6, L=9, axis='v', c2=mixc('fo', 'dp', .2)),
        'floor': planks(mixc('br', 'sa', .15), mixc('dk', 'br', .3), w=.5, L=2.6, c2=mixc('br', 'dk', .3)),
        'ceil': planks(mixc('dp', 'fo', .4), 'dp', w=.7, L=5),
        'wood': solid(mixc('br', 'dk', .25), .2, 4, c2=mixc('br', 'sa', .2)),
        'woodL': solid(mixc('br', 'sa', .25), .15, 4),
        'stone': bricks(mixc('sg', 'pa', .25), mixc('ol', 'br', .4), .55, .3, c2=mixc('sg', 'ol', .4)),
        'soot': solid(C('dp') * .35, .3, 3),
        'fire': emit('ro', 1.0), 'fire2': emit(mixc('cr','pk',.3), 1.3),
        'iron': solid(mixc('dp', 'g', .35), .15, 6),
        'brew': emit('lg', 1.4, alb='lg'), 'bub': emit('mi', 1.8),
        'sky': emit('dp', .0), 'moon': emit('cr', 2.4),
        'rug': rings([mixc('mo', 'gr', .45), 'mo', mixc('mo', 'lg', .3), mixc('fo', 'mo', .3), 'lg'], 1.0),
        'cush': solid('pk', .1, 3), 'frog': solid('lg', .08, 4), 'eye': solid('cr', 0), 'pupil': solid('dp', 0),
        'teapot': solid('gr', .1, 4), 'cup': solid('cr2', .05), 'glass': emit('mi', .9, alb='mi'),
        'straw': solid('sa', .25, 8, c2=mixc('sa', 'br', .4)), 'band': solid('wi', .05),
        'herb': solid('gr', .3, 6, c2='lg'), 'twine': solid('sa', 0),
        'brass': solid(mixc('sa', 'br', .2), .1, 5), 'wax': solid('cr', .05), 'flame': emit('cr', 3.0),
        'web': solid(mixc('pa', 'fo', .3), 0),
    })
    wx0, wx1, wy0, wy1 = -1.8, 1.8, 2.0, 5.2
    shell(s, 'back', 'side', 'floor', 'ceil', (wx0, wx1, wy0, wy1))
    # 창 테두리 + 뾰족 아치
    g = s.group()
    for x in (wx0 - .12, wx1 + .12): B(s, 'wood', (x, (wy0 + wy1) / 2, RZ0 - .05), (.14, (wy1 - wy0) / 2 + .1, .2), oid=g)
    B(s, 'woodL', (0, wy0 - .12, RZ0 + .05), ((wx1 - wx0) / 2 + .35, .1, .32), oid=g, tag='moon')
    for sg in (-1, 1):
        B(s, 'back', (sg * 1.05, wy1 - .02, RZ0 - .3), (1.15, .62, .3), R=rot('z', -sg * .6), oid=g)
    B(s, 'wood', (0, (wy0 + wy1) / 2 + .1, RZ0 - .2), (.09, (wy1 - wy0) / 2, .06), oid=g)
    B(s, 'wood', (0, 3.5, RZ0 - .2), ((wx1 - wx0) / 2, .08, .06), oid=g)
    # 창 밖: 하늘판 + 달
    s.add('ell', 'moon', (2.0, 6.3, -26), rad=(1.0, 1.0, .3), cast=False, tag='moon', noline=True)
    def nightsky(D):
        e = np.clip(D[:, 1] * 2.2, 0, 1)[:, None]
        c = mixc('dp', 'fo', .5)[None] * (1 - e) + C('dp')[None] * e
        st = (hash1(D[:, 0] * 260, D[:, 1] * 260, 1) > .985)[:, None]
        return np.where(st, C('cr')[None], c)
    s.sky = nightsky
    # 천장 들보
    for z in (-6.5, -3.5, -.5, 2.5, 5.5):
        B(s, 'wood', (0, RY - .2, z), (RX, .22, .2))
    # 벽난로 (왼쪽 뒤)
    fx, fz = -3.9, RZ0 + .55
    g = s.group()
    B(s, 'stone', (fx - 1.55, 1.4, fz), (.4, 1.4, .55), oid=g)
    B(s, 'stone', (fx + 1.55, 1.4, fz), (.4, 1.4, .55), oid=g)
    B(s, 'stone', (fx, 3.05, fz), (2.05, .3, .6), oid=g)
    B(s, 'woodL', (fx, 3.42, fz + .05), (2.25, .08, .72), oid=g)
    B(s, 'stone', (fx, 4.8, fz - .1), (1.5, 1.5, .4), oid=g)
    B(s, 'soot', (fx, 1.4, fz - .35), (1.2, 1.4, .1), noline=True)
    B(s, 'stone', (fx, .1, fz + .4), (2.2, .1, 1.0))
    for i, (dx, hh, m) in enumerate([(-.5, 1.1, 'fire'), (0, 1.5, 'fire'), (.5, 1.0, 'fire'), (-.2, .8, 'fire2'), (.25, .9, 'fire2')]):
        s.add('cone', m, (fx + dx, .2, fz + .15), r=.42 if m == 'fire' else .24, hgt=hh, cast=False, noline=True)
    s.lights.append(dict(type='pt', pos=np.array([fx, 1.0, fz + 1.4]), col=mixc('pk', 'cr', .4) * 255, range=8, k=1.4, shadow=True))
    # 가마솥
    cx, cz = -.9, -4.6
    g = s.group()
    s.add('ell', 'iron', (cx, 1.05, cz), rad=(1.25, 1.0, 1.25), oid=g, tag='cauldron')
    s.add('cyl', 'iron', (cx, 1.75, cz), r=1.05, hgt=.25, oid=g, tag='cauldron')
    s.add('tor', 'iron', (cx, 2.0, cz), RR=1.05, r=.12, oid=g, tag='cauldron')
    s.add('cyl', 'brew', (cx, 1.9, cz), r=.98, hgt=.08, cast=False, tag='cauldron')
    for bx, bz, br in [(-.3, .2, .16), (.35, -.25, .12), (.1, .45, .1), (-.5, -.3, .09)]:
        s.add('ell', 'bub', (cx + bx, 2.02, cz + bz), rad=(br, br, br), cast=False)
    for a in (0, 2.1, 4.2): B(s, 'iron', (cx + math.cos(a) * .8, .12, cz + math.sin(a) * .8), (.1, .14, .1))
    s.lights.append(dict(type='pt', pos=np.array([cx, 2.6, cz]), col=C('lg') * 255, range=6, k=1.5, shadow=False))
    # 책장 (왼쪽 벽) — 3D 책
    bx = -RX + .55
    g = s.group()
    z0, z1 = -6.2, -1.2
    B(s, 'wood', (bx, 2.9, z0), (.55, 2.9, .12), oid=g, tag='books')
    B(s, 'wood', (bx, 2.9, z1), (.55, 2.9, .12), oid=g, tag='books')
    B(s, 'wood', (bx - .5, 2.9, (z0 + z1) / 2), (.05, 2.9, (z1 - z0) / 2), oid=g, tag='books')
    B(s, 'wood', (bx, 5.85, (z0 + z1) / 2), (.62, .1, (z1 - z0) / 2 + .15), oid=g, tag='books')
    rng = np.random.default_rng(4)
    bookc = ['ro', 'gr', 'sa', 'mi', 'wi', 'pk', 'mo', 'cr2', 'lg', 'du', 'fo']
    for k in range(len(bookc)): s.mats['bk' + str(k)] = solid(mixc(bookc[k], 'dp', .12), .1, 8)
    for r in range(5):
        y = .15 + r * 1.15
        B(s, 'woodL', (bx, y, (z0 + z1) / 2), (.55, .06, (z1 - z0) / 2), tag='books')
        z = z0 + .14
        while z < z1 - .3:
            w = rng.uniform(.1, .2); h = rng.uniform(.62, .95); dep = rng.uniform(.38, .48)
            lean = 0
            if rng.random() < .08 and z < z1 - .6: lean = .32
            m = 'bk' + str(rng.integers(len(bookc)))
            B(s, m, (bx + .02 - (.48 - dep), y + .06 + h / 2 * math.cos(lean), z + w / 2 + (h / 2 * math.sin(lean))), (dep, h / 2, w / 2), R=rot('x', lean), tag='books')
            z += w + (.02 if not lean else .3) + (rng.uniform(.2, .5) if rng.random() < .07 else 0)
        if r in (1, 3):
            s.add('ell', 'glass', (bx, y + .3, z1 - .45), rad=(.18, .24, .18), tag='books')
    # 물약 선반 (오른쪽 벽)
    pcol = ['gr', 'pk', 'mi', 'lg', 'ro', 'cr2', 'wi']
    for k, c in enumerate(pcol): s.mats['pt' + str(k)] = emit(c, .45, alb=c)
    for k, y in enumerate((2.6, 3.9)):
        B(s, 'woodL', (RX - .45, y, -4.5), (.45, .07, 2.1))
        for j in range(7):
            z = -6.2 + j * .55 + (k * .2); hh = .35 + ((j + k) % 3) * .12
            m = 'pt' + str((j + k * 3) % 7)
            if (j + k) % 2: s.add('cyl', m, (RX - .5, y + .07, z), r=.14, hgt=hh)
            else: s.add('ell', m, (RX - .5, y + .07 + hh * .45, z), rad=(.19, hh * .45, .19))
            s.add('cyl', 'woodL', (RX - .5, y + .07 + hh * (.9 if (j + k) % 2 else .92), z), r=.06, hgt=.12)
    s.lights.append(dict(type='pt', pos=np.array([RX - 1.1, 3.6, -4.5]), col=mixc('mi', 'pk', .3) * 255, range=4, k=.7, shadow=False))
    # 벽 촛대
    for x in (-2.6, 2.6):
        B(s, 'brass', (x, 3.7, RZ0 + .15), (.08, .3, .12)); B(s, 'brass', (x, 3.45, RZ0 + .35), (.22, .04, .22))
        s.add('cyl', 'wax', (x, 3.5, RZ0 + .35), r=.08, hgt=.38)
        s.add('ell', 'flame', (x, 4.0, RZ0 + .35), rad=(.06, .12, .06), cast=False, noline=True)
        s.lights.append(dict(type='pt', pos=np.array([x, 4.05, RZ0 + .6]), col=C('cr') * 255, range=6, k=1.3, shadow=False))
    # 말린 약초
    for x, z in [(-1.2, -2), (-.4, -2.4), (1.6, -1.8), (2.6, 1.2), (-2.6, 1.4)]:
        s.add('cyl', 'twine', (x, RY - 1.4, z), r=.02, hgt=1.2)
        for k in range(4): s.add('ell', 'herb', (x + (k % 2 - .5) * .14, RY - 1.55 - k * .2, z), rad=(.14, .16, .14))
    # 러그
    s.add('ell', 'rug', (0, .01, 1.8), rad=(4.0, .04, 1.9), noline=False)
    # 둥근 탁자 + 찻주전자 (오른쪽 앞)
    tx, tz = 4.0, 1.6
    g = s.group()
    s.add('cyl', 'wood', (tx, 0, tz), r=.16, hgt=1.45, oid=g, tag='teapot'); s.add('cyl', 'woodL', (tx, 1.45, tz), r=1.15, hgt=.12, oid=g, tag='teapot')
    s.add('cyl', 'wood', (tx, 0, tz), r=.55, hgt=.08, oid=g)
    g2 = s.group()
    s.add('ell', 'teapot', (tx - .2, 1.88, tz), rad=(.38, .32, .38), oid=g2, tag='teapot')
    s.add('cyl', 'teapot', (tx - .2, 2.15, tz), r=.12, hgt=.12, oid=g2, tag='teapot')
    s.add('cyl', 'teapot', (tx - .62, 1.8, tz), r=.05, hgt=.42, R=rot('z', .9), oid=g2, tag='teapot')
    s.add('tor', 'teapot', (tx + .2, 1.9, tz), RR=.17, r=.04, oid=g2) if False else None
    for dx in (.45, .7): s.add('cyl', 'cup', (tx + dx, 1.57, tz + .3), r=.1, hgt=.14, tag='teapot')
    s.add('ell', 'glass', (tx + .4, 1.75, tz - .45), rad=(.17, .17, .17), tag='teapot')
    # 빗자루 (오른쪽 벽)
    g = s.group()
    br = rot('z', .2)
    s.add('cyl', 'woodL', (RX - .9, .9, -2.6), R=br, r=.06, hgt=4.2, oid=g, tag='broom')
    s.add('cone', 'straw', (RX - .9 + .02, .05, -2.6), R=rot('z', .2), r=.55, hgt=1.25, oid=g, tag='broom')
    s.add('cyl', 'band', (RX - .9 - .21, .98, -2.6), R=br, r=.12, hgt=.12, oid=g, tag='broom')
    # 개구리 방석 (왼쪽 앞)
    fx, fz = -4.2, 1.4
    s.add('ell', 'cush', (fx, .25, fz), rad=(.9, .28, .7), tag='frog')
    g = s.group()
    s.add('ell', 'frog', (fx, .75, fz), rad=(.45, .32, .4), oid=g, tag='frog')
    for sx in (-.2, .2):
        s.add('ell', 'eye', (fx + sx, 1.05, fz + .2), rad=(.12, .12, .1), oid=g, tag='frog')
        s.add('ell', 'pupil', (fx + sx, 1.07, fz + .3), rad=(.05, .06, .03), oid=g, tag='frog')
    # 소품 더: 바닥 양초, 책 더미, 의자, 창턱 화분, 랜턴
    for x, z, h in [(-5.6, -3.0, .5), (-5.2, -2.6, .35), (-5.8, -2.4, .25), (1.9, -6.9, .4), (2.3, -6.7, .28)]:
        s.add('cyl', 'wax', (x, 0, z), r=.11, hgt=h)
        s.add('ell', 'flame', (x, h + .12, z), rad=(.05, .1, .05), cast=False, noline=True)
        s.lights.append(dict(type='pt', pos=np.array([x, h + .3, z + .2]), col=C('cr') * 255, range=2.6, k=.9, shadow=False))
    for k in range(5):
        B(s, 'bk' + str((k * 4) % 11), (-.4 + (k % 2) * .06, .12 + k * .2, -6.4), (.55 - k * .04, .1, .38), R=rot('y', k * .3))
    g = s.group()
    s.add('cyl', 'wood', (2.8, 0, -1.6), r=.08, hgt=.9, oid=g); s.add('cyl', 'wood', (3.3, 0, -1.6), r=.08, hgt=.9, oid=g)
    s.add('cyl', 'wood', (3.05, 0, -2.1), r=.08, hgt=.9, oid=g); s.add('cyl', 'woodL', (3.05, .9, -1.8), r=.5, hgt=.12, oid=g)
    s.add('cyl', 'teapot', (1.0, 2.0, RZ0 + .25), r=.22, hgt=.3); s.add('ell', 'herb', (1.0, 2.45, RZ0 + .25), rad=(.3, .25, .25))
    s.add('cyl', 'cup', (-1.0, 2.0, RZ0 + .25), r=.12, hgt=.22); s.add('cyl', 'wax', (-1.0, 2.22, RZ0 + .25), r=.05, hgt=.2)
    s.add('cyl', 'twine', (-.2, RY - 1.0, 1.0), r=.02, hgt=1.0)
    g = s.group()
    B(s, 'brass', (-.2, RY - 1.05, 1.0), (.25, .05, .25), oid=g); B(s, 'brass', (-.2, RY - 1.8, 1.0), (.3, .05, .3), oid=g)
    s.add('cyl', 'glass', (-.2, RY - 1.75, 1.0), r=.2, hgt=.62, oid=g)
    s.lights.append(dict(type='pt', pos=np.array([-.2, RY - 1.45, 1.0]), col=mixc('mi', 'cr', .5) * 255, range=5, k=.8, shadow=False))
    # 빛
    s.amb_up, s.amb_dn = mixc('mo', 'lg', .35) * .95, mixc('br', 'sa', .35) * .8
    mdir = norm(np.array([2.0, 6.3, -26]) - np.array([0, 3.6, RZ0]))
    s.lights.append(dict(type='dir', dir=mdir, col=mixc('mi', 'cr', .4) * 255, k=.9, shadow=True))
    vol = dict(steps=22, maxd=24, k=.04, col=mixc('mi', 'cr', .5), dir=mdir,
               region=lambda P: (P[:, 2] > RZ0) & (P[:, 1] < RY) & (np.abs(P[:, 0]) < RX))
    s.render(ao_n=8, ao_r=.9, bloom=(.62, 2.0, 7.0, .8), dither=.12, vol=vol)
    dust(s, mixc('mi', 'cr', .6), 28)
    return s


def dust(s, col, n):
    if not hasattr(s, 'volacc'): return
    v = s.volacc.reshape(s.H, s.W)
    rng = np.random.default_rng(9); c = (np.clip(col, 0, 1) * 255).astype(np.uint8)
    ys, xs = np.nonzero(v > np.percentile(v, 80))
    for i in rng.choice(len(xs), min(n, len(xs)), replace=False):
        s.out[ys[i], xs[i]] = c


if __name__ == '__main__' and len(sys.argv) == 1:
    t = time.time()
    s = malrun()
    print('m', round(time.time() - t, 1), finish(s, 'room-m', ['books', 'cauldron', 'moon', 'teapot', 'broom', 'frog']))


def roman():
    s = Scene(320, 180)
    s.palette = make_palette([(24, 16, 24), (44, 30, 40)], keys='pk lp pp ro du wi cr cr2 sa pa g dk mi gr lg'.split())
    s.camera((0, 3.0, 8.6), (0, 2.7, -8), fov=48)
    s.mats.update({
        'back': damask(mixc('lp', 'pp', .3), mixc('pk', 'lp', .3), .62),
        'side': damask(mixc('lp', 'pk', .2), mixc('pk', 'lp', .2), .62),
        'floor': checker(mixc('pp', 'cr2', .3), mixc('du', 'ro', .3), 1.1, .12),
        'ceil': solid(mixc('pp', 'cr2', .4), .05),
        'wains': panels('pp', mixc('pk', 'pp', .3)), 'mold': solid('cr2', .05), 'gold': solid(mixc('sa', 'cr', .35), .12, 6),
        'curt': stripes('pk', mixc('pk', 'ro', .35), .18, 0), 'val': solid('ro', .1, 4),
        'sky': emit('cr', .6), 'sun': emit('cr', 2.4),
        'white': solid('pp', .05), 'cream': solid(mixc('cr2', 'pp', .5), .05), 'pink': solid('pk', .08, 4), 'rose': solid('ro', .08, 4),
        'mirror': emit(mixc('mi', 'pp', .45), .55), 'key': stripes('pp', mixc('pp', 'du', .2), .12, 0), 'black': solid(mixc('g', 'wi', .2), .1),
        'flame': emit('cr', 3.0), 'wax': solid('pp', .03), 'crys': emit('mi', .7, alb='pp'),
        'rug': rings(['wi', 'ro', 'pk', mixc('pk', 'ro', .4), 'pk', 'lp'], 1.0),
        'cake': stripes('pp', 'pk', .12, 1), 'berry': solid('wi', .05), 'leaf': solid('gr', .2, 6), 'fl1': solid('ro', .1, 5), 'fl2': solid('pk', .1, 5), 'fl3': solid('wi', .1, 5),
        'bear': solid('sa', .15, 6), 'blanket': stripes('pk', 'lp', .28, 2), 'nose': solid('dk', 0), 'cup': solid('pp', .03),
    })
    wx0, wx1, wy0, wy1 = -2.0, 2.0, 1.8, 5.0
    shell(s, 'back', 'side', 'floor', 'ceil', (wx0, wx1, wy0, wy1))
    def sky(D):
        e = np.clip(D[:, 1] * 2.5, 0, 1)[:, None]
        c = C('cr')[None] * (1 - e) + mixc('pk', 'lp', .4)[None] * e
        cl = (fbm(D * np.array([6, 18, 6]) + 2) > .6)[:, None]
        return np.where(cl, C('pp')[None], c)
    s.sky = sky
    s.add('ell', 'sun', (-2.5, 7.5, -30), rad=(1.4, 1.4, .3), cast=False, noline=True, tag='flower')
    # 아치 창 (반원 위 + 창살)
    g = s.group()
    s.add('cyl', 'back', (0, wy1 - .3, RZ0 - .4), R=rot('x', math.pi / 2), r=(wx1 - wx0) / 2 + .6, hgt=.01, oid=g, noline=True) if False else None
    for k in range(9):
        a = math.pi * (k + .5) / 9
        B(s, 'back', (math.cos(a) * 2.6, wy1 - .8 + math.sin(a) * 2.6, RZ0 - .35), (.55, .9, .3), R=rot('z', a - math.pi / 2), oid=g, noline=True)
    for x in (wx0 - .12, wx1 + .12): B(s, 'mold', (x, (wy0 + wy1) / 2, RZ0 - .05), (.14, (wy1 - wy0) / 2, .18))
    B(s, 'mold', (0, wy0 - .1, RZ0 + .15), ((wx1 - wx0) / 2 + .4, .1, .4), tag='flower')
    for x in (-.7, .7): B(s, 'mold', (x, (wy0 + wy1) / 2, RZ0 - .2), (.05, (wy1 - wy0) / 2, .05))
    for y in (2.9, 4.0): B(s, 'mold', (0, y, RZ0 - .2), ((wx1 - wx0) / 2, .05, .05))
    # 커튼 (주름 = 원통 여러 개)
    for sg in (-1, 1):
        g = s.group()
        for k in range(6):
            x = sg * (wx1 + .2 + k * .22)
            s.add('cyl', 'pink' if k % 2 else 'curt', (x, 0, RZ0 + .45 + (k % 2) * .08), r=.16, hgt=RY - .7, oid=g)
        B(s, 'gold', (sg * (wx1 + .75), 2.6, RZ0 + .72), (.7, .08, .08), oid=g)
    B(s, 'val', (0, RY - .55, RZ0 + .55), (wx1 + 1.6, .32, .18))
    for k in range(-7, 8): s.add('ell', 'rose', (k * .5, RY - .85, RZ0 + .62), rad=(.26, .16, .12))
    # 징두리 판 + 몰딩
    B(s, 'wains', (-(RX + wx0) / 2 - wx0 / 1e9, 1.0, RZ0 + .05), ((RX + wx0) / 2, 1.0, .08), noline=True)
    B(s, 'wains', ((RX + wx1) / 2, 1.0, RZ0 + .05), ((RX - wx1) / 2, 1.0, .08), noline=True)
    for sg in (-1, 1): B(s, 'wains', (sg * (RX - .05), 1.0, (RZ0 + RZ1) / 2), (.08, 1.0, (RZ1 - RZ0) / 2), noline=True)
    B(s, 'mold', (0, 2.05, RZ0 + .12), (RX, .07, .12)); B(s, 'mold', (0, RY - .12, RZ0 + .15), (RX, .14, .16))
    for sg in (-1, 1):
        B(s, 'mold', (sg * (RX - .12), 2.05, (RZ0 + RZ1) / 2), (.12, .07, (RZ1 - RZ0) / 2))
        B(s, 'mold', (sg * (RX - .15), RY - .12, (RZ0 + RZ1) / 2), (.16, .14, (RZ1 - RZ0) / 2))
    # 샹들리에
    s.add('cyl', 'gold', (0, RY - 1.0, -2.0), r=.03, hgt=1.0)
    g = s.group()
    s.add('tor', 'gold', (0, RY - 1.5, -2.0), RR=1.0, r=.07, oid=g)
    s.add('ell', 'gold', (0, RY - 1.45, -2.0), rad=(.25, .35, .25), oid=g)
    for k in range(8):
        a = k * math.pi / 4; x, z = math.cos(a), -2.0 + math.sin(a)
        s.add('cyl', 'wax', (x, RY - 1.48, z), r=.05, hgt=.3)
        s.add('ell', 'flame', (x, RY - 1.08, z), rad=(.04, .08, .04), cast=False, noline=True)
        s.add('ell', 'crys', (math.cos(a + .4) * .8, RY - 1.75, -2.0 + math.sin(a + .4) * .8), rad=(.05, .09, .05), cast=False)
    s.lights.append(dict(type='pt', pos=np.array([0, RY - 1.2, -2.0]), col=C('cr') * 255, range=9, k=1.0, shadow=False))
    # 왼쪽 벽: 거울 + 화장대
    g = s.group()
    s.add('ell', 'gold', (-RX + .1, 3.7, -3.6), rad=(.12, 1.15, .8), oid=g, tag='mirror')
    s.add('ell', 'mirror', (-RX + .18, 3.7, -3.6), rad=(.08, 1.0, .66), oid=g, tag='mirror')
    s.add('ell', 'pink', (-RX + .15, 4.95, -3.6), rad=(.1, .22, .22), tag='mirror')
    g = s.group()
    B(s, 'white', (-RX + .6, 1.35, -3.6), (.55, .12, 1.3), oid=g, tag='mirror')
    B(s, 'cream', (-RX + .6, .95, -3.6), (.5, .3, 1.2), oid=g, tag='mirror')
    for dz in (-1.1, 1.1): s.add('cyl', 'gold', (-RX + .95, 0, -3.6 + dz), r=.06, hgt=.7, oid=g)
    s.add('ell', 'gold', (-RX + .7, 1.62, -3.0), rad=(.18, .14, .18), tag='mirror'); s.add('cyl', 'pink', (-RX + .7, 1.47, -4.1), r=.1, hgt=.32, tag='mirror')
    # 피아노 (왼쪽 뒤)
    px_, pz = -3.6, -6.2
    g = s.group()
    B(s, 'black', (px_, 1.35, pz), (1.6, .3, .9), oid=g, tag='piano')
    B(s, 'black', (px_ - .7, 2.15, pz - .3), (.9, .06, .6), R=rot('z', .5), oid=g, tag='piano')
    B(s, 'key', (px_, 1.5, pz + 1.0), (1.4, .06, .14), tag='piano')
    for dx in (-1.3, 1.3): s.add('cyl', 'black', (px_ + dx, 0, pz + .5), r=.09, hgt=1.05, oid=g)
    s.add('cyl', 'black', (px_, 0, pz - .6), r=.09, hgt=1.05, oid=g)
    B(s, 'pink', (px_, .55, pz + 1.9), (.6, .1, .35), tag='piano')
    s.add('cyl', 'pink', (px_ + .9, 1.65, pz - .2), r=.15, hgt=.25, tag='piano')
    # 옷장 (뒷벽 오른쪽)
    g = s.group()
    wxx, wzz = 4.7, RZ0 + .75
    B(s, 'white', (wxx, 2.4, wzz), (1.3, 2.4, .7), oid=g, tag='wardrobe')
    B(s, 'mold', (wxx, 4.95, wzz + .05), (1.45, .15, .8), oid=g, tag='wardrobe')
    s.add('ell', 'pink', (wxx, 5.25, wzz + .3), rad=(.5, .35, .25), tag='wardrobe')
    for dx in (-.65, .65):
        B(s, 'pink', (wxx + dx, 2.8, wzz + .72), (.55, 1.5, .03), tag='wardrobe')
        B(s, 'cream', (wxx + dx, 2.8, wzz + .74), (.45, 1.3, .02), tag='wardrobe')
    for dx in (-.12, .12): s.add('ell', 'gold', (wxx + dx, 2.6, wzz + .8), rad=(.05, .08, .05))
    for dx in (-1.1, 1.1): s.add('cyl', 'gold', (wxx + dx, 0, wzz + .4), r=.08, hgt=.15)
    # 꽃병 (창 오른쪽)
    s.add('cyl', 'white', (2.6, 0, -7.0), r=.32, hgt=1.6, tag='flower')
    s.add('cyl', 'mold', (2.6, 1.6, -7.0), r=.5, hgt=.12, tag='flower')
    s.add('ell', 'pink', (2.6, 2.1, -7.0), rad=(.28, .38, .28), tag='flower')
    for k, (dx, dy, m) in enumerate([(-.4, 2.8, 'fl1'), (0, 3.1, 'fl2'), (.4, 2.85, 'fl3'), (-.2, 2.55, 'fl2'), (.25, 2.6, 'fl1'), (0, 2.75, 'leaf'), (-.5, 2.5, 'leaf')]):
        s.add('ell', m, (2.6 + dx, dy, -7.0 + (k % 3 - 1) * .2), rad=(.2, .18, .2), tag='flower')
    # 러그
    s.add('ell', 'rug', (0, .01, 1.8), rad=(4.2, .04, 2.0))
    # 캐노피 침대 (오른쪽 앞)
    bx, bz = 5.0, -1.6
    g = s.group()
    for dx in (-1.4, 1.4):
        for dz in (-1.7, 1.7): s.add('cyl', 'gold', (bx + dx, 0, bz + dz), r=.09, hgt=4.8, oid=g, tag='bed')
    B(s, 'rose', (bx, 4.9, bz), (1.6, .18, 1.9), oid=g, tag='bed')
    for k in range(9): s.add('ell', 'pink', (bx - 1.6 + k * .4, 4.65, bz + 1.9), rad=(.24, .22, .1), tag='bed')
    B(s, 'cream', (bx, .55, bz), (1.35, .3, 1.7), tag='bed')
    B(s, 'blanket', (bx, .9, bz + .5), (1.38, .12, 1.25), tag='bed')
    for dz in (-1.2, ): 
        for dx in (-.6, .6): s.add('ell', 'white', (bx + dx, 1.15, bz + dz), rad=(.55, .25, .3), tag='bed')
    B(s, 'pink', (bx, 1.6, bz - 1.75), (1.4, .9, .1), tag='bed')
    for sg in (-1, ):
        for k in range(4): s.add('cyl', 'pink' if k % 2 else 'curt', (bx - 1.45 + k * .1, .3, bz + 1.85 - k * .05), r=.11, hgt=4.4, tag='bed')
    # 티 테이블 + 케이크 (왼쪽 앞)
    tx, tz = -4.1, .8
    g = s.group()
    s.add('cyl', 'white', (tx, 0, tz), r=.14, hgt=1.3, oid=g, tag='tea'); s.add('cyl', 'pink', (tx, 1.3, tz), r=1.1, hgt=.1, oid=g, tag='tea')
    s.add('cyl', 'white', (tx, 1.4, tz), r=1.0, hgt=.04, oid=g, tag='tea')
    s.add('cyl', 'cake', (tx - .2, 1.44, tz), r=.45, hgt=.5, tag='tea'); s.add('cyl', 'white', (tx - .2, 1.94, tz), r=.47, hgt=.06, tag='tea')
    s.add('ell', 'berry', (tx - .2, 2.1, tz), rad=(.1, .1, .1), tag='tea')
    for dx, dz in ((.5, .5), (.6, -.4)): s.add('cyl', 'cup', (tx + dx, 1.44, tz + dz), r=.13, hgt=.16, tag='tea')
    # 곰 인형
    bx2, bz2 = 2.9, 2.2
    g = s.group()
    s.add('ell', 'bear', (bx2, .4, bz2), rad=(.38, .4, .34), oid=g); s.add('ell', 'bear', (bx2, 1.0, bz2), rad=(.3, .28, .28), oid=g)
    for dx in (-.22, .22): s.add('ell', 'bear', (bx2 + dx, 1.25, bz2), rad=(.1, .1, .08), oid=g)
    s.add('ell', 'nose', (bx2, .98, bz2 + .28), rad=(.05, .04, .03), oid=g); s.add('ell', 'rose', (bx2, .75, bz2 + .2), rad=(.2, .06, .1))
    # 빛
    s.amb_up, s.amb_dn = mixc('pp', 'pk', .4) * .8, mixc('pk', 'lp', .3) * .62
    sdir = norm(np.array([-2.5, 7.5, -30]) - np.array([0, 3.4, RZ0]))
    s.lights.append(dict(type='dir', dir=sdir, col=C('cr') * 255, k=.9, shadow=True))
    vol = dict(steps=22, maxd=24, k=.022, col=C('cr'), dir=sdir,
               region=lambda P: (P[:, 2] > RZ0) & (P[:, 1] < RY) & (np.abs(P[:, 0]) < RX))
    s.render(ao_n=8, ao_r=.9, bloom=(.8, 2.0, 7.0, .6), dither=.085, vol=vol)
    dust(s, C('cr'), 28)
    return s


if __name__ == '__main__' and len(sys.argv) > 1:
    t = time.time(); s = roman()
    print('r', round(time.time() - t, 1), finish(s, 'room-r', ['mirror', 'wardrobe', 'piano', 'tea', 'flower', 'bed']))
