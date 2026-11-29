# 바깥 무대: 노란 벽돌 길 끝의 성 (oz 에메랄드 시티 / gl 분홍 궁전) — 시간 4 × 날씨 3
import sys, math, time
sys.path.insert(0, '/home/claude/art/r3')
import numpy as np
from engine import *
from mats import *
from env import env
from PIL import Image


def roadx(z): return math.sin(z * .05) * 1.2


def scene(kind, t, w):
    e = env(t, w)
    s = Scene(320, 180)
    s.palette = make_palette([(24, 16, 24), (36, 44, 40)], md=110, shades=True)
    s.camera((0, 2.4, 12), (0, 3.6, -40), fov=46)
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
        'road': M(bricks(mixc('cr', 'cr2', .5), mixc('sa', 'br', .3), .7, .35, c2=mixc('cr2', 'sa', .4), bevel=.25)),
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
    for x, z, r, h, m in [(-26, -55, 18, 5, 'hill'), (24, -60, 20, 5.5, 'hill'), (-60, -110, 40, 12, 'hillf'), (55, -120, 45, 13, 'hillf'), (0, -150, 70, 9, 'hillf'),
                          (-12, -26, 7, 1.6, 'grass2'), (13, -30, 8, 1.8, 'grass2'), (0, -48, 11, 2.6, 'hill')]:
        s.add('ell', m, (x, 0, z), rad=(r, h, r * .7))
    # 성
    cz = -50; base = 2.2
    twr = [(0, 0, 2.0, 15, 9), (-3.2, 1, 1.25, 10, 5), (3.3, .6, 1.3, 11, 5.5), (-5.6, 2.2, .95, 7, 4), (5.8, 2.2, 1.0, 7.5, 4), (-1.7, -1.5, 1.0, 12.5, 6), (1.8, -1.8, .9, 13, 6.5)]
    if not em: twr = [(dx, dz, r * 1.05, h * .85, rh * .8) for dx, dz, r, h, rh in twr]
    for dx, dz, r, h, rh in twr:
        g = s.group()
        s.add('cyl', 'wall', (dx, base, cz + dz), r=r, hgt=h, oid=g)
        s.add('cone', 'roof', (dx, base + h, cz + dz), r=r * (1.05 if em else 1.25), hgt=rh, oid=g)
        s.add('ell', 'gold', (dx, base + h + rh + .15, cz + dz), rad=(.18, .3, .18))
        for k in range(int(h // 2.2)):
            for a in (-.35, .35):
                s.add('box', 'win', (dx + math.sin(a) * r * .97, base + 1.4 + k * 2.1, cz + dz + math.cos(a) * r * .97), h=(.16, .38, .06), R=rot('y', a), noline=True, cast=False)
    g = s.group()
    s.add('box', 'wall', (0, base + 1.8, cz + 1.8), h=(6.5, 1.8, 1.4), oid=g)
    for k in range(-6, 7): s.add('box', 'wall', (k * 1.0, base + 3.8, cz + 3.1), h=(.3, .25, .12), oid=g)
    s.add('box', 'roof', (0, base + 1.3, cz + 3.25), h=(.7, 1.3, .05), noline=True)
    s.lights.append(dict(type='pt', pos=np.array([0, base + 5, cz + 6]), col=C('cr'), range=18, k=.8 * e['lamp'], shadow=False))
    # 나무들
    rng = np.random.default_rng(3 if em else 4)
    spots = [(-7, -8), (-11, -14), (-6.5, -20), (-15, -24), (7.5, -10), (12, -16), (6.8, -22), (16, -26), (-20, -36), (20, -40), (-9, -34), (10, -36), (-4.5, -44), (5, -46)]
    for i, (x, z) in enumerate(spots):
        sc = rng.uniform(.8, 1.2)
        g = s.group()
        s.add('cyl', 'trunk', (x, 0, z), r=.16 * sc, hgt=1.5 * sc, oid=g)
        m = ['leaf', 'leaf2', 'leafd'][i % 3]
        s.add('ell', m, (x, 2.0 * sc, z), rad=(1.1 * sc, 1.0 * sc, 1.1 * sc), oid=g)
        s.add('ell', m, (x + .45 * sc, 2.5 * sc, z + .2), rad=(.7 * sc, .65 * sc, .7 * sc), oid=g)
    # 오른쪽 앞 큰 나무
    g = s.group()
    s.add('cyl', 'trunk', (6.4, 0, 4.0), r=.38, hgt=6.5, R=rot('z', .05), oid=g)
    s.add('cyl', 'trunk', (6.3, 3.8, 4.0), r=.18, hgt=2.2, R=rot('z', .8), oid=g)
    for dx, dy, dz, r, m in [(5.6, 7.0, 3.8, 1.9, 'leafd'), (7.3, 6.4, 4.2, 1.7, 'leaf'), (4.4, 6.0, 3.8, 1.4, 'leaf2'), (6.4, 8.2, 3.9, 1.4, 'leaf'), (7.8, 7.8, 3.8, 1.3, 'leafd'), (4.9, 7.9, 4.2, 1.2, 'leaf2')]:
        s.add('ell', m, (dx, dy, dz), rad=(r, r * .85, r))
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
    for k in range(40):
        sg = -1 if k % 2 else 1
        z = rng.uniform(-40, 8); x = roadx(z) + sg * rng.uniform(3.2, 14)
        r = rng.uniform(.35, .8)
        s.add('ell', ['leaf', 'leaf2', 'leafd'][k % 3], (x, r * .4, z), rad=(r * 1.3, r, r))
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
    return s


if __name__ == '__main__':
    kind = sys.argv[1]
    for t in sys.argv[2].split(','):
        for w in sys.argv[3].split(','):
            t0 = time.time(); s = scene(kind, t, w)
            Image.fromarray(s.out).save(f'/home/claude/app6/img/sky2/{kind}-{t}-{w}.png')
            print(kind, t, w, round(time.time() - t0, 1), flush=True)
