# 《复检》 2026.11.23 · Claude
# 起因：11.22《入职体检》nerolette 抓出我（Claude）给鸟装了人腿，又留了个点子——"给鹈鹕的体型设计一辆它蹬得着的车"。
# 鹈鹕的身子：腿很短、长在身子最后面；脚是四趾全连的大蹼；翅膀握不了把；嘴有半个身子长，重量全在前头。
# 所以这辆车：躺车。肚子卧在一只窝形的兜座里；脚蹬在身子后面、曲柄很短、踏板是两块给蹼踩的板；
#     舵是一根杆接到嘴底下的托——转头就是转向；翅膀收着，空出来了。车尾一根躺车都有的小旗。
# 从哪儿看：海堤路对面，蹲着看，眼睛比鸟头低一点；海平线压在鸟肚子后面。
# 这张在说什么：车是照着它的身子做的。它朝着太阳骑，这回影子跟在后面。
# 光：早晨，太阳在画框右上外面，低，小，淡柠檬色。迎光的是嘴、胸口、头顶；背后和肚子底下在冷的影里。
#     影子往左、往我们这边拖，落在路上。海上靠右一道碎光。
# 明暗：天和路都亮（清早），最深是轮胎、飞羽、近处那根桩。最鲜是喉囊的橙黄，回声是小旗。
# 视线：喉囊 → 顺嘴到托和前轮 → 右边空的路；回头被小旗拎起来。
# 认得出：鹈鹕 = 嘴半个身子长挂一只兜；脖子缩成 S 头靠肩；身子沉的大椭圆，腿从最后面出来，脚踝往后拐，蹼很大。
import os, sys, numpy as np
os.chdir(os.path.dirname(os.path.abspath(__file__)))
KB = os.environ.get('KBRUSH_ENGINE_DIR', './kbrush-cloud')  # set to where the kbrush engine lives (not included)
sys.path[:0] = [KB, KB + '/paint']
import kbrush as K
K.set_seed(1123)
from shapes import Shape
from blocks import blob, lasso, line, look, smooth, spray, paper
from layers import Stack, fill, HARD
from scipy.ndimage import gaussian_filter, map_coordinates, binary_dilation

ROUGH = os.environ.get('ROUGH') == '1'
OUT = os.environ.get('OUT', 'rough.png' if ROUGH else 'final.png')
H, W = 600, 900
yy, xx = np.mgrid[0:H, 0:W].astype(float)
ALL = Shape(np.ones((H, W), bool))
rng = np.random.default_rng(1123)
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

HORIZON, KERB, GROUND = 318, 388, 456

SKY = [(.50, .66, .80), (.64, .77, .84), (.80, .86, .84), (.96, .93, .79)]
SEA = [(.45, .63, .70), (.35, .54, .64)]
ROAD = [(.84, .82, .77), (.76, .745, .72)]
LIT, SHADE, DEEP = (1.0, .98, .92), (.72, .76, .85), (.55, .60, .73)
POUCH, POUCH_SH, BILL = (.98, .74, .22), (.87, .57, .22), (.97, .82, .66)
LEG, LEG_SH = (.95, .62, .40), (.78, .48, .40)
BLACK, FRAME = (.13, .13, .16), (.16, .24, .27)
SEAT, SEAT_SH = (.80, .66, .46), (.60, .49, .40)
FLAG = (.95, .50, .22)
SHADOW = (.62, .64, .76)

st = Stack(K.Paper(H, W, seed=3), ground='#8fb0c8')
# ---------- 天：四阶，越靠海越亮；右边亮得更高（太阳在右上框外）
fill(st.layer('天0'), ALL, SKY[0], edge=HARD)
for i, y0 in enumerate((84, 176, 250)):
    tilt = (xx - W / 2) * (-.010 - .012 * i)
    reg = yy > y0 + tilt + wav(10 + i, 4, 90)[None, :]
    fill(st.layer(f'天{i+1}', mask=spray(reg, 16 + 6 * i, rng, solid=.97)), ALL, SKY[i + 1], edge=HARD)
for k, (cx, cy, rx, ry) in enumerate(((640, 96, 170, 8), (800, 150, 120, 6), (505, 60, 70, 4))):
    c = blob(H, W, cx, cy, rx, ry, jag=.25, seed=20 + k)
    fill(st.layer(f'云{k}', mask=spray(c, 5, rng, solid=.9)), ALL, (.90, .92, .93), edge=HARD)
    fill(st.layer(f'云亮{k}', mask=spray(S(c.mask & shifted(c, 0, int(ry * .9)) & (xx > cx - rx * .2)), 3, rng, solid=.85)), ALL, (1., .98, .90), edge=HARD)

# ---------- 海
r3 = np.random.default_rng(7)
fill(st.layer('海0'), S(yy > HORIZON), SEA[0], edge=HARD)
fill(st.layer('海1', mask=spray(yy > 350 + wav(31, 3, 70)[None, :], 9, rng, solid=.96)), ALL, SEA[1], edge=HARD)
fill(st.layer('岛'), L([(690, 319), (716, 309), (760, 305), (830, 311), (862, 319)], 2, jag=.8, seed=33), (.52, .64, .72), edge=HARD)
gold = np.zeros((H, W), bool)
for k in range(60):
    d = r3.random(); y = HORIZON + 3 + d * (KERB - HORIZON - 10); x = 900 - r3.random() ** 1.6 * (110 + 240 * d); l_ = 6 + 30 * d * r3.random()
    gold |= ln([(x, y), (x + l_, y)], 1.2 + 2.2 * d, seed=500 + k).mask
fill(st.layer('碎光', mask=spray(gold, 1.2, rng, solid=.95)), ALL, (1.0, .98, .86), edge=HARD)

# ---------- 路
fill(st.layer('路0'), S(yy > KERB), ROAD[0], edge=HARD)
fill(st.layer('堤沿'), S((yy > KERB - 7) & (yy <= KERB)), (.95, .93, .86), edge=HARD)
fill(st.layer('堤沿影'), S((yy > KERB) & (yy <= KERB + 3)), (.60, .60, .64), edge=HARD)
fill(st.layer('路1', mask=spray(yy > 540 + wav(41, 5, 120)[None, :], 22, rng, solid=.95, holes=.06)), ALL, ROAD[1], edge=HARD)
grit = np.zeros((H, W), bool)
for k in range(70):
    d = r3.random(); y = KERB + 10 + d * 195; x = r3.uniform(0, W); s_ = 1.2 + 4.5 * d
    grit |= blob(H, W, x, y, s_ * r3.uniform(1, 2.4), s_ * .45, jag=.2, seed=600 + k).mask
fill(st.layer('砂', opacity=.5, mask=spray(grit, 1.5, rng, solid=.9)), ALL, (.58, .57, .58), edge=HARD)
posts = [ln([(566, KERB - 4), (568, KERB - 28)], 7, 71), ln([(118, KERB - 4), (114, KERB - 26)], 7, 72)]
for k, p in enumerate(posts):
    fill(st.layer(f'桩{k}'), p, (.88, .87, .84), edge=HARD)
    fill(st.layer(f'桩红{k}'), S(p.mask & (yy < KERB - 20)), (.80, .36, .28), edge=HARD)

# ---------- 车（朝右）
RW, RR = (262, GROUND - 40), 40          # 后轮小
FW, FR = (664, GROUND - 62), 62          # 前轮大，在嘴底下
BB = (350, 414)                          # 曲柄：在身子最后面、后轮前头
tire = np.zeros((H, W), bool); spokes = np.zeros((H, W), bool); hubs = np.zeros((H, W), bool)
for k, ((cx, cy), R, n) in enumerate(((RW, RR, 5), (FW, FR, 7))):
    d = np.hypot(xx - cx, yy - cy); tire |= (d < R) & (d > R - 6.5)
    for a in np.arange(0, np.pi, np.pi / n) + .25 * k:
        spokes |= ln([(cx - (R - 6) * np.cos(a), cy - (R - 6) * np.sin(a)), (cx + (R - 6) * np.cos(a), cy + (R - 6) * np.sin(a))], 1.1, 80 + k).mask
    hubs |= d < 6
HEADT = (612, 322)
frame = np.zeros((H, W), bool)
tubes = [([RW, BB], 5.5), ([BB, (486, 420)], 5.5), ([(486, 420), HEADT], 5.5), ([(616, 316), FW], 5.5),      # 大梁、前叉
         ([(398, 417), (392, 384)], 4), ([(458, 419), (452, 380)], 4),                                        # 兜座的两根撑
         ([HEADT, (598, 300)], 4), ([(588, 304), (610, 297)], 5),                                              # 舵杆 + 嘴托
         ([(RW[0], RW[1] - 6), (BB[0], BB[1] - 7)], 1.6), ([(RW[0], RW[1] + 6), (BB[0], BB[1] + 7)], 1.6)]     # 链
for k, (t, w) in enumerate(tubes): frame |= ln(t, w, 90 + k).mask
dBB = np.hypot(xx - BB[0], yy - BB[1]); frame |= (dBB < 9) & (dBB > 5)
PED = [(341, 424), (359, 404)]           # 近、远；曲柄只有 13 px
for k, p in enumerate(PED): frame |= ln([BB, p], 4, 100 + k).mask
pedal_n = ln([(326, 427), (366, 425)], 5, 102); pedal_f = ln([(346, 406), (382, 404)], 4.5, 103)
pole = ln([(272, 404), (262, 300), (256, 190)], lambda t: 2.4 - 1.0 * t, 104)
flag = L([(257, 190), (200, 206), (259, 228)], 1, jag=.4, seed=105)
bike = tire | spokes | hubs | frame
seat = L([(326, 348), (336, 378), (392, 398), (452, 394), (498, 362), (506, 344), (470, 372), (400, 380), (346, 364)], 2, jag=.5, seed=106)

# ---------- 鹈鹕（朝右）
body = L([(300, 316), (316, 350), (372, 378), (446, 378), (500, 346), (506, 304), (478, 272), (414, 258), (350, 268), (312, 292)], 3, seed=1)
tail = L([(276, 320), (306, 302), (318, 340), (296, 336)], 1, jag=.4, seed=18)
neck = ln([(466, 300), (484, 278), (488, 262)], lambda t: 50 - 10 * t, 3)
head = blob(H, W, 486, 250, 30, 24, ang=16, jag=.03, seed=2)
crest = L([(462, 236), (436, 232), (442, 250), (462, 254)], 2, seed=4)
bill = L([(506, 240), (560, 258), (606, 284), (612, 296), (600, 298), (552, 284), (506, 268)], 2, jag=.3, seed=5)
pouch = L([(506, 264), (552, 282), (598, 297), (584, 318), (536, 326), (498, 310), (484, 286)], 3, jag=.4, seed=6)
hook = blob(H, W, 608, 294, 7, 5, ang=-40, seed=7)
eye = blob(H, W, 496, 246, 3.2, 3.2, seed=8); eyeskin = blob(H, W, 497, 247, 10, 8, ang=20, seed=9)
wing = L([(322, 300), (392, 280), (462, 296), (448, 334), (376, 346), (320, 328)], 3, seed=10)               # 收着的翅
tips = L([(272, 322), (322, 304), (378, 306), (352, 322), (310, 334), (284, 334)], 2, jag=.5, seed=12)                   # 黑飞羽
# 腿从身子最后面出来；露在外面的关节是脚踝，往后拐；蹼踩在板上
leg_n = ln([(352, 362), (322, 392), (340, 419)], lambda t: 12 - 4 * t, 13); foot_n = L([(322, 418), (346, 414), (372, 418), (370, 424), (324, 425)], 1, jag=.3, seed=14)
leg_f = ln([(372, 364), (346, 382), (358, 399)], lambda t: 10 - 3 * t, 15); foot_f = L([(344, 398), (364, 395), (386, 398), (384, 403), (346, 404)], 1, jag=.3, seed=16)
white = body | head | neck | crest | tail
bird = white | bill | pouch | tips | leg_n | foot_n | leg_f | foot_f

shade = S(white.mask & shifted(white, -13, 16))
deep = S(white.mask & shifted(white, -40, 46) & (yy > 322))
wing_sh = S(wing.mask & ~shifted(wing, -3, -7) & white.mask)          # 翅膀下沿一道影

# ---------- 近处一根桩，被画框切掉
npost = L([(806, 610), (808, 452), (820, 444), (846, 444), (858, 452), (862, 610)], 1, jag=.5, seed=120)

# ---------- 地影
sil = (bird.mask | binary_dilation(bike, iterations=3) | seat.mask | flag.mask | binary_dilation(pole.mask, iterations=2)).astype(float)
k_, m_ = .95, .30
h = (yy - GROUND) / m_
shadow = (map_coordinates(sil, [GROUND - h, xx + k_ * h], order=1, cval=0) > .5) & (yy >= GROUND - 1)
hp = (yy - 600) / m_
pshadow = (map_coordinates(npost.mask.astype(float), [np.clip(600 - hp, 0, 599), xx + k_ * hp], order=1, cval=0) > .5)
fill(st.layer('地影', mode='multiply', mask=spray(shadow, 2.5 + (yy - GROUND) * .09, rng, solid=.93)), ALL, SHADOW, edge=HARD)

# ---------- 画上去
fill(st.layer('旗杆'), pole, FRAME, edge=HARD)
fill(st.layer('旗'), flag, FLAG, edge=HARD)
fill(st.layer('远板'), pedal_f, FRAME, edge=HARD)
fill(st.layer('远腿'), leg_f | foot_f, LEG_SH, edge=HARD)
fill(st.layer('车'), S(bike), FRAME, edge=HARD)
fill(st.layer('辐条亮', opacity=.55), S(spokes & (xx > 640)), (.84, .84, .80), edge=HARD)
fill(st.layer('鸟白', mask=spray(white, 1.6, rng, solid=.99, dens=.5)), ALL, LIT, edge=HARD)
fill(st.layer('鸟影', mask=spray(shade, 7, rng, solid=.95)), ALL, SHADE, edge=HARD)
fill(st.layer('鸟深', mask=spray(deep, 9, rng, solid=.9) * white.mask), ALL, DEEP, edge=HARD)
fill(st.layer('翅影', mask=spray(wing_sh, 3, rng, solid=.8) * white.mask), ALL, DEEP, edge=HARD)
fill(st.layer('飞羽'), S(tips.mask & (body | tail).mask), BLACK, edge=HARD)
fill(st.layer('飞羽亮', mask=spray(S(tips.mask & (body | tail).mask & ~shifted(tips, -8, 9)), 2, rng, solid=.8)), ALL, (.34, .35, .42), edge=HARD)
fill(st.layer('兜座'), seat, SEAT, edge=HARD)
fill(st.layer('兜座影', mask=spray(S(seat.mask & shifted(seat, -10, 8) & (xx < 440)), 5, rng, solid=.9) * seat.mask), ALL, SEAT_SH, edge=HARD)
fill(st.layer('兜'), pouch, POUCH, edge=HARD)
fill(st.layer('兜影', mask=spray(S(pouch.mask & shifted(pouch, -14, 14)), 6, rng, solid=.92) * pouch.mask), ALL, POUCH_SH, edge=HARD)
fill(st.layer('嘴'), bill, BILL, edge=HARD)
fill(st.layer('嘴钩'), hook, (.92, .52, .24), edge=HARD)
fill(st.layer('眼皮'), eyeskin, (.97, .80, .72), edge=HARD)
fill(st.layer('眼'), eye, BLACK, edge=HARD)
fill(st.layer('近板'), pedal_n, FRAME, edge=HARD)
fill(st.layer('近腿'), leg_n | foot_n, LEG, edge=HARD)
fill(st.layer('近腿影', mask=spray(S((leg_n | foot_n).mask & shifted(leg_n | foot_n, -4, 3)), 2, rng, solid=.85)), ALL, LEG_SH, edge=HARD)
# 近桩：背光面朝我们，一阶暗、右沿一线亮
fill(st.layer('近桩影', mode='multiply', mask=spray(pshadow & (yy > 520), 6, rng, solid=.9)), ALL, SHADOW, edge=HARD)
fill(st.layer('近桩'), npost, (.44, .45, .54), edge=HARD)
fill(st.layer('近桩亮', mask=spray(S(npost.mask & ~shifted(npost, -9, 4)), 2, rng, solid=.9) * npost.mask), ALL, (.93, .92, .86), edge=HARD)
fill(st.layer('近桩红'), S(npost.mask & (yy > 462) & (yy < 496)), (.58, .24, .25), edge=HARD)
fill(st.layer('近桩红亮'), S(npost.mask & ~shifted(npost, -9, 4) & (yy > 462) & (yy < 496)), (.88, .42, .30), edge=HARD)

SIG = [[(9, -10), (4, -12), (0, -7), (1, -2), (5, 0), (9, -2)], [(13, -13), (13, 0)], [(22, -6), (18, -7), (16, -3), (18, 0), (22, -2), (22, -7), (22, 0)],
       [(26, -7), (26, -2), (28, 0), (31, -2), (31, -7), (31, 0)], [(40, -6), (36, -7), (34, -3), (36, 0), (40, -2), (40, -13), (40, 0)],
       [(44, -4), (49, -4), (48, -7), (45, -7), (43, -3), (45, 0), (49, -1)]]
sig = np.zeros((H, W), bool)
for k, L_ in enumerate(SIG):
    pts = [(22 + 1.3 * x, 582 + 1.3 * y) for x, y in L_]
    sig |= ln(pts, 1.3, 400 + k).mask
    for x, y in pts: sig |= blob(H, W, x, y, 1.3, 1.3, seed=1).mask
fill(st.layer('签名', opacity=.8), S(sig), (.36, .36, .40), edge=HARD)
fill(st.layer('纸', mode='multiply'), ALL, paper(H, W), edge=HARD)
look(st, OUT)
print('saved', OUT)
