# 말런의 방 / 로망의 방 — 시간·날씨별, 픽셀아트 톤
import sys, math, json, time
sys.path.insert(0, '/home/claude/art/r3')
import numpy as np
from engine import *
from mats import *
from env import env
from PIL import Image

RX, RY, RZ0, RZ1 = 7.0, 6.4, -8.0, 9.0


def B(s, mat, c, h, **k): return s.add('box', mat, c, h=h, **k)


def shell(s, back, side, floor, ceil, win):
    wx0, wx1, wy0, wy1 = win; t = .4
    g = s.group()
    B(s, back, ((-RX + wx0) / 2, RY / 2, RZ0 - t), ((wx0 + RX) / 2, RY / 2 + .2, t), oid=g, noline=True)
    B(s, back, ((RX + wx1) / 2, RY / 2, RZ0 - t), ((RX - wx1) / 2, RY / 2 + .2, t), oid=g, noline=True)
    if wy0 > 0: B(s, back, ((wx0 + wx1) / 2, wy0 / 2, RZ0 - t), ((wx1 - wx0) / 2, wy0 / 2, t), oid=g, noline=True)
    B(s, back, ((wx0 + wx1) / 2, (wy1 + RY) / 2 + .1, RZ0 - t), ((wx1 - wx0) / 2, (RY - wy1) / 2 + .1, t), oid=g, noline=True)
    B(s, side, (-RX - t, RY / 2, (RZ0 + RZ1) / 2), (t, RY / 2 + .2, (RZ1 - RZ0) / 2 + .5), oid=g, noline=True)
    B(s, side, (RX + t, RY / 2, (RZ0 + RZ1) / 2), (t, RY / 2 + .2, (RZ1 - RZ0) / 2 + .5), oid=g, noline=True)
    B(s, floor, (0, -t, (RZ0 + RZ1) / 2), (RX + .5, t, (RZ1 - RZ0) / 2 + 1), oid=g, noline=True)
    B(s, ceil, (0, RY + t, (RZ0 + RZ1) / 2), (RX + .5, t, (RZ1 - RZ0) / 2 + 1), oid=g, noline=True)


def wthr(f, w):
    if w == 'snow': return snowtop(f)
    return f


def outside(s, kind, t, w):
    """창밖 풍경 (먼 언덕, 숲, 에메랄드 시티)"""
    night = t == 'night'
    dk = {'morn': .0, 'noon': 0, 'eve': .2, 'night': .45}[t] + (.15 if w == 'rain' else 0)
    def sh(c): return mixc(c, 'dp', dk) if isinstance(c, str) else c * (1 - dk) + C('dp') * dk
    s.mats.update({
        'o_grass': wthr(solid(sh('lg'), .25, .4, c2=sh('gr')), w), 'o_hill': wthr(solid(sh(mixc('gr', 'mi', .4)), .2, .2), w),
        'o_hill2': wthr(solid(sh(mixc('mi', 'pp', .3)), .1, .2), w),
        'o_pine': wthr(solid(sh('fo'), .2, 2, c2=sh('mo')), w), 'o_tree': wthr(solid(sh('mo'), .25, 2, c2=sh('gr')), w),
        'o_twr': wthr(solid(sh('gr'), .05, 1), w), 'o_roof': wthr(solid(sh('fo'), .05, 1), w),
        'o_win': emit('cr', .8 if (night or t == 'eve' or w == 'rain') else 0, alb=sh('fo')),
        'o_road': wthr(solid(sh('cr2'), .1, 1), w),
    })
    s.add('box', 'o_grass', (0, -.3, -150), h=(400, .3, 300), noline=True)
    for x, z, r, h, m in [(-40, -100, 30, 4, 'o_hill2'), (40, -110, 36, 5, 'o_hill2'), (-16, -30, 9, 2.2, 'o_hill'), (16, -32, 10, 2.0, 'o_hill'), (0, -480, 120, 12, 'o_hill2')]:
        s.add('ell', m, (x, 0, z), rad=(r, h, r * .6), noline=True)
    if kind == 'r':
        # 에메랄드 시티
        cx, cz = .3, -300
        twr = [(0, 0, 2.2, 16), (-3.2, 1, 1.4, 11), (3.4, .5, 1.5, 12), (-6, 2, 1.0, 7), (6.2, 2, 1.1, 8), (-1.6, -2, 1.0, 13), (1.8, -2.5, .9, 14)]
        twr = [(dx * 1.7, dz * 1.7, r * 1.7, h * 1.2) for dx, dz, r, h in twr]
        for dx, dz, r, h in twr:
            s.add('cyl', 'o_twr', (cx + dx, 0, cz + dz), r=r, hgt=h)
            s.add('cone', 'o_roof', (cx + dx, h, cz + dz), r=r * 1.2, hgt=h * .55)
            for k in range(2):
                s.add('box', 'o_win', (cx + dx, h * (.45 + k * .2), cz + dz + r * .98), h=(.35, .6, .05), noline=True, cast=False)
        s.add('box', 'o_twr', (cx, 3.5, cz + 1), h=(12, 3.5, 4))
        s.add('box', 'o_road', (0, -.02, -150), h=(2.5, .02, 140), noline=True)
        for x, z in [(-9, -28), (-14, -36), (10, -26), (15, -34), (-6, -40), (8, -44)]:
            s.add('cyl', 'o_pine', (x, 0, z), r=.3, hgt=1.2); s.add('ell', 'o_tree', (x, 2.4, z), rad=(1.6, 1.6, 1.6))
    else:
        rng = np.random.default_rng(5)
        for k in range(26):
            x = rng.uniform(-28, 28); z = rng.uniform(-48, -16); hh = rng.uniform(4, 9)
            s.add('cone', 'o_pine', (x, 0, z), r=hh * .32, hgt=hh)
        s.add('cyl', 'o_twr', (-10, 0, -90), r=1.2, hgt=10); s.add('cone', 'o_roof', (-10, 10, -90), r=1.5, hgt=5)
        s.add('cyl', 'o_twr', (-7, 0, -92), r=.9, hgt=7); s.add('cone', 'o_roof', (-7, 7, -92), r=1.1, hgt=4)


def finish(s, name, hot=None):
    Image.fromarray(s.out).save(f'/home/claude/app6/img/house/{name}.png')
    if not hot: return None
    tags = np.array([p.tag or '' for p in s.prims] + [''])[s.pi].reshape(s.H, s.W)
    res = {}
    for k in hot:
        ys, xs = np.nonzero(tags == k)
        if len(xs):
            x0, x1, y0, y1 = xs.min(), xs.max(), ys.min(), ys.max()
            res[k] = [round(float(x0) / s.W * 100, 1), round(float(y0) / s.H * 100, 1), round(float(x1 - x0 + 1) / s.W * 100, 1), round(float(y1 - y0 + 1) / s.H * 100, 1)]
    return res


def dust(s, col, n):
    if not hasattr(s, 'volacc'): return
    v = s.volacc.reshape(s.H, s.W)
    if v.max() <= 0: return
    rng = np.random.default_rng(9); c = (np.clip(col, 0, 1) * 255).astype(np.uint8)
    ys, xs = np.nonzero(v > np.percentile(v, 85))
    if not len(xs): return
    for i in rng.choice(len(xs), min(n, len(xs)), replace=False): s.out[ys[i], xs[i]] = c


def lights_common(s, e, wcenter, amb_up, amb_dn, volcol, volk, k=1.0):
    s.amb_up, s.amb_dn = amb_up * e['amb'], amb_dn * e['amb']
    if e['sk'] > .05:
        s.lights.append(dict(type='dir', dir=e['sdir'], col=e['scol'], k=e['sk'] * k, shadow=True))
    vol = None
    if e['vol'] > 0:
        vol = dict(steps=20, maxd=24, k=volk * e['vol'], col=e['scol'] * .6 + volcol * .4, dir=e['sdir'],
                   region=lambda P: (P[:, 2] > RZ0) & (P[:, 1] < RY) & (np.abs(P[:, 0]) < RX))
    return vol


# ====================== 말런의 방 ======================
def malrun(t, w):
    e = env(t, w)
    s = Scene(320, 180)
    s.palette = make_palette([(24, 16, 24), (36, 44, 40)], keys='dp fo mo gr lg mi sg ol br dk sa cr pk ro pa cr2 g wi bg2'.split(), md=110, shades=True)
    s.camera((0, 3.0, 8.6), (0, 2.7, -8), fov=48)
    s.lstep, s.bandd = .12, .6
    s.ink = (24, 16, 24); s.olL = (.5, 1.25); s.olk = .55
    s.sky = e['sky']; s.skyglow = True
    s.mats.update({
        'back': bricks(mixc('mo', 'sg', .3), mixc('fo', 'dp', .4), .9, .42, c2=mixc('fo', 'mo', .5)),
        'side': planks(mixc('fo', 'mo', .2), mixc('dp', 'fo', .3), w=.6, L=9, axis='v', c2=mixc('fo', 'dp', .2)),
        'floor': planks(mixc('br', 'sa', .2), mixc('dk', 'br', .3), w=.5, L=2.6, c2=mixc('br', 'dk', .25)),
        'ceil': planks(mixc('dp', 'fo', .4), 'dp', w=.7, L=5),
        'wood': solid(mixc('br', 'dk', .2), .15, 4, c2=mixc('br', 'sa', .2)), 'woodL': solid(mixc('br', 'sa', .3), .12, 4),
        'stone': bricks(mixc('sg', 'pa', .25), mixc('ol', 'br', .4), .55, .3, c2=mixc('sg', 'ol', .4)),
        'soot': solid(C('dp') * .35, .3, 3), 'fire': emit('ro', 1.0), 'fire2': emit(mixc('cr', 'pk', .3), 1.3),
        'iron': solid(mixc('fo', 'g', .45), .12, 6), 'brew': emit('lg', 1.2, alb='lg'), 'bub': emit('mi', 1.6),
        'rug': stripes(mixc('mo', 'gr', .3), mixc('fo', 'mo', .4), .45, 2), 'rugb': solid('wi', .1, 3),
        'cush': solid('pk', .1, 3), 'frog': solid('lg', .08, 4), 'eye': solid('cr', 0), 'pupil': solid('dp', 0),
        'teapot': solid('gr', .1, 4), 'cup': solid('cr2', .05), 'glass': emit('mi', .6, alb='mi'), 'plate': solid('pa', .05),
        'bread': solid(mixc('sa', 'br', .2), .2, 6), 'apple': solid('ro', .1, 4),
        'straw': solid('sa', .25, 8, c2=mixc('sa', 'br', .4)), 'band': solid('wi', .05),
        'herb': solid('gr', .3, 6, c2='lg'), 'herb2': solid('mo', .3, 6, c2='sg'), 'herbp': solid(mixc('du', 'pk', .5), .2, 6), 'twine': solid('sa', 0),
        'brass': solid(mixc('sa', 'br', .2), .1, 5), 'wax': solid('cr', .05), 'flame': emit('cr', 2.6),
        'pot': solid(mixc('ro', 'br', .45), .15, 4), 'leaf': solid('mo', .35, 3, c2='gr'), 'leaf2': solid('gr', .35, 3, c2='lg'),
        'crate': planks(mixc('sa', 'br', .4), mixc('br', 'dk', .3), w=.3, L=3), 'cloth': stripes('cr2', mixc('mi', 'pa', .4), .25, 0),
        'scroll': solid('cr2', .1, 5), 'skullish': solid('pa', .05),
    })
    wx0, wx1, wy0, wy1 = -1.8, 1.8, 1.9, 5.3
    shell(s, 'back', 'side', 'floor', 'ceil', (wx0, wx1, wy0, wy1))
    outside(s, 'm', t, w)
    # 창: 뾰족 아치 + 마름모 납창살
    g = s.group()
    for x in (wx0 - .12, wx1 + .12): B(s, 'wood', (x, (wy0 + wy1) / 2, RZ0 - .05), (.14, (wy1 - wy0) / 2 + .1, .2), oid=g)
    B(s, 'woodL', (0, wy0 - .12, RZ0 + .05), ((wx1 - wx0) / 2 + .35, .1, .35), oid=g, tag='moon')
    for sg in (-1, 1): B(s, 'back', (sg * 1.05, wy1 - .02, RZ0 - .3), (1.15, .62, .3), R=rot('z', -sg * .6), oid=g)
    for k in range(-5, 6):
        for sg in (-1, 1):
            B(s, 'wood', (k * .62, (wy0 + wy1) / 2 + .3, RZ0 - .22), (.025, 2.4, .03), R=rot('z', sg * .62), oid=g, noline=True, tag='moon')
    # 천장 들보
    for z in (-6.5, -3.5, -.5, 2.5, 5.5): B(s, 'wood', (0, RY - .2, z), (RX, .22, .2))
    # 벽난로 (왼쪽 뒤)
    fx, fz = -4.3, RZ0 + .55
    g = s.group()
    B(s, 'stone', (fx - 1.45, 1.4, fz), (.4, 1.4, .55), oid=g); B(s, 'stone', (fx + 1.45, 1.4, fz), (.4, 1.4, .55), oid=g)
    B(s, 'stone', (fx, 3.05, fz), (1.95, .3, .6), oid=g); B(s, 'woodL', (fx, 3.42, fz + .05), (2.15, .08, .72), oid=g)
    B(s, 'stone', (fx, 4.8, fz - .1), (1.4, 1.5, .4), oid=g)
    B(s, 'soot', (fx, 1.4, fz - .35), (1.1, 1.4, .1), noline=True)
    for dx, hh, m in [(-.45, 1.0, 'fire'), (0, 1.35, 'fire'), (.45, .9, 'fire'), (-.2, .7, 'fire2'), (.25, .8, 'fire2')]:
        s.add('cone', m, (fx + dx, .2, fz + .15), r=.4 if m == 'fire' else .22, hgt=hh, cast=False, noline=True)
    s.lights.append(dict(type='pt', pos=np.array([fx, 1.0, fz + 1.4]), col=mixc('pk', 'cr', .4), range=8, k=1.3, shadow=True))
    # 벽난로 위 소품
    for k, (dx, m, hh) in enumerate([(-1.5, 'pt0', .5), (-1.0, 'pt3', .35), (1.2, 'pt1', .45), (1.6, 'pt4', .3)]):
        pass
    # 큰 가마솥 (왼쪽 가운데)
    cx, cz = -2.4, -3.6
    g = s.group()
    s.add('ell', 'iron', (cx, 1.15, cz), rad=(1.75, 1.15, 1.75), oid=g, tag='cauldron')
    s.add('cyl', 'iron', (cx, 1.9, cz), r=1.5, hgt=.2, oid=g, tag='cauldron')
    s.add('tor', 'iron', (cx, 2.12, cz), RR=1.5, r=.15, oid=g, tag='cauldron')
    s.add('cyl', 'brew', (cx, 2.0, cz), r=1.42, hgt=.06, cast=False, tag='cauldron')
    for bx, bz, br in [(-.4, .3, .2), (.5, -.3, .15), (.15, .6, .12), (-.7, -.4, .11), (.7, .5, .1)]:
        s.add('ell', 'bub', (cx + bx, 2.1, cz + bz), rad=(br, br, br), cast=False)
    for a in (0, 2.1, 4.2): B(s, 'iron', (cx + math.cos(a) * 1.1, .15, cz + math.sin(a) * 1.1), (.13, .17, .13))
    s.add('cyl', 'woodL', (cx + 1.1, 2.4, cz + .3), r=.07, hgt=2.2, R=rot('z', -.5))
    s.lights.append(dict(type='pt', pos=np.array([cx, 3.4, cz + .5]), col=C('lg'), range=7, k=1.3, shadow=False))
    s.lights.append(dict(type='pt', pos=np.array([cx, .6, cz + 1.6]), col=mixc('pk', 'cr', .3), range=3.5, k=.9, shadow=False))
    for a in range(6):
        s.add('cone', 'fire', (cx + math.cos(a) * .5, 0, cz + math.sin(a) * .5), r=.22, hgt=.5, cast=False, noline=True)
    # 책장 두 개 (왼쪽 벽)
    rng = np.random.default_rng(4)
    bookc = ['ro', 'gr', 'sa', 'mi', 'wi', 'pk', 'mo', 'cr2', 'lg', 'du', 'fo']
    for k in range(len(bookc)): s.mats['bk' + str(k)] = solid(mixc(bookc[k], 'dp', .1), .08, 8)
    pcol = ['gr', 'pk', 'mi', 'lg', 'ro', 'cr2', 'wi']
    for k, c in enumerate(pcol): s.mats['pt' + str(k)] = emit(c, .35, alb=c)
    bx = -RX + .55
    for z0, z1 in ((-7.0, -4.6), (-3.6, -1.2)):
        g = s.group()
        for zz in (z0, z1): B(s, 'wood', (bx, 3.0, zz), (.55, 3.0, .12), oid=g, tag='books')
        B(s, 'wood', (bx - .5, 3.0, (z0 + z1) / 2), (.05, 3.0, (z1 - z0) / 2), oid=g, tag='books')
        B(s, 'wood', (bx + .05, 6.05, (z0 + z1) / 2), (.65, .1, (z1 - z0) / 2 + .2), oid=g, tag='books')
        for r in range(5):
            y = .15 + r * 1.18
            B(s, 'woodL', (bx, y, (z0 + z1) / 2), (.55, .06, (z1 - z0) / 2), tag='books')
            z = z0 + .14
            while z < z1 - .25:
                if rng.random() < .1 and z < z1 - .7:
                    m = 'pt' + str(rng.integers(7)); hh = rng.uniform(.35, .6)
                    s.add('ell', m, (bx - .05, y + .06 + hh / 2, z + .25), rad=(.2, hh / 2, .2), tag='books'); z += .55; continue
                w_ = rng.uniform(.1, .2); h = rng.uniform(.6, .98); dep = rng.uniform(.38, .48)
                lean = .32 if (rng.random() < .07 and z < z1 - .6) else 0
                m = 'bk' + str(rng.integers(len(bookc)))
                B(s, m, (bx + .02 - (.48 - dep), y + .06 + h / 2 * math.cos(lean), z + w_ / 2 + h / 2 * math.sin(lean)), (dep, h / 2, w_ / 2), R=rot('x', lean), tag='books')
                z += w_ + (.02 if not lean else .3)
        for k in range(3): B(s, 'bk' + str(k * 3), (bx + .05, 6.25 + k * .18, (z0 + z1) / 2 + k * .1), (.4, .09, .5), R=rot('y', k * .4))
    # 물약 선반 (뒷벽 오른쪽)
    for k, y in enumerate((1.6, 2.8, 4.0)):
        B(s, 'woodL', (4.3, y, RZ0 + .45), (2.2, .07, .45))
        for j in range(8):
            x = 2.4 + j * .5 + (k % 2) * .15; hh = .3 + ((j + k) % 3) * .14
            m = 'pt' + str((j + k * 3) % 7)
            if (j + k) % 3 == 0: B(s, 'crate', (x, y + .07 + .2, RZ0 + .45), (.22, .2, .3)) if False else s.add('cyl', m, (x, y + .07, RZ0 + .45), r=.15, hgt=hh)
            elif (j + k) % 3 == 1: s.add('ell', m, (x, y + .07 + hh * .45, RZ0 + .45), rad=(.2, hh * .45, .2))
            else: B(s, 'bk' + str(j % 11), (x, y + .07 + .28, RZ0 + .4), (.07, .28, .3))
    B(s, 'crate', (5.6, .5, RZ0 + .8), (.7, .5, .6)); B(s, 'crate', (5.4, 1.35, RZ0 + .8), (.5, .35, .5), R=rot('y', .3))
    s.add('cyl', 'scroll', (5.9, 1.3, RZ0 + 1.6), r=.12, hgt=.9, R=rot('z', 1.4))
    s.lights.append(dict(type='pt', pos=np.array([4.3, 3.2, RZ0 + 1.4]), col=mixc('mi', 'pk', .3), range=4, k=.5, shadow=False))
    # 벽 촛대
    for x in (-1.0 - 1.6, 2.6):
        B(s, 'brass', (x, 3.9, RZ0 + .15), (.08, .3, .12)); B(s, 'brass', (x, 3.65, RZ0 + .35), (.22, .04, .22))
        s.add('cyl', 'wax', (x, 3.7, RZ0 + .35), r=.08, hgt=.38)
        s.add('ell', 'flame', (x, 4.2, RZ0 + .35), rad=(.06, .12, .06), cast=False, noline=True)
        s.lights.append(dict(type='pt', pos=np.array([x, 4.25, RZ0 + .6]), col=C('cr'), range=6, k=1.0 * (.4 + .6 * e['lamp']), shadow=False))
    # 말린 약초 (빽빽하게)
    hm = ['herb', 'herb2', 'herbp']
    for i, (x, z) in enumerate([(-4.8, -1.8), (-3.6, -2.4), (-1.2, -2), (-.2, -2.6), (1.0, -2.2), (2.2, -1.8), (3.4, -2.4), (4.6, -2.0), (-5.0, 1.2), (5.2, 1.0), (-2.2, .8), (3.6, .9), (-.8, -5.4), (1.6, -5.6), (4.2, -5.0)]):
        L = 1.0 + (i % 3) * .3
        s.add('cyl', 'twine', (x, RY - L, z), r=.02, hgt=L)
        for k in range(4): s.add('ell', hm[(i + k) % 3], (x + (k % 2 - .5) * .16, RY - L - .1 - k * .2, z), rad=(.16, .17, .16))
    # 큰 화분 나무 (왼쪽 앞)
    px_, pz = -5.8, -.2
    g = s.group()
    s.add('cyl', 'pot', (px_, 0, pz), r=.7, hgt=1.0, oid=g); s.add('tor', 'pot', (px_, 1.0, pz), RR=.7, r=.1, oid=g)
    s.add('cyl', 'wood', (px_, .9, pz), r=.12, hgt=2.6, R=rot('z', .08))
    for k, (dx, dy, dz, r) in enumerate([(0, 3.8, 0, 1.0), (-.8, 3.2, .3, .8), (.7, 3.3, -.2, .85), (.2, 4.5, .2, .75), (-.5, 4.2, -.4, .7), (.9, 4.0, .4, .6), (-1.0, 2.7, -.2, .55)]):
        s.add('ell', 'leaf' if k % 2 else 'leaf2', (px_ + dx, dy, pz + dz), rad=(r, r * .85, r))
    # 작은 화분들 (창턱)
    for x in (-1.2, 1.2):
        s.add('cyl', 'pot', (x, 1.9, RZ0 + .2), r=.22, hgt=.3); s.add('ell', 'leaf2', (x, 2.35, RZ0 + .2), rad=(.32, .26, .25))
    # 큰 양탄자
    B(s, 'rug', (.3, .02, 2.4), (3.4, .02, 2.6))
    B(s, 'rugb', (.3, .015, 2.4), (3.6, .015, 2.8))
    # 큰 식탁 + 의자 (오른쪽)
    tx, tz = 4.4, .8
    g = s.group()
    B(s, 'woodL', (tx, 1.55, tz), (1.5, .1, 2.2), oid=g, tag='teapot')
    for dx in (-1.25, 1.25):
        for dz in (-1.9, 1.9): B(s, 'wood', (tx + dx, .75, tz + dz), (.1, .75, .1), oid=g)
    B(s, 'cloth', (tx, 1.66, tz), (.6, .01, 2.0), noline=True)
    for dz in (-1.2, .4):
        g2 = s.group()
        B(s, 'wood', (tx - 2.0, .9, tz + dz), (.4, .06, .4), oid=g2)
        B(s, 'wood', (tx - 2.35, 1.6, tz + dz), (.05, .7, .4), oid=g2)
        for ddx in (-.3, .3):
            for ddz in (-.3, .3): B(s, 'wood', (tx - 2.0 + ddx, .45, tz + dz + ddz), (.05, .45, .05), oid=g2)
    g2 = s.group()
    s.add('ell', 'teapot', (tx - .3, 2.0, tz - .6), rad=(.42, .36, .42), oid=g2, tag='teapot')
    s.add('cyl', 'teapot', (tx - .3, 2.3, tz - .6), r=.13, hgt=.14, oid=g2, tag='teapot')
    s.add('cyl', 'teapot', (tx - .76, 1.9, tz - .6), r=.06, hgt=.45, R=rot('z', .9), oid=g2, tag='teapot')
    for dz in (.4, 1.2): s.add('cyl', 'plate', (tx - .5, 1.66, tz + dz), r=.38, hgt=.04, tag='teapot'); s.add('cyl', 'cup', (tx + .3, 1.66, tz + dz), r=.13, hgt=.18, tag='teapot')
    s.add('ell', 'bread', (tx + .4, 1.85, tz - 1.3), rad=(.5, .22, .3), tag='teapot')
    for k in range(3): s.add('ell', 'apple', (tx - .4 + k * .2, 1.78, tz + 1.8 - k * .15), rad=(.13, .12, .13), tag='teapot')
    for dz in (-.1, ):
        s.add('cyl', 'wax', (tx + .4, 1.66, tz + dz), r=.08, hgt=.5); s.add('ell', 'flame', (tx + .4, 2.26, tz + dz), rad=(.05, .1, .05), cast=False, noline=True)
        s.lights.append(dict(type='pt', pos=np.array([tx + .2, 2.5, tz + dz + .4]), col=C('cr'), range=4, k=.9 * (.4 + .6 * e['lamp']), shadow=False))
    for k in range(3): B(s, 'bk' + str(k * 2 + 1), (tx + .6, 1.75 + k * .17, tz + .9), (.35 - k * .03, .08, .5), R=rot('y', k * .25))
    # 빗자루 (뒤 오른쪽 구석)
    br = rot('z', .22)
    g = s.group()
    s.add('cyl', 'woodL', (RX - .9, .9, -3.6), R=br, r=.07, hgt=4.4, oid=g, tag='broom')
    s.add('cone', 'straw', (RX - .88, .05, -3.6), R=br, r=.6, hgt=1.3, oid=g, tag='broom')
    s.add('cyl', 'band', (RX - 1.12, .98, -3.6), R=br, r=.13, hgt=.13, oid=g, tag='broom')
    # 개구리 방석 (양탄자 왼쪽)
    fx, fz = -2.4, 2.6
    s.add('ell', 'cush', (fx, .25, fz), rad=(.8, .26, .62), tag='frog')
    g = s.group()
    s.add('ell', 'frog', (fx, .72, fz), rad=(.42, .3, .38), oid=g, tag='frog')
    for sx in (-.19, .19):
        s.add('ell', 'eye', (fx + sx, 1.0, fz + .18), rad=(.11, .11, .09), oid=g, tag='frog')
        s.add('ell', 'pupil', (fx + sx, 1.02, fz + .27), rad=(.05, .06, .03), oid=g, tag='frog')
    # 매달린 랜턴
    s.add('cyl', 'twine', (.4, RY - 1.0, .6), r=.02, hgt=1.0)
    g = s.group()
    B(s, 'brass', (.4, RY - 1.05, .6), (.25, .05, .25), oid=g); B(s, 'brass', (.4, RY - 1.8, .6), (.3, .05, .3), oid=g)
    s.add('cyl', 'glass', (.4, RY - 1.75, .6), r=.2, hgt=.62, oid=g)
    s.lights.append(dict(type='pt', pos=np.array([.4, RY - 1.45, .6]), col=mixc('mi', 'cr', .5), range=6, k=.9 * (.3 + .7 * e['lamp']), shadow=False))
    # 바닥 양초 무더기
    for x, z, h in [(-6.0, -3.6, .5), (-5.7, -3.2, .35), (-6.2, -3.0, .25), (1.9, -7.2, .4), (2.2, -7.0, .28)]:
        s.add('cyl', 'wax', (x, 0, z), r=.11, hgt=h); s.add('ell', 'flame', (x, h + .12, z), rad=(.05, .1, .05), cast=False, noline=True)
    vol = lights_common(s, e, 0, mixc('mo', 'lg', .3) * .9, mixc('br', 'sa', .35) * .75, C('mi'), .038, k=.8)
    s.render(ao_n=6, ao_r=.9, bloom=(.72, 1.6, 6.0, .38), dither=.06, vol=vol)
    dust(s, mixc('mi', 'cr', .6), 22)
    s.smoke = s.project((cx, 2.2, cz))
    return s


# ====================== 로망의 방 (공주방) ======================
def roman(t, w):
    e = env(t, w)
    e['amb'] = max(e['amb'], .86) * (1.0 if t != 'night' else .95)
    s = Scene(320, 180)
    s.palette = make_palette([(150, 70, 100), (196, 110, 140), (232, 150, 170), (120, 60, 90)], keys='pk lp ro du wi cr cr2 sa mi gr lg bg2 mo'.split(), md=105, shades=True)
    s.camera((0, 3.0, 8.6), (0, 2.85, -8), fov=48)
    s.lstep, s.bandd = .12, .6
    s.olA, s.olB, s.olS = .55, .2, 1.4
    s.sky = e['sky']; s.skyglow = True; s.skyk = 1.0
    s.mats.update({
        'back': damask(mixc('lp', 'pk', .15), mixc('pk', 'lp', .45), .62), 'side': damask(mixc('lp', 'pk', .2), mixc('pk', 'lp', .4), .62),
        'floor': checker(mixc('lp', 'cr2', .25), mixc('pk', 'lp', .45), 1.1, .26),
        'ceil': coffer(mixc('lp', 'cr2', .3), mixc('lp', 'pk', .3), mixc('sa', 'cr', .5), 1.15),
        'wains': panels(mixc('pk', 'lp', .4), mixc('sa', 'cr', .45)), 'mold': solid(mixc('cr2', 'lp', .4), .02), 'gold': solid(mixc('sa', 'cr', .3), .1, 6),
        'curt': stripes(mixc('pk', 'lp', .3), mixc('lp', 'cr2', .3), .2, 0), 'sheer': solid(mixc('lp', 'cr2', .4), .03), 'val': solid('pk', .05, 4),
        'cream': solid(mixc('cr2', 'lp', .5), .02), 'pink': solid('pk', .03, 4), 'rose': solid('ro', .04, 4), 'lpink': solid('lp', .03, 4), 'wine': solid(mixc('wi', 'ro', .4), .04, 4),
        'mirror': emit(mixc('mi', 'lp', .5), .45), 'key': stripes(mixc('cr2', 'lp', .3), mixc('du', 'wi', .3), .12, 0), 'piano': solid(mixc('pk', 'lp', .35), .03),
        'flame': emit('cr', 2.4), 'wax': solid(mixc('cr2', 'lp', .4), .02), 'crys': emit('mi', .5, alb='lp'),
        'rug': rings(['wi', 'ro', 'pk', mixc('ro', 'pk', .4), 'pk', 'lp'], 1.0),
        'cake': stripes(mixc('cr2', 'lp', .4), 'pk', .12, 1), 'berry': solid('wi', .05), 'leaf': solid('gr', .2, 6, c2='lg'),
        'rosef': solid('pk', .15, 9, c2='ro'), 'rosef2': solid('lp', .15, 9, c2='pk'), 'tulip': solid('ro', .1, 5), 'tulipy': solid('cr', .1, 5), 'stem': solid('gr', 0),
        'blanket': damask(mixc('ro', 'pk', .4), mixc('pk', 'lp', .3), .35), 'cup': solid(mixc('cr2', 'lp', .3), .02),
        'bal': solid(mixc('cr2', 'lp', .4), .02), 'tap': banner(mixc('ro', 'pk', .3), mixc('sa', 'cr', .45), mixc('sa', 'cr', .45)),
        'col': solid(mixc('lp', 'cr2', .35), .03), 'wood': solid(mixc('du', 'sa', .3), .1, 5),
    })
    wx0, wx1, wy0, wy1 = -2.2, 2.2, 0.0, 5.0
    shell(s, 'back', 'side', 'floor', 'ceil', (wx0, wx1, wy0, wy1))
    outside(s, 'r', t, w)
    g = s.prims[0].oid
    # 뾰족 아치 + 장식 창살 (원형 트레이서리)
    for sg in (-1, 1): B(s, 'back', (sg * 1.25, wy1 + .1, RZ0 - .4), (1.35, .85, .4), R=rot('z', -sg * .55), oid=g, noline=True)
    g2 = s.group()
    s.add('tor', 'gold', (0, 3.9, RZ0 - .25), R=rot('x', math.pi / 2), RR=.75, r=.07, oid=g2)
    for sg in (-1, 1): s.add('tor', 'gold', (sg * 1.1, 3.1, RZ0 - .25), R=rot('x', math.pi / 2), RR=.45, r=.05, oid=g2)
    B(s, 'gold', (0, 1.6, RZ0 - .25), (.05, 1.6, .05), oid=g2)
    for x in (wx0 - .14, wx1 + .14): B(s, 'col', (x, 2.8, RZ0 + .02), (.18, 2.8, .2))
    # 발코니
    g = s.group()
    B(s, 'bal', (0, 1.3, RZ0 - 2.6), (3.0, .1, .14), oid=g)
    for k in range(-9, 10): s.add('cyl', 'bal', (k * .3, 0, RZ0 - 2.6), r=.07, hgt=1.25, oid=g)
    B(s, 'bal', (0, -.05, RZ0 - 1.6), (3.1, .05, 1.2), noline=True)
    # 꽃 덩굴 (창 아치를 따라)
    for k in range(30):
        a = math.pi * k / 29
        x = math.cos(a) * 2.7; y = 4.0 + math.sin(a) * 1.9
        s.add('ell', 'rosef' if k % 3 else 'leaf', (x, y, RZ0 + .35), rad=(.18, .16, .12))
    for sg in (-1, 1):
        for k in range(10): s.add('ell', 'rosef2' if k % 2 else 'leaf', (sg * (2.7 + (k % 2) * .1), 4.0 - k * .32, RZ0 + .38), rad=(.16, .15, .1))
    # 기둥 + 태피스트리
    for x in (-4.6, 4.6):
        s.add('cyl', 'col', (x, 0, RZ0 + .45), r=.32, hgt=RY - .5); s.add('box', 'gold', (x, RY - .55, RZ0 + .45), h=(.45, .15, .45))
        s.add('box', 'gold', (x, .15, RZ0 + .45), h=(.42, .15, .42))
    for x in (-5.85, 5.85):
        B(s, 'gold', (x, 5.25, RZ0 + .2), (.7, .04, .06))
        B(s, 'tap', (x, 3.65, RZ0 + .15), (.6, 1.5, .03))
    # 커튼 (얇은 커튼 + 분홍 휘장)
    for sg in (-1, 1):
        g = s.group()
        for k in range(6):
            x = sg * (wx1 + .15 + k * .2)
            s.add('cyl', 'pink' if k % 2 else 'curt', (x, 0, RZ0 + .55 + (k % 2) * .08), r=.15, hgt=RY - .5, oid=g)
        s.add('ell', 'gold', (sg * (wx1 + .7), 2.3, RZ0 + .8), rad=(.75, .1, .2))
        for k in range(3): s.add('cyl', 'sheer', (sg * (wx1 - .1 - k * .2), 0, RZ0 + .35), r=.1, hgt=RY - .5, noline=True)
    for k in range(-8, 9): s.add('ell', 'val', (k * .55, RY - .75, RZ0 + .8), rad=(.32, .26, .16))
    B(s, 'gold', (0, RY - .5, RZ0 + .75), (4.8, .06, .08))
    # 징두리 + 몰딩
    B(s, 'wains', (-(RX + wx1) / 2, .9, RZ0 + .05), ((RX - wx1) / 2, .9, .08), noline=True)
    B(s, 'wains', ((RX + wx1) / 2, .9, RZ0 + .05), ((RX - wx1) / 2, .9, .08), noline=True)
    for sg in (-1, 1): B(s, 'wains', (sg * (RX - .05), .9, (RZ0 + RZ1) / 2), (.08, .9, (RZ1 - RZ0) / 2), noline=True)
    B(s, 'gold', (0, 1.85, RZ0 + .12), (RX, .06, .12)); B(s, 'gold', (0, RY - .12, RZ0 + .15), (RX, .14, .16))
    for sg in (-1, 1):
        B(s, 'gold', (sg * (RX - .12), 1.85, (RZ0 + RZ1) / 2), (.12, .06, (RZ1 - RZ0) / 2))
        B(s, 'gold', (sg * (RX - .15), RY - .12, (RZ0 + RZ1) / 2), (.16, .14, (RZ1 - RZ0) / 2))
    # 천장 메달리온 + 샹들리에 (2단)
    s.add('cyl', 'gold', (0, RY - .02, -2.2), r=1.6, hgt=.02, noline=True); s.add('tor', 'gold', (0, RY - .05, -2.2), RR=1.6, r=.08)
    s.add('tor', 'gold', (0, RY - .05, -2.2), RR=1.0, r=.05)
    s.add('cyl', 'gold', (0, RY - 1.0, -2.2), r=.03, hgt=1.0)
    g = s.group()
    for lv, (y, R0, nn) in enumerate([(RY - 1.5, 1.1, 10), (RY - 1.15, .6, 6)]):
        s.add('tor', 'gold', (0, y, -2.2), RR=R0, r=.06, oid=g)
        for k in range(nn):
            a = k * 2 * math.pi / nn; x, z = math.cos(a) * R0, -2.2 + math.sin(a) * R0
            s.add('cyl', 'wax', (x, y + .02, z), r=.045, hgt=.26)
            s.add('ell', 'flame', (x, y + .36, z), rad=(.035, .075, .035), cast=False, noline=True)
            s.add('ell', 'crys', (math.cos(a + .3) * (R0 - .1), y - .25, -2.2 + math.sin(a + .3) * (R0 - .1)), rad=(.045, .09, .045), cast=False)
    s.add('ell', 'gold', (0, RY - 1.45, -2.2), rad=(.25, .4, .25), oid=g)
    s.lights.append(dict(type='pt', pos=np.array([0, RY - 1.2, -2.2]), col=C('cr'), range=10, k=.85 * (.35 + .65 * e['lamp']), shadow=False))
    # 캐노피 침대 (왼쪽)
    bx, bz = -4.6, -2.0
    g = s.group()
    for dx in (-1.9, 1.9):
        for dz in (-1.4, 1.4): s.add('cyl', 'gold', (bx + dx, 0, bz + dz), r=.1, hgt=5.0, oid=g, tag='bed')
    B(s, 'wine', (bx, 5.1, bz), (2.15, .18, 1.65), oid=g, tag='bed')
    s.add('ell', 'gold', (bx - 1.95, 5.6, bz), rad=(.2, .5, .5), tag='bed')
    for k in range(11): s.add('ell', 'pink', (bx - 2.0 + k * .4, 4.85, bz + 1.65), rad=(.24, .24, .1), tag='bed')
    for sg in (-1, 1):
        for k in range(4): s.add('cyl', 'sheer' if k % 2 else 'curt', (bx + 1.95 - k * .14, .3, bz + sg * 1.5), r=.12, hgt=4.7, tag='bed')
        s.add('ell', 'gold', (bx + 1.9, 2.4, bz + sg * 1.5), rad=(.3, .08, .2))
    B(s, 'lpink', (bx, .55, bz), (1.85, .3, 1.35), tag='bed')
    B(s, 'blanket', (bx + .4, .92, bz), (1.5, .14, 1.4), tag='bed')
    for dz in (-.6, .6): s.add('ell', 'lpink', (bx - 1.4, 1.15, bz + dz), rad=(.3, .28, .55), tag='bed')
    s.add('ell', 'rose', (bx - 1.1, 1.15, bz), rad=(.25, .22, .35), tag='bed')
    B(s, 'wood', (bx - 1.95, 1.9, bz), (.1, 1.3, 1.4), tag='bed'); s.add('ell', 'gold', (bx - 1.92, 3.2, bz), rad=(.12, .35, .7), tag='bed')
    B(s, 'pink', (bx + 2.7, .5, bz), (.38, .22, .95), tag='bed')
    for dz in (-.75, .75): s.add('cyl', 'gold', (bx + 2.7, 0, bz + dz), r=.06, hgt=.3)
    # 피아노 (왼쪽 뒤)
    px_, pz = -4.4, -6.6
    g = s.group()
    B(s, 'piano', (px_, 1.35, pz), (1.5, .3, .7), oid=g, tag='piano')
    B(s, 'piano', (px_ - .7, 2.15, pz - .25), (.85, .06, .5), R=rot('z', .5), oid=g, tag='piano')
    B(s, 'key', (px_, 1.5, pz + .8), (1.3, .06, .14), tag='piano')
    for dx in (-1.2, 1.2): s.add('cyl', 'gold', (px_ + dx, 0, pz + .4), r=.08, hgt=1.05, oid=g)
    for k in range(3):
        s.add('cyl', 'wax', (px_ + .4 + k * .25, 1.65, pz - .3), r=.04, hgt=.35 + k * .08); s.add('ell', 'flame', (px_ + .4 + k * .25, 2.07 + k * .08, pz - .3), rad=(.03, .07, .03), cast=False, noline=True)
    s.lights.append(dict(type='pt', pos=np.array([px_ + .6, 2.3, pz + .3]), col=C('cr'), range=3.5, k=.8 * (.4 + .6 * e['lamp']), shadow=False))
    # 옷장 (오른쪽 벽 뒤)
    g = s.group()
    wxx, wzz = RX - .7, -5.9
    B(s, 'pink', (wxx, 2.5, wzz), (.65, 2.5, 1.4), oid=g, tag='wardrobe')
    B(s, 'gold', (wxx - .05, 5.05, wzz), (.75, .12, 1.55), oid=g, tag='wardrobe')
    s.add('ell', 'gold', (wxx - .3, 5.4, wzz), rad=(.15, .35, .6), tag='wardrobe')
    for dz in (-.68, .68):
        B(s, 'lpink', (wxx - .67, 2.8, wzz + dz), (.03, 1.6, .55), tag='wardrobe')
        B(s, 'mirror', (wxx - .69, 3.2, wzz + dz), (.02, .8, .3), tag='wardrobe')
    for dz in (-.12, .12): s.add('ell', 'gold', (wxx - .74, 2.6, wzz + dz), rad=(.05, .08, .05))
    # 화장대 + 거울 (오른쪽 벽 가운데)
    g = s.group()
    s.add('ell', 'gold', (RX - .1, 3.8, -2.4), rad=(.12, 1.2, .82), oid=g, tag='mirror')
    s.add('ell', 'mirror', (RX - .18, 3.8, -2.4), rad=(.08, 1.04, .68), oid=g, tag='mirror')
    s.add('ell', 'rose', (RX - .15, 5.1, -2.4), rad=(.1, .22, .25), tag='mirror')
    g = s.group()
    B(s, 'lpink', (RX - .6, 1.4, -2.4), (.55, .1, 1.3), oid=g, tag='mirror'); B(s, 'pink', (RX - .6, 1.0, -2.4), (.5, .3, 1.2), oid=g, tag='mirror')
    for dz in (-1.1, 1.1): s.add('cyl', 'gold', (RX - .95, 0, -2.4 + dz), r=.06, hgt=.7, oid=g)
    s.add('cyl', 'pink', (RX - .75, 1.5, -2.9), r=.1, hgt=.32, tag='mirror'); s.add('ell', 'gold', (RX - .7, 1.62, -1.9), rad=(.18, .12, .18), tag='mirror')
    for dz in (-3.4, -1.4):
        s.add('cyl', 'gold', (RX - .55, 1.5, dz), r=.04, hgt=.5); s.add('ell', 'flame', (RX - .55, 2.12, dz), rad=(.04, .08, .04), cast=False, noline=True)
    s.lights.append(dict(type='pt', pos=np.array([RX - 1.0, 2.3, -2.4]), col=C('cr'), range=4, k=.8 * (.4 + .6 * e['lamp']), shadow=False))
    s.add('cyl', 'rose', (RX - 1.8, 0, -2.4), r=.45, hgt=.7); s.add('ell', 'pink', (RX - 1.8, .72, -2.4), rad=(.45, .12, .45))
    # 장미 · 튤립 화병
    def vase(x, z, kind_, tag=None, sc=1.0):
        s.add('cyl', 'lpink', (x, 0, z), r=.3 * sc, hgt=1.4 * sc, tag=tag); s.add('cyl', 'gold', (x, 1.4 * sc, z), r=.45 * sc, hgt=.1, tag=tag)
        s.add('ell', 'pink', (x, 1.9 * sc, z), rad=(.3 * sc, .4 * sc, .3 * sc), tag=tag)
        if kind_ == 'rose':
            for k, (dx, dy, dz) in enumerate([(-.4, 2.7, 0), (0, 3.0, .1), (.4, 2.75, -.1), (-.2, 2.45, .3), (.25, 2.5, .3), (0, 2.6, -.3), (-.55, 2.4, -.2), (.55, 2.35, .1)]):
                s.add('ell', 'rosef' if k % 2 else 'rosef2', (x + dx * sc, dy * sc, z + dz * sc), rad=(.21 * sc, .19 * sc, .21 * sc), tag=tag)
            for dx in (-.6, .6): s.add('ell', 'leaf', (x + dx * sc, 2.3 * sc, z), rad=(.22 * sc, .1 * sc, .15 * sc), tag=tag)
        else:
            for k, (dx, dz) in enumerate([(-.35, 0), (0, .15), (.35, -.05), (-.15, -.25), (.2, .25)]):
                hh = (2.4 + (k % 3) * .25) * sc
                s.add('cyl', 'stem', (x + dx * sc, 2.0 * sc, z + dz * sc), r=.03, hgt=hh - 2.0 * sc)
                s.add('ell', 'tulip' if k % 2 else 'tulipy' if k == 4 else 'rosef', (x + dx * sc, hh + .12, z + dz * sc), rad=(.13 * sc, .2 * sc, .13 * sc), tag=tag)
    vase(wx1 + 1.4, RZ0 + 1.1, 'rose', 'flower'); vase(wx0 - 1.4, RZ0 + 1.1, 'tulip', 'flower')
    # 티 테이블 + 찻잔 + 케이크 (오른쪽 앞) + 안락의자
    tx, tz = 4.3, 2.0
    g = s.group()
    s.add('cyl', 'gold', (tx, 0, tz), r=.14, hgt=1.3, oid=g, tag='tea'); s.add('cyl', 'rose', (tx, 1.3, tz), r=1.2, hgt=.1, oid=g, tag='tea')
    s.add('cyl', 'lpink', (tx, 1.4, tz), r=1.1, hgt=.04, oid=g, tag='tea')
    s.add('cyl', 'cake', (tx - .3, 1.44, tz - .2), r=.42, hgt=.48, tag='tea'); s.add('cyl', 'lpink', (tx - .3, 1.92, tz - .2), r=.44, hgt=.06, tag='tea')
    s.add('ell', 'berry', (tx - .3, 2.07, tz - .2), rad=(.1, .1, .1), tag='tea')
    for dx, dz in ((.5, .45), (.65, -.45), (-.3, .7)):
        s.add('cyl', 'gold', (tx + dx, 1.44, tz + dz), r=.24, hgt=.03, tag='tea'); s.add('cyl', 'cup', (tx + dx, 1.47, tz + dz), r=.13, hgt=.16, tag='tea')
        s.add('cyl', 'rose', (tx + dx, 1.6, tz + dz), r=.1, hgt=.02, noline=True)
    g2 = s.group()
    s.add('ell', 'cup', (tx + .3, 1.75, tz - .2), rad=(.3, .3, .3), oid=g2, tag='tea'); s.add('ell', 'gold', (tx + .3, 2.08, tz - .2), rad=(.1, .08, .1), oid=g2, tag='tea')
    g3 = s.group()
    B(s, 'pink', (tx + 1.9, .8, tz - .4), (.7, .2, .7), oid=g3); B(s, 'pink', (tx + 2.5, 1.7, tz - .4), (.15, .8, .7), oid=g3)
    for sg in (-1, 1): B(s, 'rose', (tx + 1.9, 1.2, tz - .4 + sg * .7), (.7, .2, .1), oid=g3)
    for dx in (-.55, .55):
        for dz in (-.55, .55): s.add('cyl', 'gold', (tx + 1.9 + dx, 0, tz - .4 + dz), r=.06, hgt=.6, oid=g3)
    # 러그 + 쿠션 + 촛대 (앞쪽)
    s.add('ell', 'rug', (0, .01, 2.4), rad=(3.6, .04, 1.9))
    s.add('ell', 'pink', (-3.4, .3, 3.4), rad=(.6, .3, .5)); s.add('ell', 'rose', (-2.9, .25, 3.9), rad=(.5, .25, .45))
    for x in (-5.9, ):
        s.add('cyl', 'gold', (x, 0, 3.2), r=.08, hgt=2.6); s.add('cyl', 'gold', (x, 2.6, 3.2), r=.35, hgt=.05)
        for k in range(3):
            s.add('cyl', 'wax', (x - .25 + k * .25, 2.65, 3.2), r=.05, hgt=.4); s.add('ell', 'flame', (x - .25 + k * .25, 3.15, 3.2), rad=(.04, .08, .04), cast=False, noline=True)
        s.lights.append(dict(type='pt', pos=np.array([x + .4, 3.2, 3.4]), col=C('cr'), range=4, k=.8 * (.4 + .6 * e['lamp']), shadow=False))
    # 빛 (따뜻한 분홍 노을빛)
    vol = lights_common(s, e, 0, mixc('lp', 'pk', .25) * 1.08, mixc('pk', 'lp', .4) * 1.0, mixc('cr', 'pk', .3), .03, k=.6)
    s.render(ao_n=6, ao_r=.8, bloom=(.82, 1.6, 6.0, .32), dither=.05, vol=vol)
    dust(s, C('cr'), 22)
    return s


if __name__ == '__main__':
    which = sys.argv[1]; T = sys.argv[2].split(','); Wt = sys.argv[3].split(',')
    meta = {}
    for t in T:
        for w in Wt:
            t0 = time.time()
            s = malrun(t, w) if which == 'm' else roman(t, w)
            hot = finish(s, f'room-{which}-{t}-{w}', ['books', 'cauldron', 'moon', 'teapot', 'broom', 'frog'] if which == 'm' else ['mirror', 'wardrobe', 'piano', 'tea', 'flower', 'bed'])
            meta = {'hot': hot, 'smoke': [round(float(x), 1) for x in s.smoke] if which == 'm' else None}
            print(which, t, w, round(time.time() - t0, 1), flush=True)
    json.dump(meta, open(f'/tmp/hot-{which}.json', 'w'))
