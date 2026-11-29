import numpy as np, colorsys
def teal_arr(a, deg=22, sat=1.08):
    """초록 계열을 청록 쪽으로 (a: HxWx3 uint8)"""
    f = a.astype(np.float32) / 255
    r, g, b = f[..., 0], f[..., 1], f[..., 2]
    mx = f.max(-1); mn = f.min(-1); d = mx - mn + 1e-6
    h = np.where(mx == r, ((g - b) / d) % 6, np.where(mx == g, (b - r) / d + 2, (r - g) / d + 4)) * 60
    s = np.where(mx > 0, d / (mx + 1e-6), 0); v = mx
    w = np.clip(1 - np.abs(h - 125) / 55, 0, 1) * np.clip((s - .06) / .12, 0, 1)
    h2 = (h + deg * w) % 360; s2 = np.clip(s * (1 + (sat - 1) * w), 0, 1)
    c = v * s2; x = c * (1 - np.abs((h2 / 60) % 2 - 1)); m = v - c
    k = (h2 // 60).astype(int)
    rr = np.select([k == 0, k == 1, k == 2, k == 3, k == 4, k == 5], [c, x, 0, 0, x, c])
    gg = np.select([k == 0, k == 1, k == 2, k == 3, k == 4, k == 5], [x, c, c, x, 0, 0])
    bb = np.select([k == 0, k == 1, k == 2, k == 3, k == 4, k == 5], [0, 0, x, c, c, x])
    out = np.stack([rr + m, gg + m, bb + m], -1)
    return (np.clip(out, 0, 1) * 255 + .5).astype(np.uint8)
def hexs(hx):
    a = np.array([[[int(hx[i:i+2], 16) for i in (1, 3, 5)]]], np.uint8)
    o = teal_arr(a)[0, 0]; return '#%02x%02x%02x' % tuple(o)
if __name__ == '__main__':
    for n, hx in [('mi','#afecc3'),('gr','#7ec59d'),('lg','#98dd9c'),('bg2','#45b453'),('sg','#a8bb9c'),('mo','#629069'),('fo','#2c5849'),('dp','#13332d'),('ol','#a3a783')]:
        print(n, hx, hexs(hx))
