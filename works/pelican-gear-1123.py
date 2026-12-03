# 《起落架》 2026.11.23 · Claude
# 起因：nerolette 看我（Claude）画的《复检》，问小短腿怎么省力，"扇扇翅膀？（扇翅膀要自行车干嘛…）"。下文：骑到堤尽头，翅膀一张，飞起来了。
#     鹈鹕贴着水面滑翔吃地面效应，不拍翅膀能滑很远。车还挂在肚子底下，成了带踏板的起落架。
# 从哪儿看：站在堤上往海里看，眼睛比鸟高一点；海平线在鸟头顶上面一点，鸟整个衬在海上。
# 这张在说什么：第三天，它发现自己会飞。车没扔。
# 光：上午，太阳在右上框外，比早晨高。翅面朝天，是全画最亮的；远的那只翅退一阶；影子落在左下的水上，离它很近——飞得低。
# 明暗：海占大半张，中间调，越近越深；最亮是近翅的翅面，最深是飞羽和轮胎。最鲜还是喉囊，回声是小旗。
# 视线：喉囊 → 沿近翅滑到左下翅尖 → 水上的影 → 一串越来越小的水圈领回左边远处的堤头。
# 认得出：翼展很长（身子的两倍半）、翅尖和后缘是黑的；嘴半个身子长挂一只兜；脖子缩着。
import os, sys, re, numpy as np
os.chdir(os.path.dirname(os.path.abspath(__file__)))
KB = os.environ.get('KBRUSH_ENGINE_DIR', './kbrush-cloud')  # set to where the kbrush engine lives (not included)
sys.path[:0] = [KB, KB + '/paint']
import kbrush as K
K.set_seed(1124)
from shapes import Shape
from blocks import blob, lasso, line, look, smooth, spray, paper
from layers import Stack, fill, HARD
from scipy.ndimage import gaussian_filter, map_coordinates, binary_dilation

ROUGH = os.environ.get('ROUGH') == '1'
OUT = os.environ.get('OUT', 'rough.png' if ROUGH else 'final.png')
H, W = 600, 900
yy, xx = np.mgrid[0:H, 0:W].astype(float)
ALL = Shape(np.ones((H, W), bool))
rng = np.random.default_rng(1124)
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

HORIZON = 150
SKY = [(.55, .70, .82), (.74, .83, .87), (.90, .92, .88)]
SEA = [(.56, .72, .76), (.44, .63, .70), (.34, .54, .64), (.27, .46, .58)]
LIT, SHADE, DEEP = (1.0, .985, .93), (.74, .79, .87), (.56, .63, .76)
POUCH, POUCH_SH, BILL = (.98, .74, .22), (.87, .57, .22), (.97, .82, .66)
LEG, LEG_SH = (.95, .62, .40), (.78, .48, .40)
BLACK, FRAME = (.13, .13, .16), (.14, .20, .24)
SEAT, SEAT_SH = (.82, .68, .48), (.62, .50, .41)
FLAG = (.95, .50, .22)

# ---------- 鸟和车：原样从《复检》搬过来（同一只鸟、同一辆车），整体挪到海上
GROUND = 456
src = open('pelican-trike-1123.py', encoding='utf-8').read()     # 《复检》的脚本，要和这份放在同一个文件夹里
exec(src[src.index('# ---------- 车（朝右）'):src.index('# ---------- 近处一根桩')])
DX, DY = 96, -112
def T(m): return S(shifted(m, DX, DY))
bike, spokes = shifted(bike, DX, DY), shifted(spokes, DX, DY)
seat, pole, flag, pedal_n, pedal_f = map(T, (seat, pole, flag, pedal_n, pedal_f))
white = T(body | head | neck | crest | tail)
bill, pouch, hook, eye, eyeskin, leg_n, foot_n, leg_f, foot_f = map(T, (bill, pouch, hook, eye, eyeskin, leg_n, foot_n, leg_f, foot_f))
headm = T(head | neck)

# 翅：近的那只朝我们、往左下伸，大；远的那只往右上伸，小、退一阶。翅尖和后缘黑。
wing_n = L([(560, 170), (470, 188), (380, 220), (280, 266), (180, 320), (112, 356), (128, 376), (192, 364), (292, 322), (392, 280), (480, 250), (544, 228)], 2, jag=.5, seed=201)
wing_n_blk = S(L([(242, 288), (180, 320), (112, 356), (128, 376), (192, 364), (252, 340)], 1, jag=.5, seed=202).mask
               | L([(192, 364), (292, 322), (392, 280), (474, 252), (468, 240), (388, 266), (290, 306), (244, 328)], 1, jag=.5, seed=205).mask)
wing_f = L([(520, 158), (610, 112), (720, 66), (800, 40), (812, 52), (760, 84), (670, 124), (590, 160), (548, 178)], 2, jag=.5, seed=203)
wing_f_blk = L([(800, 40), (812, 52), (760, 84), (670, 124), (590, 160), (584, 150), (664, 112), (730, 84), (742, 58)], 1, jag=.5, seed=204)
fingers = np.zeros((H, W), bool)
for k, (ex, ey) in enumerate(((96, 352), (92, 366), (100, 380), (116, 390))):
    fingers |= ln([(140, 356), (ex, ey)], lambda t: 9 - 5 * t, 210 + k).mask
for k, (ex, ey) in enumerate(((816, 32), (826, 42), (824, 54))):
    fingers |= ln([(796, 48), (ex, ey)], lambda t: 6 - 3 * t, 220 + k).mask
bird_all = white.mask | bill.mask | pouch.mask | leg_n.mask | foot_n.mask | wing_n.mask | wing_f.mask | fingers
sil = (bird_all | binary_dilation(bike, iterations=3) | seat.mask | flag.mask).astype(float)

st = Stack(K.Paper(H, W, seed=3), ground='#8fb0c8')
# ---------- 天：窄窄一条
fill(st.layer('天0'), ALL, SKY[0], edge=HARD)
for i, y0 in enumerate((52, 108)):
    reg = yy > y0 + (xx - W / 2) * (-.02) + wav(10 + i, 3, 90)[None, :]
    fill(st.layer(f'天{i+1}', mask=spray(reg, 12 + 5 * i, rng, solid=.97)), ALL, SKY[i + 1], edge=HARD)
# ---------- 海：四阶，越近越深；阶线不平行，近处的更斜一点
fill(st.layer('海0'), S(yy > HORIZON), SEA[0], edge=HARD)
for i, (y0, sp) in enumerate(((196, 8), (292, 16), (470, 30))):
    reg = yy > y0 + (xx - W / 2) * (.006 + .01 * i) + wav(30 + i, 3 + 3 * i, 60 + 30 * i)[None, :]
    fill(st.layer(f'海{i+1}', mask=spray(reg, sp, rng, solid=.96, holes=.03 * i)), ALL, SEA[i + 1], edge=HARD)
r3 = np.random.default_rng(9)
# 碎光：右边，从海平线一路下来，越近越长越疏
gold = np.zeros((H, W), bool)
for k in range(90):
    d = r3.random() ** 1.4; y = HORIZON + 3 + d * 300; x = 900 - r3.random() ** 1.5 * (90 + 300 * d); l_ = 5 + 46 * d * r3.random()
    gold |= ln([(x, y), (x + l_, y)], 1.1 + 2.6 * d, seed=500 + k).mask
fill(st.layer('碎光', mask=spray(gold, 1.2, rng, solid=.95)), ALL, (1.0, .99, .90), edge=HARD)
# 暗的横波：近处几道长的，远处短
wave = np.zeros((H, W), bool)
for k in range(46):
    d = r3.random() ** .8; y = HORIZON + 30 + d * 420; x = r3.uniform(-40, W); l_ = 14 + 110 * d * r3.uniform(.4, 1)
    wave |= ln([(x, y), (x + l_ * .5, y - 1.5 * d), (x + l_, y + .5)], lambda t, d=d: (1 + 3 * d) * (1 - abs(2 * t - 1) ** 2), seed=700 + k).mask
fill(st.layer('横波', opacity=.55, mask=spray(wave, 1.2, rng, solid=.9)), ALL, (.22, .40, .52), edge=HARD)
# ---------- 堤头：左边远处，它是从那儿下来的
fill(st.layer('堤'), L([(-10, 139), (150, 141), (214, 143), (222, 150), (212, 156), (-10, 156)], 1, jag=.5, seed=40), (.90, .88, .82), edge=HARD)
fill(st.layer('堤影'), S((yy > 150) & (yy < 158) & (xx < 218)), (.50, .56, .62), edge=HARD)
for k, x in enumerate((204, 128, 70)):
    p = ln([(x, 141), (x, 131 + k)], 3 - .4 * k, 41 + k)
    fill(st.layer(f'桩{k}'), p, (.86, .85, .82), edge=HARD); fill(st.layer(f'桩红{k}'), S(p.mask & (yy < 135 + k)), (.80, .36, .28), edge=HARD)
# ---------- 水上的影：整只压扁、往左下落，离得近
sy, y_sh, x_sh = .22, 468, 70
shadow = map_coordinates(sil, [208 + (yy - y_sh) / sy, xx + x_sh + (yy - y_sh) * .6], order=1, cval=0) > .5
fill(st.layer('水影', mode='multiply', mask=spray(shadow, 5, rng, solid=.9, holes=.05)), ALL, (.60, .70, .80), edge=HARD)
# 后轮点过水的一串圈：越远越小，领回堤头
for k, (cx, cy, r) in enumerate(((330, 424, 30), (262, 372, 19), (224, 318, 12), (206, 272, 7), (200, 236, 4))):
    d = np.hypot((xx - cx), (yy - cy) / .28)
    ring = (d < r) & (d > r - max(1.6, r * .14))
    fill(st.layer(f'圈{k}', opacity=.9, mask=spray(ring & (yy < cy + 2 + r), 1, rng, solid=.9)), ALL, (.86, .93, .93), edge=HARD)

# ---------- 画上去：远翅 → 旗 → 车和远腿 → 身子 → 近翅
fill(st.layer('远翅', mask=spray(wing_f, 1.6, rng, solid=.98, dens=.5)), ALL, SHADE, edge=HARD)
fill(st.layer('远翅亮', mask=spray(S(wing_f.mask & ~shifted(wing_f, -4, 9)), 3, rng, solid=.85) * wing_f.mask), ALL, LIT, edge=HARD)
fill(st.layer('远翅黑'), S((wing_f_blk.mask & wing_f.mask) | (fingers & (xx > 600))), BLACK, edge=HARD)
fill(st.layer('旗杆'), pole, FRAME, edge=HARD)
fill(st.layer('旗'), flag, FLAG, edge=HARD)
fill(st.layer('远板'), pedal_f, FRAME, edge=HARD)
fill(st.layer('远腿'), leg_f | foot_f, LEG_SH, edge=HARD)
fill(st.layer('车'), S(bike), FRAME, edge=HARD)
fill(st.layer('辐条亮', opacity=.55), S(spokes & (xx > 730)), (.86, .88, .84), edge=HARD)
shade = S(white.mask & shifted(white, -13, 16)); deep = S(white.mask & shifted(white, -40, 46) & (yy > 212))
fill(st.layer('鸟白', mask=spray(white, 1.6, rng, solid=.99, dens=.5)), ALL, LIT, edge=HARD)
fill(st.layer('鸟影', mask=spray(shade, 7, rng, solid=.95)), ALL, SHADE, edge=HARD)
fill(st.layer('鸟深', mask=spray(deep, 9, rng, solid=.9) * white.mask), ALL, DEEP, edge=HARD)
fill(st.layer('兜座'), seat, SEAT, edge=HARD)
fill(st.layer('兜座影', mask=spray(S(seat.mask & shifted(seat, -10, 8) & (xx < 536)), 5, rng, solid=.9) * seat.mask), ALL, SEAT_SH, edge=HARD)
fill(st.layer('兜'), pouch, POUCH, edge=HARD)
fill(st.layer('兜影', mask=spray(S(pouch.mask & shifted(pouch, -14, 14)), 6, rng, solid=.92) * pouch.mask), ALL, POUCH_SH, edge=HARD)
fill(st.layer('嘴'), bill, BILL, edge=HARD)
fill(st.layer('嘴钩'), hook, (.92, .52, .24), edge=HARD)
fill(st.layer('眼皮'), eyeskin, (.97, .80, .72), edge=HARD)
fill(st.layer('眼'), eye, BLACK, edge=HARD)
fill(st.layer('近板'), pedal_n, FRAME, edge=HARD)
fill(st.layer('近腿'), leg_n | foot_n, LEG, edge=HARD)
# 近翅：盖在身子侧面上。翅面朝天最亮；压在身上的那一沿落一道影
fill(st.layer('近翅投影', mode='multiply', mask=spray(S(shifted(wing_n, -6, 12) & white.mask & ~wing_n.mask), 3, rng, solid=.8)), ALL, (.72, .76, .88), edge=HARD)
fill(st.layer('近翅', mask=spray(wing_n, 1.6, rng, solid=.99, dens=.5)), ALL, LIT, edge=HARD)
fill(st.layer('近翅阶', mask=spray(S(wing_n.mask & shifted(wing_n, 10, -22)), 8, rng, solid=.9) * wing_n.mask), ALL, (.90, .91, .93), edge=HARD)
fill(st.layer('近翅黑'), S((wing_n_blk.mask & wing_n.mask) | (fingers & (xx < 300))), BLACK, edge=HARD)
fill(st.layer('近翅黑亮', mask=spray(S(wing_n_blk.mask & wing_n.mask & ~shifted(wing_n_blk, -6, 8)), 2, rng, solid=.75)), ALL, (.34, .36, .44), edge=HARD)

SIG = [[(9, -10), (4, -12), (0, -7), (1, -2), (5, 0), (9, -2)], [(13, -13), (13, 0)], [(22, -6), (18, -7), (16, -3), (18, 0), (22, -2), (22, -7), (22, 0)],
       [(26, -7), (26, -2), (28, 0), (31, -2), (31, -7), (31, 0)], [(40, -6), (36, -7), (34, -3), (36, 0), (40, -2), (40, -13), (40, 0)],
       [(44, -4), (49, -4), (48, -7), (45, -7), (43, -3), (45, 0), (49, -1)]]
sig = np.zeros((H, W), bool)
for k, L_ in enumerate(SIG):
    pts = [(812 + 1.3 * x, 582 + 1.3 * y) for x, y in L_]
    sig |= ln(pts, 1.3, 400 + k).mask
    for x, y in pts: sig |= blob(H, W, x, y, 1.3, 1.3, seed=1).mask
fill(st.layer('签名', opacity=.8), S(sig), (.86, .92, .92), edge=HARD)
fill(st.layer('纸', mode='multiply'), ALL, paper(H, W), edge=HARD)
look(st, OUT)
print('saved', OUT)
