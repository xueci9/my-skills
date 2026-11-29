# -*- coding: utf-8 -*-
"""
奶白演示板样片渲染器 v1 —— RS-2026-1127-02 样片（16.5s）
规范卡 v2：全屏奶白演示板 + 真人右下角画中画小窗（红描边+直播中胶囊）
真源：桌面样片组形态 + 成片0-16s字幕实测节奏
"""
from PIL import Image, ImageDraw, ImageFont, ImageFilter
import numpy as np, os

# ---------- 规范卡 v2 参数 ----------
W, H, FPS = 1080, 1920, 30
CREAM   = (255, 249, 242)   # 奶白底
CREAM2  = (255, 239, 230)   # 底部微暖
RED     = (232, 40, 30)     # #E8281E
INK     = (31, 35, 40)      # 炭黑
GREY    = (74, 80, 84)      # 说明灰
LGREY   = (154, 158, 162)   # 引导行浅灰
BORDER  = (240, 228, 214)   # 卡片暖边框
FUNC_BLUE = (91, 159, 227)  # 内容功能色（剪辑轨道）
WHITE   = (255, 255, 255)
BOLD = "C:/Windows/Fonts/SourceHanSansCNBold.ttf"
REG  = "C:/Windows/Fonts/SourceHanSansCNRegular.ttf"
f_cap    = ImageFont.truetype(BOLD, 44)
f_guide  = ImageFont.truetype(REG, 52)
f_title  = ImageFont.truetype(BOLD, 128)
f_title2 = ImageFont.truetype(BOLD, 92)
f_card   = ImageFont.truetype(BOLD, 52)
f_small  = ImageFont.truetype(BOLD, 46)
f_sub    = ImageFont.truetype(BOLD, 54)
f_live   = ImageFont.truetype(REG, 26)
f_count  = ImageFont.truetype(REG, 44)

FRAMES_DIR = r"C:\Users\%USERNAME%\Documents\Loomy Workspace\渲染样片_1127\frames"
OUT_DIR    = r"C:\Users\%USERNAME%\Documents\Loomy Workspace\渲染样片_1127"
N_FRAMES   = 495
DUR = N_FRAMES / FPS

def ease(p):  # cubic-bezier(0.4,0,0.2,1) 近似
    if p <= 0: return 0.0
    if p >= 1: return 1.0
    return p*p*(3-2*p)
def seg(t, a, b):  # 返回 [0,1] 进度
    return ease((t - a) / (b - a)) if b > a else (1.0 if t >= a else 0.0)

def rgba_draw(base):  # 返回可叠 alpha 的层
    return Image.new("RGBA", (W, H), (0,0,0,0))

def text_w(font, s):
    tmp = Image.new("RGBA", (10,10)); d = ImageDraw.Draw(tmp)
    return d.textlength(s, font=font)

def paste_alpha(img, layer, pos):
    img.paste(layer, pos, layer)

# ---------- 预渲染：场景底图（渐变+噪点+常驻暗纹） ----------
rng = np.random.default_rng(1127)
noise = (rng.normal(0, 6, (H, W, 1))).repeat(3, axis=2)
grad = np.linspace(0, 1, H).reshape(H,1,1)
base_arr = np.zeros((H, W, 3), dtype=np.float64)
for c in range(3):
    base_arr[:,:,c] = CREAM[c] + (CREAM2[c]-CREAM[c]) * grad[:,:,0]
base_arr = np.clip(base_arr + noise, 0, 255).astype(np.uint8)
BASE = Image.fromarray(base_arr).convert("RGBA")

def big_mark(ch, size, alpha, pos, rot=0):
    f = ImageFont.truetype(BOLD, size)
    tmp = Image.new("RGBA", (size*2, size*2), (0,0,0,0))
    d = ImageDraw.Draw(tmp)
    d.text((size*0.5, size*0.2), ch, font=f, fill=INK+(alpha,))
    if rot: tmp = tmp.rotate(rot, resample=Image.BICUBIC)
    return tmp.crop(tmp.getbbox()), pos

# 问号暗纹（场景01）
q_img, q_pos = big_mark("?", 760, 14, None)
qx, qy = 300, 1080

# ---------- 预渲染：常驻元素层 ----------
def rounded(draw, box, r, fill=None, outline=None, width=1):
    draw.rounded_rectangle(box, radius=r, fill=fill, outline=outline, width=width)

# 「真实踩坑」胶囊
def make_pill(text, font, fg, bg, pad=(34,18), r=None):
    tw = text_w(font, text); th = font.size
    w = int(tw + pad[0]*2); h = int(th + pad[1]*2)
    img = Image.new("RGBA", (w, h), (0,0,0,0)); d = ImageDraw.Draw(img)
    rounded(d, (0,0,w-1,h-1), r or h//2, fill=bg)
    d.text((pad[0], pad[1]-font.size*0.12), text, font=font, fill=fg)
    return img
pill_zhen = make_pill("真实踩坑", f_cap, WHITE, RED+(255,))
PILL_POS = (72, 170)

# 「直播中」胶囊
pill_live = make_pill("直播中", f_live, WHITE, RED+(255,), pad=(16,8))

# 字幕层预渲染（白字黑描边 + 红强调）
SUBS = [  # (t0, t1, [(text, is_red)])
    (0.00, 1.60, [("你有没有让 AI ",0),("改一个东西",1)]),
    (1.60, 3.20, [("他改了 ",0),("十几版",1),(" 还不对",0)]),
    (3.20, 5.00, [("三四个小时 ",0),("白折腾",1)]),
    (5.00, 6.80, [("你现在能 ",0),("翻记录",1),(" 的话",0)]),
    (6.80, 8.80, [("可以去 ",0),("翻一下",1),(" 你要AI",0)]),
    (8.80, 10.50, [("改的 ",0),("最多的",1),(" 一个东西",0)]),
    (10.50, 11.60, [("就像我拿我自己 ",0),("来举例",1)]),
    (11.60, 13.00, [("我昨天让AI",0)]),
    (13.00, 14.20, [("让他修一个 ",0),("口播",1)]),
    (14.20, 16.50, [("就是我 ",0),("昨天发的",1),(" 那个视频",0)]),
]
sub_layers = []
for t0, t1, parts in SUBS:
    img = rgba_draw(None); d = ImageDraw.Draw(img)
    total = sum(text_w(f_sub, s) for s, _ in parts)
    x = (W - total) / 2
    for s, isr in parts:
        d.text((x, 1720), s, font=f_sub, fill=(RED if isr else WHITE)+(255,),
               stroke_width=6, stroke_fill=(20,22,26,255))
        x += text_w(f_sub, s)
    sub_layers.append((t0, t1, img))

# ---------- 预渲染：场景元素 ----------
# 场景01
g1 = rgba_draw(None); d = ImageDraw.Draw(g1)
d.text(((W-text_w(f_guide,"你有没有让 AI"))/2, 600), "你有没有让 AI", font=f_guide, fill=LGREY+(235,))
t1 = rgba_draw(None); d = ImageDraw.Draw(t1)
w1 = ("改一个", INK); w2 = ("东西", RED)
tw = text_w(f_title, w1[0]) + text_w(f_title, w2[0])
x = (W-tw)/2
d.text((x, 700), w1[0], font=f_title, fill=w1[1]+(255,)); x += text_w(f_title, w1[0])
d.text((x, 700), w2[0], font=f_title, fill=w2[1]+(255,))
x0, x1 = (W-tw)/2, x + text_w(f_title, w2[0])
uln = rgba_draw(None); du = ImageDraw.Draw(uln)
rounded(du, (x0-10, 0, x1+10, 22), 11, fill=RED+(255,))  # 层内画顶部，paste 时落到 y=880；红色=样16v2 实测

# 场景02：v01-v05 卡
cards = []
for label in ["v01","v02","v03","v04","v05"]:
    img = rgba_draw(None); d = ImageDraw.Draw(img)
    cw, ch = 210, 130
    d.rounded_rectangle((6,8,cw+6,ch+8), radius=18, fill=(120,110,100,40))  # 阴影
    rounded(d, (0,0,cw,ch), 18, fill=WHITE+(255,), outline=BORDER+(255,), width=2)
    d.text(((cw-text_w(f_card,label))/2, (ch-f_card.size*1.25)/2), label, font=f_card, fill=INK+(255,))
    cards.append(img)
CARD_POS = [(100,620),(334,620),(568,620),(802,620),(100,782)]  # 2行
# 已改05版 + 进度条
cnt_layer = rgba_draw(None); d = ImageDraw.Draw(cnt_layer)
d.text((110, 1195), "已改 05 版", font=f_count, fill=GREY+(255,))
pb_layer = rgba_draw(None); d = ImageDraw.Draw(pb_layer)
rounded(d, (110, 1268, 540, 1286), 9, fill=(226,216,202,255))
g2 = rgba_draw(None); d = ImageDraw.Draw(g2)
d.text(((W-text_w(f_guide,"翻一下版本记录"))/2, 490), "翻一下版本记录", font=f_guide, fill=LGREY+(235,))

# 场景03：引导行+标题+三轨卡+缩略卡
g3 = rgba_draw(None); d = ImageDraw.Draw(g3)
d.text(((W-text_w(f_guide,"拿我自己举例"))/2, 430), "拿我自己举例", font=f_guide, fill=LGREY+(235,))
t3 = rgba_draw(None); d = ImageDraw.Draw(t3)
w1 = ("让 AI 修", INK); w2 = ("一个口播", RED)
tw = text_w(f_title2, w1[0]) + text_w(f_title2, w2[0])
x = (W-tw)/2
d.text((x, 520), w1[0], font=f_title2, fill=w1[1]+(255,)); x += text_w(f_title2, w1[0])
d.text((x, 520), w2[0], font=f_title2, fill=w2[1]+(255,))
tracks = ["字幕轨","音频轨","视频轨"]
track_layers, track_tag = [], []
for i, name in enumerate(tracks):
    img = rgba_draw(None); d = ImageDraw.Draw(img)
    d.rounded_rectangle((6,8,880+6,120+8), radius=18, fill=(120,110,100,40))
    rounded(d, (0,0,880,120), 18, fill=WHITE+(255,), outline=BORDER+(255,), width=2)
    d.text((44, 34), name, font=f_small, fill=INK+(255,))
    track_layers.append(img); track_tag.append((98, 700+i*150))
blk_layer = rgba_draw(None); d = ImageDraw.Draw(blk_layer)  # 单个蓝块
rounded(d, (0,0,80,44), 10, fill=FUNC_BLUE+(255,))
# 缩略卡
thumb_src = Image.open(os.path.join(FRAMES_DIR, "f00361.jpg"))  # 12s 帧
thumb = thumb_src.resize((240, 320), Image.LANCZOS).convert("RGBA")
mask = Image.new("L", (240,320), 0)
ImageDraw.Draw(mask).rounded_rectangle((0,0,239,319), radius=18, fill=255)
tk = rgba_draw(None); d = ImageDraw.Draw(tk)
tk.paste(thumb, (6,8), mask.filter(ImageFilter.GaussianBlur(2)))  # 阴影
tk.paste(thumb, (0,0), mask)
d.ellipse((80,120,160,200), fill=WHITE+(235,))
d.polygon((118,140,118,180,150,160), fill=INK+(255,))
d.text((36, 262), "02:29", font=f_count, fill=WHITE+(255,), stroke_width=4, stroke_fill=(20,22,26,220))
thumb_x, thumb_y = 130, 1180
tag_layer = rgba_draw(None); d = ImageDraw.Draw(tag_layer)
f_tag = ImageFont.truetype(REG, 36)
d.text((410, 1238), "昨天发的那个视频", font=f_tag, fill=GREY+(255,))
d.text((410, 1300), "02:29", font=f_tag, fill=LGREY+(255,))

# ---------- 真人小窗 ----------
def get_pip(frame_idx):
    src = Image.open(os.path.join(FRAMES_DIR, f"f{frame_idx+1:05d}.jpg"))
    crop = src.crop((160, 120, 1040, 1293)).resize((330, 440), Image.LANCZOS).convert("RGBA")
    layer = rgba_draw(None); d = ImageDraw.Draw(layer)
    d.rounded_rectangle((705,1183,1047,1641), radius=26, fill=(150,60,50,90))  # 描边外阴影
    mask = Image.new("L", (330,440), 0)
    ImageDraw.Draw(mask).rounded_rectangle((0,0,329,439), radius=24, fill=255)
    layer.paste(crop, (714,1192), mask)
    d.rounded_rectangle((710,1188,1042,1636), radius=24, outline=RED+(255,), width=4)
    return layer

# ---------- 合成 ----------
EASE_T = 0.0
out_frames = os.path.join(OUT_DIR, "render")
os.makedirs(out_frames, exist_ok=True)
for idx in range(N_FRAMES):
    t = idx / FPS
    img = BASE.copy()

    # 场景01（0-5.22 擦除前）
    if t < 5.22:
        pg = seg(t, 0.2, 0.7); pti = seg(t, 0.35, 0.95); pul = seg(t, 0.8, 1.4)
        if pg > 0:
            gl = g1.copy()
            gl.putalpha(gl.getchannel("A").point(lambda a: int(a*pg)))
            paste_alpha(img, gl, (0, int(20*(1-pg))))
        if pti > 0:
            tl = t1.copy()
            tl.putalpha(tl.getchannel("A").point(lambda a: int(a*pti)))
            paste_alpha(img, tl, (0, int(30*(1-pti))))
        if pul > 0:
            ull = uln.copy()
            ull.putalpha(ull.getchannel("A").point(lambda a: int(a*pul)))
            ull = ull.crop((0,0,int(ull.width*pul), ull.height))
            paste_alpha(img, ull, (0, 880))
        paste_alpha(img, q_img, (qx, qy))

    # 场景02（5.22-10.72）
    if 5.0 <= t < 10.72:
        pg = seg(t, 5.5, 5.9)
        if pg > 0:
            gl = g2.copy(); gl.putalpha(gl.getchannel("A").point(lambda a: int(a*pg)))
            paste_alpha(img, gl, (0, int(20*(1-pg))))
        for i, (cl, (cx, cy)) in enumerate(zip(cards, CARD_POS)):
            pa = seg(t, 5.7+i*0.45, 6.05+i*0.45)
            if pa > 0:
                l = cl.copy(); l.putalpha(l.getchannel("A").point(lambda a: int(a*pa)))
                paste_alpha(img, l, (cx, cy+int(24*(1-pa))))
        pc = seg(t, 8.2, 8.6)
        if pc > 0:
            l = cnt_layer.copy(); l.putalpha(l.getchannel("A").point(lambda a: int(a*pc)))
            paste_alpha(img, l, (0, int(16*(1-pc))))
        pbp = seg(t, 8.6, 10.0)
        if pbp > 0:
            paste_alpha(img, pb_layer, (0,0))
            fill = rgba_draw(None); df = ImageDraw.Draw(fill)
            fw = int(430 * (5/16) * pbp)
            rounded(df, (110, 1268, 110+fw, 1286), 9, fill=RED+(255,))
            paste_alpha(img, fill, (0,0))

    # 场景03（10.72-16.5）
    if t >= 10.5:
        pg = seg(t, 11.0, 11.4); pti = seg(t, 11.1, 11.7)
        if pg > 0:
            gl = g3.copy(); gl.putalpha(gl.getchannel("A").point(lambda a: int(a*pg)))
            paste_alpha(img, gl, (0, int(20*(1-pg))))
        if pti > 0:
            tl = t3.copy(); tl.putalpha(tl.getchannel("A").point(lambda a: int(a*pti)))
            paste_alpha(img, tl, (0, int(30*(1-pti))))
        for i, (tl, (tx, ty)) in enumerate(zip(track_layers, track_tag)):
            pa = seg(t, 11.8+i*0.4, 12.15+i*0.4)
            if pa > 0:
                l = tl.copy(); l.putalpha(l.getchannel("A").point(lambda a: int(a*pa)))
                paste_alpha(img, l, (tx, ty+int(24*(1-pa))))
        for i in range(18):  # 3轨×6块
            tr, bi = divmod(i, 6)
            pa = seg(t, 12.0+tr*0.4+bi*0.15, 12.14+tr*0.4+bi*0.15)
            if pa > 0:
                l = blk_layer.copy(); l.putalpha(l.getchannel("A").point(lambda a: int(a*pa)))
                paste_alpha(img, l, (track_tag[tr][0]+330+bi*94, track_tag[tr][1]+38))
        ptb = seg(t, 13.6, 14.0)
        if ptb > 0:
            paste_alpha(img, tk, (thumb_x, thumb_y+int(24*(1-ptb))))
        ptg = seg(t, 14.0, 14.4)
        if ptg > 0:
            l = tag_layer.copy(); l.putalpha(l.getchannel("A").point(lambda a: int(a*ptg)))
            paste_alpha(img, l, (0, int(16*(1-ptg))))

    # 遮罩擦除转场（5.0-5.45 / 10.5-10.95）
    for (ta, tb) in [(5.0,5.45),(10.5,10.95)]:
        p = (t-ta)/(tb-ta)
        if 0 <= p <= 1:
            wipe = rgba_draw(None); dw = ImageDraw.Draw(wipe)
            if p <= 0.5:
                dw.rectangle((0,0,W*p*2,H), fill=CREAM+(255,))
            else:
                dw.rectangle((W*(2*p-1),0,W,H), fill=CREAM+(255,))
            paste_alpha(img, wipe, (0,0))

    # 真人小窗（0.15-0.45 淡入）
    pp = seg(t, 0.15, 0.45)
    if pp > 0:
        pip = get_pip(idx)
        pip.putalpha(pip.getchannel("A").point(lambda a: int(a*pp)))
        paste_alpha(img, pip, (0, int(30*(1-pp))))
        if pp >= 1:
            paste_alpha(img, pill_live, (920, 1206))

    # 「真实踩坑」胶囊（0.1-0.4 淡入）
    pc2 = seg(t, 0.1, 0.4)
    if pc2 > 0:
        l = pill_zhen.copy(); l.putalpha(l.getchannel("A").point(lambda a: int(a*pc2)))
        paste_alpha(img, l, PILL_POS)

    # 字幕（0.2-0.5 淡入 + 分条切换）
    ps = seg(t, 0.2, 0.5)
    for t0, t1_, sl in sub_layers:
        if t0 <= t < t1_:
            l = sl.copy()
            a_mul = ps if t0 < 0.5 else 1.0
            l.putalpha(l.getchannel("A").point(lambda a: int(a*a_mul)))
            paste_alpha(img, l, (0,0))
            break

    img.convert("RGB").save(os.path.join(out_frames, f"r{idx:05d}.jpg"), quality=92)
    if idx % 100 == 0:
        print(f"frame {idx}/{N_FRAMES}")

print("render done:", out_frames)
