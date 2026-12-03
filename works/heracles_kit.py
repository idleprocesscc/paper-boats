"""我（00、13 两页）自己用的小工具：样条、蛇、女人（白皮肤长袍）。不碰 heracles_vase.py / heracles_figure.py。"""
import numpy as np
from heracles_vase import H, W, xx, yy, limb, ellipse, poly, merge, GLAZE


def spline(pts, n=12):
    """Catmull-Rom：过每个点的顺滑曲线，返回点列。"""
    P = [np.array(p, float) for p in pts]
    P = [P[0] * 2 - P[1]] + P + [P[-1] * 2 - P[-2]]
    out = []
    for i in range(1, len(P) - 2):
        p0, p1, p2, p3 = P[i - 1], P[i], P[i + 1], P[i + 2]
        for t in np.linspace(0, 1, n, endpoint=False):
            t2, t3 = t * t, t * t * t
            out.append(.5 * ((2 * p1) + (-p0 + p2) * t + (2 * p0 - 5 * p1 + 4 * p2 - p3) * t2 + (-p0 + 3 * p1 - 3 * p2 + p3) * t3))
    out.append(P[-2])
    return np.array(out)


def tube(path, r0, r1, taper=1.0):
    """沿一条线的胶囊，半径从 r0 渐变到 r1（taper>1 尾巴收得更急）。"""
    n = len(path)
    rs = [r0 + (r1 - r0) * (i / (n - 1)) ** taper for i in range(n)]
    return limb([(x, y, r) for (x, y), r in zip(path, rs)]), np.array(rs)


def normals(path):
    d = np.gradient(path, axis=0); d /= (np.hypot(d[:, 0], d[:, 1])[:, None] + 1e-6)
    return np.stack([-d[:, 1], d[:, 0]], 1), d


def snake(body_pts, head_at, head_dir, r=12, gape=34, seed=0):
    """一条蛇：body_pts 从脖子（紧挨着头）一路到尾尖。头是两片楔形的颚，张着。
    返回 glaze、red（叉舌）、white（眼）、lines（刻线）、path。"""
    path = spline(body_pts, 14)
    body, rs = tube(path, r, 1.8, taper=2.2)
    hd = np.array(head_at, float); dv = np.array(head_dir, float); dv /= np.hypot(*dv)
    nv = np.array([-dv[1], dv[0]])
    L = r * 3.0
    g = np.deg2rad(gape / 2)
    up = dv * np.cos(g) + nv * np.sin(g); lo = dv * np.cos(g) - nv * np.sin(g)
    base = hd - dv * r * .6
    upper = poly([tuple(base + nv * r * 1.3), tuple(base + up * L * .55 + nv * r * .9), tuple(base + up * L),
                  tuple(base + up * L * .9 - nv * r * .15), tuple(base - nv * r * .05)])
    lower = poly([tuple(base - nv * r * 1.05), tuple(base + lo * L * .85), tuple(base + lo * L * .8 + nv * r * .25), tuple(base + nv * r * .1)])
    skull = ellipse(*(base + dv * r * .2), r * 1.35, r * 1.15, ang=np.degrees(np.arctan2(dv[1], dv[0])))
    G = merge(body | upper | lower | skull, smooth_px=1.0)
    # 叉舌：从嘴里伸出来
    t0 = base + dv * L * .5; t1 = base + dv * L * 1.35
    tongue = [[tuple(t0), tuple(t1)], [tuple(t1), tuple(t1 + (dv + nv * .7) * r * .7)], [tuple(t1), tuple(t1 + (dv - nv * .7) * r * .7)]]
    eye = ellipse(*(base + up * L * .3 + nv * r * .25), r * .28, r * .24)
    lines = []
    # 背上一条刻线 + 一路的横纹（鳞），间距错开一点
    nn, _ = normals(path)
    spine = [tuple(p + n_ * rr * .25) for p, n_, rr in zip(path[2:-6], nn[2:-6], rs[2:-6])]
    lines.append(spine)
    rng = np.random.default_rng(seed)
    i = 3
    while i < len(path) - 8:
        p, n_, rr = path[i], nn[i], rs[i]
        lines.append([tuple(p - n_ * rr * .7), tuple(p + n_ * rr * .05 + (path[i + 1] - path[i]) * 1.2)])
        i += int(rng.integers(5, 8))
    lines.append([tuple(base + nv * r * .9), tuple(base + dv * r * .2 - nv * r * .6)])   # 颚后的一道
    return dict(glaze=G, eye=eye, tongue=tongue, lines=lines, path=path)


def dirv(a):
    a = np.deg2rad(a); return np.array([np.cos(a), np.sin(a)])


def edge_over(front, back, px=2.2):
    """front 盖在 back 上：front 的边、落在 back 里的那一圈（刻开用）。"""
    from scipy.ndimage import distance_transform_edt as edt
    f = np.asarray(front, bool)
    ring = f & (edt(f) <= px)
    return ring & np.asarray(back, bool)


def horse(R, tilt=-18, L=240, neck_ang=-64, neck_len=118, head_ang=28, head_len=92,
          hind=((690, 0), (722, 0)), fore=((-12, 62, 104), (6, 78, 96)), ground=700, tail_swing=0):
    """一匹朝右的马（黑绘）。R：屁股后端的中心。tilt：身子仰起来的角度（负 = 前高）。
    hind：两只后蹄落地的 x（第二个数是蹄子离地多高）。fore：两条前腿 (小臂角度, 小臂长 + 炮骨的角度...)
    返回 glaze、mane（紫红）、eye（白）、lines、parts。"""
    R = np.array(R, float); a = dirv(tilt); n = np.array([-a[1], a[0]])
    P = lambda s, t: R + a * s + n * t        # 身子坐标：沿身子 s，往下 t
    m = {}
    m['barrel'] = ellipse(*P(L * .5, 2), L * .47, 44, ang=tilt)
    m['haunch'] = ellipse(*P(42, -2), 52, 54, ang=tilt)
    m['chest'] = ellipse(*P(L - 36, 6), 44, 50, ang=tilt)
    # 脖子：从肩前往上拱
    nb = P(L - 28, -16); nd = dirv(neck_ang); nn = np.array([-nd[1], nd[0]])
    poll = nb + nd * neck_len
    crest = nb + nd * neck_len * .5 - nn * 10
    m['neck'] = limb([(*P(L - 52, -18), 38), (*nb, 40), (*crest, 30), (*(poll - nd * 12), 22), (*poll, 18)])
    hd = dirv(head_ang); hn = np.array([-hd[1], hd[0]])
    cheek = poll + hd * 26 + hn * 10
    muzzle = poll + hd * head_len
    m['head'] = limb([(*poll, 18), (*cheek, 22), (*(poll + hd * head_len * .7), 14), (*muzzle, 12)]) | ellipse(*(muzzle - hd * 4 + hn * 3), 13, 11, ang=head_ang)
    # 耳朵：两个小尖，朝上往后
    ear = []
    for k, off in enumerate((-4, 6)):
        b0 = poll - hn * 12 + hd * off
        tip = b0 + dirv(neck_ang - 10 + k * 14) * 30
        ear.append(poly([tuple(b0 - hd * 6), tuple(tip), tuple(b0 + hd * 7)]))
    m['ears'] = ear[0] | ear[1]
    # 尾巴：从屁股上沿甩出去，往下垂
    t0 = P(-4, -24)
    tail_pts = [(*t0, 11), (*(t0 - a * 26 + n * 18 + [tail_swing * .3, 0]), 12), (*(t0 - a * 40 + n * 80 + [tail_swing, 0]), 9), (*(t0 - a * 26 + n * 150 + [tail_swing * 1.3, 0]), 5)]
    m['tail'] = limb(tail_pts)
    # 后腿：落地
    legs = np.zeros((H, W), bool); hooves = []
    for k, (hx, lift) in enumerate(hind):
        hip = P(34 + k * 14, 26)
        hoof = np.array([hx, ground - 8 - lift])
        stifle = hip + np.array([30, 58])
        hock = hoof + np.array([-26, -84])
        fet = hoof + np.array([-6, -22])
        legs |= limb([(*hip, 26), (*(hip + (stifle - hip) * .6), 18), (*stifle, 12), (*hock, 8), (*(hock + (fet - hock) * .5), 5.5), (*fet, 6.5), (*hoof, 6)])
        legs |= poly([tuple(hoof + [-9, -6]), tuple(hoof + [9, -8]), tuple(hoof + [12, 8]), tuple(hoof + [-10, 8])])
        hooves.append((hip, stifle, hock, fet, hoof))
    # 前腿：抬起来，膝盖弯着
    for k, (fa, fl, ca) in enumerate(fore):
        sh = P(L - 34 + k * 6, 30)
        knee = sh + dirv(fa) * fl
        fet = knee + dirv(ca) * 58
        hoof = fet + dirv(ca - 50) * 16
        legs |= limb([(*sh, 24), (*(sh + (knee - sh) * .5), 14), (*knee, 9), (*(knee + (fet - knee) * .5), 6), (*fet, 7), (*hoof, 7)])
        legs |= ellipse(*hoof, 10, 7, ang=ca - 50)
        hooves.append((sh, knee, fet, hoof))
    m['legs'] = legs
    G = merge(*m.values(), smooth_px=1.4)
    # 鬃：顺着脖子上沿一条带，紫红；额前一撮
    mane_pts = [nb - nn * 30 + nd * 6, crest - nn * 24, poll - nd * 4 - nn * 16]
    mane = limb([(*mane_pts[0], 14), (*mane_pts[1], 13), (*mane_pts[2], 9)]) & G
    lines = []
    for t in np.linspace(.08, .92, 9):                     # 鬃的一根根
        p = nb + (poll - nb) * t
        lines.append([tuple(p - nn * 14), tuple(p - nn * 32 + nd * 8)])
    eye = ellipse(*(poll + hd * 22 - hn * 3), 5.5, 4.5)
    lines.append([tuple(poll + hd * 14 - hn * 1), tuple(poll + hd * 22 - hn * 8), tuple(poll + hd * 30 - hn * 2)])   # 眼眶
    lines.append([tuple(muzzle - hd * 2 + hn * 5), tuple(muzzle - hd * 26 + hn * 9)])                               # 嘴
    lines.append([tuple(muzzle - hd * 8 - hn * 5), tuple(muzzle - hd * 2 - hn * 8)])                               # 鼻孔
    lines.append([tuple(poll + hd * 10 + hn * 12), tuple(cheek + hd * 18 + hn * 8), tuple(poll + hd * 52 + hn * 6)])  # 颊
    lines.append([tuple(P(L - 60, -24)), tuple(P(L - 44, 8)), tuple(P(L - 60, 36))])                                # 肩
    lines.append([tuple(P(74, -40)), tuple(P(88, -6)), tuple(P(70, 30))])                                          # 胯
    for s in (118, 134, 150):                                                                                     # 肋
        lines.append([tuple(P(s, 6)), tuple(P(s + 6, 32))])
    lines.append([tuple(nb + nn * 30 + nd * 30), tuple(P(L - 8, 20))])                                             # 颈下
    for tt in (.35, .6, .85):                                                                                     # 尾巴的毛
        c = t0 - a * (26 + 14 * tt) + n * (18 + 132 * tt)
        lines.append([tuple(c - a * 4 - n * 14), tuple(c + a * 3 + n * 4)])
    return dict(glaze=G, mane=mane, eye=eye, lines=lines, parts=m, muzzle=muzzle, poll=poll, legs=hooves)
