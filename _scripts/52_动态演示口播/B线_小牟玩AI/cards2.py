# -*- coding: utf-8 -*-
"""v3 字卡：11 张，配合 7 个完整语义音频块。"""
import subprocess, sys, os
from PIL import Image, ImageDraw, ImageFont

FF = r"C:\Users\%USERNAME%\.local\bin\ffmpeg.exe"
FONT = r"C:\Windows\Fonts\msyhbd.ttc"
W, H = 1080, 1920
FPS = 30
BG_TOP, BG_BOT = (18, 18, 18), (5, 5, 5)
C_W, C_R, C_G, C_P = (245, 245, 245), (255, 45, 45), (138, 138, 138), (26, 26, 26)

def ease(p):
    p = max(0.0, min(1.0, p)); return p * p * (3 - 2 * p)

def make_bg():
    img = Image.new("RGB", (W, H)); d = ImageDraw.Draw(img)
    for y in range(H):
        k = y / (H - 1)
        d.line([(0, y), (W, y)], fill=tuple(int(BG_TOP[i] + (BG_BOT[i] - BG_TOP[i]) * k) for i in range(3)))
    return img

BG = make_bg()
_fc = {}
def font(s):
    if s not in _fc: _fc[s] = ImageFont.truetype(FONT, s)
    return _fc[s]

def put_text(layer, s, cy, size, color, alpha, dy=0):
    if alpha <= 0.003: return
    f = font(size); b = f.getbbox(s)
    x = (W - (b[2] - b[0])) / 2 - b[0]
    y = cy - (b[3] - b[1]) / 2 - b[1] + dy
    ImageDraw.Draw(layer).text((x, y), s, font=f, fill=(*color, int(255 * alpha)))

def put_line(layer, cy, full_w, thick, color, alpha, prog):
    if alpha <= 0.003 or prog <= 0: return
    w = full_w * prog; x0 = (W - w) / 2
    ImageDraw.Draw(layer).rectangle([x0, cy, x0 + w, cy + thick], fill=(*color, int(255 * alpha)))

def put_panel(layer, box, alpha, prog):
    if alpha <= 0.003: return
    x0, y0, x1, y1 = box; d = ImageDraw.Draw(layer)
    d.rounded_rectangle([x0, y0, x1, y1], radius=18, fill=(*C_P, int(255 * alpha)))
    d.rectangle([x0, y0, x0 + 8, y0 + (y1 - y0) * prog], fill=(*C_R, int(255 * alpha)))

CARDS = [
 {"name": "c01", "dur": 2.2, "texts": [("身边真实踩坑", 640, 46, C_G), ("AI 改了十几版", 770, 94, C_W), ("还是不对", 930, 152, C_R), ("3 个小时白折腾", 1130, 44, C_G)], "lines": [(1040, 5, C_R)]},
 {"name": "c02", "dur": 2.5, "texts": [("它自己说", 660, 48, C_G), ("这里改对了", 790, 100, C_W), ("那里也改对了", 920, 100, C_W), ("逻辑闭环", 1080, 52, C_R)], "lines": []},
 {"name": "c03", "dur": 4.1, "texts": [("它说都改对了", 600, 46, C_G), ("第 16 版", 780, 210, C_R), ("才说：字幕轨用错了", 1030, 60, C_W)], "lines": [(946, 5, C_G)]},
 {"name": "c04", "dur": 4.0, "texts": [("用错误的基础", 680, 86, C_W), ("剪正确的视频", 802, 86, C_W), ("只会越改越错", 1036, 96, C_R)], "lines": [(956, 4, C_R)]},
 {"name": "c05", "dur": 3.0, "texts": [("你只改一处", 700, 76, C_W), ("不会变对", 860, 130, C_R), ("越改越远离", 1050, 44, C_G)], "lines": []},
 {"name": "c06", "dur": 3.5, "texts": [("一直不符合要求", 660, 66, C_W), ("先停手", 820, 152, C_R), ("查方向 · 查模板", 1020, 44, C_G)], "lines": []},
 {"name": "c07", "dur": 3.0, "texts": [("别在错的版本上", 720, 80, C_W), ("继续改", 880, 140, C_R), ("改得越多，错得越远", 1070, 44, C_G)], "lines": []},
 {"name": "c08", "dur": 4.0, "texts": [("不改那十几个版本的后一版本", 620, 52, C_W), ("拆架子重画", 790, 150, C_R), ("从第 1 版重起，比改第 17 版快", 1010, 44, C_G)], "lines": [(940, 5, C_R)]},
 {"name": "c09", "dur": 3.0, "texts": [("给 AI 一条", 700, 80, C_W), ("固定指令", 860, 140, C_R), ("它才知道什么叫「深度」", 1060, 44, C_G)], "lines": []},
 {"name": "c10", "dur": 4.0, "texts": [("结尾回复时", 640, 74, C_W), ("用数据说话", 800, 130, C_R), ("别只说「我改了」", 1000, 46, C_G)], "lines": []},
 {"name": "c12", "dur": 2.2, "texts": [("你用 AI 时", 760, 76, C_W), ("踩过什么坑？", 920, 96, C_R)], "lines": []},
 {"name": "c11", "dur": 4.0, "texts": [("要它报两个数", 560, 62, C_W)], "lines": [],
  "panel": (96, 680, 984, 1000),
  "panel_texts": [("① 深度扫描百分比", 790, 56, C_W), ("② 内容范围", 900, 56, C_W)],
  "panel_after": [("它才有一个具体标准", 1090, 44, C_R)]},
]

def render_frame(spec, t):
    base = BG.copy(); layer = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    if spec.get("panel"):
        put_panel(layer, spec["panel"], ease((t - 0.06) / 0.40), ease((t - 0.24) / 0.55))
    idx = 0
    for (s, cy, size, color) in spec["texts"]:
        a = ease((t - (0.06 + idx * 0.09)) / 0.40)
        put_text(layer, s, cy, size, color, a, dy=(1 - a) * 34); idx += 1
    for (cy, thick, color) in spec["lines"]:
        dl = 0.06 + idx * 0.09 + 0.06
        put_line(layer, cy, 380, thick, color, ease((t - dl) / 0.32), ease((t - dl) / 0.5)); idx += 1
    for j, (s, cy, size, color) in enumerate(spec.get("panel_texts") or []):
        a = ease((t - (0.26 + j * 0.11)) / 0.40)
        put_text(layer, s, cy, size, color, a, dy=(1 - a) * 24)
    for j, (s, cy, size, color) in enumerate(spec.get("panel_after") or []):
        a = ease((t - (0.62 + j * 0.11)) / 0.40)
        put_text(layer, s, cy, size, color, a, dy=(1 - a) * 24)
    base.paste(layer, (0, 0), layer)
    return base

def render_card(spec, out_path):
    n = int(round(spec["dur"] * FPS))
    cmd = [FF, "-y", "-f", "rawvideo", "-vcodec", "rawvideo", "-s", f"{W}x{H}",
           "-pix_fmt", "rgb24", "-r", str(FPS), "-i", "-", "-c:v", "libx264",
           "-preset", "medium", "-crf", "18", "-pix_fmt", "yuv420p",
           "-movflags", "+faststart", out_path]
    p = subprocess.Popen(cmd, stdin=subprocess.PIPE, stdout=subprocess.DEVNULL, stderr=subprocess.PIPE)
    for i in range(n):
        p.stdin.write(render_frame(spec, i / FPS).tobytes())
    p.stdin.close(); err = p.stderr.read().decode("utf-8", "ignore"); rc = p.wait()
    if rc != 0:
        print("FAIL", spec["name"], err[-600:]); return False
    print(f"{spec['name']} {n}f {os.path.getsize(out_path)//1024}KB")
    return True

if __name__ == "__main__":
    od = sys.argv[1]; os.makedirs(od, exist_ok=True)
    ok = all([render_card(c, os.path.join(od, c["name"] + ".mp4")) for c in CARDS])
    print("ALL_OK" if ok else "HAS_FAIL")
