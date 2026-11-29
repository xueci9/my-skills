# -*- coding: utf-8 -*-
"""生成动态演示版的黑底红白字卡（无声视频），供 ffmpeg 拼接。"""
import subprocess, sys, os
from PIL import Image, ImageDraw, ImageFont

FF = r"C:\Users\%USERNAME%\.local\bin\ffmpeg.exe"
FONT = r"C:\Windows\Fonts\msyhbd.ttc"

W, H = 1080, 1920
FPS = 30
BG_TOP = (18, 18, 18)
BG_BOT = (5, 5, 5)
C_WHITE = (245, 245, 245)
C_RED = (255, 45, 45)
C_GRAY = (138, 138, 138)
C_PANEL = (26, 26, 26)

def ease(p):
    p = max(0.0, min(1.0, p))
    return p * p * (3 - 2 * p)

def make_bg():
    img = Image.new("RGB", (W, H))
    d = ImageDraw.Draw(img)
    for y in range(H):
        k = y / (H - 1)
        c = tuple(int(BG_TOP[i] + (BG_BOT[i] - BG_TOP[i]) * k) for i in range(3))
        d.line([(0, y), (W, y)], fill=c)
    return img

BG = make_bg()
_font_cache = {}
def font(size):
    if size not in _font_cache:
        _font_cache[size] = ImageFont.truetype(FONT, size)
    return _font_cache[size]

def text_w(s, size):
    f = font(size)
    b = f.getbbox(s)
    return b[2] - b[0]

def put_text(layer, s, cy, size, color, alpha, dy=0):
    if alpha <= 0.003:
        return
    d = ImageDraw.Draw(layer)
    f = font(size)
    b = f.getbbox(s)
    tw = b[2] - b[0]
    th = b[3] - b[1]
    x = (W - tw) / 2 - b[0]
    y = cy - th / 2 - b[1] + dy
    d.text((x, y), s, font=f, fill=(color[0], color[1], color[2], int(255 * alpha)))

def put_line(layer, cy, full_w, thick, color, alpha, prog):
    if alpha <= 0.003 or prog <= 0:
        return
    d = ImageDraw.Draw(layer)
    w = full_w * prog
    x0 = (W - w) / 2
    d.rectangle([x0, cy, x0 + w, cy + thick], fill=(color[0], color[1], color[2], int(255 * alpha)))

def put_panel(layer, box, alpha, prog):
    """box=(x0,y0,x1,y1)；左侧红色竖条随 prog 生长"""
    if alpha <= 0.003:
        return
    x0, y0, x1, y1 = box
    d = ImageDraw.Draw(layer)
    d.rounded_rectangle([x0, y0, x1, y1], radius=18, fill=(C_PANEL[0], C_PANEL[1], C_PANEL[2], int(255 * alpha)))
    h = (y1 - y0) * prog
    d.rectangle([x0, y0, x0 + 8, y0 + h], fill=(C_RED[0], C_RED[1], C_RED[2], int(255 * alpha)))

# ---------------- 卡片定义 ----------------
# 每张卡：dur 秒；items 依次延迟 0.10s 入场（0.42s 淡入+上移）
CARDS = []

CARDS.append({
    "name": "card01",
    "dur": 2.0,
    "texts": [
        ("身边真实踩坑", 640, 46, C_GRAY),
        ("AI 改了十几版", 770, 94, C_WHITE),
        ("还是不对", 930, 152, C_RED),
        ("3 个小时白折腾", 1130, 44, C_GRAY),
    ],
    "lines": [(1040, 5, C_RED)],
})

CARDS.append({
    "name": "card02",
    "dur": 2.0,
    "texts": [
        ("它说这里也改对了", 620, 46, C_GRAY),
        ("第 16 版", 790, 210, C_RED),
        ("才说：字幕轨用错了", 1030, 62, C_WHITE),
    ],
    "lines": [(946, 5, C_GRAY)],
})

CARDS.append({
    "name": "card03",
    "dur": 3.0,
    "texts": [
        ("用错误的基础", 690, 86, C_WHITE),
        ("剪正确的视频", 812, 86, C_WHITE),
        ("只会越改越错", 1046, 96, C_RED),
    ],
    "lines": [(966, 4, C_RED)],
})

CARDS.append({
    "name": "card04",
    "dur": 3.0,
    "texts": [
        ("一直不符合要求", 700, 70, C_WHITE),
        ("先停手", 858, 152, C_RED),
        ("查方向 · 查模板", 1058, 44, C_GRAY),
    ],
    "lines": [(1010, 5, C_GRAY)],
})

CARDS.append({
    "name": "card05",
    "dur": 4.0,
    "texts": [
        ("不改那十几个版本的后一版本", 620, 56, C_WHITE),
        ("拆架子重画", 790, 150, C_RED),
        ("从第 1 版重起，比改第 17 版快", 1010, 44, C_GRAY),
    ],
    "lines": [(940, 5, C_RED)],
})

CARDS.append({
    "name": "card06",
    "dur": 3.0,
    "texts": [
        ("给 AI 一条固定指令", 560, 62, C_WHITE),
    ],
    "lines": [],
    "panel": (96, 690, 984, 1010),
    "panel_texts": [
        ("结尾回复时，用数据告诉我：", 782, 40, C_GRAY),
        ("深度扫描百分比", 880, 54, C_WHITE),
        ("+ 内容范围", 966, 54, C_WHITE),
    ],
    "panel_after": [
        ("让它对「深度」有具体标准", 1108, 44, C_RED),
    ],
})

def render_frame(spec, t):
    base = BG.copy()
    layer = Image.new("RGBA", (W, H), (0, 0, 0, 0))

    # 面板（先画，位于文字下方）
    if spec.get("panel"):
        pa = ease((t - 0.10) / 0.42)
        pp = ease((t - 0.30) / 0.55)
        put_panel(layer, spec["panel"], pa, pp)

    idx = 0
    for (s, cy, size, color) in spec["texts"]:
        dl = 0.10 + idx * 0.10
        a = ease((t - dl) / 0.42)
        put_text(layer, s, cy, size, color, a, dy=(1 - a) * 34)
        idx += 1

    for (cy, thick, color) in spec["lines"]:
        dl = 0.10 + idx * 0.10 + 0.08
        a = ease((t - dl) / 0.35)
        pr = ease((t - dl) / 0.55)
        put_line(layer, cy, 380, thick, color, a, pr)
        idx += 1

    if spec.get("panel_texts"):
        for j, (s, cy, size, color) in enumerate(spec["panel_texts"]):
            dl = 0.34 + j * 0.12
            a = ease((t - dl) / 0.42)
            put_text(layer, s, cy, size, color, a, dy=(1 - a) * 26)

    if spec.get("panel_after"):
        for j, (s, cy, size, color) in enumerate(spec["panel_after"]):
            dl = 0.80 + j * 0.12
            a = ease((t - dl) / 0.42)
            put_text(layer, s, cy, size, color, a, dy=(1 - a) * 26)

    base.paste(layer, (0, 0), layer)
    return base

def render_card(spec, out_path):
    n = int(round(spec["dur"] * FPS))
    cmd = [FF, "-y", "-f", "rawvideo", "-vcodec", "rawvideo",
           "-s", f"{W}x{H}", "-pix_fmt", "rgb24", "-r", str(FPS), "-i", "-",
           "-c:v", "libx264", "-preset", "medium", "-crf", "18",
           "-pix_fmt", "yuv420p", "-movflags", "+faststart", out_path]
    p = subprocess.Popen(cmd, stdin=subprocess.PIPE,
                         stdout=subprocess.DEVNULL, stderr=subprocess.PIPE)
    for i in range(n):
        img = render_frame(spec, i / FPS)
        p.stdin.write(img.tobytes())
    p.stdin.close()
    err = p.stderr.read().decode("utf-8", "ignore")
    rc = p.wait()
    if rc != 0:
        print("FFMPEG FAIL", spec["name"], err[-800:])
        return False
    print(f"{spec['name']}: {n} frames, {os.path.getsize(out_path)/1024:.0f} KB")
    return True

if __name__ == "__main__":
    outdir = sys.argv[1]
    os.makedirs(outdir, exist_ok=True)
    ok = True
    for c in CARDS:
        ok = render_card(c, os.path.join(outdir, c["name"] + ".mp4")) and ok
    print("ALL_OK" if ok else "HAS_FAIL")
