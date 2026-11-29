# 시간 · 날씨별 빛과 하늘
import numpy as np
from engine import C, mixc, norm, fbm, hash1, BAY4

SKY = {
    'clear': {'morn': [np.array([142, 190, 234]) / 255, np.array([164, 204, 240]) / 255, np.array([188, 218, 246]) / 255, np.array([212, 232, 250]) / 255, np.array([234, 244, 252]) / 255],
              'noon': [mixc('gr', 'mi', .4), 'mi', mixc('mi', 'pp', .5), 'pp', 'cr'],
              'eve': ['lp', 'pk', mixc('pk', 'cr2', .5), 'cr2', 'cr'],
              'night': ['dp', mixc('dp', 'fo', .5), 'fo', mixc('fo', 'mo', .5), mixc('mo', 'du', .35)]},
    'rain': {'morn': [mixc('sg', 'ol', .5), 'sg', mixc('sg', 'pa', .5), 'pa', mixc('pa', 'cr2', .5)],
             'noon': ['ol', mixc('ol', 'sg', .5), 'sg', mixc('sg', 'pa', .5), 'pa'],
             'eve': [mixc('br', 'wi', .3), mixc('ol', 'du', .5), 'du', mixc('du', 'pa', .5), 'pa'],
             'night': ['dp', 'dp', mixc('dp', 'fo', .5), 'fo', mixc('fo', 'mo', .4)]},
    'snow': {'morn': [mixc('sg', 'pa', .5), 'pa', mixc('pa', 'pp', .5), 'pp', 'pp'],
             'noon': [mixc('sg', 'mi', .5), mixc('mi', 'pp', .3), mixc('pp', 'mi', .3), 'pp', 'pp'],
             'eve': [mixc('ro', 'du', .5), 'du', mixc('du', 'pk', .5), mixc('pk', 'pp', .4), 'pp'],
             'night': ['dp', mixc('dp', 'fo', .5), 'fo', mixc('fo', 'mo', .5), mixc('mo', 'sg', .4)]},
}
# 해/달이 오는 방향 (뒤쪽 창 너머, -z)
SUN = {'morn': (-.75, .42, -1), 'noon': (-.25, 1.25, -1), 'eve': (.8, .3, -1), 'night': (.45, .7, -1)}
SUNC = {'morn': np.array([255, 250, 236]) / 255, 'noon': C('cr'), 'eve': mixc('cr2', 'pk', .45), 'night': mixc('mi', 'cr', .3)}


def env(t, w):
    e = {}
    stops = [C(c) if isinstance(c, str) else c for c in SKY[w][t]]
    d = norm(np.array(SUN[t], float))
    e['sdir'] = d
    e['scol'] = SUNC[t]
    e['sk'] = {'clear': 1.0, 'rain': .12, 'snow': .45}[w] * {'morn': .95, 'noon': 1.0, 'eve': .9, 'night': .55}[t]
    e['vol'] = {'clear': 1.0, 'rain': .0, 'snow': .35}[w]
    e['lamp'] = min(1, {'morn': .15, 'noon': 0, 'eve': .7, 'night': 1}[t] + (.5 if w == 'rain' else 0))
    e['amb'] = {'morn': .92, 'noon': 1.0, 'eve': .8, 'night': .58}[t] * (.82 if w == 'rain' else 1.0)
    e['night'] = t == 'night'

    def sky(D):
        el = np.clip(D[:, 1] * 2.0 + .05, 0, .999)
        f = (1 - el) * (len(stops) - 1)
        i = np.clip(f.astype(int), 0, len(stops) - 2); fr = f - i
        n = len(D)
        bx = hash1(D[:, 0] * 900, D[:, 1] * 900, 3)
        pick = np.where((fr > .78) & (bx < (fr - .78) * 4.5), i + 1, i)
        pick = np.where(fr > .92, i + 1, pick)
        col = np.array(stops)[np.minimum(pick, len(stops) - 1)]
        # 구름
        cl = fbm(np.stack([D[:, 0] * 5, D[:, 1] * 14, D[:, 2] * 5], 1) + 4)
        thr = {'clear': .62, 'rain': .42, 'snow': .5}[w]
        cc = {'clear': {'night': mixc('fo', 'mo', .6)}.get(t, C('pp')), 'rain': mixc('ol', 'sg', .3) if t != 'night' else mixc('dp', 'fo', .6),
              'snow': C('pp') if t != 'night' else mixc('fo', 'sg', .5)}[w]
        cm = (cl > thr) & (D[:, 1] > .02)
        col = np.where(cm[:, None], cc[None] * .9 + col * .1, col)
        if t == 'morn' and w == 'clear':
            shade = (cl > thr) & (cl < thr + .05) & (D[:, 1] > .02)
            col = np.where(shade[:, None], np.array([214, 228, 246])[None] / 255, col)
        cm2 = (cl > thr + .08) & (D[:, 1] > .02)
        col = np.where(cm2[:, None], np.minimum(cc[None] * 1.08, 1), col)
        if t == 'night' and w == 'clear':
            st = (hash1(D[:, 0] * 400, D[:, 1] * 400, 1) > .992) & ~cm
            col = np.where(st[:, None], C('cr')[None], col)
        # 해/달 원반
        if w != 'rain':
            dd = (D * d[None]).sum(1)
            disk = dd > .9992
            col = np.where(disk[:, None], C('cr')[None] if t != 'night' else C('pp')[None], col)
            halo = (dd > .996) & ~disk
            col = np.where(halo[:, None], col * .5 + e['scol'][None] * .6, col)
        return col
    e['sky'] = sky
    e['hz'] = stops[-1]
    return e
