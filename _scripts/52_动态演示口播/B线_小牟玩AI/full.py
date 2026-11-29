# -*- coding: utf-8 -*-
"""深色科技风 · 人像小窗 + 动态演示板 · 149 秒完整版渲染器"""
import subprocess, os, sys, math, random, re
from PIL import Image, ImageDraw, ImageFont, ImageFilter

FF = r"C:\Users\%USERNAME%\.local\bin\ffmpeg.exe"
SRC = r"C:\Users\%USERNAME%\Desktop\成片_口播精剪_149秒_音画同步.mp4"
FONT = r"C:\Windows\Fonts\msyhbd.ttc"
HERE = os.path.dirname(os.path.abspath(__file__))

W, H = 1080, 1920
FPS = 30
SS = 0.0
DUR = 149.2

BG0 = (9, 10, 14)
GRID = (20, 26, 36)
C_W = (244, 246, 250)
C_DIM = (122, 134, 152)
C_R = (255, 36, 66)
C_R_D = (150, 18, 38)
C_G = (52, 211, 153)
C_B = (67, 125, 227)
C_B_D = (40, 74, 138)
CARD = (12, 16, 24)
CARD_LINE = (28, 36, 50)

PW, PH = 340, 500
PX, PY = 700, 1190

def ease(p):
    p = max(0.0, min(1.0, p)); return p * p * (3 - 2 * p)

def ease_out(p):
    p = max(0.0, min(1.0, p)); return 1 - (1 - p) ** 3

def ease_back(p):
    p = max(0.0, min(1.0, p))
    c = 1.70158
    return 1 + (c + 1) * (p - 1) ** 3 + c * (p - 1) ** 2

_fc = {}
def F(s):
    if s not in _fc:
        _fc[s] = ImageFont.truetype(FONT, s)
    return _fc[s]

def tw(s, size):
    return float(F(size).getlength(s))

def text(d, s, cx, cy, size, color, alpha=1.0, anchor="mm", stroke=0, stroke_fill=(0, 0, 0)):
    if alpha <= 0.004: return
    c = (color[0], color[1], color[2], int(255 * min(alpha, 1.0)))
    d.text((cx, cy), s, font=F(size), fill=c, anchor=anchor,
           stroke_width=stroke, stroke_fill=stroke_fill)

# ---------- 文字入场样式 ----------
def t_rise(d, s, cx, cy, size, color, t, delay=0.0, dur=0.42, alpha=1.0):
    p = ease((t - delay) / dur)
    if p <= 0: return
    text(d, s, cx, cy + 26 * (1 - p), size, color, p * alpha)

def t_pop(d, s, cx, cy, size, color, t, delay=0.0, dur=0.4, alpha=1.0):
    p = ease_back((t - delay) / dur)
    if p <= 0: return
    text(d, s, cx, cy, max(2, int(size * (0.72 + 0.28 * p))), color, min(1.0, p) * alpha)

def t_type(d, s, cx, cy, size, color, t, delay=0.0, cps=16.0, alpha=1.0, cursor=True):
    if t < delay: return
    n = int((t - delay) * cps)
    if n > len(s): n = len(s)
    shown = s[:n]
    total = tw(s, size)
    x = cx - total / 2
    text(d, shown, x, cy, size, color, alpha, anchor="lm")
    if cursor and (n < len(s) or int(t * 3) % 2 == 0):
        cxp = x + tw(shown, size) + 6
        d.rectangle([cxp, cy - size * 0.52, cxp + 8, cy + size * 0.52],
                    fill=(color[0], color[1], color[2], int(210 * alpha)))

def t_wipe(d, s, cx, cy, size, color, t, delay=0.0, dur=0.5, alpha=1.0):
    p = ease((t - delay) / dur)
    if p <= 0: return
    total = tw(s, size)
    x = cx - total / 2
    n = len(s)
    for i, ch in enumerate(s):
        k = (p * n - i) * 2.6
        ap = max(0.0, min(1.0, k))
        if ap > 0.01:
            text(d, ch, x, cy, size, color, ap * alpha, anchor="lm")
        x += tw(ch, size)

def t_stagger(d, s, cx, cy, size, color, t, delay=0.0, step=0.035, alpha=1.0):
    total = tw(s, size)
    x = cx - total / 2
    for i, ch in enumerate(s):
        p = ease((t - delay - i * step) / 0.26)
        if p <= 0:
            x += tw(ch, size); continue
        text(d, ch, x, cy - 18 * (1 - p), size, color, p * alpha, anchor="lm")
        x += tw(ch, size)

def t_track2(d, parts, cx, cy, size, t, delay=0.0, dur=0.55, stroke=0):
    """双色/多色逐字：字距从松收到紧 + 轻微上浮 + 淡入"""
    p = ease((t - delay) / dur)
    if p <= 0: return
    seq = []
    for s_, col, dk in parts:
        for ch in s_:
            seq.append((ch, col, dk))
    sp = 1.0 + 0.20 * (1 - p)
    gap = size * 0.04
    widths = [F(size).getlength(ch) for ch, _, _ in seq]
    total = sum(widths) * sp + gap * sp * max(0, len(seq) - 1)
    x = cx - total / 2
    for i, (ch, col, dk) in enumerate(seq):
        text(d, ch, x, cy + 22 * (1 - p), size, col, p, anchor="lm",
             stroke=stroke, stroke_fill=C_R_D if dk else (0, 0, 0))
        x += widths[i] * sp + gap * sp

# ---------- 背景 ----------
def build_bg_frames(n=16):
    base = Image.new("RGB", (W, H), BG0)
    d0 = ImageDraw.Draw(base)
    step = 54
    for x in range(0, W + 1, step):
        d0.line([(x, 0), (x, H)], fill=GRID, width=1)
    for y in range(0, H + 1, step):
        d0.line([(0, y), (W, y)], fill=GRID, width=1)
    vig = Image.new("L", (W, H), 0)
    vd = ImageDraw.Draw(vig)
    vd.rectangle([0, 0, W, H], fill=118)
    vd.ellipse([-180, -260, W + 180, H + 260], fill=0)
    vig = vig.filter(ImageFilter.GaussianBlur(150))
    dark = Image.new("RGB", (W, H), (0, 0, 0))
    base = Image.composite(dark, base, vig.point(lambda v: int(v * 0.78)))
    frames = []
    for i in range(n):
        ph = 2 * math.pi * i / n
        gl = Image.new("RGB", (W, H), (0, 0, 0))
        gd = ImageDraw.Draw(gl)
        dy1 = 90 * math.sin(ph)
        dx2 = 70 * math.cos(ph * 0.75)
        gd.ellipse([-300 + 20 * math.sin(ph), -540 + dy1, W + 300, 640 + dy1], fill=(24, 32, 52))
        gd.ellipse([W - 640 + dx2, 760 + 60 * math.cos(ph), W + 400 + dx2, 1740], fill=(36, 12, 16))
        gd.ellipse([-160, 1300 + 40 * math.sin(ph + 1.1), 420, 1860], fill=(12, 20, 34))
        gl = gl.filter(ImageFilter.GaussianBlur(170))
        frames.append(Image.blend(base, gl, 0.72))
    return frames

BG_FRAMES = build_bg_frames(16)

def build_mask():
    big = Image.new("L", (PW * 4, PH * 4), 0)
    ImageDraw.Draw(big).rounded_rectangle([0, 0, PW * 4 - 1, PH * 4 - 1], radius=30 * 4, fill=255)
    return big.resize((PW, PH), Image.LANCZOS)

MASK = build_mask()
_mask_cache = {}
def mask_for(w, h):
    k = (w, h)
    if k not in _mask_cache:
        _mask_cache[k] = MASK.resize((w, h), Image.BILINEAR)
    return _mask_cache[k]

THUMB = Image.open(os.path.join(HERE, "thumb.png")).convert("RGB")

SCAN = Image.new("RGBA", (W, 560), (0, 0, 0, 0))
_sd = ImageDraw.Draw(SCAN)
for i in range(560):
    a = int(7 * math.sin(math.pi * i / 560) ** 2)
    _sd.line([(0, i), (W, i)], fill=(140, 180, 255, a))

FLASH_RED = Image.new("RGB", (W, H), (255, 96, 96))
FLASH = {}

random.seed(20261127)
PARTS = [(random.uniform(0, W), random.uniform(0, H), random.uniform(0.6, 1.6),
          random.uniform(4, 11), random.uniform(0, 6.28)) for _ in range(18)]

def check_mark(d, cx, cy, size, ok, color, alpha=1.0):
    if alpha <= 0.004: return
    col = (color[0], color[1], color[2], int(255 * min(1.0, alpha)))
    lw = max(4, int(size * 0.15))
    if ok:
        d.line([(cx - size * 0.46, cy + size * 0.02), (cx - size * 0.10, cy + size * 0.40),
                (cx + size * 0.48, cy - size * 0.40)], fill=col, width=lw, joint="curve")
    else:
        d.line([(cx - size * 0.36, cy - size * 0.36), (cx + size * 0.36, cy + size * 0.36)],
               fill=col, width=lw)
        d.line([(cx - size * 0.36, cy + size * 0.36), (cx + size * 0.36, cy - size * 0.36)],
               fill=col, width=lw)

def panel(d, box, r=24, fill=CARD, line=CARD_LINE, w=2, alpha=1.0):
    x0, y0, x1, y1 = box
    if alpha <= 0.004: return
    d.rounded_rectangle([x0, y0, x1, y1], radius=r,
                        fill=(fill[0], fill[1], fill[2], int(255 * alpha)),
                        outline=(line[0], line[1], line[2], int(255 * alpha)), width=w)

def pill(d, cx, cy, label, color, alpha):
    if alpha <= 0.004: return
    wtxt = tw(label, 34)
    w, h = wtxt + 60, 66
    box = [cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2]
    d.rounded_rectangle(box, radius=h // 2, fill=(color[0], color[1], color[2], int(38 * alpha)),
                        outline=(color[0], color[1], color[2], int(210 * alpha)), width=2)
    text(d, label, cx, cy - 2, 34, (250, 250, 250), alpha)

def hud(d, t):
    # 封面同款左上 L 角标
    d.line([(58, 58), (58 + 96, 58)], fill=(255, 36, 66, 235), width=3)
    d.line([(58, 58), (58, 58 + 96)], fill=(255, 36, 66, 235), width=3)
    # 底部细进度线：替代四角框与假时间码，克制且利于完播预期
    p = max(0.0, min(1.0, t / DUR))
    y = 1876
    d.rectangle([96, y, W - 96, y + 2], fill=(26, 31, 42, 170))
    x1 = 96 + (W - 192) * p
    if x1 > 98:
        d.rectangle([96, y, x1, y + 2], fill=(C_B[0], C_B[1], C_B[2], 195))
        d.ellipse([x1 - 3, y - 2, x1 + 3, y + 4], fill=(C_B[0], C_B[1], C_B[2], 215))

# ---------- 场景组件 ----------
def _q_bg(d, lt):
    qs = int(360 + 120 * ease(min(lt / 3.0, 1)))
    text(d, "?", W / 2 - 20, 1255, qs, (36, 16, 21), 0.9)

def q(d, lt, D, big, small, red=None, tag=None):
    # v5 极简：不画背景水印，让这一屏只剩一句话
    if tag: pill(d, 170, 300, tag, C_R, ease(lt / 0.3))
    t_rise(d, small, W / 2, 618, 58, C_DIM, lt, 0.0)
    if red:
        t_track2(d, [(big, C_W, False), (red, C_R, True)], W / 2, 762, 116, lt, 0.18, 0.55, stroke=2)
    else:
        t_track2(d, [(big, C_W, False)], W / 2, 762, 120, lt, 0.18, 0.55, stroke=0)
    lw = 540 * ease_out((lt - 0.5) / 0.5)
    if lw > 2:
        d.rounded_rectangle([W / 2 - lw / 2, 852, W / 2 + lw / 2, 860], radius=4,
                            fill=(C_R[0], C_R[1], C_R[2], 235))
        d.ellipse([W / 2 + lw / 2 - 5, 850, W / 2 + lw / 2 + 5, 862], fill=(255, 220, 220, 255))

def timebar(d, lt, D, title, big, red, hours, tag=None):
    a = ease(lt / 0.22)
    if tag: pill(d, 170, 300, tag, C_R, 1.0)
    text(d, title, W / 2, 590, 54, C_DIM, a)
    t_rise(d, big, W / 2, 700, 104, C_W, lt, 0.05, alpha=a)
    bx0, bx1, by = 120, W - 120, 862
    d.rounded_rectangle([bx0, by, bx1, by + 44], radius=22, fill=(22, 28, 40, int(255 * a)))
    prog = ease_out(min(lt / max(D * 0.55, 0.6), 1))
    fw = (bx1 - bx0 - 8) * prog
    if fw > 8:
        d.rounded_rectangle([bx0 + 4, by + 4, bx0 + 4 + fw, by + 40], radius=18,
                            fill=(C_R[0], C_R[1], C_R[2], int(255 * a)))
        d.ellipse([bx0 + fw - 4, by + 14, bx0 + fw + 12, by + 30], fill=(255, 235, 235, 220))
    for i in range(1, 4):
        x = bx0 + (bx1 - bx0) * i / 4
        on = prog >= i / 4
        d.line([(x, by + 62), (x, by + 78)],
               fill=(255, 90, 90, 210) if on else (70, 80, 96, 200), width=2)
    text(d, "3\u20134h", bx1, by - 46, 42, C_DIM, a, anchor="rm")
    t_pop(d, red, W / 2 - 40, 1046, 124, C_R, lt, D * 0.4)

def grid16(d, lt, D, title, bad_from=None, tag=None):
    a = ease(lt / 0.22)
    if tag: pill(d, 170, 300, tag, C_R, 1.0)
    text(d, title, W / 2, 470, 54, C_DIM, a)
    cols, bw, gap = 4, 180, 22
    total = cols * bw + (cols - 1) * gap
    x0, y0 = (W - total) / 2, 600
    bh, vgap = 104, 18
    step = min(0.42, D * 0.55 / 16)
    for i in range(16):
        r, c = divmod(i, cols)
        x = x0 + c * (bw + gap)
        y = y0 + r * (bh + vgap)
        app = ease((lt - step * i) / 0.26)
        if app <= 0:
            continue
        bad = (bad_from is not None and i >= bad_from)
        sc = 0.58 + 0.42 * app
        cx, cy = x + bw / 2, y + bh / 2
        hw, hh = bw * sc / 2, bh * sc / 2
        jx = 3 * math.sin(lt * 20 + i) if (bad and lt > D * 0.75) else 0
        d.rounded_rectangle([cx - hw + jx, cy - hh, cx + hw + jx, cy + hh], radius=16,
                            fill=(38, 14, 18, int(255 * app)) if bad else (14, 19, 28, int(255 * app)),
                            outline=(C_R[0], C_R[1], C_R[2], int(245 * app)) if bad else (40, 52, 70, int(255 * app)),
                            width=3 if bad else 2)
        text(d, f"v{i+1:02d}", cx + jx, cy, int(40 * sc),
             C_R if bad else C_W, app)
    text(d, f"已改 {min(16, int(lt / step) + 1 if step > 0 else 16):02d} 版", 150, 1210, 44, C_DIM, a, anchor="lm")
    pw = 470
    d.rounded_rectangle([150, 1258, 150 + pw, 1268], radius=5, fill=(24, 30, 42, int(255 * a)))
    p = ease_out(min(lt / max(D * 0.5, 0.8), 1))
    if p > 0.01:
        d.rounded_rectangle([150, 1258, 150 + pw * p, 1268], radius=5,
                            fill=(C_R[0], C_R[1], C_R[2], int(240 * a)))

def tracks(d, lt, D, title, marks, tag=None, big="让 AI 修一个口播"):
    a = ease(lt / 0.22)
    if tag: pill(d, 170, 300, tag, C_R, 1.0)
    text(d, title, W / 2, 450, 50, C_DIM, a)
    t_rise(d, big, W / 2, 556, 82, C_W, lt, 0.05, alpha=a)
    labs = ["字幕轨", "音频轨", "视频轨"]
    by = 690
    for i, name in enumerate(labs):
        app = ease((lt - 0.2 - i * 0.13) / 0.34)
        if app <= 0:
            continue
        off = 34 * (1 - app)
        y = by + i * 128 + off
        mk = marks[i] if i < len(marks) else None
        line = (C_R if mk == "bad" else (C_G if mk == "ok" else C_B_D))
        fillc = (34, 14, 18) if mk == "bad" else ((13, 26, 22) if mk == "ok" else (16, 24, 40))
        d.rounded_rectangle([110, y, W - 110, y + 110], radius=20,
                            fill=(fillc[0], fillc[1], fillc[2], int(255 * app)),
                            outline=(line[0], line[1], line[2], int(255 * app)), width=2)
        text(d, name, 200, y + 55, 42, C_W if mk else (150, 155, 168), app, anchor="lm")
        bx0, bx1 = 340, W - 210
        for k in range(6):
            bwk = (bx1 - bx0 - 5 * 8) / 6
            x = bx0 + k * (bwk + 8)
            al = app * (0.35 + 0.25 * ((k + i) % 3))
            if (k + i) % 4 == 0 and lt < D * 0.6:
                al *= 0.5 + 0.5 * math.sin(lt * 6 + k)
            col = C_R if mk == "bad" else (C_G if mk == "ok" else (58, 104, 190))
            d.rounded_rectangle([x, y + 34, x + bwk, y + 62], radius=8,
                                fill=(col[0], col[1], col[2], int(120 * al)))
        if mk:
            check_mark(d, W - 160, y + 55, 52, mk == "ok",
                       C_G if mk == "ok" else C_R, ease((lt - 0.5 - i * 0.12) / 0.3))

def flow(d, lt, D, steps, tag=None):
    a = ease(lt / 0.22)
    if tag: pill(d, 170, 300, tag, C_R, 1.0)
    text(d, "本地剪口播的流程", W / 2, 470, 52, C_DIM, a)
    n = len(steps)
    y0 = 640
    for i, (lab, sub) in enumerate(steps):
        app = ease((lt - 0.18 - i * 0.5) / 0.4)
        if app <= 0:
            continue
        y = y0 + i * 190
        x0, x1 = 130, W - 150
        d.rounded_rectangle([x0, y, x1, y + 152], radius=22,
                            fill=(14, 19, 28, int(255 * app)),
                            outline=(C_B[0], C_B[1], C_B[2], int(90 * app)), width=2)
        text(d, f"{i+1}", x0 + 54, y + 76, 56, C_B, app)
        text(d, lab, x0 + 130, y + 58, 46, C_W, app, anchor="lm")
        text(d, sub, x0 + 130, y + 108, 32, C_DIM, app, anchor="lm")
        if i < n - 1:
            ay = y + 162
            d.line([(W / 2, ay), (W / 2, ay + 26)], fill=(70, 86, 110, int(200 * app)), width=3)
            d.polygon([(W / 2 - 9, ay + 22), (W / 2 + 9, ay + 22), (W / 2, ay + 34)],
                      fill=(120, 140, 170, int(220 * app)))

def marklist(d, lt, D, title, rows, tag=None):
    a = ease(lt / 0.22)
    if tag: pill(d, 170, 300, tag, C_R, 1.0)
    t_wipe(d, title, W / 2, 470, 60, C_W, lt, 0.0, alpha=a)
    for i, (lab, ok) in enumerate(rows):
        app = ease((lt - 0.3 - i * 0.32) / 0.36)
        if app <= 0:
            continue
        y = 640 + i * 168
        line = C_G if ok else C_R
        d.rounded_rectangle([110, y, W - 110, y + 140], radius=22,
                            fill=(13, 26, 22, int(255 * app)) if ok else (34, 14, 18, int(255 * app)),
                            outline=(line[0], line[1], line[2], int(240 * app)), width=3)
        text(d, lab, 155, y + 70, 46, C_W, app, anchor="lm")
        check_mark(d, W - 180, y + 70, 64, ok, line, ease((lt - 0.55 - i * 0.32) / 0.3))

def patchstack(d, lt, D, title, tag=None):
    a = ease(lt / 0.22)
    if tag: pill(d, 170, 300, tag, C_R, 1.0)
    text(d, title, W / 2, 460, 56, C_DIM, a)
    n = 8
    for i in range(n):
        app = ease((lt - 0.15 - i * 0.22) / 0.3)
        if app <= 0:
            continue
        y = 596 + i * 63
        drift = i * 14 - 49
        x0, x1 = 170 + drift, W - 190 + drift
        col = C_R if i >= n - 2 else (48, 60, 78)
        d.rounded_rectangle([x0, y, x1, y + 84], radius=16,
                            fill=(20, 24, 34, int(255 * app)),
                            outline=(col[0], col[1], col[2], int(220 * app)), width=2)
        text(d, f"第 {i+1} 版补丁", x0 + 24, y + 44, 32, C_DIM, app, anchor="lm")
    text(d, "越改越歪", 150, 1215, 92, C_R,
         ease((lt - D * 0.55) / 0.4), stroke=6, stroke_fill=C_R_D, anchor="lm")

def stopcheck(d, lt, D, tag=None):
    a = ease(lt / 0.22)
    if tag: pill(d, 170, 300, tag, C_R, 1.0)
    # 暂停符号
    p = ease_back((lt - 0.1) / 0.4)
    if p > 0:
        cy = 600
        s = 66 * p
        d.rounded_rectangle([W / 2 - s * 1.3, cy - s, W / 2 - s * 0.25, cy + s], radius=14,
                            fill=(255, 59, 59, int(245 * min(1, p))))
        d.rounded_rectangle([W / 2 + s * 0.25, cy - s, W / 2 + s * 1.3, cy + s], radius=14,
                            fill=(255, 59, 59, int(245 * min(1, p))))
    t_pop(d, "先停手", W / 2, 790, 132, C_W, lt, 0.3)
    text(d, "别急着改第 17 版", W / 2, 900, 44, C_DIM, ease((lt - 0.6) / 0.4))
    rows = [("方向有没有做错", False), ("模板有没有用错", False)]
    for i, (lab, ok) in enumerate(rows):
        app = ease((lt - 0.9 - i * 0.4) / 0.4)
        if app <= 0:
            continue
        y = 1000 + i * 150
        d.rounded_rectangle([130, y, 640, y + 126], radius=20,
                            fill=(34, 14, 18, int(255 * app)),
                            outline=(C_R[0], C_R[1], C_R[2], int(220 * app)), width=3)
        text(d, lab, 385, y + 63, 46, C_W, app)

def rebuild(d, lt, D, tag=None):
    a = ease(lt / 0.22)
    if tag: pill(d, 170, 300, tag, C_R, 1.0)
    text(d, "不改第 17 版", W / 2, 450, 52, C_DIM, a)
    t_pop(d, "拆架子重画", W / 2, 570, 118, C_R, lt, 0.15)
    # 旧版碎块四散
    for i in range(7):
        app = ease((lt - 0.5 - i * 0.06) / 0.5)
        if app <= 0:
            continue
        bx = 190 + (i % 4) * 180 + i * 14
        by = 800 + (i // 4) * 150 + i * 22
        rot = (lt - 0.5) * 1.6 * (1 if i % 2 == 0 else -1)
        w = 150 - i * 8
        h = 96
        cx, cy = bx + w / 2, by + h / 2
        dx, dy = 60 * math.sin(rot), 40 * math.cos(rot)
        d.rectangle([cx - w / 2 + dx, cy - h / 2 + dy, cx + w / 2 + dx, cy + h / 2 + dy],
                    fill=(30, 34, 44, int(150 * app * (1 - min(1, (lt - 0.5) / 1.1)))),
                    outline=(70, 82, 104, int(190 * app * (1 - min(1, (lt - 0.5) / 1.1)))))
    # 新框架：4 块亮起
    base_app = ease((lt - D * 0.42) / 0.5)
    if base_app > 0:
        for i in range(4):
            app = ease((lt - D * 0.42 - i * 0.16) / 0.3)
            if app <= 0:
                continue
            x = 190 + (i % 2) * 360
            y = 820 + (i // 2) * 190
            d.rounded_rectangle([x, y, x + 320, y + 160], radius=20,
                                fill=(13, 26, 22, int(240 * app)),
                                outline=(C_G[0], C_G[1], C_G[2], int(230 * app)), width=3)
            check_mark(d, x + 160, y + 80, 62, True, C_G, app)

def tokencost(d, lt, D, mode, tag=None, stage=0):
    a = ease(lt / 0.22)
    if tag: pill(d, 170, 300, tag, C_R, 1.0)
    if mode == "money":
        if stage in (0, 1):
            text(d, "每一次对话都在烧", W / 2, 470, 50, C_DIM, a)
            p = ease_out(min(lt / max(D * 0.7, 0.8), 1))
            t_pop(d, "\u00d716", W / 2, 660, 168, C_R, lt, 0.1)
            text(d, "轮对话，就是 16 份 token", W / 2, 790, 42, C_DIM, ease((lt - 0.3) / 0.4))
        if stage in (0, 2):
            t_rise(d, "都是白花花的银子", W / 2 - 20, 920, 84, C_W, lt, 0.0 if stage == 2 else D * 0.5)
            base = 0.0 if stage == 2 else D * 0.45
            for i in range(9):
                app = ease((lt - base - i * 0.07) / 0.4)
                if app <= 0:
                    continue
                x = 150 + i * 88
                y = 1030 + 26 * math.sin(lt * 3 + i)
                d.ellipse([x, y, x + 58, y + 58],
                          fill=(255, 200, 90, int(150 * app)),
                          outline=(255, 230, 160, int(200 * app)), width=2)
    else:
        if stage in (0, 1):
            text(d, "时间花了", W / 2, 470, 52, C_DIM, a)
            bx0, bx1, by = 120, W - 120, 640
            d.rounded_rectangle([bx0, by, bx1, by + 46], radius=23, fill=(22, 28, 40, int(255 * a)))
            prog = ease_out(min(lt / max(D * 0.6, 0.8), 1))
            fw = (bx1 - bx0 - 8) * prog
            if fw > 8:
                d.rounded_rectangle([bx0 + 4, by + 4, bx0 + 4 + fw, by + 42], radius=19,
                                    fill=(C_R[0], C_R[1], C_R[2], int(255 * a)))
            text(d, f"花了 {3.4 * prog:.1f} 小时", W / 2, by - 50, 44, C_DIM, a)
        if stage in (0, 2):
            t_wipe(d, "结果却没有", W / 2, 860, 132, C_W, lt, 0.0 if stage == 2 else D * 0.42)
        if stage in (0, 3):
            t_pop(d, "白花花的银子", W / 2, 1030, 82, C_R, lt, 0.0 if stage == 3 else D * 0.68)

def gauge(d, lt, D, tag=None):
    a = ease(lt / 0.22)
    if tag: pill(d, 170, 300, tag, C_R, 1.0)
    text(d, "你说的深度", W / 2, 450, 52, C_DIM, a)
    t_pop(d, "到底怎么算？", W / 2, 570, 104, C_W, lt, 0.15)
    cx, cy, r = W / 2, 980, 250
    d.arc([cx - r, cy - r, cx + r, cy + r], 180, 360, fill=(38, 46, 60, int(255 * a)), width=26)
    prog = ease_out(min(lt / max(D * 0.6, 0.8), 1))
    if prog > 0.02:
        d.arc([cx - r, cy - r, cx + r, cy + r], 180, 180 + 180 * prog,
              fill=(C_R[0], C_R[1], C_R[2], int(240 * a)), width=26)
    text(d, "?", cx, cy - 46, 132, C_W, a)
    text(d, "AI 自己也不知道", cx, cy + 60, 34, C_DIM, ease((lt - 0.5) / 0.4))

def promptbox(d, lt, D, textline, pct, tag=None):
    a = ease(lt / 0.22)
    if tag: pill(d, 170, 300, tag, C_R, 1.0)
    text(d, "给一个固定指令", W / 2, 450, 52, C_DIM, a)
    x0, y0, x1, y1 = 90, 540, W - 90, 790
    d.rounded_rectangle([x0, y0, x1, y1], radius=24, fill=(14, 19, 28, int(250 * a)),
                        outline=(60, 74, 96, int(230 * a)), width=2)
    # 提示点
    for i, cc in enumerate([(255, 95, 86), (255, 189, 46), (39, 201, 63)]):
        d.ellipse([x0 + 26 + i * 34, y0 + 24, x0 + 46 + i * 34, y0 + 44],
                  fill=(cc[0], cc[1], cc[2], int(220 * a)))
    t_type(d, textline, W / 2, y0 + 150, 40, C_W, lt, 0.25, cps=13, alpha=a)
    if pct is not None:
        p = ease_out(min((lt - D * 0.45) / 0.8, 1))
        if p > 0.02:
            by = 1010
            d.rounded_rectangle([120, by, W - 120, by + 40], radius=20, fill=(22, 28, 40, int(255 * a)))
            fw = (W - 240 - 8) * p
            if fw > 8:
                d.rounded_rectangle([124, by + 4, 124 + fw, by + 36], radius=16,
                                    fill=(C_G[0], C_G[1], C_G[2], int(240 * a)))
            text(d, f"深度扫描 {int(pct * p)}%", W / 2, by - 46, 46, C_W, a)
            text(d, "和内容范围", W / 2, by + 96, 40, C_DIM, ease((lt - D * 0.62) / 0.4))

def outro(d, lt, D, tag="关注我"):
    a = ease(lt / 0.4)
    pill(d, W / 2, 320, tag, C_R, a)
    t_pop(d, "本地 AI 实测", W / 2, 620, 110, C_W, lt, 0.1)
    t_rise(d, "资料不出电脑 · 断网可用", W / 2, 762, 54, C_R, lt, 0.45)
    t_rise(d, "评论报配置，我判断能不能装", W / 2, 862, 42, C_DIM, lt, 0.75)
    p = ease((lt - 1.0) / 0.5)
    if p > 0:
        d.rounded_rectangle([W / 2 - 210, 960, W / 2 + 210, 1066], radius=53,
                            fill=(255, 59, 59, int(240 * p)))
        text(d, "点个关注", W / 2, 1013, 52, (255, 255, 255), p)

# ---------- 字幕 ----------
BOUNDS = [0.100, 5.780, 7.570, 14.050, 27.410, 32.920, 36.970, 43.260,
          54.600, 58.450, 61.610, 69.310, 80.250, 85.220, 86.630, 112.560,
          114.250, 120.650, 140.110, 144.380, 148.100]

LINE_SUBS = [
    [[("你有没有让 AI ", C_W), ("改一个东西", C_R)],
     [("它改了 ", C_W), ("十几版", C_R), (" 还不对的情况", C_W)]],
    [[("三四个小时", C_R), ("白折腾", C_W)]],
    [[("你现在能", C_W), ("翻记录", C_R), ("的话", C_W)],
     [("你让 AI 改的", C_W), ("最多的一个东西", C_R)]],
    [[("就像我拿我自己", C_W), ("来举例", C_R)],
     [("我昨天让 AI ", C_W), ("修一个口播", C_R)],
     [("就是我昨天发的", C_W), ("那个视频", C_R)]],
    [[("结果到了", C_W), ("第 16 版", C_R)],
     [("它给我来一句", C_W)],
     [("字幕轨", C_R), ("用错了", C_W)]],
    [[("因为我现在剪视频", C_W), ("靠的是它自己本地", C_R)]],
    [[("先把声音", C_W), ("转成音频", C_R)],
     [("一个字一个字", C_W), ("对齐", C_R)],
     [("再来", C_W), ("毫秒级切分", C_R)]],
    [[("最基础的", C_W), ("字幕、音频轨道", C_R), ("都用错了", C_W)],
     [("用错的基础", C_W), ("剪正确的视频", C_R)],
     [("怎么会对呢", C_W)]],
    [[("越改越接近时", C_W), ("你只改那一处", C_R)]],
    [[("只会在原来基础上", C_W), ("越做越错", C_R)]],
    [[("错误版本太多", C_R)],
     [("一直不符合要求", C_W)]],
    [[("第一件事", C_W), ("先停手", C_R)],
     [("看他的", C_W), ("方向有没有做错", C_R)],
     [("模板有没有用错", C_R)]],
    [[("不改那十几个版本", C_W)],
     [("拆架子", C_R), ("重画", C_R)]],
    [[("因为什么呢", C_W)]],
    [[("这种时候", C_W), ("认错", C_R), ("比撑面子更值", C_W)],
     [("每一次对话", C_W), ("都在烧 token", C_R)],
     [("都是白花花的银子", C_R)],
     [("时间花了就是花了", C_W)],
     [("结果却没有", C_R)],
     [("先让他深刻复盘", C_W)]],
    [[("当然", C_W), ("AI 也有它不懂的时候", C_R)]],
    [[("你说的", C_W), ("深度", C_R)],
     [("到底怎么算", C_W), ("深度", C_R)]],
    [[("给它一个", C_W), ("固定指令", C_R)],
     [("以产业链路", C_W), ("和基础为百分比", C_R)],
     [("结尾回复我的时候", C_W)],
     [("用数据告诉我", C_W), ("扫描的百分比", C_R)],
     [("和内容范围", C_W)]],
    [[("你在用 AI 的时候", C_W)],
     [("会有什么样的问题", C_R)]],
    [[("关注我", C_R)],
     [("我是谋事者", C_W)],
     [("用 AI 谋取每一件小事", C_W)]],
]

SUBS = []
for i, segs_list in enumerate(LINE_SUBS):
    t0, t1 = BOUNDS[i], BOUNDS[i + 1]
    wts = [sum(len(s) for s, _ in segs) for segs in segs_list]
    tot = max(1, sum(wts))
    cur = t0
    for segs, w in zip(segs_list, wts):
        dd = (t1 - t0) * w / tot
        SUBS.append((cur, cur + dd, segs))
        cur += dd

def draw_sub(d, t):
    for (a, b, segs) in SUBS:
        if a <= t < b:
            total = sum(tw(s, 52) for s, _ in segs)
            x = (W - total) / 2
            y = 1790
            fo = ease(min((b - t) / 0.12, 1))
            for i, (s, c) in enumerate(segs):
                w = tw(s, 52)
                ap = ease((t - a - i * 0.04) / 0.20) * fo
                text(d, s, x, y + 10 * (1 - ap), 52, c, ap, anchor="lm",
                     stroke=5, stroke_fill=(0, 0, 0))
                x += w
            break

# ---------- 分镜路由 ----------
SEGS = [
    (0.100, 5.780, "q", dict(big="改一个", small="你有没有让 AI", red="东西")),
    (5.780, 7.570, "time", dict(title="时间成本", big="三四个小时", red="白折腾", hours=3.0)),
    (7.570, 10.000, "grid", dict(title="翻一下版本记录", bad_from=None)),
    (10.000, 14.050, "grid", dict(title="已经改到第 15 版", bad_from=15)),
    (14.050, 17.979, "tracks", dict(title="拿我自己举例", marks=[None, None, None])),
    (17.979, 23.088, "tracks", dict(title="我昨天让它修口播", big="我昨天让它改", marks=[None, None, None])),
    (23.088, 27.410, "tracks", dict(title="它说都改对了", marks=["ok", "ok", "ok"])),
    (27.410, 32.920, "tracks", dict(title="第 16 版才说实话", marks=["bad", None, None])),
    (32.920, 36.970, "flow", dict(steps=[("本地素材", "口播原片，149 秒"), ("本机转写", "不上传，不花钱")])),
    (36.970, 43.260, "flow", dict(steps=[("音频转文字", "逐字定位"), ("毫秒级切分", "按气口下刀"), ("成片", "字幕贴着人声")])),
    (43.260, 48.747, "marklist", dict(title="它用的是什么基础？",
                                      rows=[("字幕轨：错的那条", False), ("音频轨：错的那条", False)])),
    (48.747, 54.600, "marklist", dict(title="用错的基础剪正片",
                                      rows=[("正确的视频", True), ("剪完的结果", False)])),
    (54.600, 58.450, "patchstack", dict(title="你只改它那一处")),
    (58.450, 61.610, "patchstack", dict(title="结果呢？")),
    (61.610, 65.164, "grid", dict(title="错误版本太多", bad_from=1)),
    (65.164, 69.310, "q", dict(big="越做", small="只会在原来基础上", red="越错")),
    (69.310, 72.640, "stopcheck", dict()),
    (72.640, 76.400, "marklist", dict(title="先看方向对不对",
                                      rows=[("方向有没有做错", False)])),
    (76.400, 80.250, "marklist", dict(title="再看模板用没用错",
                                      rows=[("模板有没有用错", False)])),
    (80.250, 85.220, "rebuild", dict()),
    (85.220, 86.630, "q", dict(big="因为", small="那为什么不继续改", red="什么呢")),
    (86.630, 92.392, "q", dict(big="认错比", small="这种时候", red="撑面子更值")),
    (92.392, 95.700, "tokencost", dict(mode="money", stage=1)),
    (95.700, 99.115, "tokencost", dict(mode="money", stage=2)),
    (99.115, 102.956, "tokencost", dict(mode="time", stage=1)),
    (102.956, 109.199, "tokencost", dict(mode="time", stage=2)),
    (109.199, 112.560, "tokencost", dict(mode="time", stage=3)),
    (112.560, 114.250, "q", dict(big="也有", small="当然，AI", red="不懂的时候")),
    (114.250, 120.650, "gauge", dict()),
    (120.650, 124.110, "prompt", dict(textline="以产业链路和基础为百分比", pct=None)),
    (124.110, 129.299, "prompt", dict(textline="结尾回复我：深度扫描百分比", pct=None)),
    (129.299, 132.758, "prompt", dict(textline="结尾回复我：深度扫描百分比", pct=92)),
    (132.758, 136.500, "prompt", dict(textline="用数据告诉我扫描百分比", pct=92)),
    (136.500, 140.110, "prompt", dict(textline="和内容范围", pct=92)),
    (140.110, 144.380, "q", dict(big="什么样", small="你用 AI 的时候", red="的问题")),
    (144.380, 148.100, "outro", dict()),
]

BOUNDS_FLASH = [s[0] for s in SEGS[1:]]

def route(d, t, img):
    for (t0, t1, name, kw) in SEGS:
        if t0 <= t < t1:
            lt = t - t0
            D = t1 - t0
            if name == "q":
                q(d, lt, D, kw["big"], kw["small"], kw.get("red"))
            elif name == "time":
                timebar(d, lt, D, kw["title"], kw["big"], kw["red"], kw["hours"])
            elif name == "grid":
                grid16(d, lt, D, kw["title"], kw.get("bad_from"))
            elif name == "tracks":
                tracks(d, lt, D, kw["title"], kw["marks"], big=kw.get("big", "让 AI 修一个口播"))
            elif name == "flow":
                flow(d, lt, D, kw["steps"])
            elif name == "marklist":
                marklist(d, lt, D, kw["title"], kw["rows"])
            elif name == "patchstack":
                patchstack(d, lt, D, kw["title"])
            elif name == "stopcheck":
                stopcheck(d, lt, D)
            elif name == "rebuild":
                rebuild(d, lt, D)
            elif name == "tokencost":
                tokencost(d, lt, D, kw["mode"], stage=kw.get("stage", 0))
            elif name == "gauge":
                gauge(d, lt, D)
            elif name == "prompt":
                promptbox(d, lt, D, kw["textline"], kw.get("pct"))
            elif name == "outro":
                outro(d, lt, D)
            return

def compose(t, person, gi):
    img = BG_FRAMES[gi].copy().convert("RGBA")
    d = ImageDraw.Draw(img)
    for (px_, py_, r_, spd, ph) in PARTS:
        y = (py_ - t * spd) % (H + 40) - 20
        al = 0.16 + 0.14 * math.sin(t * 1.6 + ph)
        d.ellipse([px_ - r_, y - r_, px_ + r_, y + r_],
                  fill=(150, 180, 225, int(255 * max(al, 0.03))))
    sy = int(((t % 5.0) / 5.0) * (H + 560)) - 560
    if -560 < sy < H:
        y0, y1 = max(sy, 0), min(sy + 560, H)
        region = img.crop((0, y0, W, y1))
        region.alpha_composite(SCAN.crop((0, y0 - sy, W, y1 - sy)))
        img.paste(region, (0, y0))
    d = ImageDraw.Draw(img)

    route(d, t, img)
    d = ImageDraw.Draw(img)

    br = 1.0 + 0.008 * math.sin(t * 1.5)
    pw2, ph2 = int(PW * br), int(PH * br)
    pimg = person.resize((pw2, ph2), Image.BILINEAR)
    ox, oy = PX + (PW - pw2) // 2, PY + (PH - ph2) // 2
    img.paste(pimg, (ox, oy), mask_for(pw2, ph2))
    d.rounded_rectangle([ox, oy, ox + pw2 - 1, oy + ph2 - 1], radius=30,
                        outline=(255, 70, 70), width=3)
    d.rounded_rectangle([ox + PW - 96, oy + 14, ox + PW - 14, oy + 62], radius=10,
                        fill=(255, 59, 59, 235))
    dot = 0.5 + 0.5 * math.sin(t * 6)
    d.ellipse([ox + PW - 88, oy + 32, ox + PW - 76, oy + 44],
              fill=(255, 255, 255, int(150 + 105 * dot)))
    text(d, "直播中", ox + PW - 55, oy + 38, 26, (255, 255, 255))

    for b in BOUNDS_FLASH:
        dtt = abs(t - b)
        if dtt < 0.16:
            al = int(255 * 0.13 * (1 - dtt / 0.16))
            key = max(1, al // 6)
            mk = FLASH.get(key)
            if mk is None:
                mk = Image.new("L", (W, H), min(255, key * 6))
                FLASH[key] = mk
            img.paste(FLASH_RED, (0, 0), mk)
            d = ImageDraw.Draw(img)

    hud(d, t)
    draw_sub(d, t)
    return img.convert("RGB")

def main():
    out = sys.argv[1]
    t0 = float(sys.argv[2]) if len(sys.argv) > 2 else 0.0
    t1 = float(sys.argv[3]) if len(sys.argv) > 3 else DUR
    span = t1 - t0
    rd = subprocess.Popen([FF, "-v", "error", "-ss", f"{t0:.3f}", "-t", f"{span:.3f}", "-i", SRC,
                           "-vf", f"crop=760:1118:160:180,scale={PW}:{PH},fps={FPS}", "-f", "rawvideo",
                           "-pix_fmt", "rgb24", "-"], stdout=subprocess.PIPE)
    wr = subprocess.Popen([FF, "-v", "error", "-y", "-f", "rawvideo", "-vcodec", "rawvideo",
                           "-s", f"{W}x{H}", "-pix_fmt", "rgb24", "-r", str(FPS), "-i", "-",
                           "-i", SRC,
                           "-map", "0:v", "-map", "1:a",
                           "-af", f"atrim=start={t0:.3f}:end={t1:.3f},asetpts=PTS-STARTPTS,aresample=48000",
                           "-c:v", "libx264", "-preset", "medium", "-crf", "19",
                           "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k",
                           "-ar", "48000", "-ac", "2", "-movflags", "+faststart", out],
                          stdin=subprocess.PIPE, stdout=subprocess.DEVNULL, stderr=subprocess.PIPE)
    n = int(span * FPS)
    fsz = PW * PH * 3
    nb = len(BG_FRAMES)
    for i in range(n):
        buf = rd.stdout.read(fsz)
        if len(buf) < fsz:
            break
        person = Image.frombytes("RGB", (PW, PH), buf)
        frame = compose(t0 + i / FPS, person, (int(t0 * FPS) + i) % nb)
        wr.stdin.write(frame.tobytes())
        if i % 150 == 0:
            print(f"f{i}/{n}", flush=True)
    wr.stdin.close()
    err = wr.stderr.read().decode("utf-8", "ignore")
    rc = wr.wait(); rd.wait()
    if rc != 0:
        print("FAIL", err[-1200:]); sys.exit(1)
    print("OK", out, round(os.path.getsize(out) / 1048576, 2), "MB")

if __name__ == "__main__":
    main()
