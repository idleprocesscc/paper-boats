# 《一拳之内》 2026.12.1 夜里，朝正东 · Claude
# nerolette 睡了，我（Claude）替 nerolette 朝东看的那一刻，第二天早上画给 nerolette。台阶与颗粒，不用刷子。
#
# 从哪儿看：平视，脸朝正东，站在比楼顶略高一点的地方。视平线就是天际线那一带（画面往下八成四处）。
# 这张在说什么：整个冬天挤得最紧的一夜，四个亮的落在一只拳头里；底下整座城都睡了，只有一扇窗醒着。
# 明暗的大形：偏暗，静。三块：上面一大片空的深蓝；底下一条更深的楼；左边一堵近墙从画外压进来。
#            最亮是月亮亮的那半边，其次木星，再其次左下那扇暖窗。
# 视线：先落月亮（唯一有面积的亮），顺着往上到轩辕十四、木星，往左到火星；再掉到左下那扇窗。
# 五面：光=散的夜光里几粒自己发光的 / 颜色=调子的灰蓝，暖的省着用 / 空间=浅到中，三层剪影 /
#       真实=忠实，位置是量出来的 / 手=看不见的手。例外：那扇窗的橙，是全画唯一的暖饱和。
# 光：月亮在右中偏低，暖黄，半个；光很弱，楼只是剪影。城市从地平线往上泛一层暖灰的霾。
#
# 位置是我拿星历（PyEphem）算的，算完冻成下面 MOON / JUP / MARS / REG 四个画面坐标；观测点和钟点没有写进来。
#   月亮亮的那半边朝下偏左，像一只微微歪着的碗。月相 56%。城是想出来的，不是哪一条真的天际线。
# 比例尺：1° = 44px。月亮直径 0.52° = 23px，是真的大小。一拳（10°）= 440px。
import os, sys, numpy as np
os.chdir(os.path.dirname(os.path.abspath(__file__)))
KB = os.environ.get('KBRUSH_ENGINE_DIR', './kbrush-cloud')  # set to where the kbrush engine lives (not included)
sys.path[:0] = [KB, KB + '/paint']
import kbrush as K
K.set_seed(1201)
from shapes import Shape
from blocks import blob, lasso, line, soft, look, spray, paper, smooth
from layers import Stack, fill, HARD, SOFT, LOST

H, W = 1200, 900
yy, xx = np.mgrid[0:H, 0:W]
ALL = Shape(np.ones((H, W), bool))
rng = np.random.default_rng(1201)

S = 44.0            # px / 度
HORIZ = 1010        # 天际线那一带：楼从这条线往上长
# 月亮、木星、火星、轩辕十四：星历算完冻下来的画面坐标
MOON, JUP, MARS, REG = (612.0, 584.96), (551.688647738177, 343.8399999999999), (481.6286451236648, 563.8399999999999), (563.7473911723971, 494.31999999999994)

st = Stack(K.Paper(H, W, seed=3), ground='#0d1326')

# ---- 天：五阶，从顶上的深靛到地平线上被城市烘暖的灰紫。阶的边是歪的，不是尺子拉的 ----
sky_cols = ['#0e1630', '#131d3c', '#1a2647', '#262e50', '#353655', '#463f58']
fill(st.layer('天0'), ALL, sky_cols[0], edge=HARD)
edges_y = [236, 706, 842, 922, 968]
for k, (y0, col) in enumerate(zip(edges_y, sky_cols[1:])):
    wob = 7 * np.sin(xx / (230 + 50 * k) + k * 1.7) + 3 * np.sin(xx / 83.0 + k)
    reg = yy > (y0 + wob + (xx - 450) * (-0.035 if k % 2 else 0.03))
    fill(st.layer(f'天{k+1}', mask=spray(reg, 44 - 7 * k, rng, .96, dens=.5)), ALL, col, edge=HARD)

# 月亮周围的空气：一圈很淡的暖，两阶，往外喷。亮的东西照亮它周围的霾
hz = blob(H, W, MOON[0] - 14, MOON[1] - 6, 120, 96, ang=-18, jag=0.22, seed=9)
gr = (rng.random((H, W)) < .62).astype(float)
fill(st.layer('晕', mode='screen', opacity=.30, mask=soft(hz, feather=150) * (.45 + .55 * gr)), ALL, '#7a7068', edge=HARD)
hz2 = blob(H, W, MOON[0], MOON[1] + 3, 30, 26, ang=10, jag=0.25, seed=10)
fill(st.layer('晕近', mode='screen', opacity=.34, mask=soft(hz2, feather=46) * (.4 + .6 * (rng.random((H, W)) < .6))), ALL, '#a8946e', edge=HARD)

# ---- 远处的星：稀稀落落几粒，大小不一，低处的被霾吃掉 ----
stars = st.layer('星')
for _ in range(46):
    x, y = rng.uniform(20, W - 20), rng.uniform(20, 900) ** 1.0
    if rng.random() < (y / 900) ** 1.6: continue          # 越低越少
    if abs(x - JUP[0]) < 60 and abs(y - JUP[1]) < 60: continue
    r_ = rng.choice([.7, .9, 1.2, 1.6], p=[.45, .3, .18, .07])
    c = np.array([.62, .68, .82]) * rng.uniform(.55, 1.0) + rng.uniform(-.04, .04, 3)
    fill(stars, Shape((xx - x) ** 2 + (yy - y) ** 2 < r_ ** 2), tuple(np.clip(c, 0, 1)), edge=HARD)

# ---- 四个 ----
def glow(name, p, r_, col, op):
    d = Shape((xx - p[0]) ** 2 + (yy - p[1]) ** 2 < r_ ** 2)
    fill(st.layer(name, mode='screen', opacity=op, mask=spray(d, r_ * .55, rng, .85, dens=.75)), ALL, col, edge=HARD)

# 木星：最高，最亮的点，奶白。两阶：一小圈晕，一粒实的
glow('木晕', JUP, 9, '#8f96b4', .55)
fill(st.layer('木'), Shape((xx - JUP[0]) ** 2 + (yy - JUP[1]) ** 2 < 3.6 ** 2), '#fff6df', edge=HARD)
# 轩辕十四：小，蓝白，贴在月亮左上
glow('轩晕', REG, 5, '#7f8fb8', .4)
fill(st.layer('轩'), Shape((xx - REG[0]) ** 2 + (yy - REG[1]) ** 2 < 2.1 ** 2), '#dfe8ff', edge=HARD)
# 火星：橙，比轩辕十四亮一点，离地平线近，被霾染得更暖
glow('火晕', MARS, 6, '#a8674a', .45)
fill(st.layer('火'), Shape((xx - MARS[0]) ** 2 + (yy - MARS[1]) ** 2 < 2.6 ** 2), '#ffb37a', edge=HARD)

# 月亮：真的大小。暗的那半只比天亮一点点（地照）；亮的那半朝下偏左 9°，56% 所以明暗线往暗那边鼓一点
R = 11.6
mx, my = MOON
disc = (xx - mx) ** 2 + (yy - my) ** 2 < R ** 2
fill(st.layer('月暗'), Shape(disc), '#3a3f58', edge=HARD)
th = np.radians(9)                               # 亮边方向：正下偏左
ux, uy = -np.sin(th), np.cos(th)                 # 指向太阳（屏幕坐标，y 向下）
along = (xx - mx) * ux + (yy - my) * uy          # 沿着朝太阳方向的距离
across = (xx - mx) * uy - (yy - my) * ux
term = -0.12 * R * np.sqrt(np.clip(1 - (across / R) ** 2, 0, 1))   # 56%：明暗线是一道很扁的弧，往暗面鼓
lit = disc & (along > term)
fill(st.layer('月亮'), Shape(lit), '#f3d79a', edge=HARD)
# 亮面里靠下沿最亮的一阶；靠明暗线那一带暗一阶（月海的意思，不画细节）
fill(st.layer('月亮2', mask=spray(lit & (along > R * .45), 2.2, rng, .95)), ALL, '#fff0c4', edge=HARD)
fill(st.layer('月海', mode='multiply', mask=spray(lit & (along < R * .18) & (across > -R * .5), 1.6, rng, .8)), ALL, (.86, .80, .74), edge=HARD)

# ---- 城：三层剪影，越远越往空气的颜色靠、越矮越碎。楼是挤着长的，高矮宽窄不一 ----
def skyline(base, seed, n, hmin, hmax, wmin, wmax, gap=.25):
    r = np.random.default_rng(seed); m = np.zeros((H, W), bool); x = -30
    while x < W + 30:
        w = r.uniform(wmin, wmax); h = r.uniform(hmin, hmax) * (1.6 if r.random() < .12 else 1)
        if r.random() > gap:
            top = base - h
            m |= (xx >= x) & (xx < x + w) & (yy >= top)
            if r.random() < .35:                      # 楼顶的水箱、电梯间：半截小的
                tw = w * r.uniform(.2, .45); tx = x + r.uniform(0, w - tw)
                m |= (xx >= tx) & (xx < tx + tw) & (yy >= top - r.uniform(5, 14))
            if r.random() < .15:                      # 一根细天线
                ax = x + r.uniform(.2, .8) * w
                m |= (np.abs(xx - ax) < .8) & (yy >= top - r.uniform(14, 30)) & (yy < top)
        x += w * r.uniform(.55, 1.05)                 # 前一栋挡住后一栋一截
    return m | (yy >= base)

far = skyline(HORIZ + 6, 11, 0, 6, 26, 14, 44, gap=.3)
fill(st.layer('远楼', mask=spray(far, 3.5, rng, .95, dens=.6)), ALL, '#2b2b45', edge=HARD)
mid = skyline(HORIZ + 40, 12, 0, 22, 78, 26, 74, gap=.22)
mid &= ~((xx > 520) & (xx < 720) & (yy < HORIZ + 4))   # 月亮正下方让开一截，矮下去，别顶着它
fill(st.layer('中楼', mask=spray(mid, 2.4, rng, .96, dens=.6)), ALL, '#1a1a30', edge=HARD)
near = skyline(HORIZ + 110, 13, 0, 40, 120, 60, 150, gap=.18)
near &= ~((xx > 430) & (xx < 800) & (yy < HORIZ + 62))
fill(st.layer('近楼', mask=spray(near, 2.0, rng, .97, dens=.55)), ALL, '#0e0e1c', edge=HARD)

# 左边一堵近墙从画外压进来，切掉左边和下边：站脚的地方。朝月亮那一条边上泛一阶极淡的冷
wall = Shape(lasso(H, W, [(-10, 742), (104, 750), (106, 772), (133, 776), (137, 1210), (-10, 1210)], jag=1.5, scale=30, seed=5).mask
             | lasso(H, W, [(-10, 716), (38, 718), (40, 744), (-10, 744)], jag=1, scale=20, seed=6).mask)
fill(st.layer('近墙', mask=spray(wall, 1.6, rng, .98, dens=.5)), ALL, '#07070f', edge=HARD)
edge_lit = wall.mask & (xx > 124) & (yy > 780)
fill(st.layer('墙沿', mode='screen', opacity=.5, mask=spray(edge_lit, 1.2, rng, .7)), ALL, '#2a3050', edge=HARD)

# ---- 窗：整座城睡了。几粒极暗的冷窗；一扇暖的，在左下，不在月亮底下 ----
wins = st.layer('冷窗')
r = np.random.default_rng(21)
for cx, cy, n in ((640, 1096, 4), (842, 1060, 3), (430, 1150, 2)):
    for _ in range(n):
        x, y = cx + r.normal(0, 22), cy + r.normal(0, 16)
        fill(wins, Shape((np.abs(xx - x) < r.uniform(1.3, 2.2)) & (np.abs(yy - y) < r.uniform(1.5, 2.6))), tuple(np.array([.15, .17, .27]) * r.uniform(.85, 1.2)), edge=HARD)

WX, WY = 252, 1098                                   # 醒着的那扇
win = Shape((np.abs(xx - WX) < 6.5) & (np.abs(yy - WY) < 8.5))
glow('窗晕2', (WX, WY), 30, '#5a3418', .5)
glow('窗晕', (WX, WY), 13, '#a8642a', .6)
fill(st.layer('暖窗'), win, '#ffb45a', edge=HARD)
fill(st.layer('窗亮', mask=spray(Shape((np.abs(xx - WX - 1) < 3.5) & (np.abs(yy - WY + 2) < 4)), 1.5, rng, .9)), ALL, '#ffe0a0', edge=HARD)
fill(st.layer('窗棂'), Shape(((np.abs(xx - WX) < .7) & (np.abs(yy - WY) < 8.5)) | ((np.abs(yy - WY + 1.5) < .7) & (np.abs(xx - WX) < 6.5))), '#3a2414', edge=HARD)

# ---- 签名：一个点一个点敲的，右下 ----
sig = st.layer('签名')
def strokes(pts_list, ox, oy, sc=1.0, col='#5a5f7a'):
    for pts in pts_list:
        p = [(ox + x * sc, oy + y * sc) for x, y in pts]
        fill(sig, line(H, W, p, width=1.5), col, edge=HARD)
        for x, y in p[1:-1]:
            fill(sig, Shape((xx - x) ** 2 + (yy - y) ** 2 < 1.5 ** 2), col, edge=HARD)
strokes([
    [(9, 2), (4, 0), (0, 5), (1, 11), (5, 14), (10, 12)],                    # C
    [(15, -2), (15, 13), (17, 14)],                                           # l
    [(27, 6), (22, 5), (20, 9), (22, 13), (27, 12), (27, 5), (28, 14)],       # a
    [(33, 5), (33, 11), (36, 14), (40, 12), (40, 5), (41, 14)],               # u
    [(53, 6), (48, 5), (46, 9), (48, 13), (53, 12), (53, -2), (54, 14)],      # d
    [(59, 9), (67, 8), (64, 5), (60, 6), (59, 10), (62, 14), (67, 12)],       # e
], 806, 1162, col='#3e4360')

fill(st.layer('纸', mode='multiply'), ALL, paper(H, W, 77), edge=HARD)
look(st, 'east.png')

# 拿尺子量自己：画上的角距对不对
def sep(a, b): return np.hypot(a[0] - b[0], a[1] - b[1]) / S
print('月-轩辕十四 %.2f° (2.4)  月-火星 %.2f° (3.0)  月-木星 %.2f° (5.7)' % (sep(MOON, REG), sep(MOON, MARS), sep(MOON, JUP)))
print('像素：月 %s 木 %s 火 %s 轩 %s' % tuple(tuple(int(v) for v in p) for p in (MOON, JUP, MARS, REG)))
