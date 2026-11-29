# -*- coding: utf-8 -*-
"""
三线合一 · 动态演示口播 统一渲染器 v1
A线(通用引擎/色板/判据) + B线(D/M/S疏密/画中画/插屏/质感) + Loomy(框架层常驻/纵向擦除)
2026-11-27  20秒样片验证版
"""
import json, math, subprocess, sys, os, random
from PIL import Image, ImageDraw, ImageFont, ImageFilter

W, H, FPS = 1080, 1920, 30
SRC   = r"C:\Users\%USERNAME%\Desktop\成片_口播精剪_149秒_音画同步.mp4"
OUT   = r"C:\Users\%USERNAME%\Desktop\样片_三线合一_v1_20秒.mp4"
T0, T1 = 0.0, 20.0
FF    = r"C:\Users\%USERNAME%\.local\bin\ffmpeg.exe"
FONT  = r"C:\Windows\Fonts\msyhbd.ttc"

BG0=(9,10,14); BG1=(18,21,28); CARD=(22,26,34)
TEXT=(244,246,250); DIM=(122,134,152)
RED=(255,36,66); RED_DEEP=(150,18,38)
BLUE=(67,125,227); BLUE_DEEP=(40,74,138)
GREEN=(47,163,126)
CARD_LINE=(28,36,50)

def Ft(sz):
    return ImageFont.truetype(FONT, sz)

F_HERO=Ft(116); F_HERO2=Ft(104); F_SUB2=Ft(76)
F_NUM=Ft(210); F_UNIT=Ft(64)
F_LIST=Ft(46); F_LIST_S=Ft(30)
F_SUB=Ft(52); F_BADGE=Ft(26); F_CARD_T=Ft(44); F_CARD_B=Ft(31)

# ---------- 分镜表（疏密由 lv 决定：D=满 M=中 S=空）----------
SHOTS = [
 dict(t0=0.37, t1=2.53, lv="D", kind="hero",  a="改一个东西", b="", sub="你有没有让AI改一个东西", dbar=0),
 dict(t0=2.53, t1=4.53, lv="D", kind="hero2", a="十几版", b="还不对", sub="他改了十几版还不对的情况", dbar=13),
 dict(t0=4.53, t1=6.51, lv="D", kind="num",   a="3-4", b="小时", a2="白折腾", sub="三四个小时白折腾", dbar=4),
 dict(t0=6.51, t1=9.85, lv="M", kind="list",  a="翻记录", items=["你让它改最多的","那个东西","现在还在不在"], sub="你现在能翻记录的话可以翻一下", dbar=0),
 dict(t0=9.85, t1=11.97,lv="D", kind="hero2", a="改得最多", b="那一个", sub="你让AI改的最多的一个东西", dbar=16),
 dict(t0=11.97,t1=17.13,lv="M", kind="inset", a="昨天那条口播", b="我让它修", sub="就像我拿我自己来举例", dbar=0),
 dict(t0=17.13,t1=19.11,lv="M", kind="inset", a="昨天发的那条", b="就是它", sub="就是我昨天发的那个视频", dbar=0),
 dict(t0=19.11,t1=20.00,lv="S", kind="hero",  a="它说改对了", b="", sub="", dbar=0),
]
for i,s in enumerate(SHOTS):
    if i+1 < len(SHOTS):
        s["t1"] = SHOTS[i+1]["t0"]
SHOTS[-1]["t1"] = T1

# ---------- 素材 ----------
def glow(sz, col, peak=30):
    im = Image.new("L", (sz, sz), 0)
    d = ImageDraw.Draw(im)
    n = 46
    for i in range(n, 0, -1):
        r = sz/2 * i/n
        d.ellipse([sz/2-r, sz/2-r, sz/2+r, sz/2+r], fill=int(peak*(1-i/n)**2))
    im = im.filter(ImageFilter.GaussianBlur(sz//14))
    lay = Image.new("RGBA", (sz, sz), col+(0,))
    lay.putalpha(im)
    return lay

print("生成光晕缓存...")
GLOW = glow(1500, BLUE, 34)
GLOW_R = glow(1100, RED, 22)

_rng = random.Random(20261127)
def noise_tile():
    im = Image.new("RGBA", (W, H), (0,0,0,0))
    px = im.load()
    for _ in range(9000):
        x = _rng.randrange(W); y = _rng.randrange(H)
        v = _rng.randrange(120, 200)
        px[x, y] = (v, v, v, _rng.randrange(6, 16))
    return im
NOISE = [noise_tile() for _ in range(4)]

def bg(t, shot_i):
    im = Image.new("RGBA", (W, H), BG0+(255,))
    # 蓝光晕锁左上（配合内容偏心，形成左上→右下对角线）
    gx = int(380 + 110*math.sin(t*0.42))
    gy = int(620 + 80*math.cos(t*0.33))
    im.alpha_composite(GLOW, (gx-750, gy-750))
    if SHOTS[shot_i]["lv"] == "D":
        im.alpha_composite(GLOW_R, (int(300+50*math.sin(t*1.1))-550, 1120-550))
    # 缓动暗角
    im.alpha_composite(NOISE[int(t*4) % 4])
    return im

def ease(p):
    p = max(0.0, min(1.0, p))
    return 1 - (1-p)**3

def text_w(d, s, f):
    return d.textlength(s, font=f)

# ---------- 组件 ----------
def comp_hero(im, d, t, shot, p, big=True):
    """关键词大字：左对齐（锁左上，给右下人让出对角线）"""
    a = shot["a"]
    f = F_HERO if big else F_HERO2
    e = ease(p)
    y = 560 - 26*e
    tw = text_w(d, a, f)
    x = 96
    n = len(a)
    acc = 0.0
    for i, ch in enumerate(a):
        cp = ease((p - i*0.05) / 0.5)
        if cp <= 0:
            continue
        cw = text_w(d, ch, f)
        yy = y + (1-cp)*40
        d.text((x+acc, yy), ch, font=f, fill=TEXT+(int(255*cp),))
        acc += cw
    lw = tw * ease((p-0.18)/0.45)
    d.line([(x, y+150), (x+lw, y+150)], fill=BLUE+(255,), width=6)
    # 左侧竖标，压住对角线起点
    d.line([(72, y-30), (72, y+150)], fill=BLUE+(160,), width=4)
    return im

def comp_hero2(im, d, t, shot, p):
    """双色对比：左对齐，主词白 / 次词红"""
    a, b = shot["a"], shot["b"]
    fa, fb = F_HERO2, F_SUB2
    e = ease(p)
    x = 96
    d.text((x, 500 - 24*e), a, font=fa, fill=TEXT+(int(255*ease(p/0.45)),))
    p2 = ease((p-0.28)/0.5)
    if p2 > 0:
        d.text((x, 670 - 18*e), b, font=fb, fill=RED+(int(255*p2),))
    wa = text_w(d, a, fa)
    lw = max(wa, 320) * ease(p/0.5)
    d.line([(x, 476), (x+lw, 476)], fill=BLUE+(255,), width=6)
    d.line([(72, 446), (72, 700)], fill=BLUE+(160,), width=4)
    return im

def comp_num(im, d, t, shot, p):
    """数字滚动：左对齐"""
    a, b, a2 = shot["a"], shot["b"], shot["a2"]
    e = ease(p)
    val = 4 * ease((p-0.05)/0.5)
    s = "3-%d" % int(round(val)) if val < 3.6 else "3-4"
    if val < 0.4: s = "0"
    tw = text_w(d, s, F_NUM)
    x = 96
    y = 470 - 30*e
    d.text((x, y), s, font=F_NUM, fill=BLUE+(255,))
    d.text((x+tw+14, y+120), b, font=F_UNIT, fill=TEXT+(int(255*ease((p-0.3)/0.4)),))
    p2 = ease((p-0.42)/0.45)
    if p2 > 0:
        d.text((x, 720 + (1-p2)*30), a2, font=F_SUB2, fill=RED+(int(255*p2),))
    d.line([(x, y-26), (x + 520*e, y-26)], fill=BLUE+(255,), width=6)
    d.line([(72, y-40), (72, 800)], fill=BLUE+(160,), width=4)
    return im

def comp_list(im, d, t, shot, p):
    """清单逐行上浮：左对齐，行距大（疏档）"""
    items = shot["items"]
    d.text((96, 430), shot["a"], font=F_LIST_S, fill=BLUE+(255,))
    y0 = 520
    for i, it in enumerate(items):
        cp = ease((p - 0.12 - i*0.14)/0.5)
        if cp <= 0: continue
        y = y0 + i*170 + (1-cp)*34
        d.text((96, y), "%02d" % (i+1), font=F_LIST_S, fill=DIM+(int(255*cp),))
        d.text((176, y-8), it, font=F_LIST, fill=TEXT+(int(255*cp),))
        d.line([(96, y+86), (96 + 700*ease((p-0.2-i*0.14)/0.5), y+86)], fill=CARD_LINE+(255,), width=2)
    d.line([(72, 400), (72, 900)], fill=BLUE+(160,), width=4)
    return im

def comp_inset(im, d, t, shot, p):
    """旧画面插屏卡（B线长处：数据表驱动，卡内只写素材元信息，不重复字幕）"""
    e = ease(p/0.5)
    bx0, by0, bx1, by1 = 96, 400, 812, 830
    yy = by0 + (1-e)*26
    sc = 0.94 + 0.06*e
    cw, chh = (bx1-bx0), (by1-by0)
    card = Image.new("RGBA", (cw, chh), (0,0,0,0))
    cd = ImageDraw.Draw(card)
    a255 = int(246*e)
    cd.rounded_rectangle([0,0,cw-1,chh-1], radius=22, fill=CARD+(a255,), outline=BLUE_DEEP+(a255,), width=3)
    # 左：缩略图位（虚线框，标明"这里要换真帧"）
    tx0, ty0, tx1, ty1 = 24, 24, 244, 244
    cd.rounded_rectangle([tx0,ty0,tx1,ty1], radius=14, fill=(30,36,48,a255), outline=CARD_LINE+(a255,), width=2)
    for k in range(4):
        cd.line([(tx0+28, ty0+48+k*40), (tx1-28, ty0+48+k*40)], fill=(58,68,86,a255), width=6)
    cd.text((tx0+28, ty1-40), "旧视频帧", font=F_BADGE, fill=DIM+(a255,))
    # 右：标题 + 元信息
    cd.text((278, 30), shot["a"], font=F_CARD_T, fill=TEXT+(a255,))
    cd.text((278, 94), shot["b"], font=F_CARD_B, fill=BLUE+(a255,))
    cd.line([(278, 146), (cw-30, 146)], fill=CARD_LINE+(a255,), width=2)
    cd.text((278, 172), "来源：昨天的成片·真人出镜", font=F_CARD_B, fill=DIM+(a255,))
    cd.text((278, 216), "换素材 → 改素材表一行", font=F_CARD_B, fill=DIM+(a255,))
    # 底部演示位提示（补满卡内空白，但不重复口播）
    cd.rounded_rectangle([24, chh-56, cw-24, chh-20], radius=10, outline=(52,64,84,a255), width=2)
    cd.text((42, chh-50), "演示位：这条视频的旧画面将插在这里", font=F_BADGE, fill=(96,110,132,a255))
    if sc != 1.0:
        card = card.resize((int(cw*sc), int(chh*sc)), Image.LANCZOS)
        ox = bx0 + (cw - card.width)//2
        oy = int(yy) + (chh - card.height)//2
    else:
        ox, oy = bx0, int(yy)
    im.alpha_composite(card, (ox, oy))
    return im

COMPS = {"hero": lambda im,d,t,s,p: comp_hero(im,d,t,s,p,True),
         "hero2": comp_hero2, "num": comp_num, "list": comp_list, "inset": comp_inset}

# ---------- 框架层（常驻，Loomy）----------
def frame_layer(im, t, shot):
    d = ImageDraw.Draw(im)
    # 顶部踩坑胶囊
    label = {"D":"高密度 · 一句一换", "M":"中密度", "S":"留白"}[shot["lv"]]
    lb = 4 + 3 + 4 + len(label)
    tw = text_w(d, label, F_BADGE)
    pw = tw + 90
    d.rounded_rectangle([58, 96, 58+pw, 96+58], radius=29, fill=(16,22,34,235), outline=BLUE_DEEP+(200,), width=2)
    d.ellipse([76, 116, 90, 130], fill=BLUE+(255,))
    d.text((104, 112), label, font=F_BADGE, fill=TEXT+(235,))
    # 密度条：把 D/M/S 画成看得见的疏密（D=4格 M=2格 S=1格）
    lit = {"D":4, "M":2, "S":1}[shot["lv"]]
    for i in range(4):
        x0 = 58 + i*44
        col = BLUE if i < lit else (44,52,66)
        d.rounded_rectangle([x0, 186, x0+32, 206], radius=6, fill=col+(230,))
    # D 档加横向细导引线（只走左侧，不压右下人）
    if shot["lv"] == "D":
        for k in range(4):
            yy = 300 + k*26
            ln = 420 - k*70
            d.line([(96, yy), (96 + ln, yy)], fill=(34,44,60,200), width=2)
        # 版本计数条：改到第几版还在错（信息可视化，不是装饰）
        n = shot.get("dbar", 0)
        if n:
            for i in range(16):
                xx = 96 + i*48
                on = i < n
                col = RED if on else (34,40,52)
                d.rounded_rectangle([xx, 880, xx+36, 936], radius=6, fill=col+(225,))
            d.text((96, 952), "改到第 %d 版" % n, font=F_BADGE, fill=DIM+(230,))
            # 一条从左上向右下延伸的细线，把视线递给右下的人
            d.line([(96, 1002), (96 + 300, 1012)], fill=(40,52,70,160), width=2)
    # 右下角标
    tag = "小牟·本地AI实测"
    tw2 = text_w(d, tag, F_BADGE)
    d.text((W-58-tw2, 1100), tag, font=F_BADGE, fill=DIM+(190,))
    # 底部字幕条（自绘覆盖烧录坏字幕）
    sub = shot["sub"]
    if sub:
        n = len(sub)
        size = 52 if n <= 14 else 46
        f = Ft(size)
        tw3 = text_w(d, sub, f)
        bx0 = max(40, (W-tw3)/2 - 34); bx1 = min(W-40, (W+tw3)/2 + 34)
        d.rounded_rectangle([bx0, 1742, bx1, 1838], radius=16, fill=(6,8,12,225))
        d.text(((W-tw3)/2, 1752), sub, font=f, fill=TEXT+(255,), stroke_width=4, stroke_fill=(0,0,0))
    # 蓝色进度线
    pgs = (t - T0)/(T1 - T0)
    d.line([(0, H-8), (W*pgs, H-8)], fill=BLUE+(255,), width=8)
    return im

def render_main(t, idx):
    shot = SHOTS[idx]
    im = bg(t, idx)
    d = ImageDraw.Draw(im)
    p = (t - shot["t0"]) / max(0.001, shot["t1"]-shot["t0"])
    COMPS[shot["kind"]](im, d, t, shot, p)
    im = frame_layer(im, t, shot)
    return im

def shot_index(t):
    i = 0
    for k, s in enumerate(SHOTS):
        if t >= s["t0"] - 1e-6:
            i = k
    return i

WIPE = 0.30
def render_frame(t):
    i = shot_index(t)
    cur = render_main(t, i)
    if i > 0:
        el = t - SHOTS[i]["t0"]
        if 0 <= el < WIPE:
            prev = render_main(SHOTS[i]["t0"] - 0.02, i-1)
            k = ease(el/WIPE)
            # 纵向擦除：竖直线从左扫到右
            edge = int(W * k)
            band = max(0, edge - 46)
            out = prev.copy()
            if edge > 0:
                out.paste(cur.crop((0, 0, edge, H)), (0, 0))
            if 0 <= band < W:
                dd = ImageDraw.Draw(out)
                dd.line([(edge, 0), (edge, H)], fill=BLUE+(120,), width=10)
            return out.convert("RGB")
    return cur.convert("RGB")

def main():
    n = int((T1-T0)*FPS)
    print("frames", n)
    cmd = [FF, "-y", "-v", "error",
           "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
           "-ss", str(T0), "-i", SRC,
           "-filter_complex",
           "[1:v]crop=680:960:200:330,scale=333:495,setsar=1,"
           "drawbox=x=0:y=0:w=iw:h=ih:color=0x437DE3@0.95:t=6[pip];"
           "[0:v][pip]overlay=700:1190[v]",
           "-map", "[v]", "-map", "1:a:0",
           "-t", str(T1-T0), "-r", str(FPS), "-c:v", "libx264", "-preset", "medium", "-crf", "20",
           "-c:a", "aac", "-b:a", "192k", OUT]
    p = subprocess.Popen(cmd, stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
    for i in range(n):
        p.stdin.write(render_frame(T0 + i/FPS).tobytes())
    p.stdin.close()
    err = p.stderr.read().decode("utf-8", "ignore")
    rc = p.wait()
    if rc:
        print("FFMPEG_FAIL", err[-3000:]); sys.exit(rc)
    print("OK", OUT, os.path.getsize(OUT), "bytes")

if __name__ == "__main__":
    main()
