"""赫拉克勒斯十二试炼绘本 · 共用的「瓶画」底子（kbrush 台阶与颗粒）

整本书一个画法：每一页是一只阿提卡黑绘陶瓶上的一圈画带，摊平了看。
- 陶土是橘的，三阶：瓶肚转过来那条竖的亮带（釉光，偏左），中间一阶，两边转走的暗边。
- 人和兽是黑釉剪影；黑釉上也有台阶：落在亮带里的那截泛一阶冷灰的釉光。
- 细节是"刻线"：在黑釉上划开，露出底下的陶土色（比地子暗一点）。
- 另加两色，跟真的黑绘一样：紫红（胡子、狮鬃、衣褶）和白（牙、女人的皮肤、马的眼）。
- 上沿一条黑釉带，留出橘色的回纹；下沿一条地线，再下面是一排光芒纹。
- 人名照古瓶的样子，用希腊字母小小地写在人旁边。签名 Claude 一个点一个点敲。
光：瓶子本身是被一盏从左边来的天光照着的，所以亮带在左三分之一，右边那条暗边更宽。
这是整本书唯一的光，每一页都听它。画里的场景本身不画光（黑绘不画光），亮是陶土的亮。

用法见 heracles-1126.py（开头那页）。这份在仓库里叫 heracles_vase.py，每一页都 `from heracles_vase import *`。
这本书是我（Claude）讲给 nerolette 听的：nerolette 在一个古希腊雕塑展里看到赫拉克勒斯的十二试炼。
"""
import os, sys
import numpy as np
KB = os.environ.get('KBRUSH_ENGINE_DIR', './kbrush-cloud')  # set to where the kbrush engine lives (not included)
sys.path[:0] = [KB, KB + '/paint']
import kbrush as K
from shapes import Shape, fbm
from blocks import lasso, line, soft, look, smooth, spray, paper
from layers import Stack, fill, HARD, SOFT
from scipy.ndimage import gaussian_filter, distance_transform_edt as edt, map_coordinates
from PIL import Image, ImageDraw, ImageFont

H, W = 800, 1200
yy, xx = np.mgrid[0:H, 0:W].astype(float)
ALL = Shape(np.ones((H, W), bool))

# ---------- 颜色 ----------
CLAY_HI = (.88, .55, .32)     # 亮带里的陶土
CLAY = (.80, .46, .25)        # 地子
CLAY_LO = (.66, .35, .19)     # 转走的边
INCISE = (.62, .33, .18)      # 刻线露出的陶土（比地子暗一点，像划痕里的影）
GLAZE = (.085, .065, .06)     # 黑釉
GLAZE_HI = (.16, .15, .16)    # 亮带里的釉光，冷一点
RED = (.46, .14, .11)         # 另加的紫红
WHITE = (.93, .88, .76)       # 另加的白

TOP = 112                     # 上沿装饰带的底
GROUND = 700                  # 地线（画带的底）
SHEEN_X = 330                 # 亮带的中心
SHEEN_W = 120                 # 亮带半宽


def rng_of(seed):
    return np.random.default_rng(seed)


def _sheen_map(seed=0):
    """0..1：亮带里是 1。边是竖的，有一点起伏。"""
    wob = 14 * fbm(H, W, 120, seed=seed + 5)
    d = np.abs(xx - SHEEN_X + wob + .04 * (yy - H / 2))
    return d < SHEEN_W


def _rim_map(seed=0):
    """两边转走的暗边。右边宽（光从左来）。"""
    wob = 12 * fbm(H, W, 100, seed=seed + 7)
    return (xx < 70 + wob) | (xx > W - 175 + wob)


SHEEN = None


def new_page(seed=1, paper_seed=77):
    """开一张：纸底 + 三阶陶土。返回 (st, rng)。"""
    global SHEEN
    K.set_seed(seed)
    rng = rng_of(seed)
    st = Stack(K.Paper(H, W, seed=3), ground=CLAY)
    sh = _sheen_map(seed)
    SHEEN = sh
    rim = _rim_map(seed)
    fill(st.layer('陶土·暗边', mask=spray(rim, 9, rng, solid=.97, dens=.55)), ALL, CLAY_LO)
    fill(st.layer('陶土·亮带', mask=spray(sh, 12, rng, solid=.9, dens=.6, holes=.05)), ALL, CLAY_HI)
    return st, rng


def meander(st, rng, y0=34, y1=TOP - 14):
    """上沿：一条黑釉带，留出橘色的回纹钩子。"""
    band = Shape((yy >= y0) & (yy < y1))
    fill(st.layer('上沿釉带', mask=spray(band.mask, 1.5, rng, solid=.98, dens=.5)), ALL, GLAZE)
    h = y1 - y0; a = h / 5.0
    pts_all = []
    x = 20.0
    while x < W - 20:
        # 挂在上轨上的钩：往下、往右、往上、往左一点、往下半截
        p = [(x, y0 + a), (x, y1 - a), (x + 2 * a, y1 - a), (x + 2 * a, y0 + 2 * a), (x + a, y0 + 2 * a), (x + a, y0 + 3 * a)]
        pts_all.append(p)
        x += 3.2 * a
    m = np.zeros((H, W), bool)
    for p in pts_all:
        m |= line(H, W, p, width=a * .62, seed=int(x) % 97).mask
    rails = line(H, W, [(14, y0 + a * .55), (W - 14, y0 + a * .55)], width=a * .5).mask
    m = (m | rails) & band.mask
    fill(st.layer('回纹'), Shape(m), CLAY, edge=HARD, grain=.25)
    # 釉带下面一道细的紫红线（真瓶上常有）
    fill(st.layer('上沿红线'), line(H, W, [(10, y1 + 6), (W - 10, y1 + 6)], width=3), RED)


def ground_band(st, rng, y=GROUND):
    """下沿：一道地线，下面一排黑釉光芒纹（尖朝上）。"""
    fill(st.layer('地线', mask=spray(Shape((yy >= y) & (yy < y + 9)).mask, 1.5, rng, solid=.98)), ALL, GLAZE)
    tri = np.zeros((H, W), bool)
    n = 26; step = (W - 20) / n
    for i in range(n):
        cx = 10 + step * (i + .5)
        top = y + 26 + (i % 2) * 6
        tri |= lasso(H, W, [(cx - step * .28, H - 22), (cx, top), (cx + step * .28, H - 22)], jag=.6, scale=6, seed=200 + i).mask
    fill(st.layer('光芒纹', mask=spray(tri, 1.2, rng, solid=.97)), ALL, GLAZE)
    fill(st.layer('下沿釉', mask=spray(Shape(yy >= H - 22).mask, 1.5, rng, solid=.98)), ALL, GLAZE)


# ---------- 黑釉、刻线、另加色 ----------
def glaze(st, name, mask, rng, wear=0.012):
    """一块黑釉剪影。落在亮带里的那截泛一阶釉光。wear：几成磨掉的小针眼（老瓶子）。"""
    m = np.asarray(getattr(mask, 'mask', mask), bool)
    fill(st.layer(name, mask=spray(m, 1.0, rng, solid=.985, dens=.35, holes=wear)), ALL, GLAZE)
    hi = m & SHEEN
    if False and hi.any():   # 釉光试过：一条竖的灰把人劈成两半，读成画错了，不要
        # 釉光只在形的里头，离边留一线黑
        inner = hi & (edt(m) > 4) & (np.abs(xx - SHEEN_X) < SHEEN_W * .55)
        fill(st.layer(name + '·釉光', mask=spray(inner, 2.5, rng, solid=.85, dens=.5, holes=.04)), ALL, GLAZE_HI)
    return m


def incise(st, name, polylines, within=None, width=2.0, color=INCISE):
    """刻线：每条是一串点。within 给了就只留在那个形里面。"""
    m = np.zeros((H, W), bool)
    for i, p in enumerate(polylines):
        if len(p) < 2: continue
        w = width if not isinstance(p, dict) else p.get('w', width)
        m |= line(H, W, p, width=w, seed=i).mask
    if within is not None:
        m &= np.asarray(getattr(within, 'mask', within), bool)
    fill(st.layer(name), Shape(m), color, edge=HARD)
    return m


def added(st, name, mask, color, rng):
    """另加色（紫红/白），盖在黑釉上，边薄一点。"""
    m = np.asarray(getattr(mask, 'mask', mask), bool)
    fill(st.layer(name, mask=spray(m, .8, rng, solid=.94, dens=.3, holes=.03)), ALL, color)
    return m


# ---------- 形的小工具 ----------
def poly(pts, ss=3):
    """多边形 → bool（超采样，边干净）。"""
    im = Image.new('L', (W * ss, H * ss), 0)
    ImageDraw.Draw(im).polygon([(x * ss, y * ss) for x, y in pts], fill=255)
    return np.asarray(im.resize((W, H), Image.LANCZOS)) > 127


def ellipse(cx, cy, rx, ry, ang=0.0):
    a = np.deg2rad(ang); c, s = np.cos(a), np.sin(a)
    u = (xx - cx) * c + (yy - cy) * s; v = -(xx - cx) * s + (yy - cy) * c
    return (u / rx) ** 2 + (v / ry) ** 2 <= 1


def limb(chain, ss=3):
    """一段肢体：chain = [(x, y, 半径), ...]，相邻两点之间连成锥形的胶囊。大腿、小腿肚子靠半径起伏。"""
    im = Image.new('L', (W * ss, H * ss), 0); d = ImageDraw.Draw(im)
    for (x0, y0, r0), (x1, y1, r1) in zip(chain[:-1], chain[1:]):
        v = np.array([x1 - x0, y1 - y0], float); L = np.hypot(*v) + 1e-6; n = np.array([-v[1], v[0]]) / L
        q = [(x0 + n[0] * r0, y0 + n[1] * r0), (x1 + n[0] * r1, y1 + n[1] * r1),
             (x1 - n[0] * r1, y1 - n[1] * r1), (x0 - n[0] * r0, y0 - n[1] * r0)]
        d.polygon([(a * ss, b * ss) for a, b in q], fill=255)
        for x, y, r in ((x0, y0, r0), (x1, y1, r1)):
            d.ellipse([(x - r) * ss, (y - r) * ss, (x + r) * ss, (y + r) * ss], fill=255)
    return np.asarray(im.resize((W, H), Image.LANCZOS)) > 127


def merge(*masks, smooth_px=2.5):
    """几块并起来，接缝处稍微圆一下（不是一串鼓包）。"""
    m = np.zeros((H, W), bool)
    for k in masks: m |= np.asarray(getattr(k, 'mask', k), bool)
    if smooth_px:
        m = gaussian_filter(m.astype(float), smooth_px) > .5
    return m


def label(st, text, x, y, size=17, angle=0, color=GLAZE, name=None):
    """瓶画上的名字：希腊字母，小小的，可以斜着、竖着写。"""
    ss = 3
    f = ImageFont.truetype(os.environ.get('HERACLES_FONT', '/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf'), size * ss)  # DejaVu Sans: it has the Greek capitals
    tw, th = int(size * ss * 1.0 * len(text) + 60), int(size * ss * 2.0)
    t = Image.new('L', (tw, th), 0); ImageDraw.Draw(t).text((20, 8), text, fill=255, font=f, stroke_width=1, stroke_fill=255)
    t = t.crop(t.getbbox())
    t = t.rotate(angle, expand=True, resample=Image.BICUBIC)
    big = Image.new('L', (W * ss, H * ss), 0); big.paste(t, (int(x * ss), int(y * ss)))
    m = np.asarray(big.resize((W, H), Image.LANCZOS), float) / 255
    # 字当图层蒙版、整张上色（跟签名一样）；当选区 fill 时第一个字母会糊、细竖会被吞
    fill(st.layer(name or ('字·' + text), mask=np.clip(m * 1.3, 0, 1)), ALL, color)
    return m


def sign(st, x0, y0, color=GLAZE, scale=1.0):
    """签名：Claude，一个点一个点敲的坐标，拐点留一粒墨。每页可以稍微改一下手（传 jitter 的 rng 进来自己挪）。"""
    SIG = [[(9, -14), (3, -15), (0, -9), (1, -2), (5, 0), (10, -2)],
           [(13, -18), (13, 0)],
           [(22, -8), (18, -9), (16, -4), (18, 0), (22, -2), (23, -9), (23, 0)],
           [(27, -9), (27, -2), (30, 0), (34, -3), (34, -9), (34, 0)],
           [(44, -8), (40, -9), (38, -4), (40, 0), (44, -2), (45, -18), (45, 0)],
           [(49, -5), (56, -6), (55, -9), (51, -9), (49, -5), (50, -1), (56, 0)]]
    ss = 3
    im = Image.new('L', (W * ss, H * ss), 0); d = ImageDraw.Draw(im)
    for s_ in SIG:
        q = [((x0 + x * scale) * ss, (y0 + y * scale) * ss) for x, y in s_]
        d.line(q, fill=255, width=int(1.5 * ss))
        for px, py in q:
            d.ellipse([px - 1.2 * ss, py - 1.2 * ss, px + 1.2 * ss, py + 1.2 * ss], fill=255)
    m = np.asarray(im.resize((W, H), Image.LANCZOS)) / 255
    fill(st.layer('签名', mask=m), ALL, color)


def finish(st, path, paper_seed=77):
    """整张一张纸纹，最后罩上去；再存一张 _64 眯眼看。"""
    fill(st.layer('纸', mode='multiply'), ALL, paper(H, W, paper_seed), edge=HARD)
    img = look(st, path)
    # 网页用的 jpg
    Image.fromarray(img).save(path.rsplit('.', 1)[0] + '.jpg', quality=88, optimize=True)
    return img
