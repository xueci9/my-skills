# -*- coding: utf-8 -*-
"""v9：PIL逐帧精细渲染 + 语义疏密节奏（作者22:31反馈）。

作者原话：'画面有点糙不够精细' + '疏密度重新设计，一句话一变不行、四五句不变也不行，
该疏疏该密密，整体节奏不能一味快或一味慢'。

两个方向同时改：
1) 精细度：弃 ffmpeg 裸 drawbox/drawtext 硬边，改 PIL 逐帧渲染——抗锯齿圆角卡、
   柔和投影、渐变纸底、精细排版、easeOutBack/easeOutCubic 缓动。
2) 疏密：ASR 67句按语义打 D(密)/M(中)/S(疏)，D单句完整动效、M两句一组、S三四句共用
   一组组件只做呼吸。形成 密-疏-密 的节奏曲线，非全片匀速。

ffmpeg 职责收缩为：PIL帧(rawvideo管道) + 真人画中画crop叠加 + 原音轨copy编码。
真源：asr.json(67句带s/e)；画面比例/构图沿用豆包v3实测(暖白+朱红+右下画中画)。"""
import json, math, os, sys, subprocess
from PIL import Image, ImageDraw, ImageFont

ASR = r"C:/Users/%USERNAME%/Desktop/今日抖音小红书素材/抖音_谋事者AI/11-27_第1次尝试改16版/_中间产物_1127/asr.json"
SRC = r"C:/Users/%USERNAME%/Desktop/成片_口播精剪_149秒_音画同步.mp4"
OUT = r"C:/Users/%USERNAME%/Desktop/样片_动态演示板_v9_精细疏密_20秒.mp4"
W, H, FPS = 1080, 1920, 30
DUR = 20.0
FB = "C:/Windows/Fonts/msyhbd.ttc"
FR = "C:/Windows/Fonts/msyh.ttc"

RED = (230, 57, 38)
BLUE = (74, 127, 224)
INK = (43, 43, 43)
GREY = (150, 150, 150)
WHITE = (255, 255, 255)
CARD = (255, 255, 255)
SHADOW = (222, 216, 206)

_fc = {}
def font(sz, bold=False):
    k = (sz, bold)
    if k not in _fc:
        _fc[k] = ImageFont.truetype(FB if bold else FR, sz)
    return _fc[k]

T2S = str.maketrans({
    "讓":"让","個":"个","幾":"几","還":"还","對":"对","視":"视","頻":"频","過":"过",
    "與":"与","後":"后","裡":"里","這":"这","騰":"腾","記":"记","錄":"录","輯":"辑",
    "閉":"闭","環":"环","認":"认","錯":"错","場":"场","時":"时","間":"间","問":"问",
    "題":"题","麼":"么","樣":"样","據":"据","關":"关","於":"于","並":"并","說":"说",
    "話":"话","價":"价","錢":"钱","銀":"银","為":"为","從":"从","會":"会","東":"东",
    "開":"开","嚐":"尝","執":"执","機":"机","軟":"软","條":"条","進":"进","點":"点",
    "線":"线","準":"准","備":"备","務":"务","細":"细","沒":"没","況":"况","現":"现",
    "來":"来","舉":"举","發":"发","邏":"逻","覺":"觉","撐":"撑","國":"国","幹":"干",
    "買":"买","應":"应","當":"当","們":"们","數":"数","訴":"诉","範":"范","謀":"谋",
    "違":"违","錯":"错","證":"证","實":"实","氣":"气","還":"还","嘗":"尝","訪":"访",
})
def cn(s):
    return s.translate(T2S)

def ease_out(t):
    t = max(0.0, min(1.0, t)); return 1 - (1 - t) ** 3
def ease_back(t):
    t = max(0.0, min(1.0, t)); c = 1.70158
    return 1 + (c + 1) * (t - 1) ** 3 + c * (t - 1) ** 2
def ease_sine(t):
    t = max(0.0, min(1.0, t)); return -(math.cos(math.pi * t) - 1) / 2

def shadow_card(img, box, radius=22, fill=CARD, border=None, bw=3, off=(6, 8)):
    d = ImageDraw.Draw(img)
    x0, y0, x1, y1 = box
    d.rounded_rectangle((x0+off[0], y0+off[1], x1+off[0], y1+off[1]), radius=radius, fill=SHADOW)
    d.rounded_rectangle(box, radius=radius, fill=fill, outline=border, width=bw)
    return d

def txt(img, s, xy, sz, color=INK, bold=False, anchor="la"):
    ImageDraw.Draw(img).text(xy, s, font=font(sz, bold), fill=color, anchor=anchor)

# ---------- 语义疏密：D密 / M中 / S疏 ----------
# 前20秒对应句0-9：钩子密、代入中、举例中
LEVELS = ["D","D","D","M","M","D","M","M","M","M","S","S","S","D","D","D","M","M","M","M","S","S","S","M","M","S","S","S","S","S","M","M","D","D","D","M","D","D","D","M","D","M","M","S","S","S","S","M","D","D","M","M","M","S","S","S","S","M","M","D","D","D","D","D","M","M","M","M"]
COMPS = ["tracks", "number", "cards", "grid", "list", "tracks", "cards", "number", "grid", "list"]

def build_events(dur):
    segs = json.load(open(ASR, encoding="utf-8"))
    segs = [s for s in segs if s["s"] < dur]
    ev, i = [], 0
    while i < len(segs):
        lv = LEVELS[i] if i < len(LEVELS) else "M"
        span = {"D": 1, "M": 2, "S": 3}[lv]
        grp = segs[i:i+span]
        a, b = grp[0]["s"], min(grp[-1]["e"], dur)
        ev.append({"a": a, "b": b, "lv": lv,
                   "title": cn(grp[0]["t"]),
                   "subs": [cn(g["t"]) for g in grp],
                   "comp": COMPS[len(ev) % len(COMPS)]})
        i += span
    return ev

def cur_event(t, events):
    if not events: return None
    for e in events:
        if e["a"] <= t < e["b"]:
            return e
    if t < events[0]["a"]: return events[0]
    return events[-1]

def sub_at(e, t):
    r = max(0.0, min(0.999999, (t - e["a"]) / max(0.01, e["b"] - e["a"])))
    return e["subs"][min(len(e["subs"]) - 1, int(r * len(e["subs"])))]

# ---------- 组件 ----------
def comp_tracks(img, e, t, p, dense):
    d = ImageDraw.Draw(img)
    n = 3 if dense else 2
    for k in range(n):
        y = 590 + k * 112
        pk = ease_back(max(0, min(1, p * 1.6 - k * 0.18)))
        x = int(90 + (1 - pk) * 900)
        d.rounded_rectangle((x+4, y+6, x+884, y+100), radius=16, fill=SHADOW)
        d.rounded_rectangle((x, y, x+880, y+94), radius=16, fill=WHITE, outline=RED if k == 0 else BLUE, width=3)
        txt(img, ["字幕轨", "音频轨", "视频轨"][k], (x+26, y+30), 30, INK, True)
        cells = 7 if dense else 5
        for g in range(cells):
            gp = ease_out(max(0, min(1, (p * 1.6 - k * 0.18 - 0.2 - g * 0.06) * 4)))
            if gp <= 0: continue
            gx = x + 210 + g * 92
            col = RED if (k == 0 and g == 2) else (RED if k == 0 else BLUE)
            d.rounded_rectangle((gx, y+26, gx+int(74*gp), y+62), radius=8, fill=col)
        if k == 0 and dense and p > 0.7:
            txt(img, "✗", (x+790, y+22), 40, RED, True)

def comp_cards(img, e, t, p, dense):
    d = ImageDraw.Draw(img)
    for k in range(2 if dense else 1):
        pk = ease_back(max(0, min(1, p * 1.5 - k * 0.2)))
        x = int(90 + (1 - pk) * 900); y = 600 + k * 128
        shadow_card(img, (x, y, x+880, y+108), 18, WHITE, RED if k == 0 else BLUE, 3)
        d.rounded_rectangle((x+22, y+36, x+22+int(800*ease_out(max(0,p-k*0.2))), y+76), radius=10,
                            fill=RED if k == 0 else BLUE)

def comp_number(img, e, t, p, dense):
    d = ImageDraw.Draw(img)
    shadow_card(img, (330, 590, 750, 800), 24, WHITE, RED, 4)
    stages = ["1.0", "1.3", "1.6"] if dense else ["1.0", "1.6"]
    q = min(len(stages)-1, int(p * len(stages)))
    sz = 96 + int(6 * math.sin(t * 3))
    txt(img, stages[q], (540, 632), sz, RED, True, "ma")

def comp_grid(img, e, t, p, dense):
    d = ImageDraw.Draw(img)
    rows, cols = (2, 6) if dense else (1, 6)
    for r in range(rows):
        for c in range(cols):
            k = r * cols + c
            gp = ease_out(max(0, min(1, (p * 1.8 - k * 0.055) * 4)))
            if gp <= 0: continue
            col = RED if (k % 3 == 0) else BLUE
            x, y = 160 + c * 130, 600 + r * 142
            d.rounded_rectangle((x, y, x+int(108*gp), y+int(122*gp)), radius=12, fill=col)

def comp_list(img, e, t, p, dense):
    d = ImageDraw.Draw(img)
    items = ["先停手", "看方向", "拆架子重画"] if dense else ["先停手", "看方向"]
    for k, it in enumerate(items):
        pk = ease_back(max(0, min(1, p * 1.6 - k * 0.22)))
        if pk <= 0: continue
        x = int(90 + (1 - pk) * 800); y = 610 + k * 132
        txt(img, f"0{k+1}", (x, y), 46, RED, True)
        txt(img, it, (x+96, y+4), 42, INK, True)

COMPS_FN = {"tracks": comp_tracks, "cards": comp_cards, "number": comp_number,
            "grid": comp_grid, "list": comp_list}

def render_frame(t, events):
    img = Image.new("RGB", (W, H), (247, 243, 236))
    d = ImageDraw.Draw(img)
    # 渐变纸底
    for y in range(0, H, 4):
        f = y / H
        d.line((0, y, W, y), fill=(int(247+8*f), int(243+9*f), int(236+11*f)), width=4)
    # 顶部进度条
    d.rounded_rectangle((0, 0, int(W * min(1, t / DUR)), 8), radius=4, fill=RED)
    # 顶部胶囊
    shadow_card(img, (48, 84, 236, 142), 28, RED, None, 0, (4, 6))
    txt(img, "真实踩坑", (70, 98), 28, WHITE, True)
    # 期号
    txt(img, "谋事者AI / 第16版", (W-48, 104), 24, GREY, False, "ra")

    e = cur_event(t, events)
    if e:
        dense = e["lv"] == "D"
        p = max(0, min(1, (t - e["a"]) / max(0.5, (e["b"] - e["a"]) * 0.55)))
        # 文字层：主标题（密=大+弹入，疏=小+淡入）
        sz = 74 if dense else (60 if e["lv"] == "M" else 50)
        pk = ease_back(p) if dense else ease_out(p)
        ty = int(480 - 60 * pk)
        txt(img, e["title"], (70, ty), sz, INK, True)
        # 下划线生长
        ul = 70 + int((sz * len(e["title"]) * 0.92 + 40) * ease_out(p))
        d.rounded_rectangle((70, ty + sz + 24, ul, ty + sz + 32), radius=4, fill=RED)
        # 组件
        COMPS_FN[e["comp"]](img, e, t, p, dense)

    # 画中画框（ffmpeg将原片crop叠加到框内 701,1190,333x495）
    shadow_card(img, (697, 1186, 1040, 1691), 20, WHITE, RED, 5, (8, 10))
    # 直播标移到框外上方，避免被overlay盖住
    d.rounded_rectangle((925, 1138, 1030, 1178), radius=12, fill=RED)
    txt(img, "直播中", (940, 1143), 24, WHITE, True)
    # 底部字幕条 + 当前句
    d.line((48, 1790, W-48, 1790), fill=RED, width=3)
    if e:
        txt(img, sub_at(e, t), (W//2, 1824), 38, INK, False, "ma")
    return img

def main():
    if not os.path.isfile(SRC): print("SRC_MISSING"); sys.exit(2)
    if not os.path.isfile(ASR): print("ASR_MISSING"); sys.exit(2)
    events = build_events(DUR)
    print("EVENTS", len(events), [(e["lv"], e["comp"], round(e["b"]-e["a"],1)) for e in events])
    # ffmpeg：rawvideo管道收PIL帧 + 画中画crop叠加 + 音轨copy
    fc = ("[1:v]crop=680:960:200:330,scale=333:495,setsar=1[pip];"
          "[0:v][pip]overlay=701:1190:enable='gte(t,0)'[v]")
    cmd = ["ffmpeg", "-y", "-v", "error",
           "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
           "-i", SRC,
           "-filter_complex", fc, "-map", "[v]", "-map", "1:a:0",
           "-c:v", "libx264", "-preset", "veryfast", "-crf", "19",
           "-pix_fmt", "yuv420p", "-r", str(FPS), "-c:a", "copy", "-t", str(DUR), OUT]
    p = subprocess.Popen(cmd, stdin=subprocess.PIPE, stdout=subprocess.DEVNULL, stderr=subprocess.PIPE)
    n = int(DUR * FPS)
    for i in range(n):
        t = i / FPS
        img = render_frame(t, events)
        p.stdin.write(img.tobytes())
        if i % 150 == 0: print("frame", i, "/", n)
    p.stdin.close()
    err = p.stderr.read().decode("utf-8", "replace")
    rc = p.wait()
    if rc: print("FFMPEG_FAIL", err[-3000:]); sys.exit(rc)
    print("OUT", OUT, os.path.getsize(OUT), "bytes")

if __name__ == "__main__":
    main()
