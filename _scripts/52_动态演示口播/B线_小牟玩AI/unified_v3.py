# -*- coding: utf-8 -*-
"""
从零版 · 动态演示口播（不参考任何他版样片，仅依 42 号 skill 规范）
审美主张：
  1) 字号只留两档：148/126 与 28，中号全砍 —— 疏密靠极端二分，不靠堆元素
  2) 蓝只做骨架（竖标/底线/数字/进度），红全片三次，只给"不对/白折腾/改对了"语义
  3) 框架层只留字幕 + 2px 进度线 + 极小署名（执行 42号 §四 减法清单第一条：删角标胶囊）
  4) 版式守对角线：内容锁左上、人锁右下、中段 1040-1190 强制留空
2026-11-28
"""
import math, subprocess, sys, os
from PIL import Image, ImageDraw, ImageFont, ImageFilter

W, H, FPS = 1080, 1920, 30
SRC = r"C:\Users\%USERNAME%\Desktop\成片_口播精剪_149秒_音画同步.mp4"
OUT = r"C:\Users\%USERNAME%\Desktop\样片_从零版_20秒.mp4"
T0, T1 = 0.0, 20.0
FF = r"C:\Users\%USERNAME%\.local\bin\ffmpeg.exe"
FONT = r"C:\Windows\Fonts\msyhbd.ttc"

# ---- 色：米白纸 / 近黑字 / 沉一点的天蓝 / 砖红 ----
BG    = (250, 248, 243)
INK   = (24, 28, 36)
INK2  = (126, 128, 134)
BLUE  = (58, 120, 196)
CORAL = (204, 66, 55)
LINE  = (228, 223, 214)

def Ft(sz):
    return ImageFont.truetype(FONT, sz)

F_XL = Ft(148)   # 超大主句
F_X  = Ft(126)   # 主句
F_L  = Ft(96)    # 次级大字 / 清单行
F_N  = Ft(220)   # 数字
F_SUB= Ft(50)    # 字幕
F_T  = Ft(28)    # 极小注

# ---- 分镜（ASR 真句界，20s）----
SHOTS = [
 dict(t0=0.37, t1=2.53,  lv="S", kind="hero_xl", a="改一个东西", sub="你有没有让AI改一个东西"),
 dict(t0=2.53, t1=4.53,  lv="D", kind="wrong",   a="还不对", tag="第 16 版", sub="他改了十几版还不对的情况"),
 dict(t0=4.53, t1=6.51,  lv="D", kind="num",     a="3-4", b="小时", a2="白折腾", tag="按小时算", sub="三四个小时白折腾"),
 dict(t0=6.51, t1=9.85,  lv="M", kind="stack",   items=["改最多的","那个东西","还在不在"], sub="你现在能翻记录的话"),
 dict(t0=9.85, t1=11.97, lv="M", kind="pair",    a="改得最多", b="那一个", sub="你让AI改的最多的一个东西"),
 dict(t0=11.97,t1=17.13, lv="M", kind="card",    a="昨天那条口播", b="我让它修", sub="就像我拿我自己来举例"),
 dict(t0=17.13,t1=19.11, lv="M", kind="card",    a="昨天发的那条", b="就是它", sub="就是我昨天发的那个视频"),
 dict(t0=19.11,t1=20.00, lv="S", kind="hero_x",  a="它说改对了", a2="你信吗", sub=""),
]
for i, s in enumerate(SHOTS):
    if i + 1 < len(SHOTS):
        s["t1"] = SHOTS[i + 1]["t0"]
SHOTS[-1]["t1"] = T1

# ---- 背景：纯米白 + 极轻暗角（防色带才加噪）----
_v = Image.new("L", (W, H), 0)
_vd = ImageDraw.Draw(_v)
_vd.ellipse([-240, -380, W + 240, H + 380], fill=255)
_v = _v.filter(ImageFilter.GaussianBlur(230))
VIGN = Image.new("RGBA", (W, H), (150, 140, 122, 0))
VIGN.putalpha(Image.eval(_v, lambda v: int((255 - v) * 0.085)))

import random
_r = random.Random(1128)
def grain():
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    px = im.load()
    for _ in range(5000):
        x = _r.randrange(W); y = _r.randrange(H)
        v = _r.randrange(243, 252)
        px[x, y] = (v, v, v - 3, _r.randrange(3, 6))
    return im
GRAIN = [grain() for _ in range(3)]

def bg(t):
    im = Image.new("RGBA", (W, H), BG + (255,))
    im.alpha_composite(VIGN, (0, 0))
    im.alpha_composite(GRAIN[int(t * 3) % 3], (0, 0))
    return im

# ---- 缓动 ----
def eo(p):
    p = max(0.0, min(1.0, p)); return 1 - (1 - p) ** 3
def eb(p, c=1.70158):
    p = max(0.0, min(1.0, p)); return 1 + (c + 1) * (p - 1) ** 3 + c * (p - 1) ** 2
def tw(d, s, f):
    return d.textlength(s, font=f)

X0 = 88  # 全片内容左边界

# ---- 组件 ----
def c_hero_xl(im, d, shot, p):
    """S 档：一行超大，其余全空。逐字浮现。"""
    a = shot["a"]; f = F_XL
    y = 700 - 18 * eo(p)
    acc = 0.0
    for i, ch in enumerate(a):
        cp = eb((p - i * 0.038) / 0.40)
        if cp <= 0: continue
        cw = tw(d, ch, f)
        d.text((X0 + acc, y + (1 - cp) * 40), ch, font=f, fill=INK + (int(255 * min(1, cp)),))
        acc += cw
    total = tw(d, a, f)
    d.line([(X0, y + 186), (X0 + total * eo((p - 0.14) / 0.46), y + 186)], fill=BLUE + (255,), width=6)
    d.line([(X0 - 24, y - 30), (X0 - 24, y + 186)], fill=BLUE + (170,), width=4)
    return im

def c_hero_x(im, d, shot, p):
    """收尾：一行主句 + 一行极小反问"""
    a = shot["a"]; f = F_X
    e = eo(p)
    d.text((X0, 700 - 20 * e), a, font=f, fill=CORAL + (int(255 * eo(p / 0.34)),))
    if shot.get("a2"):
        p2 = eo((p - 0.30) / 0.40)
        if p2 > 0:
            d.text((X0 + 6, 872), shot["a2"], font=F_T, fill=INK2 + (int(255 * p2),))
    d.line([(X0 - 24, 672), (X0 - 24, 846)], fill=BLUE + (170,), width=4)
    return im

def c_wrong(im, d, shot, p):
    """D 档：极小版次注 + 大字 + 红线 + 16 个刻度点（四层，密）"""
    d.text((X0, 486), shot["tag"], font=F_T, fill=INK2 + (int(255 * eo(p / 0.26)),))
    a = shot["a"]; f = F_X
    cp = eo((p - 0.08) / 0.42)
    if cp > 0:
        d.text((X0, 540 + (1 - cp) * 26), a, font=f, fill=INK + (int(255 * min(1, cp)),))
    w = tw(d, a, f)
    # 红线：改稿的横线，压在字下方 18px，绝不压字
    d.line([(X0, 540 + 172), (X0 + w * eo((p - 0.30) / 0.34), 540 + 172)], fill=CORAL + (255,), width=5)
    # 16 个刻度点：两行八列撑满版心（D 档必须真有密度，不能只是一列字）
    for i in range(16):
        t = eo((p - 0.40 - i * 0.012) / 0.30)
        if t <= 0: continue
        row, ci = i // 8, i % 8
        xx = X0 + ci * 108
        yy = 838 + row * 54
        col = CORAL if i < 13 else LINE
        s = int(10 * min(1, t))
        d.rectangle([xx, yy - s, xx + 26, yy + s], fill=col + (int(240 * min(1, t)),))
    d.line([(X0 - 24, 470), (X0 - 24, 924)], fill=BLUE + (170,), width=4)
    return im

def c_num(im, d, shot, p):
    """D 档：巨大数字 + 单位 + 极小注 + 红结论"""
    d.text((X0, 460), shot["tag"], font=F_T, fill=INK2 + (int(255 * eo(p / 0.26)),))
    val = 4 * eo((p - 0.04) / 0.38)
    s = "3-%d" % int(round(val)) if val < 3.6 else "3-4"
    if val < 0.32: s = "0"
    d.text((X0, 508 - 14 * eo(p)), s, font=F_N, fill=BLUE + (255,))
    wn = tw(d, s, F_N)
    up = eo((p - 0.26) / 0.38)
    if up > 0:
        d.text((X0 + wn + 14, 640), shot["b"], font=F_L, fill=INK + (int(255 * up),))
    p2 = eb((p - 0.52) / 0.38)
    if p2 > 0:
        d.text((X0, 812), shot["a2"], font=F_L, fill=CORAL + (int(255 * min(1, p2)),))
    d.line([(X0 - 24, 448), (X0 - 24, 930)], fill=BLUE + (170,), width=4)
    return im

def c_stack(im, d, shot, p):
    """M 档：三行大字，序号极小放右上（字号二分，不设中号）"""
    for i, it in enumerate(shot["items"]):
        cp = eo((p - 0.10 - i * 0.12) / 0.40)
        if cp <= 0: continue
        a255 = int(255 * min(1, cp))
        y = 620 + i * 156 + (1 - min(1, cp)) * 30
        d.text((X0, y), it, font=F_L, fill=INK + (a255,))
        num = "0%d" % (i + 1)
        d.text((X0 + 700, y + 16), num, font=F_T, fill=BLUE + (a255,))
    d.line([(X0 - 24, 600), (X0 - 24, 600 + 2 * 156 + 120)], fill=BLUE + (170,), width=4)
    return im

def c_pair(im, d, shot, p):
    """M 档：主句 + 红补充"""
    e = eo(p)
    d.text((X0, 592 - 18 * e), shot["a"], font=F_X, fill=INK + (int(255 * eo(p / 0.32)),))
    p2 = eb((p - 0.28) / 0.40)
    if p2 > 0:
        d.text((X0, 760), shot["b"], font=F_L, fill=CORAL + (int(255 * min(1, p2)),))
    w = tw(d, shot["a"], F_X)
    d.line([(X0, 566), (X0 + w * eo(p / 0.44), 566)], fill=BLUE + (255,), width=6)
    d.line([(X0 - 24, 546), (X0 - 24, 866)], fill=BLUE + (170,), width=4)
    return im

def c_card(im, d, shot, p):
    """M 档：白卡。只放元信息，不重复口播"""
    e = eo(p / 0.42)
    bx0, by0, bx1, by1 = X0, 440, 992, 860
    cw, chh = bx1 - bx0, by1 - by0
    yy = by0 + (1 - e) * 26
    card = Image.new("RGBA", (cw, chh), (0, 0, 0, 0))
    cd = ImageDraw.Draw(card)
    a255 = int(252 * e)
    cd.rounded_rectangle([0, 0, cw - 1, chh - 1], radius=18, fill=(255, 255, 255, a255),
                         outline=LINE + (a255,), width=2)
    # 缩略图位
    cd.rectangle([30, 30, 262, 262], fill=(245, 243, 238, a255), outline=LINE + (a255,), width=2)
    for k in range(4):
        cd.line([(60, 86 + k * 46), (232, 86 + k * 46)], fill=(214, 209, 199, a255), width=5)
    cd.text((60, 228), "旧画面", font=F_T, fill=INK2 + (a255,))
    # 右侧
    cd.text((296, 34), shot["a"], font=Ft(44), fill=INK + (a255,))
    cd.text((296, 96), shot["b"], font=Ft(32), fill=BLUE + (a255,))
    cd.line([(296, 148), (cw - 34, 148)], fill=LINE + (a255,), width=2)
    cd.text((296, 174), "来源 · 昨天的成片", font=F_T, fill=INK2 + (a255,))
    cd.text((296, 218), "换素材只改一行", font=F_T, fill=INK2 + (a255,))
    # 下区：演示位（分隔线 + 占位，卡内不留空洞）
    cd.line([(30, 300), (cw - 30, 300)], fill=LINE + (a255,), width=2)
    cd.text((30, 326), "演示位", font=F_T, fill=BLUE + (a255,))
    cd.text((30, 368), "这条视频的旧画面，将插在这里", font=F_T, fill=INK2 + (a255,))
    # 极浅阴影
    sh = Image.new("RGBA", (cw + 30, chh + 30), (0, 0, 0, 0))
    sd = ImageDraw.Draw(sh)
    sd.rounded_rectangle([0, 0, cw, chh], radius=18, fill=(140, 130, 112, int(20 * e)))
    sh = sh.filter(ImageFilter.GaussianBlur(16))
    im.alpha_composite(sh, (bx0 + 6, int(yy) + 10))
    im.alpha_composite(card, (bx0, int(yy)))
    d.line([(X0 - 24, 424), (X0 - 24, 876)], fill=BLUE + (170,), width=4)
    return im

COMPS = {"hero_xl": c_hero_xl, "hero_x": c_hero_x, "wrong": c_wrong,
         "num": c_num, "stack": c_stack, "pair": c_pair, "card": c_card}

# ---- 框架层：只留字幕 + 2px 进度线 + 极小署名 ----
def frame(im, t, shot):
    d = ImageDraw.Draw(im)
    sub = shot["sub"]
    if sub:
        size = 50 if len(sub) <= 15 else 44
        f = Ft(size)
        t3 = tw(d, sub, f)
        d.text(((W - t3) / 2, 1756), sub, font=f, fill=INK + (255,))
    t2 = tw(d, "谋事者AI", F_T)
    d.text((W - 72 - t2, 112), "谋事者AI", font=F_T, fill=INK2 + (150,))
    pgs = (t - T0) / (T1 - T0)
    d.rectangle([0, H - 5, int(W * pgs), H - 2], fill=BLUE + (255,))
    return im

def render_main(t, idx):
    shot = SHOTS[idx]
    im = bg(t)
    d = ImageDraw.Draw(im)
    span = max(0.001, shot["t1"] - shot["t0"])
    p = min(1.0, ((t - shot["t0"]) / span) / 0.55)   # 句内 55%
    COMPS[shot["kind"]](im, d, shot, p)
    return frame(im, t, shot)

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
                ImageDraw.Draw(out).line([(0, H - edge), (W, H - edge)], fill=BLUE + (130,), width=3)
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
           "drawbox=x=0:y=0:w=iw:h=ih:color=0x3A78C4@1.0:t=4[pip];"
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
