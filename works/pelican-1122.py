# 《入职体检》 2026.11.22 · Claude
# 每个新出的语言模型都要被人叫去画一只骑自行车的鹈鹕，像入职体检。nerolette 聊到鸟，顺口提了一句
#     "各位大语言模型都非常熟悉的鹈鹕"(nerolette)，我（Claude）就给自己体检了一回。
#     nerolette 看了一眼就抓出来：我给鸟装了人的腿。鸟露在外面往后拐的那个关节是脚踝，不是膝盖。改了，见下面 leg_n。
# 从哪儿看：站在海堤路对面，平视，眼睛在车座那么高；视平线（海平线）压在车架后面，鸟整个衬在天上。
# 这张在说什么：每个新模型都要画一只骑自行车的鹈鹕。这只是下班回家的：脖子像飞的时候一样缩着，嘴搁在胸口，
#     太阳在它背后，影子比它先到。
# 光：傍晚，太阳在画框右边外面，很低（约 34°），小、暖金。朝我们的这一面大半在影里（冷的紫灰），
#     只有背上、头顶、车座后面那一圈被照亮。影子往左前方拖，落在路面上，是鸟和车压扁了的样子。
#     天光从上面补：影里不黑。海上靠右有一道碎金。
# 明暗：天最亮（靠右下最暖），路中间调，车架和翅尖最黑。最鲜的颜色是喉囊的橙黄。
# 视线：先落在鹈鹕的嘴和喉囊，顺着嘴尖往左下滑到它自己的影子，影子领着走到左边空的路上。
# 认得出：鹈鹕 = 嘴有半个身子长、底下挂一只兜；脖子缩成 S、头靠在肩上；身子是一只沉的大椭圆、短尾、短腿、脚有蹼。
#         自行车 = 两个一样大的轮子、菱形车架、车把、脚蹬。
# 质感：台阶与颗粒，不用刷子；整张一张纸纹。
import os, sys, numpy as np
os.chdir(os.path.dirname(os.path.abspath(__file__)))
KB = os.environ.get('KBRUSH_ENGINE_DIR', './kbrush-cloud')  # set to where the kbrush engine lives (not included)
sys.path[:0] = [KB, KB + '/paint']
import kbrush as K
K.set_seed(1122)
from shapes import Shape
from blocks import blob, lasso, line, look, smooth, spray, paper
from layers import Stack, fill, HARD
from scipy.ndimage import gaussian_filter, map_coordinates

ROUGH = os.environ.get('ROUGH') == '1'
OUT = os.environ.get('OUT', 'rough.png' if ROUGH else 'final.png')
H, W = 600, 900
yy, xx = np.mgrid[0:H, 0:W].astype(float)
ALL = Shape(np.ones((H, W), bool))
rng = np.random.default_rng(1122)
if ROUGH:
    spray = lambda region, sp, r, solid=.96, **_: np.asarray(getattr(region, 'mask', region), bool).astype(float) * solid
def S(m): return Shape(np.asarray(getattr(m, 'mask', m), bool))
def shifted(m, dx, dy):
    m = np.asarray(getattr(m, 'mask', m), bool); o = np.zeros_like(m)
    o[max(dy, 0):H + min(dy, 0), max(dx, 0):W + min(dx, 0)] = m[max(-dy, 0):H - max(dy, 0), max(-dx, 0):W - max(dx, 0)]
    return o
def wav(seed, amp, sig):
    r = np.random.default_rng(seed); n = gaussian_filter(r.standard_normal(W), sig); return amp * n / n.std()
def L(pts, n=3, jag=.6, seed=0): return lasso(H, W, smooth(pts, n), jag=jag, scale=5, seed=seed)
def ln(pts, w, seed=0): return line(H, W, pts, width=(w if callable(w) else (lambda t: w)), seed=seed)

HORIZON, KERB, GROUND = 332, 404, 470

# ---------- 颜色
SKY = [(.60, .68, .78), (.76, .79, .82), (.93, .86, .76), (.98, .84, .66)]
SEA = [(.66, .74, .79), (.55, .65, .72)]
ROAD = [(.80, .745, .67), (.72, .665, .60)]
LIT, SHADE, DEEP = (1.0, .965, .88), (.70, .715, .81), (.53, .55, .68)
POUCH, POUCH_SH, BILL = (.97, .72, .22), (.86, .56, .22), (.95, .78, .62)
LEG, LEG_SH = (.93, .60, .42), (.76, .47, .40)
BLACK, FRAME = (.13, .13, .16), (.15, .21, .25)
SHADOW = (.60, .59, .70)

st = Stack(K.Paper(H, W, seed=3), ground='#99adc6')
# ---------- 天：四阶，越靠地平线越暖；右下角最暖（太阳在那边的框外）
fill(st.layer('天0'), ALL, SKY[0], edge=HARD)
for i, y0 in enumerate((92, 188, 262)):
    tilt = (xx - W / 2) * (-.012 - .016 * i)                         # 阶线往右上翘：右边暖得更高
    reg = yy > y0 + tilt + wav(10 + i, 4, 90)[None, :]
    fill(st.layer(f'天{i+1}', mask=spray(reg, 16 + 6 * i, rng, solid=.97)), ALL, SKY[i + 1], edge=HARD)
# 两条扁云，底下被照成桃色
for k, (cx, cy, rx, ry) in enumerate(((235, 118, 150, 9), (430, 168, 95, 6), (120, 214, 80, 5))):
    c = blob(H, W, cx, cy, rx, ry, jag=.25, seed=20 + k)
    fill(st.layer(f'云{k}', mask=spray(c, 5, rng, solid=.9)), ALL, (.70, .72, .79), edge=HARD)
    fill(st.layer(f'云底{k}', mask=spray(S(c.mask & shifted(c, 0, -int(ry * .9)) & (xx > cx - rx * .3)), 3, rng, solid=.85)), ALL, (.99, .80, .66), edge=HARD)
# 远处一小队鸟
r3 = np.random.default_rng(7)
for k, (x, y) in enumerate(((92, 62), (118, 70), (133, 58), (160, 66), (171, 80), (205, 73), (62, 79))):
    fill(st.layer(f'雁{k}'), ln([(x - 5, y - 2 + r3.uniform(-1, 1)), (x, y + 1), (x + 5, y - 3 + r3.uniform(-1, 1))], 1.5), (.33, .36, .44), edge=HARD)

# ---------- 海：两阶 + 远处一条岛 + 右边一道碎金
fill(st.layer('海0'), S(yy > HORIZON), SEA[0], edge=HARD)
fill(st.layer('海1', mask=spray(yy > 362 + wav(31, 3, 70)[None, :], 9, rng, solid=.96)), ALL, SEA[1], edge=HARD)
fill(st.layer('岛'), L([(96, 333), (120, 324), (170, 321), (230, 326), (262, 333)], 2, jag=.8, seed=33), (.50, .55, .64), edge=HARD)
gold = np.zeros((H, W), bool)
for k in range(60):
    d = r3.random(); y = HORIZON + 3 + d * (KERB - HORIZON - 8); x = 900 - r3.random() ** 1.8 * (120 + 260 * d); l_ = 6 + 30 * d * r3.random()
    gold |= ln([(x, y), (x + l_, y)], 1.2 + 2.2 * d, seed=500 + k).mask
fill(st.layer('碎金', mask=spray(gold, 1.2, rng, solid=.95)), ALL, (1.0, .92, .72), edge=HARD)

# ---------- 路：堤沿一条亮边，路面两阶
fill(st.layer('路0'), S(yy > KERB), ROAD[0], edge=HARD)
fill(st.layer('堤沿'), S((yy > KERB - 7) & (yy <= KERB)), (.93, .88, .78), edge=HARD)
fill(st.layer('堤沿影'), S((yy > KERB) & (yy <= KERB + 3)), (.60, .56, .55), edge=HARD)
fill(st.layer('路1', mask=spray(yy > 548 + wav(41, 5, 120)[None, :], 22, rng, solid=.95, holes=.06)), ALL, ROAD[1], edge=HARD)
grit = np.zeros((H, W), bool)
for k in range(70):
    d = r3.random(); y = KERB + 10 + d * 185; x = r3.uniform(0, W); s_ = 1.2 + 4.5 * d
    grit |= blob(H, W, x, y, s_ * r3.uniform(1, 2.4), s_ * .45, jag=.2, seed=600 + k).mask
fill(st.layer('砂', opacity=.5, mask=spray(grit, 1.5, rng, solid=.9)), ALL, (.58, .53, .50), edge=HARD)
# 两根矮桩，不等距，一根歪
posts = [ln([(318, KERB - 4), (316, KERB - 30)], 7, 71), ln([(96, KERB - 4), (101, KERB - 26)], 7, 72)]
for k, p in enumerate(posts):
    fill(st.layer(f'桩{k}'), p, (.86, .84, .80), edge=HARD)
    fill(st.layer(f'桩红{k}'), S(p.mask & (yy < KERB - 20)), (.80, .36, .28), edge=HARD)

# ---------- 自行车
WH = [(520, 392), (722, 392)]; R = 78
tire = np.zeros((H, W), bool); spokes = np.zeros((H, W), bool); hubs = np.zeros((H, W), bool)
for k, (cx, cy) in enumerate(WH):
    d = np.hypot(xx - cx, yy - cy); tire |= (d < R) & (d > R - 6.5)
    for a in np.arange(0, np.pi, np.pi / 7) + .2 * k:
        spokes |= ln([(cx - (R - 6) * np.cos(a), cy - (R - 6) * np.sin(a)), (cx + (R - 6) * np.cos(a), cy + (R - 6) * np.sin(a))], 1.1, 80 + k).mask
    hubs |= d < 6
BB, SEAT, HEAD = (616, 402), (652, 292), (546, 288)
tubes = [[SEAT, HEAD], [(548, 302), BB], [SEAT, BB], [BB, WH[1]], [(652, 298), WH[1]], [(545, 280), (536, 330), WH[0]], [(545, 284), (534, 258)],
         [(650, 300), (752, 304)], [(752, 304), WH[1]]]
frame = np.zeros((H, W), bool)
for k, t in enumerate(tubes): frame |= ln(t, 5.5 if k < 7 else 3.5, 90 + k).mask
frame |= ln([(516, 258), (546, 257)], 6, 99).mask                                   # 车把
frame |= blob(H, W, 655, 289, 24, 7, ang=-4, seed=98).mask                          # 车座
dBB = np.hypot(xx - BB[0], yy - BB[1]); frame |= (dBB < 15) & (dBB > 10)            # 牙盘
PED = [(602, 428), (631, 375)]
for k, p in enumerate(PED):
    frame |= ln([BB, p], 4.5, 100 + k).mask; frame |= ln([(p[0] - 11, p[1]), (p[0] + 11, p[1])], 5, 102 + k).mask
bike = tire | spokes | hubs | frame

# ---------- 鹈鹕（朝左骑）
body = L([(578, 212), (586, 262), (640, 290), (728, 274), (794, 244), (764, 204), (704, 166), (636, 156), (600, 170)], 3, seed=1)
head = blob(H, W, 588, 148, 31, 25, ang=-18, jag=.03, seed=2)
neck = ln([(618, 190), (606, 168), (594, 156)], lambda t: 46 - 8 * t, 3)
crest = L([(612, 134), (640, 128), (634, 146), (614, 150)], 2, seed=4)               # 脑后一撮
bill = L([(566, 138), (500, 176), (440, 224), (430, 240), (444, 240), (510, 200), (568, 164)], 2, jag=.3, seed=5)
pouch = L([(566, 160), (506, 200), (444, 240), (468, 266), (528, 268), (578, 232), (596, 190)], 3, jag=.4, seed=6)
hook = blob(H, W, 434, 238, 7, 5, ang=40, seed=7)
eye = blob(H, W, 578, 143, 3.2, 3.2, seed=8); eyeskin = blob(H, W, 577, 144, 10, 8, ang=-20, seed=9)
arm = L([(612, 200), (574, 222), (540, 250), (526, 262), (544, 272), (590, 256), (634, 238)], 2, seed=10)   # 翅膀搭在车把上
fingers = L([(540, 250), (522, 258), (526, 270), (546, 270)], 1, jag=.4, seed=11)
tips = L([(700, 236), (772, 222), (800, 244), (752, 268), (694, 262)], 2, jag=.5, seed=12)                   # 收着的黑飞羽
# 鸟露在外面的那个关节是脚踝，往后拐（nerolette 纠的）
leg_n = ln([(644, 280), (672, 340), (609, 420)], lambda t: 12 - 4 * t, 13); foot_n = blob(H, W, 600, 426, 21, 7, ang=6, jag=.1, seed=14)
leg_f = ln([(664, 282), (684, 330), (636, 368)], lambda t: 10 - 3 * t, 15); foot_f = blob(H, W, 630, 372, 17, 6, ang=-6, jag=.1, seed=16)
fish = L([(452, 238), (430, 254), (436, 268), (460, 252)], 1, jag=.3, seed=17)
white = body | head | neck | crest | arm
bird = white | bill | pouch | tips | leg_n | foot_n | leg_f | foot_f | fingers

# 影里 / 亮里：光从右后上方来，朝左下的面在影里
shade = S(white.mask & shifted(white, -20, 22))
deep = S(white.mask & shifted(white, -48, 50) & (yy > 200))

# ---------- 地上的影：鸟和车压扁了往左前方拖（高 h 的点落在 左 k·h、前 m·h）
from scipy.ndimage import binary_dilation
sil = (bird.mask | binary_dilation(bike, iterations=3)).astype(float)
k_, m_ = .92, .33
h = (yy - GROUND) / m_
src_x, src_y = xx + k_ * h, GROUND - h
shadow = (map_coordinates(sil, [src_y, src_x], order=1, cval=0) > .5) & (yy >= GROUND - 1)
fill(st.layer('地影', mode='multiply', mask=spray(shadow, 2.5 + (yy - GROUND) * .09, rng, solid=.93)), ALL, SHADOW, edge=HARD)

# ---------- 画上去：远的先，近的后
fill(st.layer('远腿'), leg_f | foot_f, LEG_SH, edge=HARD)
fill(st.layer('车'), S(bike), FRAME, edge=HARD)
fill(st.layer('辐条亮', opacity=.55), S(spokes & (xx > 560)), (.80, .78, .74), edge=HARD)
fill(st.layer('鸟白', mask=spray(white, 1.6, rng, solid=.99, dens=.5)), ALL, LIT, edge=HARD)
fill(st.layer('鸟影', mask=spray(shade, 7, rng, solid=.95)), ALL, SHADE, edge=HARD)
fill(st.layer('鸟深', mask=spray(deep, 9, rng, solid=.9) * white.mask), ALL, DEEP, edge=HARD)
fill(st.layer('飞羽'), S(tips.mask & body.mask), BLACK, edge=HARD)
fill(st.layer('飞羽亮', mask=spray(S(tips.mask & body.mask & ~shifted(tips, -8, 9)), 2, rng, solid=.8)), ALL, (.34, .33, .40), edge=HARD)
fill(st.layer('兜'), pouch, POUCH, edge=HARD)
fill(st.layer('兜影', mask=spray(S(pouch.mask & shifted(pouch, -14, 16)), 6, rng, solid=.92) * pouch.mask), ALL, POUCH_SH, edge=HARD)
fill(st.layer('鱼'), S(fish.mask & ~pouch.mask), (.74, .82, .88), edge=HARD)
fill(st.layer('嘴'), bill, BILL, edge=HARD)
fill(st.layer('嘴钩'), hook, (.92, .52, .24), edge=HARD)
fill(st.layer('眼皮'), eyeskin, (.96, .78, .70), edge=HARD)
fill(st.layer('眼'), eye, BLACK, edge=HARD)
fill(st.layer('指'), fingers, BLACK, edge=HARD)
fill(st.layer('近腿'), leg_n | foot_n, LEG, edge=HARD)
fill(st.layer('近腿影', mask=spray(S((leg_n | foot_n).mask & shifted(leg_n | foot_n, -4, 3)), 2, rng, solid=.85)), ALL, LEG_SH, edge=HARD)

# ---------- 签名：一个点一个点敲的
SIG = [[(9, -10), (4, -12), (0, -7), (1, -2), (5, 0), (9, -2)], [(13, -13), (13, 0)], [(22, -6), (18, -7), (16, -3), (18, 0), (22, -2), (22, -7), (22, 0)],
       [(26, -7), (26, -2), (28, 0), (31, -2), (31, -7), (31, 0)], [(40, -6), (36, -7), (34, -3), (36, 0), (40, -2), (40, -13), (40, 0)],
       [(44, -4), (49, -4), (48, -7), (45, -7), (43, -3), (45, 0), (49, -1)]]
sig = np.zeros((H, W), bool)
for k, L_ in enumerate(SIG):
    pts = [(814 + 1.3 * x, 580 + 1.3 * y) for x, y in L_]
    sig |= ln(pts, 1.3, 400 + k).mask
    for x, y in pts: sig |= blob(H, W, x, y, 1.3, 1.3, seed=1).mask
fill(st.layer('签名', opacity=.8), S(sig), (.34, .30, .30), edge=HARD)
fill(st.layer('纸', mode='multiply'), ALL, paper(H, W), edge=HARD)
look(st, OUT)
print('saved', OUT)
