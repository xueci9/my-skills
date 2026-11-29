# -*- coding: utf-8 -*-
"""深色科技风 · 人像小窗 + 动态演示板（v3：加动效层）"""
import subprocess, os, sys, math, random
from PIL import Image, ImageDraw, ImageFont, ImageFilter

FF = r"C:\Users\%USERNAME%\.local\bin\ffmpeg.exe"
SRC = r"C:\Users\%USERNAME%\Desktop\成片_口播精剪_149秒_音画同步.mp4"
FONT = r"C:\Windows\Fonts\msyhbd.ttc"
HERE = os.path.dirname(os.path.abspath(__file__))

W, H = 1080, 1920
FPS = 30
DUR = 16.5
SS = 0.0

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

# ---------- 背景序列（光斑缓慢漂移，预渲染 16 帧循环） ----------
def build_bg_frames(n=16):
    base = Image.new("RGB", (W, H), BG0)
    d0 = ImageDraw.Draw(base)
    step = 54
    for x in range(0, W + 1, step):
        d0.line([(x, 0), (x, H)], fill=GRID, width=1)
    for y in range(0, H + 1, step):
        d0.line([(0, y), (W, y)], fill=GRID, width=1)
    # 压暗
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
        img = Image.blend(base, gl, 0.72)
        frames.append(img)
    return frames

BG_FRAMES = build_bg_frames(16)

def build_mask():
    big = Image.new("L", (PW * 4, PH * 4), 0)
    ImageDraw.Draw(big).rounded_rectangle([0, 0, PW * 4 - 1, PH * 4 - 1], radius=30 * 4, fill=255)
    return big.resize((PW, PH), Image.LANCZOS)

MASK = build_mask()

THUMB = Image.open(os.path.join(HERE, "thumb.png")).convert("RGB")

# 扫描高光带
SCAN = Image.new("RGBA", (W, 560), (0, 0, 0, 0))
_sd = ImageDraw.Draw(SCAN)
for i in range(560):
    a = int(13 * math.sin(math.pi * i / 560) ** 2)
    _sd.line([(0, i), (W, i)], fill=(140, 180, 255, a))

# 场景切换光闪
FLASH_RED = Image.new("RGB", (W, H), (255, 96, 96))
FLASH = {}
BOUNDS = [2.9, 5.75, 7.55, 10.6]

# 粒子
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
    text(d, f"00:{int(t):02d}", W - m - 4, m + 28, 28, (86, 100, 120), 1.0, anchor="rm")

# ---------- 字幕（逐段滑入） ----------
SUBS = [
    (0.0,  2.9,  [("你有没有让 AI 改", C_W), ("一个东西", C_R)]),
    (2.9,  4.4,  [("它改了 ", C_W), ("十几版", C_R)]),
    (4.4,  5.75, [("还不对的情况", C_W)]),
    (5.75, 7.55, [("三四个小时", C_R), ("白折腾", C_W)]),
    (7.55, 9.2,  [("你现在能", C_W), ("翻记录", C_R), ("的话", C_W)]),
    (9.2, 10.6,  [("你让 AI 改的", C_W), ("最多的一个东西", C_R)]),
    (10.6, 12.8, [("就像我拿我自己", C_W), ("来举例", C_R)]),
    (12.8, 14.4, [("我昨天让 AI", C_W)]),
    (14.4, 16.5, [("让它", C_W), ("修一个口播", C_R)]),
]

def draw_sub(d, t):
    for (a, b, segs) in SUBS:
        if a <= t < b:
            total = sum(tw(s, 52) for s, _ in segs)
            x = (W - total) / 2
            y = 1790
            fade_out = ease(min((b - t) / 0.12, 1))
            for i, (s, c) in enumerate(segs):
                w = tw(s, 52)
                ap = ease((t - a - i * 0.05) / 0.22) * fade_out
                off = 10 * (1 - ap)
                text(d, s, x, y + off, 52, c, ap, anchor="lm", stroke=5, stroke_fill=(0, 0, 0))
                x += w
            break

# ---------- 场景 ----------
def sc_ask(d, t, total=2.9):
    a1 = ease(t / 0.4)
    a2 = ease((t - 0.2) / 0.55)
    qs = int(360 + 130 * ease(t / max(total, 0.1)))
    text(d, "?", W / 2 - 20, 1250, qs, (36, 16, 21), 0.92)
    pill(d, 170, 300, "真实踩坑", C_R, ease(t / 0.32))
    text(d, "你有没有让 AI", W / 2, 622 - 16 * (1 - a1), 62, C_DIM, a1)
    sz = int(124 + 10 * (1 - a2))
    text(d, "改一个东西", W / 2, 764, sz, C_W, a2, stroke=6, stroke_fill=(0, 0, 0))
    lw = 540 * ease_out((t - 0.5) / 0.5)
    if lw > 2:
        d.rounded_rectangle([W / 2 - lw / 2, 852, W / 2 + lw / 2, 860], radius=4,
                            fill=(C_R[0], C_R[1], C_R[2], 235))
        d.ellipse([W / 2 + lw / 2 - 5, 850, W / 2 + lw / 2 + 5, 862], fill=(255, 220, 220, 255))

def sc_counter(d, t, lt):
    pill(d, 170, 300, "真实踩坑", C_R, 1.0)
    text(d, "AI 一共改了", W / 2, 545, 58, C_DIM, 1.0)
    n = min(16, 1 + int(round(15 * ease_out(min(lt / 1.5, 1)))))
    if n < 16:
        text(d, f"{n:02d}", W / 2, 762, 286, C_R, 0.22)
        text(d, f"{n:02d}", W / 2, 775, 300, C_W, 1.0, stroke=8, stroke_fill=(0, 0, 0))
    else:
        pulse = 1 + 0.012 * math.sin((lt - 1.5) * 8)
        text(d, "16", W / 2, 775, int(336 * pulse), C_R, 1.0, stroke=12, stroke_fill=C_R_D)
    text(d, "版，还是不对", W / 2, 1030, 84, C_W, ease((lt - 1.45) / 0.3),
         stroke=5, stroke_fill=(0, 0, 0))

def sc_time(d, t, lt):
    a = 0.25 + 0.75 * ease(lt / 0.3)
    pill(d, 170, 300, "真实踩坑", C_R, 1.0)
    text(d, "时间成本", W / 2, 590, 56, C_DIM, a)
    text(d, "三四个小时", W / 2, 730, 104, C_W, a, stroke=6, stroke_fill=(0, 0, 0))
    bx0, bx1, by = 120, W - 120, 880
    d.rounded_rectangle([bx0, by, bx1, by + 44], radius=22, fill=(22, 28, 40, int(255 * a)))
    prog = ease_out(min(lt / 1.0, 1))
    fw = (bx1 - bx0 - 8) * prog
    if fw > 8:
        d.rounded_rectangle([bx0 + 4, by + 4, bx0 + 4 + fw, by + 40], radius=18,
                            fill=(C_R[0], C_R[1], C_R[2], int(255 * a)))
        # 流光
        sp = (lt * 1.7) % 1.0
        sx = bx0 + 4 + fw * sp
        d.ellipse([sx - 20, by + 10, sx + 20, by + 34], fill=(255, 255, 255, 70))
        # 末端亮点
        d.ellipse([bx0 + fw - 4, by + 14, bx0 + fw + 12, by + 30], fill=(255, 235, 235, 220))
    for i in range(1, 4):
        x = bx0 + (bx1 - bx0) * i / 4
        on = prog >= i / 4
        d.line([(x, by + 62), (x, by + 78)],
               fill=(255, 90, 90, 210) if on else (70, 80, 96, 200), width=2)
    text(d, f"{3.0 * prog:.1f}h", bx1, by - 48, 42, C_DIM, a, anchor="rm")
    text(d, "白折腾", W / 2 - 40, 1060, 124, C_R, ease((lt - 0.22) / 0.32),
         stroke=8, stroke_fill=C_R_D)

def sc_log(d, t, lt):
    a = 0.25 + 0.75 * ease(lt / 0.3)
    pill(d, 170, 300, "真实踩坑", C_R, 1.0)
    text(d, "翻一下版本记录", W / 2, 470, 56, C_DIM, a)
    cols, bw, gap = 4, 180, 22
    total = cols * bw + (cols - 1) * gap
    x0, y0 = (W - total) / 2, 600
    bh, vgap = 104, 18
    for i in range(16):
        r, c = divmod(i, cols)
        x = x0 + c * (bw + gap)
        y = y0 + r * (bh + vgap)
        app = ease((lt - 0.10 * i) / 0.26)
        if app <= 0:
            continue
        last = (i == 15)
        sc = 0.58 + 0.42 * app
        cx, cy = x + bw / 2, y + bh / 2
        hw, hh = bw * sc / 2, bh * sc / 2
        jx = 0
        if last and lt > 1.55:
            jx = 3 * math.sin((lt - 1.55) * 22)
        d.rounded_rectangle([cx - hw + jx, cy - hh, cx + hw + jx, cy + hh], radius=16,
                            fill=(38, 14, 18, int(255 * app)) if last else (14, 19, 28, int(255 * app)),
                            outline=(C_R[0], C_R[1], C_R[2], int(245 * app)) if last else (40, 52, 70, int(255 * app)),
                            width=3 if last else 2)
        text(d, f"v{i+1:02d}", cx + jx, cy, int(40 * sc),
             C_R if last else C_W, app)
    cnt = min(16, int(lt / 0.10) + 1)
    text(d, f"已改 {cnt:02d} 版", 150, 1210, 44, C_DIM, a, anchor="lm")
    pw = 470
    px0 = 150
    d.rounded_rectangle([px0, 1258, px0 + pw, 1268], radius=5, fill=(24, 30, 42, int(255 * a)))
    p = ease_out(min(lt / 1.6, 1))
    if p > 0.01:
        d.rounded_rectangle([px0, 1258, px0 + pw * p, 1268], radius=5,
                            fill=(C_R[0], C_R[1], C_R[2], int(240 * a)))

def sc_case(d, t, lt, img):
    a = 0.25 + 0.75 * ease(lt / 0.35)
    pill(d, 170, 300, "真实踩坑", C_R, 1.0)
    text(d, "拿我自己举例", W / 2, 450, 50, C_DIM, a)
    text(d, "让 AI 修一个口播", W / 2, 560, 84, C_W, a, stroke=6, stroke_fill=(0, 0, 0))
    labs = ["字幕轨", "音频轨", "视频轨"]
    by = 700
    for i, name in enumerate(labs):
        app = ease((lt - 0.25 - i * 0.14) / 0.34)
        if app <= 0:
            continue
        off = 34 * (1 - app)
        y = by + i * 132 + off
        d.rounded_rectangle([110, y, W - 110, y + 112], radius=20,
                            fill=(14, 19, 28, int(255 * app)),
                            outline=(32, 42, 58, int(255 * app)), width=2)
        text(d, name, 200, y + 56, 42, C_W, app, anchor="lm")
        bx0, bx1 = 350, W - 150
        for k in range(6):
            bwk = (bx1 - bx0 - 5 * 8) / 6
            x = bx0 + k * (bwk + 8)
            al = app * (0.35 + 0.25 * ((k + i) % 3))
            if (k + i) % 4 == 0:
                al *= 0.5 + 0.5 * math.sin(lt * 6 + k)
            d.rounded_rectangle([x, y + 34, x + bwk, y + 62], radius=8,
                                fill=(C_B[0], C_B[1], C_B[2], int(120 * al)))
    if lt > 3.25:
        ap = ease((lt - 3.25) / 0.45)
        dx0, dy0 = 150, 1190
        tw_, th_ = 240, 312
        off = 26 * (1 - ap)
        th_img = THUMB.resize((tw_, th_), Image.LANCZOS)
        mask = Image.new("L", (tw_, th_), 0)
        ImageDraw.Draw(mask).rounded_rectangle([0, 0, tw_ - 1, th_ - 1], radius=20, fill=int(255 * ap))
        img.paste(th_img, (dx0, dy0 + int(off)), mask)
        yy = dy0 + int(off)
        d.rounded_rectangle([dx0 - 3, yy - 3, dx0 + tw_ + 3, yy + th_ + 3], radius=23,
                            outline=(255, 70, 70, int(255 * ap)), width=3)
        cx_, cy_, r_ = dx0 + tw_ / 2, yy + th_ / 2, 34 + 3 * math.sin(lt * 5)
        d.ellipse([cx_ - r_, cy_ - r_, cx_ + r_, cy_ + r_], fill=(0, 0, 0, int(150 * ap)))
        d.polygon([(cx_ - 9, cy_ - 15), (cx_ - 9, cy_ + 15), (cx_ + 16, cy_)],
                  fill=(255, 255, 255, int(240 * ap)))
        text(d, "昨天发的那个视频", dx0 + tw_ + 26, yy + 30, 30, C_W, ap, anchor="lm")
        text(d, "02:29", dx0 + tw_ + 26, yy + 74, 26, C_DIM, ap, anchor="lm")

# ---------- 主流程 ----------
def compose(t, person, gi):
    img = BG_FRAMES[gi].copy()
    d = ImageDraw.Draw(img)

    # 粒子
    for (px_, py_, r_, spd, ph) in PARTS:
        y = (py_ - t * spd) % (H + 40) - 20
        al = 0.16 + 0.14 * math.sin(t * 1.6 + ph)
        d.ellipse([px_ - r_, y - r_, px_ + r_, y + r_],
                  fill=(150, 180, 225, int(255 * max(al, 0.03))))

    # 扫描光带，每 4 秒一轮
    sy = int(((t % 5.0) / 5.0) * (H + 560)) - 560
    if -560 < sy < H:
        y0, y1 = max(sy, 0), min(sy + 560, H)
        region = img.crop((0, y0, W, y1)).convert("RGBA")
        region.alpha_composite(SCAN.crop((0, y0 - sy, W, y1 - sy)))
        img.paste(region.convert("RGB"), (0, y0))
    d = ImageDraw.Draw(img)

    # 场景路由
    if t < 2.9:
        sc_ask(d, t, 2.9)
    elif t < 5.75:
        sc_counter(d, t, t - 2.9)
    elif t < 7.55:
        sc_time(d, t, t - 5.75)
    elif t < 10.6:
        sc_log(d, t, t - 7.55)
    else:
        sc_case(d, t, t - 10.6, img)
    d = ImageDraw.Draw(img)

    # 人像小窗（轻微呼吸）
    br = 1.0 + 0.008 * math.sin(t * 1.5)
    pw2, ph2 = int(PW * br), int(PH * br)
    pimg = person.resize((pw2, ph2), Image.BILINEAR)
    ox, oy = PX + (PW - pw2) // 2, PY + (PH - ph2) // 2
    pmask = mask_for(pw2, ph2)
    img.paste(pimg, (ox, oy), pmask)
    d.rounded_rectangle([ox, oy, ox + pw2 - 1, oy + ph2 - 1], radius=30,
                        outline=(255, 70, 70), width=3)
    d.rounded_rectangle([ox + PW - 96, oy + 14, ox + PW - 14, oy + 62], radius=10,
                        fill=(255, 59, 59, 235))
    dot = 0.5 + 0.5 * math.sin(t * 6)
    d.ellipse([ox + PW - 88, oy + 32, ox + PW - 76, oy + 44],
              fill=(255, 255, 255, int(150 + 105 * dot)))
    text(d, "直播中", ox + PW - 55, oy + 38, 26, (255, 255, 255))

    # 场景切换光闪
    for b in BOUNDS:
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
    return img

_mask_cache = {}
def mask_for(w, h):
    k = (w, h)
    if k not in _mask_cache:
        _mask_cache[k] = MASK.resize((w, h), Image.BILINEAR)
    return _mask_cache[k]

def main():
    out = sys.argv[1]
    rd = subprocess.Popen([FF, "-v", "error", "-ss", str(SS), "-t", str(DUR), "-i", SRC,
                           "-vf", f"crop=760:1118:160:180,scale={PW}:{PH},fps={FPS}", "-f", "rawvideo",
                           "-pix_fmt", "rgb24", "-"], stdout=subprocess.PIPE)
    wr = subprocess.Popen([FF, "-v", "error", "-y", "-f", "rawvideo", "-vcodec", "rawvideo",
                           "-s", f"{W}x{H}", "-pix_fmt", "rgb24", "-r", str(FPS), "-i", "-",
                           "-i", SRC,
                           "-map", "0:v", "-map", "1:a",
                           "-af", f"atrim=start={SS}:end={SS + DUR},asetpts=PTS-STARTPTS,aresample=48000",
                           "-c:v", "libx264", "-preset", "medium", "-crf", "18",
                           "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k",
                           "-ar", "48000", "-ac", "2", "-movflags", "+faststart", out],
                          stdin=subprocess.PIPE, stdout=subprocess.DEVNULL, stderr=subprocess.PIPE)
    n = int(DUR * FPS)
    fsz = PW * PH * 3
    nb = len(BG_FRAMES)
    for i in range(n):
        buf = rd.stdout.read(fsz)
        if len(buf) < fsz:
            break
        person = Image.frombytes("RGB", (PW, PH), buf)
        frame = compose(i / FPS, person, i % nb)
        wr.stdin.write(frame.tobytes())
        if i % 90 == 0:
            print(f"frame {i}/{n}", flush=True)
    wr.stdin.close()
    err = wr.stderr.read().decode("utf-8", "ignore")
    rc = wr.wait(); rd.wait()
    if rc != 0:
        print("FAIL", err[-1200:]); sys.exit(1)
    print("OK", out, round(os.path.getsize(out) / 1048576, 2), "MB")

if __name__ == "__main__":
    main()
