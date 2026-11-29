# 말런의 방 · 로망의 방 — 한 점 투시, 창빛, 촛불빛, 빛먼지
import sys, math, random
sys.path.insert(0, '/home/claude/art')
from px import Canvas, mix, P, bay

W, H = 240, 135
VX, VY = 120, 60
BX0, BX1, BY0, BY1 = 52, 188, 14, 84

def proj_floor_x(x_back, y):  # 뒷벽 바닥선의 x를 y 높이로 끌어오기
    return VX + (x_back - VX) * (y - VY) / (BY1 - VY)

def left_wall_y(x, top):  # 왼쪽 벽 경계
    if top: return 0 if x < 31 else (x - 31) * 14 / 21
    return 102 - 18 * x / 52
def right_wall_y(x, top):
    xr = W - x
    return left_wall_y(xr, top)

def shell(c, wallB, wallS, ceil, floorA, floorB, line):
    c.poly([(31, 0), (209, 0), (BX1, BY0), (BX0, BY0)], ceil)
    c.rect(BX0, BY0, BX1, BY1, wallB)
    c.poly([(0, 0), (31, 0), (BX0, BY0), (BX0, BY1), (0, 102)], wallS)
    c.poly([(209, 0), (W, 0), (W, 102), (BX1, BY1), (BX1, BY0)], wallS)
    c.poly([(0, 102), (BX0, BY1), (BX1, BY1), (W, 102), (W, H), (0, H)], floorA)
    # 바닥 결 (원근선)
    for xb in range(BX0, BX1 + 1, 8):
        c.line(xb, BY1, proj_floor_x(xb, H), H, line)
    ys = []; z = 1.0
    while True:
        y = VY + (BY1 - VY) * z
        if y > H: break
        ys.append(y); z *= 1.28
    return ys

def checker(c, ys, a, b):
    for y in range(BY1, H):
        k = sum(1 for yy in ys if yy <= y)
        for x in range(0, W):
            if y < 102 - 18 * min(x, W - x) / 52 and (x < BX0 or x > BX1): continue
            u = (x - VX) / max(.1, (y - VY)) * (BY1 - VY)
            col = int((u + 400) // 8) + k
            c.put(x, y, a if col % 2 else b)

def dust(c, rnd, area, n, col):
    x0, y0, x1, y1 = area
    for _ in range(n):
        x, y = rnd.randint(x0, x1), rnd.randint(y0, y1)
        c.put(x, y, col)

def roman_room():
    rnd = random.Random(3)
    c = Canvas(W, H)
    wall, wallS = mix('lp', 'pp', .2), mix('lp', 'pk', .45)
    ys = shell(c, wall, wallS, mix('pp', 'cr2', .4), 'pp', mix('du', 'pp', .35), mix('du', 'pp', .2))
    checker(c, ys, 'pp', mix('du', 'pp', .45))
    for y in ys: c.line(0, y, W, y, mix('du', 'pp', .2))
    # 벽지 다마스크 (뒷벽)
    for y in range(BY0 + 8, 62, 8):
        for x in range(BX0 + 4 + (y // 8 % 2) * 4, BX1 - 2, 8):
            for dx, dy in [(0, -1), (-1, 0), (1, 0), (0, 1), (0, 0)]: c.put(x + dx, y + dy, mix('pk', wall, .4))
    # 옆벽 줄무늬 (원근)
    for xs in range(4, BX0, 6):
        c.line(xs, left_wall_y(xs, True) + 1, xs, left_wall_y(xs, False) - 1, mix('pk', wallS, .3))
        xr = W - xs; c.line(xr, left_wall_y(xs, True) + 1, xr, left_wall_y(xs, False) - 1, mix('pk', wallS, .3))
    # 몰딩 · 징두리
    c.rect(BX0, BY0, BX1, BY0 + 3, 'cr2'); c.rect(BX0, BY0 + 3, BX1, BY0 + 3, 'sa')
    for x in range(BX0 + 1, BX1, 3): c.put(x, BY0 + 2, 'sa')
    c.rect(BX0, 64, BX1, BY1, 'pp'); c.rect(BX0, 64, BX1, 65, 'cr2'); c.rect(BX0, BY1 - 1, BX1, BY1, mix('du', 'pp', .3))
    for x in range(BX0 + 4, BX1 - 10, 16): c.rect(x, 68, x + 11, 80, mix('pk', 'pp', .6)); c.rect(x + 1, 69, x + 10, 79, 'pp')
    c.poly([(0, 82), (BX0, 64), (BX0, BY1), (0, 102)], mix('pp', 'lp', .3))
    c.poly([(W, 82), (BX1, 64), (BX1, BY1), (W, 102)], mix('pp', 'lp', .3))
    c.line(0, 82, BX0, 64, 'cr2'); c.line(W, 82, BX1, 64, 'cr2')
    # 큰 아치 창 + 커튼
    wx0, wx1, wy0, wy1 = 102, 138, 22, 66
    c.rect(wx0 - 3, wy0 + 14, wx1 + 3, wy1 + 3, 'cr2')
    c.ellipse((wx0 + wx1) / 2, wy0 + 15, (wx1 - wx0) / 2 + 3, 17, 'cr2')
    c.rect(wx0, wy0 + 14, wx1, wy1, 'mi')
    c.ellipse((wx0 + wx1) / 2, wy0 + 15, (wx1 - wx0) / 2, 15, 'mi')
    c.bands(wx0, wy0, wx1, wy1, [mix('mi', 'pp', .2), mix('mi', 'pp', .5), 'pp', 'cr'])
    for x in range(wx0, wx1 + 1):
        for y in range(wy0 - 1, wy0 + 14):
            if ((x + .5 - (wx0 + wx1) / 2) / ((wx1 - wx0) / 2)) ** 2 + ((y + .5 - (wy0 + 15)) / 15) ** 2 > 1: c.put(x, y, 'cr2')
    c.ellipse(112, 40, 6, 2, 'pp'); c.ellipse(128, 32, 5, 2, 'pp')  # 창밖 구름
    for x in [(wx0 + wx1) // 2]: c.rect(x - 1, wy0, x, wy1, 'cr2')
    for y in [wy0 + 22, wy0 + 34]: c.rect(wx0, y, wx1, y, 'cr2')
    c.rect(wx0 - 4, wy1 + 1, wx1 + 4, wy1 + 3, 'sa')
    for side in (-1, 1):
        cx = wx0 - 6 if side < 0 else wx1 + 6
        c.poly([(cx - 7, wy0 - 6), (cx + 7, wy0 - 6), (cx + 5 * side + 2, wy1 + 12), (cx - 5 * side + 2 * side, wy1 + 12)], 'pk')
        for k in range(-5, 6, 3): c.line(cx + k, wy0 - 4, cx + k * .5 + side * 3, wy1 + 10, 'ro' if k % 2 else mix('pk', 'pp', .4))
        c.rect(cx - 2, wy0 + 30, cx + 2, wy0 + 32, 'cr2')
    c.poly([(wx0 - 14, wy0 - 8), (wx1 + 14, wy0 - 8), (wx1 + 6, wy0 + 2), ((wx0 + wx1) / 2, wy0 - 2), (wx0 - 6, wy0 + 2)], 'ro')
    c.poly([(wx0 - 14, wy0 - 9), (wx1 + 14, wy0 - 9), (wx1 + 12, wy0 - 6), (wx0 - 12, wy0 - 6)], 'cr2')
    # 왼쪽 벽: 타원 거울 + 화장대
    c.ellipse(22, 46, 9, 16, 'cr2'); c.ellipse(22, 46, 7, 14, mix('mi', 'pp', .5)); c.ellipse(20, 41, 3, 6, 'pp')
    c.put(22, 29, 'pk'); c.put(21, 30, 'cr2'); c.put(23, 30, 'cr2')
    c.poly([(6, 68), (36, 60), (36, 80), (6, 92)], mix('pp', 'cr2', .3))
    c.poly([(6, 68), (36, 60), (38, 61), (8, 69)], 'cr2')
    c.line(14, 72, 30, 67, 'du'); c.line(14, 80, 30, 75, 'du')
    c.ellipse(27, 59, 3, 2, 'cr'); c.put(27, 57, 'pk')  # 왕관
    # 오른쪽 벽: 옷장
    c.poly([(204, 26), (232, 12), (232, 96), (204, 84)], 'pp')
    c.poly([(204, 26), (232, 12), (234, 10), (202, 24)], 'cr2')
    c.line(218, 20, 218, 90, 'du'); c.put(216, 54, 'cr2'); c.put(220, 54, 'cr2')
    c.poly([(208, 32), (216, 28), (216, 46), (208, 48)], mix('pk', 'pp', .6)); c.poly([(220, 27), (229, 22), (229, 42), (220, 45)], mix('pk', 'pp', .6))
    # 피아노 (왼쪽 뒤)
    c.poly([(56, 74), (96, 72), (100, 86), (58, 90)], 'pp')
    c.poly([(58, 90), (100, 86), (100, 92), (58, 96)], mix('du', 'pp', .4))
    c.poly([(60, 74), (92, 72), (84, 54)], mix('pp', 'cr2', .4)); c.line(60, 74, 84, 54, 'du')
    for x in range(60, 96, 3): c.rect(x, 78, x + 1, 80, 'pp'); c.put(x + 2, 78, 'g')
    c.rect(60, 76, 96, 76, 'du')
    for x in (62, 96): c.rect(x, 92, x + 1, 100, 'cr2')
    # 샹들리에 + 빛
    c.line(120, 0, 120, 8, 'cr2')
    c.ellipse(120, 14, 14, 3, 'cr2'); c.ellipse(120, 14, 12, 2, 'sa')
    for k, x in enumerate(range(108, 133, 6)):
        c.rect(x, 9, x, 12, 'pp'); c.put(x, 8, 'cr'); c.put(x, 7, 'pk')
        c.put(x, 17, 'mi'); c.put(x, 18, 'pp')
    c.rect(119, 16, 121, 21, 'cr2'); c.put(120, 22, 'mi')
    c.light(120, 12, 40, 'cr', .45, ry=26)
    # 꽃병 받침 (창 오른쪽)
    c.rect(150, 70, 154, 86, 'cr2'); c.rect(148, 68, 156, 69, 'sa'); c.ellipse(152, 64, 4, 4, 'pp')
    for fx, fy, col in [(149, 58, 'ro'), (153, 56, 'wi'), (156, 59, 'pk'), (151, 54, 'pk')]: c.ellipse(fx, fy, 2, 2, col); c.put(fx - 1, fy - 1, 'lp')
    c.line(151, 60, 152, 64, 'mo'); c.line(155, 61, 153, 64, 'mo')
    # 러그 (원근 타원)
    c.ellipse(120, 112, 58, 14, 'ro'); c.ellipse(120, 112, 55, 12.5, 'pk'); c.ellipse(120, 112, 44, 9, 'lp')
    for a in range(0, 360, 20):
        x = 120 + math.cos(math.radians(a)) * 50; y = 112 + math.sin(math.radians(a)) * 11.3; c.put(x, y, 'cr2')
    c.ellipse(120, 112, 14, 3, mix('pk', 'ro', .4))
    # 캐노피 침대 (오른쪽 벽에 머리)
    c.poly([(204, 56), (236, 46), (236, 98), (204, 96)], mix('pp', 'cr2', .4))
    c.poly([(206, 58), (234, 49), (234, 66), (206, 72)], 'pk'); c.ellipse(220, 54, 10, 4, 'pk')
    for k in range(4): c.ellipse(210 + k * 6, 66 - k * 2, 2, 2, 'ro')
    c.poly([(184, 100), (206, 94), (240, 100), (240, 128), (192, 132)], 'pp')
    c.poly([(186, 108), (210, 102), (240, 108), (240, 128), (192, 132)], 'pk')
    for k in range(5): c.line(192 + k * 10, 107 - k, 196 + k * 10, 131 - k, 'ro')
    c.line(186, 108, 240, 110, 'ro')
    c.ellipse(212, 98, 8, 3, 'pp'); c.ellipse(226, 99, 8, 3, 'pp'); c.ellipse(219, 99, 3, 2, 'lp')
    c.rect(186, 50, 187, 132, 'cr2'); c.rect(185, 48, 188, 49, 'cr2')
    c.line(186, 50, 236, 38, 'cr2')
    for x in range(187, 236):
        y = 50 - (x - 186) * 12 / 50
        for k in range(1, 5 + int(2 * abs(math.sin((x - 186) / 5)))): c.put(x, y + k, 'ro' if k < 2 else 'pk')
    c.poly([(188, 52), (196, 50), (192, 94), (188, 98)], mix('pk', 'pp', .35))
    c.line(192, 70, 196, 68, 'cr2')
    # 티 테이블 (왼쪽 앞) + 케이크
    c.rect(36, 118, 38, 134, 'cr2'); c.ellipse(37, 116, 20, 5, 'pk'); c.ellipse(37, 115, 18, 4, 'pp')
    for k in range(-16, 17, 4): c.put(37 + k, 120 - abs(k) * .12, 'ro')
    c.rect(28, 109, 36, 114, 'pp'); c.rect(28, 111, 36, 111, 'ro'); c.rect(28, 108, 36, 108, 'pk'); c.put(32, 106, 'wi'); c.put(32, 107, 'ro')
    c.ellipse(44, 113, 3, 1.5, 'pp'); c.rect(42, 110, 46, 112, 'pp'); c.put(47, 111, 'pp')
    # 곰 인형
    c.ellipse(170, 124, 5, 5, 'sa'); c.ellipse(170, 116, 4, 4, 'sa'); c.put(167, 112, 'sa'); c.put(173, 112, 'sa'); c.put(169, 116, 'dk'); c.put(171, 116, 'dk'); c.rect(168, 119, 172, 119, 'ro')
    # 창빛 + 빛먼지
    c.shine([(wx0, wy1 - 6), (wx1, wy1 - 6), (172, H), (70, H)], 'cr', .32, fall=.6)
    c.shine([(wx0 + 4, wy0 + 6), (wx1 - 4, wy0 + 6), (wx1 + 2, wy1), (wx0 - 2, wy1)], 'cr', .18, fall=0)
    c.light(120, 112, 60, 'cr', .25, ry=16)
    dust(c, rnd, (82, 70, 160, 128), 30, 'cr')
    # 그늘 (구석)
    c.light(0, H, 60, mix('ro', 'du', .5), .4, ry=44)
    c.light(W, 0, 70, mix('ro', 'du', .5), .3, ry=40)
    c.light(0, 0, 60, mix('ro', 'du', .5), .3, ry=40)
    c.shine([(0, 102), (BX0, BY1), (BX0 + 6, BY1), (8, 104)], mix('du', 'ro', .3), .3, fall=0)
    return c

def malrun_room():
    rnd = random.Random(7)
    c = Canvas(W, H)
    wall, wallS = mix('fo', 'mo', .25), mix('fo', 'dp', .35)
    ys = shell(c, wall, wallS, mix('dp', 'fo', .3), mix('br', 'dk', .25), mix('br', 'dk', .45), mix('br', 'dk', .55))
    for y in ys: c.line(0, y, W, y, mix('br', 'dk', .5))
    for y in range(BY1 + 2, H, 3):
        for x in range(0, W, 11): c.put(x + (y * 7) % 11, y, mix('br', 'sa', .25))
    # 뒷벽 돌 블록
    for row, y in enumerate(range(BY0 + 4, BY1, 7)):
        off = (row % 2) * 7
        for x in range(BX0 - off, BX1, 14):
            c.rect(max(BX0, x + 1), y + 1, min(BX1, x + 12), y + 5, mix(wall, 'mo', .35))
            c.rect(max(BX0, x + 1), y + 1, min(BX1, x + 12), y + 1, mix('mo', 'gr', .3))
    # 천장 들보 (원근)
    for k in range(5):
        y = 3 + k * 2.6
        x0 = 31 + (BX0 - 31) * y / 14; x1 = W - x0
        c.rect(x0, y, x1, y + 1, mix('br', 'dk', .3))
    for xb in range(BX0, BX1 + 1, 17):
        c.line(xb, BY0, VX + (xb - VX) * (0 - VY) / (BY0 - VY), 0, mix('br', 'dk', .2))
    # 옆벽 나무판 (원근)
    for xs in range(4, BX0, 7):
        c.line(xs, left_wall_y(xs, True) + 1, xs, left_wall_y(xs, False) - 1, mix(wallS, 'dp', .4))
        xr = W - xs; c.line(xr, left_wall_y(xs, True) + 1, xr, left_wall_y(xs, False) - 1, mix(wallS, 'dp', .4))
    # 고딕 창 (밤하늘 + 달)
    wx0, wx1, wy0, wy1 = 104, 136, 22, 64
    c.rect(wx0 - 3, wy0 + 12, wx1 + 3, wy1 + 3, mix('br', 'dk', .3))
    c.poly([(wx0 - 3, wy0 + 13), ((wx0 + wx1) / 2, wy0 - 4), (wx1 + 3, wy0 + 13)], mix('br', 'dk', .3))
    c.rect(wx0, wy0 + 12, wx1, wy1, 'dp')
    c.poly([(wx0, wy0 + 13), ((wx0 + wx1) / 2, wy0 - 1), (wx1, wy0 + 13)], 'dp')
    c.bands(wx0, wy0, wx1, wy1, ['dp', mix('dp', 'fo', .5), 'fo', mix('fo', 'mo', .4)])
    for x in range(wx0, wx1 + 1):
        for y in range(wy0 - 2, wy0 + 13):
            if abs(x - (wx0 + wx1) / 2) > (y - (wy0 - 1)) * (wx1 - wx0) / 2 / 14: c.put(x, y, mix('br', 'dk', .3))
    c.ellipse(126, 34, 5, 5, 'cr'); c.ellipse(128, 33, 4, 4, 'dp')
    c.light(125, 35, 16, 'mi', .35)
    for sx, sy in [(110, 30), (114, 48), (131, 52), (108, 58), (120, 24)]: c.put(sx, sy, 'cr')
    def inwin(x, y): return (wy0 + 12 <= y <= wy1 and wx0 <= x <= wx1) or (wy0 - 1 <= y < wy0 + 13 and abs(x + .5 - (wx0 + wx1) / 2) <= (y - (wy0 - 1)) * (wx1 - wx0) / 2 / 14)
    lat = mix('br', 'dk', .45)
    for y in range(wy0 - 2, wy1 + 1):
        for x in range(wx0, wx1 + 1):
            if inwin(x, y) and ((x - wx0 + y) % 8 == 0 or (x - wx0 - y) % 8 == 0): c.put(x, y, lat)
    c.rect(wx0, wy0 - 3, wx0 - 1, wy0 - 3, 'dp')
    for x in range(wx0 - 4, wx1 + 5):
        for y in range(wy0 - 6, wy1 + 4):
            inside = (wy0 + 12 <= y <= wy1 and wx0 <= x <= wx1) or (wy0 - 1 <= y < wy0 + 13 and abs(x - (wx0 + wx1) / 2) <= (y - (wy0 - 1)) * (wx1 - wx0) / 2 / 14)
            if not inside and abs(x - (wx0 + wx1) / 2) <= 19 and wy0 - 5 <= y <= wy1 + 3:
                pass
    c.rect(wx0 - 5, wy1 + 2, wx1 + 5, wy1 + 4, mix('br', 'sa', .2))
    # 벽 촛대 두 개
    for cx in (88, 152):
        c.rect(cx - 1, 34, cx + 1, 40, mix('br', 'sa', .3)); c.rect(cx - 3, 40, cx + 3, 41, mix('br', 'sa', .3))
        c.rect(cx, 30, cx, 33, 'cr'); c.put(cx, 29, 'pk'); c.put(cx, 28, 'cr')
        c.light(cx, 31, 20, 'cr', .3); c.light(cx, 30, 7, 'cr', .5)
    # 왼쪽 벽: 큰 책장 (원근)
    c.poly([(6, 10), (40, 21), (40, 84), (6, 98)], mix('br', 'dk', .35))
    c.poly([(9, 14), (37, 23), (37, 82), (9, 94)], mix('dp', 'br', .3))
    cols = ['ro', 'gr', 'sa', 'mi', 'wi', 'pk', 'mo', 'cr2', 'lg']
    for r in range(5):
        y0f = lambda x: 14 + (x - 9) * 9 / 28 + r * 16
        for x in range(10, 37, 2):
            top = y0f(x) + 2 + (x * 7 + r * 3) % 4; bot = y0f(x) + 14 - (x - 9) * 0.0
            col = cols[(x * 3 + r * 5) % len(cols)]
            c.rect(x, top, x + 1, bot - 1, mix(col, 'dp', .25)); c.put(x, top, mix(col, 'pp', .3))
        c.line(9, 14 + r * 16 + 14 - 2, 37, 23 + r * 16 + 14 - 2, mix('br', 'sa', .2))
    # 오른쪽 벽: 물약 선반 + 말린 약초
    for k, sy in enumerate([34, 52]):
        c.poly([(202, sy + 6), (232, sy - 4), (232, sy - 2), (202, sy + 8)], mix('br', 'sa', .2))
        for j, col in enumerate(['gr', 'pk', 'mi', 'lg', 'ro', 'cr2']):
            x = 204 + j * 5; yb = sy + 5 - j * 1.6
            hgt = 4 + (j + k) % 3
            c.rect(x, yb - hgt, x + 2, yb, col); c.put(x + 1, yb - hgt - 1, mix('br', 'sa', .3)); c.put(x, yb - hgt + 1, 'pp')
            c.light(x + 1, yb - 2, 5, col, .25)
    for hx in (60, 72, 168, 180, 192):
        top = 4
        c.line(hx, top, hx, top + 8, 'sa')
        for k in range(6): c.put(hx - 1 + k % 3, top + 8 + k, 'lg' if k % 2 else 'gr')
    # 벽난로 + 가마솥 (왼쪽 뒤)
    c.rect(56, 50, 96, 84, mix('sg', 'ol', .4)); c.rect(56, 48, 98, 51, mix('ol', 'br', .3))
    for row, y in enumerate(range(52, 84, 5)):
        for x in range(56 + (row % 2) * 4, 96, 8): c.rect(x, y, x + 6, y + 3, mix('sg', 'pa', .25))
    c.rect(64, 60, 88, 84, 'dp')
    c.ellipse(76, 84, 12, 3, 'pk'); c.ellipse(76, 83, 8, 2, 'cr')
    for k, fx in enumerate(range(68, 86, 4)): c.poly([(fx, 84), (fx + 4, 84), (fx + 2, 74 + (k % 2) * 3)], 'pk' if k % 2 else 'cr')
    c.light(76, 80, 40, 'pk', .45, ry=30); c.light(76, 82, 14, 'cr', .5)
    c.ellipse(76, 96, 18, 13, mix('dp', 'g', .2)); c.ellipse(76, 86, 17, 4, mix('g', 'dp', .2)); c.ellipse(76, 86, 15, 3, 'lg'); c.ellipse(74, 86, 8, 1.5, 'mi')
    c.ellipse(70, 99, 7, 8, mix('dp', 'fo', .3))
    for bx, by in [(70, 82), (80, 80), (76, 77), (84, 83)]: c.ellipse(bx, by, 1.5, 1.5, 'mi'); c.put(bx - 1, by - 1, 'pp')
    c.light(76, 86, 26, 'lg', .45, ry=18)
    c.rect(62, 107, 64, 112, 'dp'); c.rect(88, 107, 90, 112, 'dp')
    # 러그 (둥근 초록)
    c.ellipse(130, 114, 50, 12, mix('fo', 'mo', .3)); c.ellipse(130, 114, 46, 10, 'mo'); c.ellipse(130, 114, 34, 7, mix('mo', 'gr', .4))
    for a in range(0, 360, 24): c.put(130 + math.cos(math.radians(a)) * 40, 114 + math.sin(math.radians(a)) * 8.5, 'lg')
    # 오른쪽 앞: 둥근 탁자 + 찻주전자
    c.rect(196, 112, 198, 134, mix('br', 'dk', .2)); c.ellipse(197, 110, 18, 5, mix('br', 'sa', .2)); c.ellipse(197, 109, 16, 4, mix('br', 'sa', .45))
    c.ellipse(192, 104, 5, 4, 'gr'); c.ellipse(191, 103, 2, 1.5, 'mi'); c.rect(190, 99, 194, 100, 'mo'); c.put(198, 103, 'gr'); c.put(199, 102, 'gr')
    c.rect(202, 104, 205, 107, 'cr2'); c.rect(207, 105, 210, 107, 'cr2')
    c.ellipse(186, 106, 2, 2, 'mi')  # 수정구
    # 빗자루 (오른쪽 벽에 기대기)
    c.line(232, 54, 218, 120, mix('br', 'sa', .3)); c.line(233, 54, 219, 120, 'br')
    c.poly([(214, 116), (224, 116), (228, 134), (208, 134)], 'sa')
    for k in range(5): c.line(212 + k * 3, 118, 210 + k * 4, 134, mix('sa', 'br', .5))
    c.rect(214, 115, 224, 116, 'wi')
    # 개굴이 방석
    c.ellipse(44, 124, 10, 4, mix('pk', 'du', .3)); c.ellipse(44, 123, 9, 3, 'pk')
    c.ellipse(44, 118, 5, 4, 'lg'); c.put(42, 115, 'cr'); c.put(46, 115, 'cr'); c.put(42, 116, 'fo'); c.put(46, 116, 'fo'); c.put(41, 119, 'pk'); c.put(47, 119, 'pk')
    # 거미줄
    for k in range(0, 16, 4): c.line(31 + k * 0, k, 31 + k, 0, mix('pa', wall, .4))
    c.line(31, 0, 45, 10, mix('pa', wall, .4))
    for k in range(0, 14, 4): c.line(209 - k, 0, 209, k, mix('pa', wall, .4))
    # 달빛 기둥 + 빛먼지
    c.shine([(wx0, wy1 - 8), (wx1, wy1 - 8), (176, H), (96, H)], mix('mi', 'cr', .5), .26, fall=.55)
    c.light(136, 118, 46, 'mi', .22, ry=12)
    dust(c, rnd, (100, 66, 172, 128), 26, mix('mi', 'cr', .6))
    c.light(0, H, 46, 'dp', .45, ry=40); c.light(W, H, 34, 'dp', .35, ry=30)
    c.light(VX, 0, 90, 'dp', .35, ry=12)
    return c

if __name__ == '__main__':
    roman_room().save('/home/claude/app6/img/house/room-r.png')
    malrun_room().save('/home/claude/app6/img/house/room-m.png')
    print('ok')
