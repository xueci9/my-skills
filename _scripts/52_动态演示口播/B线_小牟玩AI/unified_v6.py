# -*- coding: utf-8 -*-
"""
谋事者AI · v6 ｜ v5（对版海报+动态疏密）之上修"版面落点"
v5 实测已过动态判据（静止8% / 最长0.5s / 明显动46% / 均3.69），但抽帧发现
内容全压在 y430–1000，中段与下半是断崖式空白 —— 这不是"疏"，是"断"。
v6 只改版式坐标：主区下延到 y430–1200，留白统一压到底部（小窗+字幕承接），
结构带加粗撑满全宽。
色板/动效/字幕/音轨一律不动。
2026-11-28
"""
import math, subprocess, sys, os, random
from PIL import Image, ImageDraw, ImageFont, ImageFilter

W, H, FPS = 1080, 1920, 30
SRC = r"C:\Users\%USERNAME%\Desktop\成片_口播精剪_149秒_音画同步.mp4"
OUT = r"C:\Users\%USERNAME%\Desktop\样片_谋事者AI_v6_版面对齐_20秒.mp4"
T0, T1 = 0.0, 20.0
FF = r"C:\Users\%USERNAME%\.local\bin\ffmpeg.exe"
FONT = r"C:\Windows\Fonts\msyhbd.ttc"

BG    = (246, 239, 227)
CARD  = (252, 247, 238)
INK   = (30, 27, 23)
INK2  = (110, 96, 82)
RED   = (184, 78, 50)
RED_D = (146, 58, 36)
BLUE  = (94, 133, 168)
BLUE_D= (70, 104, 134)
LINE  = (222, 210, 192)

def Ft(sz):
    return ImageFont.truetype(FONT, sz)

F_H1 = Ft(132); F_H2 = Ft(112); F_N = Ft(210)
F_L  = Ft(94);  F_M  = Ft(58);  F_S = Ft(44)
F_SUB= Ft(48);  F_T  = Ft(26);  F_T2= Ft(30)

SHOTS = [
 dict(t0=0.37, t1=2.53,  lv="S", kind="hero",  a="改一个东西", tag="第 1 版", sub="你有没有让AI改一个东西"),
 dict(t0=2.53, t1=4.53,  lv="D", kind="wrong", a="还不对", tag="第 16 版", sub="他改了十几版还不对的情况"),
 dict(t0=4.53, t1=6.51,  lv="D", kind="num",   a="3-4", b="小时", a2="白折腾", tag="按小时算", sub="三四个小时白折腾"),
 dict(t0=6.51, t1=9.85,  lv="M", kind="stack", tag="翻记录，看这三处",
      items=["你让它改最多的","那个东西","现在还在不在"], sub="你现在能翻记录的话"),
 dict(t0=9.85, t1=11.97, lv="M", kind="pair",  a="改得最多", b="那一个", tag="我说的就是我", sub="你让AI改的最多的一个东西"),
 dict(t0=11.97,t1=17.13, lv="M", kind="card",  a="昨天那条口播", b="我让它修", tag="案例", sub="就像我拿我自己来举例"),
 dict(t0=17.13,t1=19.11, lv="M", kind="card",  a="昨天发的那条", b="就是它", tag="案例", sub="就是我昨天发的那个视频"),
 dict(t0=19.11,t1=20.00, lv="S", kind="hero2", a="它说改对了", a2="你信吗", tag="", sub=""),
]
for i, s in enumerate(SHOTS):
    if i + 1 < len(SHOTS):
        s["t1"] = SHOTS[i + 1]["t0"]
SHOTS[-1]["t1"] = T1

def soft_blob(cx, cy, rx, ry, col, peak):
    im = Image.new("L", (W, H), 0)
    ImageDraw.Draw(im).ellipse([cx - rx, cy - ry, cx + rx, cy + ry], fill=peak)
    im = im.filter(ImageFilter.GaussianBlur(180))
    lay = Image.new("RGBA", (W, H), col + (0,))
    lay.putalpha(im)
    return lay

HALO_A = soft_blob(300, 420, 760, 760, (255, 236, 208), 30)
HALO_B = soft_blob(980, 1720, 700, 700, (240, 216, 190), 22)

_v = Image.new("L", (W, H), 0)
ImageDraw.Draw(_v).ellipse([-260, -400, W + 260, H + 400], fill=255)
_v = _v.filter(ImageFilter.GaussianBlur(240))
VIGN = Image.new("RGBA", (W, H), (150, 130, 104, 0))
VIGN.putalpha(Image.eval(_v, lambda v: int((255 - v) * 0.09)))

_r = random.Random(1128)
def grain():
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0)); px = im.load()
    for _ in range(6000):
        x, y = _r.randrange(W), _r.randrange(H)
        v = _r.randrange(238, 250)
        px[x, y] = (v, v - 4, v - 10, _r.randrange(3, 7))
    return im
GRAIN = [grain() for _ in range(3)]

def bg(t):
    im = Image.new("RGBA", (W, H), BG + (255,))
    ax = int(10 * math.sin(t * 2 * math.pi / 6.0))
    ay = int(7 * math.sin(t * 2 * math.pi / 8.5 + 1.1))
    bx = int(-8 * math.sin(t * 2 * math.pi / 7.3))
    by = int(6 * math.sin(t * 2 * math.pi / 5.7 + 0.6))
    im.alpha_composite(HALO_A, (ax, ay))
    im.alpha_composite(HALO_B, (bx, by))
    im.alpha_composite(VIGN, (0, 0))
    im.alpha_composite(GRAIN[int(t * 3) % 3], (0, 0))
    return im

def eo(p):
    p = max(0.0, min(1.0, p)); return 1 - (1 - p) ** 3
def eb(p, c=1.70158):
    p = max(0.0, min(1.0, p)); return 1 + (c + 1) * (p - 1) ** 3 + c * (p - 1) ** 2
def tw(d, s, f):
    return d.textlength(s, font=f)

X0 = 84
XR = 996          # 右边界，结构带撑满用

# ---------- 镜头 ----------
def c_hero(im, d, shot, p, t):
    a = shot["a"]; f = F_H1
    y = 730 - 18 * eo(p)
    acc = 0.0
    for i, ch in enumerate(a):
        cp = eb((p - i * 0.04) / 0.42)
        if cp <= 0: continue
        cw = tw(d, ch, f)
        d.text((X0 + acc, y + (1 - cp) * 42), ch, font=f, fill=INK + (int(255 * min(1, cp)),))
        acc += cw
    total = tw(d, a, f)
    d.rectangle([X0, y + 180, X0 + int(total * eo((p - 0.14) / 0.46)), y + 188], fill=RED + (255,))
    if shot.get("tag"):
        d.text((X0, y - 80), shot["tag"], font=F_T, fill=INK2 + (int(255 * eo(p / 0.3)),))
    br = 0.55 + 0.45 * (0.5 + 0.5 * math.sin(t * 2 * math.pi / 1.6))
    d.ellipse([X0 + total + 18, y + 176, X0 + total + 30, y + 188], fill=RED + (int(210 * br),))
    return im

def c_hero2(im, d, shot, p, t):
    a = shot["a"]; f = F_H1
    e = eo(p)
    d.text((X0, 760 - 20 * e), a, font=f, fill=RED + (int(255 * eo(p / 0.34)),))
    if shot.get("a2"):
        p2 = eo((p - 0.30) / 0.40)
        if p2 > 0:
            d.text((X0 + 4, 950), shot["a2"], font=F_T2, fill=INK2 + (int(255 * p2),))
    br = 0.5 + 0.5 * (0.5 + 0.5 * math.sin(t * 2 * math.pi / 1.4))
    d.rectangle([X0, 1060, X0 + int(120 + 40 * br), 1062], fill=RED + (int(120 * eo(p)),))
    return im

def c_wrong(im, d, shot, p, t):
    d.text((X0, 500), shot["tag"], font=F_T, fill=INK2 + (int(255 * eo(p / 0.26)),))
    a = shot["a"]; f = F_H1
    cp = eo((p - 0.06) / 0.42)
    if cp > 0:
        d.text((X0, 556 + (1 - cp) * 24), a, font=f, fill=INK + (int(255 * min(1, cp)),))
    w = tw(d, a, f)
    d.rectangle([X0, 730, X0 + int(w * eo((p - 0.28) / 0.34)), 740], fill=RED + (255,))
    # 16 格：8 列撑满 X0–XR，格高 32，行距 76
    for i in range(16):
        tt = eo((p - 0.30 - i * 0.016) / 0.26)
        if tt <= 0: continue
        row, ci = i // 8, i % 8
        xx, yy = X0 + ci * 126, 880 + row * 76
        hh = int(16 * min(1, tt))
        if i < 13:
            col, al = RED, 245
        elif i == 13:
            br = 0.30 + 0.70 * (0.5 + 0.5 * math.sin(t * 2 * math.pi / 1.2))
            col, al = RED, int(245 * br)
        else:
            col, al = (232, 222, 206), 245
        d.rectangle([xx, yy - hh, xx + 34, yy + hh], fill=col + (int(al * min(1, tt)),))
    d.text((X0, 1080), "每次都说改好了", font=F_M, fill=RED + (int(255 * eo((p - 0.58) / 0.3)),))
    return im

def c_num(im, d, shot, p, t):
    d.text((X0, 500), shot["tag"], font=F_T, fill=INK2 + (int(255 * eo(p / 0.26)),))
    val = 4 * eo((p - 0.02) / 0.34)
    s = "3-%d" % int(round(val)) if val < 3.6 else "3-4"
    if val < 0.28: s = "0"
    d.text((X0, 556 - 14 * eo(p)), s, font=F_N, fill=RED + (255,))
    wn = tw(d, s, F_N)
    if eo((p - 0.22) / 0.34) > 0:
        d.text((X0 + wn + 12, 700), shot["b"], font=F_L, fill=INK + (int(255 * eo((p - 0.22) / 0.34)),))
    # 24 格撑满 X0–XR，格高 56
    step = (XR - X0 - 26) / 23.0
    for i in range(24):
        tt = eo((p - 0.26 - i * 0.008) / 0.24)
        if tt <= 0: continue
        xx, yy = X0 + i * step, 890
        col = RED if i < 8 else (232, 222, 206)
        d.rectangle([xx, yy - 28, xx + 26, yy + 28], fill=col + (int(245 * min(1, tt)),))
    d.text((X0, 990), "按小时算，就这么没了", font=F_T2, fill=INK2 + (int(255 * eo((p - 0.42) / 0.28)),))
    p2 = eb((p - 0.52) / 0.34)
    if p2 > 0:
        d.text((X0, 1050), shot["a2"], font=F_L, fill=RED + (int(255 * min(1, p2)),))
    return im

def c_stack(im, d, shot, p, t):
    d.text((X0, 500), shot["tag"], font=F_T, fill=INK2 + (int(255 * eo(p / 0.26)),))
    for i, it in enumerate(shot["items"]):
        cp = eo((p - 0.06 - i * 0.10) / 0.36)
        if cp <= 0: continue
        a255 = int(255 * min(1, cp))
        y = 580 + i * 190 + (1 - min(1, cp)) * 28
        d.text((X0, y), "0%d" % (i + 1), font=F_T2, fill=BLUE + (a255,))
        d.text((X0 + 66, y - 14), it, font=F_L, fill=INK + (a255,))
        d.rectangle([X0, y + 104, X0 + int((XR - X0) * eo((p - 0.12 - i * 0.10) / 0.40)), y + 106],
                    fill=LINE + (a255,))
    return im

def c_pair(im, d, shot, p, t):
    d.text((X0, 520), shot["tag"], font=F_T, fill=INK2 + (int(255 * eo(p / 0.26)),))
    e = eo(p)
    d.text((X0, 620 - 16 * e), shot["a"], font=F_H2, fill=INK + (int(255 * eo(p / 0.32)),))
    p2 = eb((p - 0.24) / 0.36)
    if p2 > 0:
        d.text((X0, 800), shot["b"], font=F_L, fill=RED + (int(255 * min(1, p2)),))
    w = tw(d, shot["a"], F_H2)
    d.rectangle([X0, 598, X0 + int(w * eo(p / 0.40)), 608], fill=RED + (255,))
    d.text((X0, 960), "我说的是我自己", font=F_T2, fill=INK2 + (int(255 * eo((p - 0.42) / 0.28)),))
    return im

def c_card(im, d, shot, p, t):
    d.text((X0, 500), shot["tag"], font=F_T, fill=INK2 + (int(255 * eo(p / 0.26)),))
    e = eo(p / 0.42)
    bx0, by0, bx1, by1 = X0, 560, XR, 1180
    cw, chh = bx1 - bx0, by1 - by0
    yy = by0 + (1 - e) * 26
    card = Image.new("RGBA", (cw, chh), (0, 0, 0, 0))
    cd = ImageDraw.Draw(card)
    a255 = int(253 * e)
    cd.rounded_rectangle([0, 0, cw - 1, chh - 1], radius=16, fill=CARD + (a255,),
                         outline=LINE + (a255,), width=2)
    cd.rectangle([36, 32, 236, 232], fill=(238, 231, 218, a255), outline=LINE + (a255,), width=2)
    for k in range(4):
        cd.line([(62, 82 + k * 40), (210, 82 + k * 40)], fill=(206, 196, 180, a255), width=5)
    cd.text((62, 196), "旧画面", font=F_T, fill=INK2 + (a255,))
    cd.text((272, 36), shot["a"], font=Ft(44), fill=INK + (a255,))
    cd.text((272, 98), shot["b"], font=F_T2, fill=RED + (a255,))
    cd.rectangle([272, 148, cw - 40, 151], fill=RED + (a255,))
    cd.text((272, 172), "来源 · 昨天成片", font=F_T, fill=INK2 + (a255,))
    cd.text((272, 212), "换素材只改一行", font=F_T, fill=INK2 + (a255,))
    cd.rectangle([36, 258, cw - 36, 260], fill=LINE + (a255,))
    cd.text((36, 272), "演示位", font=F_T, fill=BLUE + (a255,))
    cd.text((136, 272), "这条视频的旧画面，将插在这里", font=F_T, fill=INK2 + (a255,))
    # 待插素材槽（虚线框，占满卡下半，消掉死白）
    sx0, sy0, sx1, sy1 = 36, 312, cw - 36, chh - 58
    dash, gap = 14, 10
    x = sx0
    while x < sx1:
        cd.line([(x, sy0), (min(x + dash, sx1), sy0)], fill=(206, 194, 176, a255), width=3)
        cd.line([(x, sy1), (min(x + dash, sx1), sy1)], fill=(206, 194, 176, a255), width=3)
        x += dash + gap
    y_ = sy0
    while y_ < sy1:
        cd.line([(sx0, y_), (sx0, min(y_ + dash, sy1))], fill=(206, 194, 176, a255), width=3)
        cd.line([(sx1, y_), (sx1, min(y_ + dash, sy1))], fill=(206, 194, 176, a255), width=3)
        y_ += dash + gap
    midx, midy = (sx0 + sx1) // 2, (sy0 + sy1) // 2
    cd.polygon([(midx - 100, midy - 74), (midx - 100, midy - 6),
                (midx - 44, midy - 40)], fill=(206, 194, 176, a255))
    cd.text((midx - 22, midy - 60), "待插素材", font=F_T2, fill=(176, 162, 142, a255))
    cd.text((midx - 82, midy + 8), "替换只改一行代码", font=F_T, fill=(196, 184, 166, a255))
    prog = max(0.0, min(1.0, (t - shot["t0"]) / max(0.001, shot["t1"] - shot["t0"])))
    cd.rectangle([36, chh - 28, cw - 36, chh - 24], fill=(230, 222, 208, a255))
    cd.rectangle([36, chh - 28, 36 + int((cw - 72) * prog), chh - 24], fill=RED + (a255,))
    cd.ellipse([36 + int((cw - 72) * prog) - 5, chh - 32,
                36 + int((cw - 72) * prog) + 5, chh - 20], fill=RED + (a255,))
    sh = Image.new("RGBA", (cw + 34, chh + 34), (0, 0, 0, 0))
    ImageDraw.Draw(sh).rounded_rectangle([0, 0, cw, chh], radius=16,
                                         fill=(150, 128, 100, int(24 * e)))
    sh = sh.filter(ImageFilter.GaussianBlur(16))
    im.alpha_composite(sh, (bx0 + 8, int(yy) + 12))
    im.alpha_composite(card, (bx0, int(yy)))
    return im

COMPS = {"hero": c_hero, "hero2": c_hero2, "wrong": c_wrong,
         "num": c_num, "stack": c_stack, "pair": c_pair, "card": c_card}

def frame(im, t, shot):
    d = ImageDraw.Draw(im)
    # 书脊轴线：10 段平滑渐隐（alpha 180→45），避免肉眼可见的色阶接缝
    SEG, Y_TOP, Y_BOT = 10, 430, 1400
    step_h = (Y_BOT - Y_TOP) / SEG
    for k in range(SEG):
        y0 = int(Y_TOP + k * step_h)
        y1 = int(Y_TOP + (k + 1) * step_h) + 1
        al = int(180 - k * 15)
        d.rectangle([X0 - 22, y0, X0 - 18, y1], fill=BLUE + (al,))
    d.ellipse([X0 - 25, Y_BOT + 4, X0 - 15, Y_BOT + 14], fill=RED + (105,))
    lv = shot["lv"]
    label = "真实踩坑"
    tl = tw(d, label, F_T2)
    d.rounded_rectangle([58, 96, 58 + tl + 56, 96 + 56], radius=28, fill=RED + (255,))
    d.text((58 + 28, 96 + 12), label, font=F_T2, fill=(252, 247, 238, 255))
    lit = {"D": 4, "M": 2, "S": 1}[lv]
    for i in range(4):
        x0 = 58 + i * 42
        col = RED if i < lit else (226, 214, 198)
        d.rounded_rectangle([x0, 176, x0 + 30, 194], radius=4, fill=col + (255,))
    tag = "谋事者AI / 第16版"
    t2 = tw(d, tag, F_T)
    d.text((W - 58 - t2, 106), tag, font=F_T, fill=INK2 + (205,))
    sub = shot.get("sub", "")
    if sub:
        size = 48 if len(sub) <= 15 else 42
        f = Ft(size)
        t3 = tw(d, sub, f)
        x = (W - t3) / 2
        d.text((x + 2, 1760), sub, font=f, fill=(120, 100, 78, 40))
        d.text((x, 1758), sub, font=f, fill=INK + (255,))
    return im

FLOAT_AMP, FLOAT_T = 3.0, 4.0
def float_dy(t):
    return int(round(FLOAT_AMP * math.sin(t * 2 * math.pi / FLOAT_T)))

def render_main(t, idx):
    shot = SHOTS[idx]
    im = bg(t)
    layer = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    span = max(0.001, shot["t1"] - shot["t0"])
    p = min(1.0, ((t - shot["t0"]) / span) / 0.55)
    COMPS[shot["kind"]](layer, d, shot, p, t)
    frame(layer, t, shot)
    im.alpha_composite(layer, (0, float_dy(t)))
    ImageDraw.Draw(im).rectangle(
        [0, H - 6, int(W * (t - T0) / (T1 - T0)), H - 2], fill=RED + (255,))
    return im

def shot_index(t):
    i = 0
    for k, s in enumerate(SHOTS):
        if t >= s["t0"] - 1e-6: i = k
    return i

WIPE = 0.28
def render_frame(t):
    i = shot_index(t)
    cur = render_main(t, i)
    if i > 0:
        el = t - SHOTS[i]["t0"]
        if 0 <= el < WIPE:
            prev = render_main(SHOTS[i]["t0"] - 0.02, i - 1)
            edge = int(H * eo(el / WIPE))
            out = prev.copy()
            if edge > 0:
                out.paste(cur.crop((0, H - edge, W, H)), (0, H - edge))
            if 0 < edge < H:
                ImageDraw.Draw(out).rectangle([0, H - edge - 2, W, H - edge + 1], fill=RED + (140,))
            return out.convert("RGB")
    return cur.convert("RGB")

def self_check():
    bad = []
    for s in SHOTS:
        sub = s.get("sub", "")
        if not sub: continue
        cands = [s.get("a", ""), s.get("b", ""), s.get("a2", ""), s.get("tag", "")] + list(s.get("items", []))
        for c in cands:
            if not c: continue
            if (c in sub or sub in c) and len(c) >= max(4, 0.6 * len(sub)):
                bad.append((s["t0"], c, sub))
    return bad

def main():
    bad = self_check()
    if bad:
        print("SELF_CHECK_FAIL", flush=True)
        for b in bad: print("  t=%.2f 组件[%s] 字幕[%s]" % b, flush=True)
        sys.exit(2)
    print("self_check OK", flush=True)
    n = int((T1 - T0) * FPS)
    print("frames", n, flush=True)
    cmd = [FF, "-y", "-v", "error",
           "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
           "-ss", str(T0), "-i", SRC,
           "-filter_complex",
           "[1:v]crop=680:960:200:330,scale=333:495,setsar=1,"
           "drawbox=x=0:y=0:w=iw:h=ih:color=0x5E85A8@1.0:t=5[pip];"
           "[0:v][pip]overlay=706:1196[v]",
           "-map", "[v]", "-map", "1:a:0",
           "-t", str(T1 - T0), "-r", str(FPS),
           "-c:v", "libx264", "-preset", "medium", "-crf", "19",
           "-c:a", "copy", OUT]
    p = subprocess.Popen(cmd, stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
    for i in range(n):
        p.stdin.write(render_frame(T0 + i / FPS).tobytes())
    p.stdin.close()
    err = p.stderr.read().decode("utf-8", "ignore")
    rc = p.wait()
    if rc:
        print("FFMPEG_FAIL", err[-3000:]); sys.exit(rc)
    print("OK", OUT, os.path.getsize(OUT), "bytes")

if __name__ == "__main__":
    main()
