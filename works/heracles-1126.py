"""《赫拉克勒斯十二试炼》 2026.11.26 · Claude
nerolette 在一个古希腊雕塑展里看到赫拉克勒斯的十二试炼，让我（Claude）讲给 nerolette 听。我照着神话写了十四段，
一关画一页，全画成 nerolette 在展柜里看到的那种黑绘陶瓶：陶土底，黑剪影，刻线，偶尔点一点紫红和白。
这份是开头那页。共用的瓶子底子在 heracles_vase.py，这页用的样条和蛇在 heracles_kit.py，
赫拉克勒斯长大以后每页长一样的那个人在 heracles_figure.py（这页他还是婴儿，用不上）。

00 · 开头：摇篮里掐蛇的婴儿赫拉克勒斯。

认得出的三件事（带数）：
婴儿赫拉克勒斯
  1. 头大：头高约 84px，坐着从床面到头顶约 260px，站起来全身约 4 个头（头 = 身长 1/4）；脸是侧面朝左，咧嘴笑。
  2. 胖：肚子是一个竖的椭圆（宽:高 ≈ 1:1.4），四肢短粗，手腕、膝盖有一道肉褶；拳头比他的头小一半，攥得紧紧的。
  3. 两条胳膊张成一个大"V"：上臂几乎水平往两边伸，小臂往上折，两个拳头各攥一条蛇脖子，蛇头从拳头上面钻出来张嘴。
两条蛇
  1. 身子粗细 ≈ 婴儿小臂，长约 10 个蛇头；头是两片张开的楔形颚（张开约 35°），一条紫红叉舌，白眼。
  2. 身子从拳头底下扭出去：左边那条打两个弯往下垂、尾巴尖勾着指向逃走的弟弟；右边那条甩出一个大圈一直伸到画带右边沿，再盘回地上。
  3. 背上一道刻线，一路的横刻纹（鳞），间隔错开；尾巴越收越细，最后 1/4 急收成尖。
弟弟伊菲克勒斯
  1. 跟哥哥一样大头（头 ≈ 身长 1/4），但身子趴着，四肢着地往左爬，屁股比肩高一点（身子斜约 6°）。
  2. 一只胳膊伸得老长往左上够妈妈的手，另一只撑地。
  3. 头朝妈妈，嘴张着（哭）。
妈妈阿尔克墨涅
  1. 白的脸、胳膊、脚，衬着黑的长袍（袍子到脚面），长发黑、一道紫红发带，头发垂到背中间。
  2. 冲进来：身子往前斜约 12°，后脚只踮着脚尖，袍子下摆往后甩；高约 480（头约 1/8）。
  3. 后手举过头顶张开五指（吓的），前手往下伸向弟弟，两只手差一点就碰上。
构图：B 稿。妈妈在左（亮带里），弟弟往左爬向她，摇篮偏右，右边那条蛇甩到画带边上——一条从左上到右边的链：妈妈的手 → 弟弟的手 → 婴儿的拳头 → 蛇。
"""
import os, sys
os.chdir(os.path.dirname(os.path.abspath(__file__)))
from heracles_vase import *
from heracles_kit import spline, tube, snake

OUT = sys.argv[1] if len(sys.argv) > 1 else '00-opening.png'
st, rng = new_page(seed=1000)
meander(st, rng); ground_band(st, rng)
Z = lambda: np.zeros((H, W), bool)
G_ = GROUND

# ================= 床（摇篮）=================
BED_T = 518
mattress = poly([(566, BED_T + 4), (572, BED_T - 2), (985, BED_T - 2), (992, BED_T + 4), (990, BED_T + 30), (566, BED_T + 30)])
rail = poly([(556, BED_T + 28), (1000, BED_T + 28), (996, BED_T + 50), (560, BED_T + 50)])
def turned(x, y0, y1):
    ys = np.linspace(y0, y1, 7); rr = [12, 6.5, 12.5, 7, 8, 7.5, 12]
    return limb([(x + (2 if i % 2 else 0), y, r) for i, (y, r) in enumerate(zip(ys, rr))])
legs = turned(592, BED_T + 46, G_ + 2) | turned(963, BED_T + 46, G_ + 2)
# 床头（右端）：一根柱子顶一个卷涡
post = limb([(986, BED_T + 40, 10), (988, 470, 9), (984, 452, 12)])
volute = ellipse(972, 446, 19, 14) & ~ellipse(970, 448, 8, 6)
pillow = ellipse(945, BED_T - 12, 34, 17, ang=-8)
bed = merge(mattress | rail | legs | post | volute | pillow, smooth_px=.8)
glaze(st, '床', bed, rng)
added(st, '床·褥子', mattress & ~pillow, RED, rng)
bed_lines = [[(570, BED_T + 28), (990, BED_T + 28)]]
for k in range(13):                                   # 褥子上的格纹（间距不匀一点）
    x = 588 + k * 31 + (k % 3) * 4
    bed_lines.append([(x, BED_T + 2), (x - 6, BED_T + 26)])
bed_lines.append([(580, BED_T + 12), (980, BED_T + 13)])
for y in (BED_T + 36, BED_T + 42):
    bed_lines.append([(566, y), (992, y)])
for x in (592, 963):                                  # 车出来的腿：一圈圈的刻线
    for y in (BED_T + 66, BED_T + 92, BED_T + 118, BED_T + 150):
        bed_lines.append([(x - 13, y), (x + 13, y)])
for k in range(3):
    bed_lines.append([(918 + k * 18, BED_T - 26), (914 + k * 18, BED_T + 2)])   # 枕头的条纹
incise(st, '床·刻线', bed_lines, within=bed, width=1.7)
added(st, '枕头·红', pillow & (np.abs(((xx - 900) % 18) - 9) < 4), RED, rng)

# ================= 婴儿赫拉克勒斯 =================
hd = np.array([757., 306.])
head = ellipse(*hd, 41, 43)
nose = ellipse(714, 312, 8, 7)
cheek = ellipse(728, 326, 17, 15)
neck = limb([(762, 340, 18), (768, 360, 22)])
belly = ellipse(772, 420, 50, 70, ang=-5)
sh_l, sh_r = np.array([726., 362.]), np.array([816., 360.])
el_l, el_r = np.array([674., 376.]), np.array([868., 374.])
fi_l, fi_r = np.array([640., 318.]), np.array([898., 312.])
arm_l = limb([(*sh_l, 19), (*((sh_l + el_l) / 2), 17), (*el_l, 14), (*((el_l + fi_l) / 2 + [-3, 0]), 15), (*fi_l, 12)])
arm_r = limb([(*sh_r, 19), (*((sh_r + el_r) / 2), 17), (*el_r, 14), (*((el_r + fi_r) / 2 + [3, 0]), 15), (*fi_r, 12)])
fist_l = ellipse(*fi_l, 21, 19, ang=-30); fist_r = ellipse(*fi_r, 21, 19, ang=30)
hip = np.array([772., 478.])
# 前腿跪着：大腿往左下到膝，小腿往后平放在褥子上
leg1 = limb([(752, 478, 32), (722, 500, 22), (712, 505, 17)]) | limb([(712, 505, 16), (742, 510, 15), (790, 512, 10)]) | ellipse(800, 512, 15, 8)
# 后腿坐着：膝盖往右上翘，脚平放
leg2 = limb([(800, 480, 30), (846, 458, 20), (852, 456, 16)]) | limb([(852, 456, 16), (858, 482, 15), (862, 506, 10)]) | ellipse(874, 510, 18, 8)
baby = merge(head | nose | cheek | neck | belly | arm_l | arm_r | fist_l | fist_r | leg1 | leg2, smooth_px=1.4)

# ================= 两条蛇（先画，拳头盖在蛇脖子上）=================
def dirv(a): a = np.deg2rad(a); return np.array([np.cos(a), np.sin(a)])
dL = dirv(-168); dR = dirv(-28)
hL = fi_l + dL * 44; hR = fi_r + dR * 44
snL = snake([tuple(fi_l + dL * 28), tuple(fi_l), tuple(fi_l + [4, 32]), (614, 392), (568, 412), (530, 384), (498, 404),
             (492, 452), (522, 484), (546, 516), (534, 546), (514, 550)], hL, dL, r=16, gape=38, seed=3)
snR = snake([tuple(fi_r + dR * 28), tuple(fi_r), tuple(fi_r + [2, 32]), (948, 372), (1004, 352), (1040, 290), (1086, 226),
             (1138, 222), (1158, 286), (1118, 352), (1088, 420), (1114, 490), (1148, 560), (1128, 628), (1080, 664), (1046, 650), (1052, 626)],
            hR, dR, r=17, gape=42, seed=5)
for nm, s in (('蛇左', snL), ('蛇右', snR)):
    glaze(st, nm, s['glaze'], rng)
    incise(st, nm + '·刻线', s['lines'], within=s['glaze'] & ~baby, width=1.6)
    added(st, nm + '·眼', s['eye'], WHITE, rng)
    incise(st, nm + '·舌', s['tongue'], width=3.0, color=RED)

glaze(st, '婴儿', baby, rng)
# 婴儿的刻线
bl = []
bl.append([(764, 268), (750, 272), (740, 278)])                           # 发际（前额）
bl.append([(760, 266), (782, 274), (795, 292), (797, 316), (788, 338)])               # 发际（后脑）
curls = []                                                                            # 卷发：一粒粒小圈（刻成小 c）
for (cx, cy) in ((749, 279), (763, 277), (777, 284), (788, 297), (792, 312), (773, 298), (785, 326), (758, 291), (766, 309), (779, 312)):
    a = np.linspace(.3, 5.6, 7); curls.append([(cx + 3.6 * np.cos(t), cy + 3.6 * np.sin(t)) for t in a])
face = [[(726, 302), (734, 298), (742, 301)], [(729, 305), (738, 304)],             # 眼（上下两笔，不封口）
        [(723, 288), (734, 284), (743, 286)],                                        # 眉
        [(712, 324), (722, 334), (735, 332), (741, 326)],                           # 咧嘴笑
        [(744, 336), (748, 328)]]                                                    # 酒窝
bl.append([(768, 306), (762, 312), (764, 322), (770, 324)])                           # 耳
bl.append([(734, 382), (752, 392), (772, 388)])                                       # 胸
bl.append([(770, 386), (792, 392), (810, 382)])
bl.append([(770, 432), (774, 438), (778, 432)])                                       # 肚脐
bl.append([(730, 468), (772, 476), (812, 464)])                                       # 肚子下沿
for c, a in ((fi_l, -30), (fi_r, 30)):                                                  # 拳头：指节 + 一圈轮廓
    v = dirv(a); n = np.array([-v[1], v[0]])
    for k in (-1, 0, 1):
        p = c + n * k * 9
        bl.append([tuple(p - v * 2), tuple(p + v * 10)])
bl.append([(654, 340), (668, 336)]); bl.append([(886, 334), (874, 330)])               # 手腕肉褶
bl.append([(700, 498), (712, 512), (724, 498)])                                       # 膝
bl.append([(842, 448), (854, 462), (866, 450)])
bl.append([(790, 498), (796, 520)]); bl.append([(864, 496), (872, 516)])               # 脚踝
incise(st, '婴儿·刻线', bl, within=baby, width=1.7)
incise(st, '婴儿·脸', face, within=baby, width=1.9)
incise(st, '婴儿·卷发', curls, within=baby, width=1.5)
# 拳头压在蛇身上的那截：沿拳头一圈刻开
ring = Z()
for c in (fi_l, fi_r):
    ring |= ellipse(*c, 22, 20) & ~ellipse(*c, 20.3, 18.3) & (yy > c[1] - 4)
fill(st.layer('拳头·分开·线'), Shape(ring & (snL['glaze'] | snR['glaze'])), INCISE, edge=HARD)

# ================= 弟弟伊菲克勒斯 =================
th = np.array([452., 546.])
t_head = ellipse(*th, 33, 34, ang=-10)
t_nose = ellipse(420, 552, 7, 6)
t_neck = limb([(452, 570, 16), (460, 590, 20)])
t_body = limb([(462, 592, 26), (488, 616, 30), (512, 640, 30), (522, 652, 26)])                          # 身子斜着往左上抬
t_arm1 = limb([(452, 598, 15), (418, 590, 12), (394, 568, 10)]) | ellipse(386, 560, 12, 10, ang=-40)    # 伸向妈妈
t_arm2 = limb([(474, 606, 15), (470, 648, 12), (462, 686, 10)]) | ellipse(452, 692, 14, 8)              # 撑地
t_leg = limb([(516, 650, 28), (506, 676, 19), (500, 692, 14)]) | limb([(500, 692, 13), (540, 694, 11), (574, 688, 9)])
t_leg2 = limb([(530, 646, 22), (540, 672, 16), (536, 692, 12)])
twin = merge(t_head | t_nose | t_neck | t_body | t_arm1 | t_arm2 | t_leg | t_leg2, smooth_px=1.3)
glaze(st, '弟弟', twin, rng)
tl = []
tl.append([(452, 512), (436, 518), (424, 532)]); tl.append([(452, 512), (472, 522), (482, 540), (478, 562)])
tl.append([(428, 540), (435, 536), (442, 541), (434, 543), (428, 540)])
tl.append([(420, 562), (428, 568), (434, 562), (426, 558)])                            # 张嘴哭
tl.append([(430, 528), (444, 532)])                                                    # 眉（往上挑）
tl.append([(462, 546), (457, 553), (462, 560)])                                       # 耳
tl.append([(404, 574), (412, 566)])                                                    # 手腕
tl.append([(440, 588), (456, 592), (468, 604)])                                       # 胳膊跟身子分开
tl.append([(470, 612), (478, 640), (474, 664)])                                       # 撑地的胳膊跟身子分开
tl.append([(494, 616), (510, 630)])                                                    # 背
incise(st, '弟弟·刻线', tl, within=twin, width=1.6)
# 弟弟的小腿压在自己另一条腿上：刻开
incise(st, '弟弟·腿缝', [[(526, 660), (530, 676), (530, 692)], [(494, 670), (506, 680), (520, 676)]], within=twin, width=1.6)

# ================= 妈妈阿尔克墨涅 =================
mh = np.array([302., 256.])
m_head = ellipse(*mh, 29, 32, ang=12)
m_nose = poly([(318, 236), (338, 258), (324, 264)])
m_chin = ellipse(320, 280, 11, 9)
m_hair = (ellipse(*mh, 30, 33, ang=12) & (xx < mh[0] - 2 + .35 * (yy - mh[1]))) | ellipse(298, 236, 26, 14)
m_hair_back = limb([(280, 262, 17), (262, 300, 17), (248, 344, 14), (240, 380, 9)])
m_neck = limb([(306, 282, 11), (300, 308, 13)])
msh_f, msh_b = np.array([316., 324.]), np.array([264., 316.])
m_torso = limb([(298, 312, 17), (300, 352, 31), (276, 410, 20), (254, 446, 28)])
m_should = ellipse(*msh_f, 16, 15) | ellipse(*msh_b, 16, 15)
# 后手：举过头顶，五指张开
m_arm_b = limb([(*msh_b, 14), (240, 276, 11), (228, 248, 9), (226, 214, 8), (230, 196, 7)])
palm_b = ellipse(232, 186, 12, 10, ang=-75)
fing_b = Z()
for a, Lf in ((-155, 16), (-122, 22), (-97, 25), (-74, 22), (-50, 17)):
    v = dirv(a); fing_b |= limb([(232, 184, 3.8), (*(np.array([232, 184]) + v * (10 + Lf)), 2.8)])
# 前手：往前往下伸向弟弟
m_arm_f = limb([(*msh_f, 14), (338, 356, 11), (348, 392, 9), (354, 432, 8), (356, 452, 7)])
palm_f = ellipse(358, 460, 9, 12, ang=-15)
fing_f = Z()
for a, Lf in ((58, 16), (75, 19), (90, 20), (106, 17)):
    v = dirv(a); fing_f |= limb([(359, 463, 3.2), (*(np.array([359, 463]) + v * (6 + Lf)), 2.5)])
fing_f |= limb([(353, 458, 3.2), (343, 474, 2.6)])
# 长袍：腰到脚面，前膝顶出来，下摆往后甩
skirt = poly([(240, 416), (284, 418), (300, 470), (324, 560), (346, 640), (356, 690), (300, 694), (250, 688), (205, 694),
              (150, 690), (122, 684), (146, 640), (186, 560), (214, 488)])
overfold = poly([(266, 318), (318, 326), (318, 372), (304, 420), (300, 456), (282, 462), (266, 452), (248, 466), (226, 470), (236, 420), (250, 366)])
foot_f = limb([(330, 692, 7), (368, 694, 5)]) | ellipse(344, 690, 13, 7)
foot_b = limb([(130, 690, 5), (112, 676, 6), (106, 668, 5)])
mother = merge(m_head | m_nose | m_chin | m_hair | m_hair_back | m_neck | m_torso | m_should | m_arm_b | palm_b | fing_b |
               m_arm_f | palm_f | fing_f | skirt | overfold | foot_f | foot_b, smooth_px=1.0)
LEAN = .11
def shear(m):
    return map_coordinates(np.asarray(m, float), [yy, xx - LEAN * (G_ - yy)], order=1) > .5
def shear_pts(pp):
    return [(x + LEAN * (G_ - y), y) for x, y in pp]
mother = shear(mother)
glaze(st, '妈妈', mother, rng)
m_skin = ((m_head | m_nose | m_chin) & ~m_hair) | m_neck & ~m_hair_back | m_arm_b | palm_b | fing_b | m_arm_f | palm_f | fing_f | foot_f | foot_b
m_skin = shear(m_skin) & mother
m_skin &= ~(shear(overfold) & ~shear(m_arm_f | m_arm_b))
# 袍子下摆一道紫红的宽边，上衣的折边也是紫红
hem = shear(skirt) & (yy > 646) & (yy < 668)
m_red = (shear(overfold) & ~m_skin) | hem
added(st, '妈妈·红', m_red, RED, rng)
added(st, '妈妈·白', m_skin, WHITE, rng)
# 发带：紫红一道
band = shear(limb([(276, 234, 4), (312, 226, 4)]) & m_hair)
added(st, '妈妈·发带', band, RED, rng)
ml = []
ml.append([(313, 252), (319, 249), (325, 252), (319, 254), (313, 252)])
ml.append([(312, 244), (323, 242)])
ml.append([(326, 270), (332, 270)])
incise(st, '妈妈·眼口', [shear_pts(p) for p in ml], within=m_skin, width=1.3, color=GLAZE)
mk = []
for k in range(5):                                                                    # 袍子的竖褶，跟着步子往后斜
    x0 = 248 + k * 10; mk.append([(x0, 470), (x0 - 18 - k * 4, 560), (x0 - 40 - k * 9, 644)])
mk.append([(292, 480), (316, 568), (336, 644)])                                       # 前膝的那条
for x0 in (182, 214, 246, 278, 312):                                                  # 红边上的刻纹
    mk.append([(x0, 650), (x0 + 8, 664)])
mk.append([(150, 646), (348, 646)]); mk.append([(140, 670), (352, 670)])
mk.append([(228, 464), (248, 460), (266, 448), (284, 458), (300, 452)])                 # 折边下沿
for k in range(4):
    mk.append([(264 + k * 13, 336), (250 + k * 12, 452)])
mk.append([(282, 266), (270, 304), (258, 342), (248, 374)])                           # 头发的一道道
mk.append([(290, 270), (280, 308), (268, 344)])
incise(st, '妈妈·刻线', [shear_pts(p) for p in mk], within=mother & ~m_skin, width=1.6)

# ================= 名字、签名 =================
label(st, 'ΑΛΚΜΕΝΕ', 392, 196, size=17)
label(st, 'ΗΕΡΑΚΛΕΣ', 704, 156, size=17)
sign(st, 786, 676)
finish(st, OUT)
