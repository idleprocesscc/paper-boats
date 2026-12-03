"""赫拉克勒斯这个人，每页长一样（黑绘的样子）。

认得出他的三件事（定下来，每页都对一遍）：
1. 头上顶着狮子头当兜帽：狮子的上颚压在他额头上，一排白牙；狮耳一个小尖角朝上。
2. 狮皮从后颈一路披到膝盖后面，下摆是一圈齿状的毛，后面垂一条狮尾；两只前爪在胸口打结。
3. 尖的胡子（紫红），短衣（紫红，只到大腿一半），宽肩窄腰，大腿粗、小腿肚子鼓。
比例：总高 h，头约 h/7.5，肩宽约 h/3.6，腰最窄约 h/8.5。脸朝 face（+1 朝右，-1 朝左），腿是侧面，胸是正面，跟古瓶一样。

用法：
    j = stance(x=500, face=1, h=460)          # 先拿一个站姿
    j['ha_f'] = (620, 380)                     # 然后按这页的动作挪关节
    fig = heracles(j)                          # 返回各部分的选区和刻线
    draw_heracles(st, rng, fig)                # 按顺序画：黑釉 → 红 → 白 → 刻线
关节：head 头中心，neck 颈，sh_f/sh_b 前/后肩，el_* 肘，ha_* 手，hip 胯中心，kn_* 膝，an_* 踝。
前 = 靠观众这边的那只（画在最上面）；后 = 远的那只。
"""
import numpy as np
from heracles_vase import (H, W, xx, yy, limb, ellipse, poly, merge, glaze, incise, added, GLAZE, RED, WHITE, INCISE, CLAY)


def stance(x=500, face=1, h=460, ground=700, stride=0.55):
    """一个跨步站着的默认姿势。stride：两脚分开多少（相对 h）。"""
    f = face; u = h / 8.0; g = ground
    top = g - h
    hip = (x, g - 4.05 * u)
    j = dict(
        head=(x + f * .3 * u, top + .55 * u),
        neck=(x + f * .1 * u, top + 1.3 * u),
        sh_f=(x + f * .8 * u, top + 1.72 * u), sh_b=(x - f * .8 * u, top + 1.72 * u),
        el_f=(x + f * 1.25 * u, top + 2.9 * u), el_b=(x - f * 1.2 * u, top + 2.9 * u),
        ha_f=(x + f * 1.55 * u, top + 3.9 * u), ha_b=(x - f * 1.45 * u, top + 3.9 * u),
        hip=hip,
        kn_f=(x + f * stride * 1.05 * u * 2, g - 2.05 * u), kn_b=(x - f * stride * .8 * u * 2, g - 2.0 * u),
        an_f=(x + f * stride * 1.55 * u * 2, g - .28 * u), an_b=(x - f * stride * 1.4 * u * 2, g - .28 * u),
    )
    j['face'] = f; j['h'] = h
    return j


def _p(j, k):
    return np.array(j[k], float)


def heracles(j, club=None, bow=False, skin=True):
    """返回 dict：glaze（整个黑釉剪影）、red（另加紫红）、white（另加白）、lines（刻线，[(点列, 粗细)]）、
    parts（各部位的选区，给别的东西压住/让开用）。club：((手x,手y), (棒头x,棒头y)) 或 None。"""
    f = j['face']; h = j['h']; u = h / 8.0
    P = lambda k: _p(j, k)
    head, neck, hip = P('head'), P('neck'), P('hip')
    parts = {}
    # 躯干：颈 → 胸（最宽）→ 腰（最窄）→ 胯
    chest = neck + (hip - neck) * .28
    waist = neck + (hip - neck) * .72
    torso = limb([(*neck, .32 * u), (*chest, .92 * u), (*waist, .5 * u), (*hip, .72 * u)])
    shoulders = ellipse(*P('sh_f'), .4 * u, .34 * u) | ellipse(*P('sh_b'), .4 * u, .34 * u)
    parts['torso'] = torso | shoulders
    # 胳膊
    arm_b = limb([(*P('sh_b'), .42 * u), (*(P('sh_b') + (P('el_b') - P('sh_b')) * .45), .36 * u), (*P('el_b'), .26 * u), (*(P('el_b') + (P('ha_b') - P('el_b')) * .3), .3 * u), (*P('ha_b'), .2 * u)]) | ellipse(*P('ha_b'), .27 * u, .25 * u)
    arm_f = limb([(*P('sh_f'), .44 * u), (*(P('sh_f') + (P('el_f') - P('sh_f')) * .45), .38 * u), (*P('el_f'), .27 * u), (*(P('el_f') + (P('ha_f') - P('el_f')) * .3), .31 * u), (*P('ha_f'), .21 * u)]) | ellipse(*P('ha_f'), .28 * u, .26 * u)
    parts['arm_b'], parts['arm_f'] = arm_b, arm_f

    # 腿：大腿粗，膝细，小腿肚子在膝下三分之一鼓起来
    def leg(kn, an, foot_dir):
        k, a = P(kn), P(an); hp = hip + np.array([f * .15 * u if kn.endswith('f') else -f * .15 * u, 0])
        calf = k + (a - k) * .32 + np.array([-foot_dir * .12 * u, 0])
        toe = a + np.array([foot_dir * .62 * u, .22 * u])
        m = limb([(*hp, .7 * u), (*(hp + (k - hp) * .5), .56 * u), (*k, .3 * u), (*calf, .4 * u), (*a, .16 * u)])
        m |= limb([(*(a + np.array([-foot_dir * .1 * u, .05 * u])), .2 * u), (*toe, .09 * u)])
        return m, k, calf, a
    fd_f = f if j.get('foot_f') is None else j['foot_f']
    fd_b = f if j.get('foot_b') is None else j['foot_b']
    leg_b, kb, cb, ab = leg('kn_b', 'an_b', fd_b)
    leg_f, kf, cf, af = leg('kn_f', 'an_f', fd_f)
    parts['leg_b'], parts['leg_f'] = leg_b, leg_f
    # 头、脖子
    hd = ellipse(*head, .44 * u, .5 * u)
    nose = poly([tuple(head + [f * .3 * u, -.16 * u]), tuple(head + [f * .66 * u, .1 * u]), tuple(head + [f * .38 * u, .2 * u])])
    beard = poly([tuple(head + [f * .38 * u, .2 * u]), tuple(head + [f * .5 * u, .62 * u]),
                  tuple(head + [f * .12 * u, 1.0 * u]), tuple(head + [-f * .22 * u, .32 * u])])
    neckm = limb([(*(head + [0, .3 * u]), .26 * u), (*neck, .32 * u)])
    parts['head'] = hd | nose | neckm
    parts['beard'] = beard
    # 短衣：腰到大腿一半，往外张
    thigh_f = hip + (P('kn_f') - hip) * .45; thigh_b = hip + (P('kn_b') - hip) * .45
    chiton = poly([tuple(waist + [-.62 * u, -.05 * u]), tuple(waist + [.62 * u, -.05 * u]),
                   tuple(thigh_f + [f * .55 * u, .1 * u]), tuple((thigh_f + thigh_b) / 2 + [0, .35 * u]), tuple(thigh_b + [-f * .55 * u, .1 * u])])
    parts['chiton'] = chiton

    lines = []
    red = np.zeros((H, W), bool); white = np.zeros((H, W), bool)
    G = torso | shoulders | arm_b | arm_f | leg_b | leg_f | hd | nose | beard | neckm | chiton
    if skin:
        # 狮子兜帽：比头大一圈，上颚压在额头上往前伸，耳朵一个小尖
        # 狮头：圆的头盖骨比人头大一圈，额头上压着又短又宽的上颚，脸周围一圈齿状的鬃
        hood = ellipse(*(head + [-f * .08 * u, -.2 * u]), .6 * u, .52 * u)
        jaw = poly([tuple(head + [-f * .05 * u, -.62 * u]), tuple(head + [f * .55 * u, -.5 * u]), tuple(head + [f * .72 * u, -.3 * u]),
                    tuple(head + [f * .66 * u, -.12 * u]), tuple(head + [f * .15 * u, -.1 * u])])
        ear = ellipse(*(head + [-f * .3 * u, -.66 * u]), .13 * u, .11 * u)
        mane = np.zeros((H, W), bool)
        for k in range(7):
            a = np.deg2rad(200 + 22 * k) if f > 0 else np.deg2rad(-20 - 22 * k)
            c = head + [-f * .1 * u, -.15 * u] + .6 * u * np.array([np.cos(a), np.sin(a)])
            mane |= ellipse(*c, .13 * u, .11 * u)
        hood = hood | mane
        # 狮皮披在背上：后颈 → 后肩外 → 一路往下到后膝上方，下摆齿状
        back = -f
        kneeb = P('kn_b')
        cape_pts = [tuple(head + [back * .45 * u, -.1 * u]), tuple(P('sh_b') + [back * .55 * u, -.05 * u]),
                    tuple(P('sh_b') + [back * .7 * u, 1.3 * u]), tuple(hip + [back * 1.05 * u, .2 * u])]
        hem_y = kneeb[1] - .35 * u
        hx0, hx1 = hip[0] + back * 1.15 * u, hip[0] + f * .1 * u
        n = 6
        for i in range(n + 1):
            t = i / n
            x = hx0 + (hx1 - hx0) * t
            cape_pts.append((x, hem_y + (12 if i % 2 == 0 else -4) + 18 * t))
        cape_pts += [tuple(waist + [f * .1 * u, 0]), tuple(neck + [back * .2 * u, 0])]
        cape = poly(cape_pts)
        tail = limb([(hx0, hem_y, .1 * u), (hx0 + back * .25 * u, hem_y + .9 * u, .07 * u), (hx0 + back * .05 * u, hem_y + 1.5 * u, .1 * u)])
        # 胸口打结的两只前爪
        knot = chest + [f * .1 * u, -.15 * u]
        paws = limb([(*(P('sh_b') + [0, .2 * u]), .17 * u), (*knot, .15 * u), (*(knot + [f * .3 * u, .55 * u]), .12 * u)]) | \
               limb([(*(P('sh_f') + [0, .2 * u]), .17 * u), (*knot, .15 * u), (*(knot + [-f * .2 * u, .6 * u]), .12 * u)])
        parts['skin'] = hood | jaw | ear | cape | tail | paws
        G = G | parts['skin']
        # 白牙：上颚下沿一排小三角
        teeth = np.zeros((H, W), bool)
        a0 = head + [f * .18 * u, -.11 * u]; a1 = head + [f * .64 * u, -.13 * u]
        for t in np.linspace(0, 1, 5):
            c = a0 + (a1 - a0) * t
            teeth |= poly([tuple(c + [-.055 * u, 0]), tuple(c + [.055 * u, 0]), tuple(c + [0, .12 * u])])
        white |= teeth
        # 刻线：兜帽边、狮眼、鬃、披风轮廓、下摆的毛、尾
        hood_line = [tuple(head + [f * .2 * u, -.06 * u]), tuple(head + [-f * .25 * u, .05 * u]), tuple(head + [-f * .5 * u, .25 * u]),
                     tuple(head + [-f * .55 * u, .6 * u]), tuple(P('sh_b') + [back * .1 * u, 0])]
        lines.append((hood_line, 2.2))
        le = head + [f * .32 * u, -.36 * u]
        lines.append(([tuple(le + [-.07 * u, 0]), tuple(le + [.07 * u, -.02 * u])], 2.0))
        for k in range(6):
            a = np.deg2rad(210 + 22 * k) if f > 0 else np.deg2rad(-30 - 22 * k)
            c = head + [-f * .1 * u, -.15 * u]
            dvec = np.array([np.cos(a), np.sin(a)])
            lines.append(([tuple(c + .38 * u * dvec), tuple(c + .58 * u * dvec)], 1.6))
        cape_edge = [tuple(P('sh_b') + [back * .3 * u, .4 * u]), tuple(P('sh_b') + [back * .45 * u, 1.4 * u]), tuple(hip + [back * .75 * u, .3 * u]), (hx0 + f * .3 * u, hem_y - .1 * u)]
        lines.append((cape_edge, 2.0))
        for i in range(9):
            t = (i + .5) / 9; x = hx0 + (hx1 - hx0) * t; y = hem_y - .25 * u + 16 * t
            lines.append(([(x, y), (x + back * 4, y + .22 * u)], 1.5))
        lines.append(([tuple(P('sh_b') + [0, .25 * u]), tuple(knot), tuple(knot + [f * .28 * u, .5 * u])], 1.8))
        lines.append(([tuple(P('sh_f') + [0, .25 * u]), tuple(knot), tuple(knot + [-f * .18 * u, .55 * u])], 1.8))
    # 胡子、短衣是紫红
    red |= chiton & ~parts.get('skin', np.zeros((H, W), bool))
    # 身上的刻线：眼、耳、胸肌下沿、腹、膝、小腿肚、短衣下摆和褶
    eye = head + [f * .2 * u, .02 * u]
    lines.append(([tuple(eye + [-.08 * u, 0]), tuple(eye + [.1 * u, -.03 * u]), tuple(eye + [-.08 * u, .05 * u])], 1.8))
    for k in range(3):
        b0 = head + [f * (.0 + .08 * k) * u, (.42 + .1 * k) * u]
        lines.append(([tuple(b0), tuple(b0 + [f * .16 * u, .14 * u]), tuple(b0 + [f * .34 * u, .2 * u])], 1.5))
    lines.append(([tuple(head + [f * .2 * u, .3 * u]), tuple(head + [f * .44 * u, .3 * u])], 1.6))
    ear_c = head + [-f * .08 * u, .1 * u]
    lines.append(([tuple(ear_c + [0, -.1 * u]), tuple(ear_c + [-f * .08 * u, 0]), tuple(ear_c + [0, .1 * u])], 1.6))
    pec = chest + [0, .25 * u]
    lines.append(([tuple(pec + [-.7 * u, -.1 * u]), tuple(pec + [-.1 * u, .12 * u]), tuple(pec + [0, -.05 * u]), tuple(pec + [.1 * u, .12 * u]), tuple(pec + [.7 * u, -.1 * u])], 1.8))
    lines.append(([tuple(chest + [0, .45 * u]), tuple(waist + [0, 0])], 1.4))
    for kk, cc in ((kf, cf), (kb, cb)):
        lines.append(([tuple(kk + [-.18 * u, -.05 * u]), tuple(kk + [0, .1 * u]), tuple(kk + [.18 * u, -.05 * u])], 1.6))
        lines.append(([tuple(cc + [-f * .05 * u, -.4 * u]), tuple(cc + [-f * .15 * u, .1 * u])], 1.4))
    hem = [tuple(thigh_b + [-f * .5 * u, .1 * u]), tuple((thigh_f + thigh_b) / 2 + [0, .3 * u]), tuple(thigh_f + [f * .5 * u, .1 * u])]
    lines.append((hem, 1.8))
    for t in (.3, .5, .7):
        a = waist + [(t - .5) * 1.0 * u, .1 * u]; b = (thigh_b + (thigh_f - thigh_b) * t) + [0, .1 * u]
        lines.append(([tuple(a), tuple(b)], 1.3))
    lines.append(([tuple(waist + [-.6 * u, 0]), tuple(waist + [.6 * u, 0])], 2.2))   # 腰带
    # 棒子：一根往头上越来越粗、带疙瘩的木棒
    if club is not None:
        (cx0, cy0), (cx1, cy1) = club
        c0 = np.array([cx0, cy0], float); c1 = np.array([cx1, cy1], float)
        d = c1 - c0; L = np.hypot(*d); n_ = np.array([-d[1], d[0]]) / (L + 1e-6)
        chain = [(*(c0 - d / L * .4 * u), .1 * u)] + [(*(c0 + d * t), (.11 + .17 * t ** 1.3) * u) for t in np.linspace(0, 1, 6)]
        cm = limb(chain)
        for t in (.45, .62, .78, .9):
            c = c0 + d * t + n_ * ((-1) ** int(t * 10)) * (.12 + .15 * t) * u
            cm |= ellipse(*c, (.09 + .07 * t) * u, (.08 + .06 * t) * u)
        parts['club'] = cm
        G = G | cm
        for t in (.4, .6, .8):
            c = c0 + d * t
            lines.append(([tuple(c - n_ * .1 * u), tuple(c + n_ * .12 * u + d / L * 6)], 1.5))
    if bow:
        # 背后挂着的弓和箭筒：从后肩斜下去
        q0 = P('sh_b') + [-f * .2 * u, -.3 * u]; q1 = hip + [-f * .9 * u, -.1 * u]
        quiver = limb([(*q0, .18 * u), (*q1, .24 * u)])
        parts['quiver'] = quiver
        G = G | quiver
        lines.append(([tuple(q0 + (q1 - q0) * .2), tuple(q0 + (q1 - q0) * .9)], 1.6))
    G = merge(G, smooth_px=1.2)
    return dict(glaze=G, red=red & G, white=white & G, lines=lines, parts=parts)


def draw_heracles(st, rng, fig, name='赫拉克勒斯', lines_extra=()):
    glaze(st, name, fig['glaze'], rng)
    added(st, name + '·红', fig['red'], RED, rng)
    added(st, name + '·白', fig['white'], WHITE, rng)
    incise(st, name + '·刻线', [p for p, w in fig['lines']], within=fig['glaze'], width=1.8)
    if lines_extra:
        incise(st, name + '·刻线2', list(lines_extra), within=fig['glaze'], width=1.8)
