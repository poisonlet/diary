# 바깥 무대: 노란 벽돌 길 끝의 성 (에메랄드 시티 / 분홍 궁전) — 시간 4 × 날씨 3
import sys, math, random
sys.path.insert(0, '/home/claude/art')
from px import Canvas, mix, P, bay

W, H = 240, 135
VX, VY = 120, 80  # 소실점 (성 아래)

def grade(t, w, kind):
    G = {}
    night = t == 'night'
    if w == 'clear':
        G['sky'] = {'morn': ['lp', 'pk', mix('pk', 'cr2', .5), 'cr2', 'cr'],
                    'noon': [mix('gr', 'mi', .4), 'mi', mix('mi', 'pp', .5), 'pp', 'cr'],
                    'eve': ['wi', mix('wi', 'ro', .5), 'ro', 'pk', 'cr2'],
                    'night': ['dp', mix('dp', 'fo', .5), 'fo', mix('fo', 'mo', .5), mix('mo', 'du', .35)]}[t]
    elif w == 'rain':
        G['sky'] = {'morn': [mix('sg', 'ol', .5), 'sg', mix('sg', 'pa', .5), 'pa', mix('pa', 'cr2', .5)],
                    'noon': ['ol', mix('ol', 'sg', .5), 'sg', mix('sg', 'pa', .5), 'pa'],
                    'eve': [mix('br', 'wi', .3), mix('ol', 'du', .5), 'du', mix('du', 'pa', .5), 'pa'],
                    'night': ['dp', 'dp', mix('dp', 'fo', .5), 'fo', mix('fo', 'mo', .4)]}[t]
    else:
        G['sky'] = {'morn': [mix('sg', 'pa', .5), 'pa', mix('pa', 'pp', .5), 'pp', 'pp'],
                    'noon': [mix('sg', 'mi', .5), mix('mi', 'pp', .3), mix('pp', 'mi', .3), 'pp', 'pp'],
                    'eve': [mix('ro', 'du', .5), 'du', mix('du', 'pk', .5), mix('pk', 'pp', .4), 'pp'],
                    'night': ['dp', mix('dp', 'fo', .5), 'fo', mix('fo', 'mo', .5), mix('mo', 'sg', .4)]}[t]
    sky = G['sky']
    hz = sky[-1]
    dark = {'morn': 0, 'noon': 0, 'eve': .25, 'night': .55}[t] + (.15 if w == 'rain' else 0)
    def sh(c, k=1.0):  # 시간대에 맞게 어둡게 (검정 대신 진초록으로)
        return mix(c, 'dp', min(.8, dark * k))
    snow = w == 'snow'
    G['far'] = mix(hz, 'mo', .35 if not night else .25)
    G['far2'] = mix(hz, 'fo', .5 if not night else .45)
    G['hillF'] = sh(mix('lg', hz, .35) if not snow else mix('pp', hz, .3))
    G['hillFs'] = sh(mix('gr', hz, .25) if not snow else mix('pa', hz, .2))
    G['hillN'] = sh('lg' if not snow else 'pp')
    G['hillNs'] = sh('gr' if not snow else 'pa')
    G['hillNe'] = sh('mi' if not snow else 'pp', .6)
    G['grass'] = sh('bg2' if not snow else 'pp', .9)
    G['grass2'] = sh('mo' if not snow else 'pa', .8)
    G['grassL'] = sh('lg' if not snow else 'pp', .7)
    G['tuft'] = sh('fo' if not snow else 'sg', .5)
    G['roadA'] = sh('cr' if not snow else 'pp', .9)
    G['roadB'] = sh('cr2' if not snow else 'pa', .9)
    G['roadM'] = sh('sa' if not snow else 'sg', .9)
    G['roadE'] = sh('br', .6)
    if kind == 'em':
        G['cL'], G['cS'], G['cD'], G['roofL'], G['roofS'] = sh('lg', .7), sh('bg2', .7), sh('mo', .7), sh('mi', .6), sh('gr', .7)
        G['aura'] = 'mi' if not night else 'lg'
    else:
        G['cL'], G['cS'], G['cD'], G['roofL'], G['roofS'] = sh('pp', .6), sh('lp', .7), sh('du', .7), sh('pk', .6), sh('ro', .7)
        G['aura'] = 'pk' if not night else 'lp'
    G['win'] = 'cr' if (night or t == 'eve' or w == 'rain') else sh('fo', .5)
    G['trunk'], G['trunkL'] = sh('br', .6), sh('sa', .7)
    G['leaf'], G['leafM'], G['leafL'] = sh('fo', .4), sh('mo', .6), sh('bg2', .8)
    G['flower'] = sh('wi', .4) if kind == 'em' else sh('ro', .4)
    G['flowerL'] = sh('ro', .5) if kind == 'em' else sh('pk', .5)
    G['lampGlow'] = 'cr' if dark > .2 else 'cr2'
    G['lampStr'] = .55 if night else .35 if dark > .2 else .12
    G['dark'] = dark
    return G

def sh2(G, c_):
    return mix(c_, 'dp', min(.8, G['dark'] * .7))

def scene(t, w, kind, seed=5):
    rnd = random.Random(seed)
    G = grade(t, w, kind)
    c = Canvas(W, H)
    sky = G['sky']
    n = len(sky)
    cols = []
    for i in range(n - 1):
        for k in range(2): cols.append(mix(sky[i], sky[i + 1], k / 2))
    cols.append(sky[-1])
    c.bands(0, 0, W - 1, 82, cols)
    night = t == 'night'
    # 별
    if night and w == 'clear':
        for _ in range(70):
            x, y = rnd.randrange(W), rnd.randrange(0, 58)
            c.put(x, y, 'cr' if rnd.random() < .3 else mix('cr', sky[1], .5))
        for x, y in [(30, 12), (70, 8), (160, 14), (210, 30)]:
            for dx, dy in [(0, 0), (1, 0), (-1, 0), (0, 1), (0, -1)]: c.put(x + dx, y + dy, 'cr')
    # 해 · 달
    if w == 'clear':
        sx, sy, sr = {'morn': (52, 44, 9), 'noon': (176, 20, 8), 'eve': (190, 56, 11), 'night': (186, 22, 7)}[t]
        hal = {'morn': 'cr', 'noon': 'pp', 'eve': 'cr2', 'night': mix('mo', 'cr', .5)}[t]
        c.light(sx, sy, sr * 5, hal, .5)
        c.light(sx, sy, sr * 2.2, 'cr', .6)
        c.ellipse(sx, sy, sr, sr, 'cr')
        if night:
            c.ellipse(sx + 3, sy - 2, sr - 1, sr - 1, sky[1])
        else:
            c.ellipse(sx - 2, sy - 2, sr * .5, sr * .5, 'pp')
    # 구름
    def cloud(cx, cy, s, light, mid, shade):
        blobs = [(cx, cy, 9 * s, 5 * s), (cx - 8 * s, cy + 2 * s, 6 * s, 4 * s), (cx + 9 * s, cy + 2 * s, 7 * s, 4 * s), (cx + 3 * s, cy - 3 * s, 6 * s, 4 * s)]
        for bx, by, rx, ry in blobs: c.ellipse(bx, by + 1.5 * s, rx, ry, shade)
        for bx, by, rx, ry in blobs: c.ellipse(bx, by, rx, ry * .9, mid)
        for bx, by, rx, ry in blobs: c.ellipse(bx - 1 * s, by - 1.2 * s, rx * .7, ry * .55, light)
    if w == 'clear':
        cl = {'morn': ('pp', 'lp', 'pk'), 'noon': ('pp', mix('pp', 'mi', .4), 'mi'), 'eve': ('cr2', 'pk', 'du'), 'night': (mix('mo', 'sg', .3), 'mo', mix('fo', 'mo', .5))}[t]
        for cx, cy, s in [(30, 22, 1.1), (96, 12, .8), (150, 34, .9), (218, 16, 1.0)]: cloud(cx, cy, s, *cl)
    else:
        top = sky[0]
        cl = (mix(sky[2], 'pp', .25), sky[2], sky[1]) if not night else (mix('fo', 'mo', .4), 'fo', 'dp')
        for i in range(9):
            cloud(i * 30 - 6, 6 + (i % 3) * 5, 1.25, *cl)
        for i in range(8):
            cloud(i * 33 + 10, 20 + (i % 2) * 6, 1.0, *cl)
    # 먼 산 두 겹 (대기 원근)
    for layer, col, base, amp, fr in [(0, G['far'], 66, 7, .05), (1, G['far2'], 72, 5, .09)]:
        for x in range(W):
            y = base - amp * (.6 * math.sin(x * fr + layer * 2) + .4 * math.sin(x * fr * 2.3 + 1)) - (6 if abs(x - 60) < 30 and layer == 0 else 0) * math.cos((x - 60) / 30 * math.pi / 2)
            c.rect(x, y, x, 82, col)
            if w == 'snow' and layer == 0: c.rect(x, y, x, y + 1, mix(col, 'pp', .6))
    c.shine([(0, 58), (W, 58), (W, 86), (0, 86)], sky[-1], .35, fall=-.4)
    # 성
    aura = G['aura']
    c.light(VX, 64, 54, aura, .35 if not night else .55, ry=34)
    towers = [(-26, 7, 18, 10), (-16, 8, 30, 12), (-6, 9, 44, 14), (0, 11, 56, 17), (8, 9, 40, 14), (18, 8, 26, 12), (27, 6, 16, 9)]
    for dx, tw, th, rh in sorted(towers, key=lambda q: q[2]):
        x0, x1 = VX + dx - tw / 2, VX + dx + tw / 2
        y1 = 82; y0 = y1 - th
        c.rect(x0, y0, x1, y1, G['cS'])
        c.rect(x0, y0, (x0 + x1) / 2 - .5, y1, G['cL'])
        c.rect(x1 - 1, y0, x1, y1, G['cD'])
        # 창문
        for wy in range(int(y0 + 4), int(y1 - 3), 6):
            for wx in [x0 + 2, x1 - 3] if tw > 7 else [x0 + tw / 2 - .5]:
                c.rect(wx, wy, wx, wy + 1, G['win'])
                if night or t == 'eve': c.light(wx + .5, wy + 1, 4, 'cr', .45)
        # 지붕
        c.poly([(x0 - 1, y0), (x1 + 1, y0), ((x0 + x1) / 2, y0 - rh)], G['roofS'])
        c.poly([(x0 - 1, y0), ((x0 + x1) / 2, y0), ((x0 + x1) / 2, y0 - rh)], G['roofL'])
        if w == 'snow':
            c.poly([((x0 + x1) / 2 - 2, y0 - rh + 4), ((x0 + x1) / 2 + 2, y0 - rh + 4), ((x0 + x1) / 2, y0 - rh)], 'pp')
            c.rect(x0 - 1, y0, x1 + 1, y0, 'pp')
        c.line((x0 + x1) / 2, y0 - rh, (x0 + x1) / 2, y0 - rh - 3, G['cD'])
        c.put((x0 + x1) / 2 + 1, y0 - rh - 3, G['flower'])
    c.rect(VX - 30, 78, VX + 30, 82, G['cD'])
    c.rect(VX - 30, 77, VX + 30, 77, G['cL'])
    c.rect(VX - 3, 76, VX + 3, 82, mix(G['cD'], 'dp', .3))
    # 언덕 두 겹 + 나무
    def hill(base, amp, fr, ph, col, scol, ecol):
        tops = []
        for x in range(W):
            y = base - amp * (.5 + .5 * math.sin(x * fr + ph)) - 3 * math.sin(x * fr * 3.1 + ph)
            tops.append(y)
            c.rect(x, y, x, H, col)
            c.put(x, y, ecol)
            # 아래쪽 그늘 (디더)
            for yy in range(int(y) + 5, H):
                if (yy - y) > 9 or (yy - y > 7 and (x + yy) % 2 == 0): c.put(x, yy, scol)
        return tops
    tF = hill(84, 6, .045, 1.3, G['hillF'], G['hillFs'], G['hillNe'])
    def tree(x, y, s, snowy):
        c.rect(x, y - 2 * s, x, y, G['trunk'])
        c.ellipse(x, y - 4 * s, 2.6 * s, 3 * s, G['leaf'])
        c.ellipse(x - .6 * s, y - 4.6 * s, 1.8 * s, 2 * s, G['leafM'])
        c.put(x - s, y - 5.5 * s, G['leafL'])
        if snowy: c.ellipse(x, y - 6 * s, 2 * s, .9 * s, 'pp')
    xs = []
    x = 4
    while x < W - 4:
        if not (88 < x < 152):
            for k in range(rnd.randint(1, 3)): xs.append((x + k * 4 + rnd.randint(-1, 1), .8 + rnd.random() * .5))
        x += rnd.randint(10, 22)
    for x, sz in xs:
        x = min(W - 1, max(0, x)); tree(x, tF[x] + 2, sz, w == 'snow')
    tN = hill(98, 7, .03, 4.0, G['hillN'], G['hillNs'], G['hillNe'])
    for x in [14, 40, 196, 226]:
        tree(x, tN[x] + 3, 1.6, w == 'snow')
    # 노란 벽돌 길 (원근)
    def hw(y): return 1.5 + (y - VY) * 1.08
    for y in range(VY, H):
        x0, x1 = VX - hw(y), VX + hw(y)
        c.rect(x0, y, x1, y, G['roadA'])
    d, rows = 1.0, []
    y = VY + 1.0
    while y < H:
        rows.append(y); d *= 1.2; y = VY + d * 1.3 + (len(rows) * .4)
    for i, ry in enumerate(rows):
        x0, x1 = VX - hw(ry), VX + hw(ry)
        c.rect(x0, ry, x1, ry, G['roadM'])
        nb = 8
        for k in range(nb + 1):
            u = -1 + 2 * k / nb + (1 / nb if i % 2 else 0)
            if -1 < u < 1:
                ny = rows[i + 1] if i + 1 < len(rows) else H
                for yy in range(int(ry), int(ny)):
                    c.put(VX + u * hw(yy), yy, G['roadM'])
        if i % 3 == 1:
            ny = rows[i + 1] if i + 1 < len(rows) else H
            for yy in range(int(ry) + 1, int(ny)):
                for xx in range(int(VX - hw(yy) * .3), int(VX + hw(yy) * .1)):
                    if bay(xx, yy) < .5: c.put(xx, yy, G['roadB'])
    for y in range(VY, H):
        c.put(VX - hw(y) - 1, y, G['roadE']); c.put(VX + hw(y) + 1, y, G['roadE'])
    # 울타리: 소실점으로 모이는 기둥과 가로대
    fence, fenceL = sh2(G, 'br'), sh2(G, 'sa')
    posts = []
    d_ = 2.0
    while True:
        y = VY + d_
        if y > H + 20: break
        posts.append(y); d_ *= 1.32
    for side in (-1, 1):
        prev = None
        for y in posts:
            x = VX + side * (hw(y) + 4 + (y - VY) * .25)
            ph = max(1, (y - VY) * .32)
            if y - ph < H:
                c.rect(x - ph * .08, y - ph, x + ph * .08, min(H - 1, y), fence)
                c.put(x - ph * .08, y - ph, fenceL)
                if w == 'snow': c.rect(x - ph * .1 - .5, y - ph - 1, x + ph * .1 + .5, y - ph, 'pp')
            if prev:
                (px_, py_, pph) = prev
                c.line(px_, py_ - pph * .7, x, y - ph * .7, fence)
                c.line(px_, py_ - pph * .35, x, y - ph * .35, fence)
            prev = (x, y, ph)
    # 앞쪽 풀밭 결 + 꽃 (가까울수록 크게)
    for _ in range(260 if w != 'snow' else 70):
        y = rnd.randint(100, H - 1); x = rnd.randrange(W)
        if abs(x - VX) < hw(y) + 3: continue
        ln = 1 + int((y - 98) / 11)
        for b in (-1, 0, 1):
            col = G['tuft'] if b else G['grassL']
            for k in range(ln - abs(b)): c.put(x + b * (k // 2 + 1) * (1 if b else 0) + (b if k > 0 else 0), y - k, col)
    if w != 'snow':
        for cx0, cy0, n_ in [(52, 122, 9), (78, 108, 6), (168, 112, 7), (190, 128, 9), (12, 112, 5), (150, 128, 6)]:
            for _ in range(n_):
                x = cx0 + rnd.randint(-9, 9); y = cy0 + rnd.randint(-5, 5)
                if abs(x - VX) < hw(y) + 3: continue
                sz = 1 + (y - 100) / 14
                c.line(x, y + 1, x, y + sz + 2, G['tuft'])
                c.ellipse(x, y, sz, sz * .8, G['flower'])
                c.put(x - 1, y - 1, G['flowerL']); c.put(x, y, mix(G['flower'], 'dp', .4))
    else:
        for y in range(VY, H):
            for side in (-1, 1):
                x = VX + side * (hw(y) + 2)
                for k in range(int(1 + (y - VY) / 12)): c.put(x + side * k, y, 'pp' if k % 2 == 0 else 'pa')
    # 비: 길 위 물웅덩이와 반사
    if w == 'rain':
        for px_, py_, rx in [(VX - 20, 112, 10), (VX + 16, 124, 13), (VX - 4, 96, 5)]:
            c.ellipse(px_, py_, rx, rx * .28, mix(sky[2], 'pp', .2))
            c.ellipse(px_ - rx * .3, py_ - 1, rx * .4, rx * .1, 'pp')
            c.line(px_ - rx * .6, py_ + 1, px_ + rx * .5, py_ + 1, G['roadE'])
        for yy in range(84, H, 2):
            if bay(VX, yy) < .5: c.put(VX + (yy % 5) - 2, yy, mix(G['aura'], 'pp', .4))
    # 왼쪽 가로등 (빛 번짐)
    lx = 28
    c.rect(lx, 70, lx + 1, H, mix('dp', 'fo', .3))
    c.rect(lx - 2, H - 4, lx + 3, H, mix('dp', 'fo', .3))
    c.rect(lx - 3, 62, lx + 4, 70, mix('dp', 'fo', .2))
    c.rect(lx - 2, 63, lx + 3, 68, G['lampGlow'])
    c.rect(lx - 4, 61, lx + 5, 61, mix('dp', 'fo', .2))
    c.light(lx + .5, 66, 30, G['lampGlow'], G['lampStr'] + .1)
    c.light(lx + .5, 66, 10, 'cr', G['lampStr'] + .3)
    if G['dark'] > .2:
        c.light(lx + .5, H - 3, 22, G['lampGlow'], .45, ry=6)
    # 오른쪽 앞 큰 나무 (화면을 감싸는 액자)
    tx = 224
    c.poly([(tx - 8, H), (tx + 14, H), (tx + 9, 96), (tx + 8, 30), (tx + 2, 30), (tx + 1, 96)], G['trunk'])
    c.poly([(tx - 5, H), (tx - 1, H), (tx + 3, 96), (tx + 3, 32), (tx + 2, 32), (tx + 1, 96)], G['trunkL'])
    for k in range(6): c.line(tx + 3 + k % 2, 120 - k * 14, tx + 5, 116 - k * 14, mix(G['trunk'], 'dp', .3))
    c.poly([(tx + 2, 52), (tx + 4, 50), (tx - 22, 26), (tx - 24, 28)], G['trunk'])
    c.poly([(tx + 6, 44), (tx + 8, 46), (tx + 22, 24), (tx + 20, 22)], G['trunk'])
    c.poly([(tx - 12, H), (tx + 18, H), (tx + 10, H - 5), (tx - 6, H - 5)], G['trunk'])
    for i in range(90):
        a = rnd.uniform(0, math.pi * 2); r = rnd.uniform(0, 1)
        x = 218 + math.cos(a) * 40 * r; y = 20 + math.sin(a) * 26 * r
        c.ellipse(x, y, 5, 4, G['leaf'])
    for i in range(50):
        a = rnd.uniform(0, math.pi * 2); r = rnd.uniform(0, .9)
        x = 220 + math.cos(a) * 30 * r; y = 14 + math.sin(a) * 18 * r
        c.ellipse(x - 1, y - 1, 3, 2.5, G['leafM'])
        if rnd.random() < .4: c.put(x - 2, y - 2, G['leafL'])
        if w == 'snow' and rnd.random() < .5: c.rect(x - 2, y - 3, x + 1, y - 3, 'pp')
    c.light(206, 122, 30, 'dp', .3, ry=7)
    # 햇살 (빛줄기 + 빛먼지)
    if w == 'clear' and t != 'night':
        sx = {'morn': 52, 'noon': 176, 'eve': 190}[t]
        for k, ang in enumerate([-0.5, -0.25, 0.05, 0.3]):
            x0 = sx + 4 * k
            c.shine([(sx - 2, 30), (sx + 2, 30), (x0 + math.tan(ang) * 110 + 18, H), (x0 + math.tan(ang) * 110 - 6, H)], 'cr', .22, fall=.8)
    if t == 'night' and w == 'clear':
        c.shine([(184, 26), (190, 26), (150, H), (110, H)], mix('mo', 'cr', .6), .2, fall=.7)
    dust = 'cr' if t != 'night' else 'lg'
    for _ in range(40):
        x, y = rnd.randrange(W), rnd.randrange(30, H - 10)
        c.put(x, y, dust)
    return c

if __name__ == '__main__':
    import os
    out = '/home/claude/app6/img/sky2'
    os.makedirs(out, exist_ok=True)
    for kind, pre in [('em', 'oz'), ('pk', 'gl')]:
        for t in ['morn', 'noon', 'eve', 'night']:
            for w in ['clear', 'rain', 'snow']:
                scene(t, w, kind).save(f'{out}/{pre}-{t}-{w}.png')
    print('ok')
