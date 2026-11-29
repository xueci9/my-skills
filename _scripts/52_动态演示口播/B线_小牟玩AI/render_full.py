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

BG0 = (7, 9, 14)
GRID = (20, 26, 36)
C_W = (232, 236, 243)
C_DIM = (122, 134, 152)
C_R = (255, 59, 59)
C_R_D = (140, 22, 30)
C_G = (52, 211, 153)
C_B = (74, 158, 255)
CARD = (14, 19, 28)
CARD_LINE = (32, 42, 58)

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
    b = F(size).getbbox(s); return b[2] - b[0]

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
    a = int(13 * math.sin(math.pi * i / 560) ** 2)
    _sd.line([(0, i), (W, i)], fill=(140, 180, 255, a))

FLASH_RED = Image.new("RGB", (W, H), (255, 96, 96))
FLASH = {}

random.seed(20261127)
PARTS = [(random.uniform(0, W), random.uniform(0, H), random.uniform(0.8, 2.6),
          random.uniform(6, 22), random.uniform(0, 6.28)) for _ in range(46)]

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
    L, m = 52, 38
    for (x, y, sx, sy) in [(m, m, 1, 1), (W - m, m, -1, 1), (m, H - m, 1, -1), (W - m, H - m, -1, -1)]:
        d.line([(x, y), (x + sx * L, y)], fill=(56, 70, 92, 190), width=2)
        d.line([(x, y), (x, y + sy * L)], fill=(56, 70, 92, 190), width=2)
    mm = int(t) // 60
    ssq = int(t) % 60
    text(d, f"{mm:02d}:{ssq:02d}", W - m - 4, m + 28, 28, (86, 100, 120), 1.0, anchor="rm")