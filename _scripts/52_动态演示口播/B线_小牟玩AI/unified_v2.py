# -*- coding: utf-8 -*-
"""
谋事者AI 账号 · 暖白极简版 · 动态演示口播 v2
基线：42号 skill《三线合一统一产线》v2 口径
取长：
  小牟玩AI —— 对角线版式 / 密度条 / 版本计数条 / alpha 阶梯 / 4 张循环噪点
  谋事者AI —— 暖白体系 / 句内 55% / 字号随档 / 三轨信息可视化 / 音轨 copy
  Loomy   —— 纵向擦除（下→上）/ 框架层三层常驻
2026-11-28
"""
import math, subprocess, sys, os, random
from PIL import Image, ImageDraw, ImageFont, ImageFilter

W, H, FPS = 1080, 1920, 30
SRC = r"C:\Users\%USERNAME%\Desktop\成片_口播精剪_149秒_音画同步.mp4"
OUT = r"C:\Users\%USERNAME%\Desktop\样片_谋事者AI_新版_20秒.mp4"
T0, T1 = 0.0, 20.0
FF = r"C:\Users\%USERNAME%\.local\bin\ffmpeg.exe"
FONT = r"C:\Windows\Fonts\msyhbd.ttc"

# ---------------- 色板（谋事者AI 暖白体系）----------------
BG      = (247, 244, 237)   # 暖白底
CARD    = (255, 255, 255)   # 卡片白
INK     = (31, 42, 61)      # 深墨
INK2    = (92, 104, 124)    # 次墨
BLUE    = (91, 155, 213)    # 天蓝（主结构色 · 规范卡）
BLUE_D  = (62, 111, 168)    # 深蓝（细线条）
CORAL   = (226, 82, 73)     # 珊瑚红（只给"错/不对"语义）
AMBER   = (229, 156, 47)    # 琥珀（辅助强调）
LINE    = (223, 228, 234)   # 浅灰线
LINE_D  = (203, 210, 220)

# ---------------- 字体（先定义后使用）----------------
def Ft(sz):
    return ImageFont.truetype(FONT, sz)

F_S   = Ft(116)   # S 档大字
F_M   = Ft(76)    # M 档主词
F_D   = Ft(58)    # D 档标题（越密越小）
F_NUM = Ft(196)
F_UNIT= Ft(60)
F_LIST= Ft(44)
F_LIS2= Ft(28)
F_SUB = Ft(50)
F_BAD = Ft(26)
F_CT  = Ft(40)
F_CB  = Ft(29)
F_TK  = Ft(28)

# ---------------- 分镜（ASR 真句界）----------------
SHOTS = [
 dict(t0=0.37, t1=2.53,  lv="S", kind="hero",   a="改一个东西", sub="你有没有让AI改一个东西"),
 dict(t0=2.53, t1=4.53,  lv="D", kind="tracks", a="改乱了",     sub="他改了十几版还不对的情况"),
 dict(t0=4.53, t1=6.51,  lv="D", kind="num",    a="3-4", b="小时", a2="白折腾", sub="三四个小时白折腾"),
 dict(t0=6.51, t1=9.85,  lv="M", kind="list",   a="翻记录，看这三处",
      items=["你让它改最多的","那个东西","现在还在不在"], sub="你现在能翻记录的话"),
 dict(t0=9.85, t1=11.97, lv="M", kind="hero2",  a="改得最多", b="那一个", sub="你让AI改的最多的一个东西"),
 dict(t0=11.97,t1=17.13, lv="M", kind="inset",  a="昨天那条口播", b="我让它修", sub="就像我拿我自己来举例"),
 dict(t0=17.13,t1=19.11, lv="M", kind="inset",  a="昨天发的那条", b="就是它", sub="就是我昨天发的那个视频"),
 dict(t0=19.11,t1=20.00, lv="S", kind="hero",   a="它说改对了", sub=""),
]
for i, s in enumerate(SHOTS):
    if i + 1 < len(SHOTS):
        s["t1"] = SHOTS[i + 1]["t0"]
SHOTS[-1]["t1"] = T1

# ---------------- 背景素材（预生成一次）----------------
def soft_blob(cx, cy, rx, ry, col, peak):
    im = Image.new("L", (W, H), 0)
    d = ImageDraw.Draw(im)
    d.ellipse([cx - rx, cy - ry, cx + rx, cy + ry], fill=peak)
    im = im.filter(ImageFilter.GaussianBlur(190))
    lay = Image.new("RGBA", (W, H), col + (0,))
    lay.putalpha(im)
    return lay

print("生成背景缓存...")
# 光晕/收光：圆心全部在画外或贴近边缘（42号 §十一.23：半径小会露同心环）
HALO_BLUE = soft_blob(-120, 260, 900, 900, (91, 155, 213), 26)   # 左上出画蓝晕
HALO_AMBER= soft_blob(1180, 1980, 760, 760, (229, 156, 47), 14)  # 右下出画暖光
# 四角收光（中心亮边缘略沉，暖灰）
_vig = Image.new("L", (W, H), 0)
_vd = ImageDraw.Draw(_vig)
_vd.ellipse([-260, -420, W + 260, H + 420], fill=255)
_vig = _vig.filter(ImageFilter.GaussianBlur(210))
VIGN = Image.new("RGBA", (W, H), (118, 108, 92, 0))
VIGN.putalpha(Image.eval(_vig, lambda v: int((255 - v) * 0.075)))

_rng = random.Random(20261128)
def noise_tile():
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    px = im.load()
    for _ in range(7000):
        x = _rng.randrange(W); y = _rng.randrange(H)
        v = _rng.randrange(196, 226)          # 比底色略暗的暖点
        px[x, y] = (v, v - 2, v - 6, _rng.randrange(3, 8))
    return im
NOISE = [noise_tile() for _ in range(4)]

def bg(t, shot):
    im = Image.new("RGBA", (W, H), BG + (255,))
    # 异频微动（42号 §8.8：同频会"整张图在闪"）
    dx = int(14 * math.sin(t * 0.12))
    dy = int(10 * math.sin(t * 0.09 + 0.3))
    im.alpha_composite(HALO_BLUE, (dx, dy))
    im.alpha_composite(HALO_AMBER, (-dx // 2, -dy // 2))
    im.alpha_composite(VIGN, (0, 0))
    im.alpha_composite(NOISE[int(t * 4) % 4], (0, 0))
    return im

# ---------------- 缓动 ----------------
def ease_out(p):
    p = max(0.0, min(1.0, p))
    return 1 - (1 - p) ** 3

def ease_back(p, c=1.70158):
    p = max(0.0, min(1.0, p))
    return 1 + (c + 1) * (p - 1) ** 3 + c * (p - 1) ** 2

def tw(d, s, f):
    return d.textlength(s, font=f)

# ---------------- 组件 ----------------
def comp_hero(im, d, t, shot, p, size=None, fs=None):
    """S 档大字：逐字浮现 + 蓝竖标 + 底线（左对齐，对角线起点）"""
    a = shot["a"]
    f = fs or F_S
    e = ease_out(p)
    x0 = 96
    y = 620 - 22 * e
    acc = 0.0
    for i, ch in enumerate(a):
        cp = ease_back((p - i * 0.045) / 0.42)
        if cp <= 0:
            continue
        cw = tw(d, ch, f)
        yy = y + (1 - cp) * 44
        raw = a[i]
        d.text((x0 + acc, yy), ch, font=f, fill=INK + (int(255 * min(1, cp)),))
        acc += cw
    total = tw(d, a, f)
    lw = total * ease_out((p - 0.16) / 0.45)
    d.line([(x0, y + 152), (x0 + lw, y + 152)], fill=BLUE + (255,), width=6)   # 偶数宽
    d.line([(64, y - 34), (64, y + 152)], fill=BLUE_D + (150,), width=4)
    return im

def comp_hero2(im, d, t, shot, p):
    """M 档双色：主词深墨 / 次词珊瑚红（只给"错"的语义）"""
    a, b = shot["a"], shot["b"]
    e = ease_out(p)
    x = 96
    d.text((x, 540 - 20 * e), a, font=F_M, fill=INK + (int(255 * ease_out(p / 0.30)),))
    p2 = ease_back((p - 0.26) / 0.42)
    if p2 > 0:
        d.text((x, 660), b, font=F_M, fill=CORAL + (int(255 * min(1, p2)),))
    wa = tw(d, a, F_M)
    lw = max(wa, 300) * ease_out(p / 0.45)
    d.line([(x, 516), (x + lw, 516)], fill=BLUE + (255,), width=6)
    d.line([(64, 486), (64, 700)], fill=BLUE_D + (150,), width=4)
    return im

def comp_tracks(im, d, t, shot, p):
    """D 档三轨条：把"改乱了"画成看得见的错乱（信息可视化，不是装饰）"""
    d.text((96, 452), shot["a"], font=F_D, fill=INK + (int(255 * ease_out(p / 0.30)),))
    d.line([(96, 536), (96 + 220 * ease_out(p / 0.45), 536)], fill=BLUE + (255,), width=6)
    rows = [("字幕轨", 12, CORAL), ("音频轨", 9, BLUE), ("视频轨", 7, BLUE)]
    for i, (name, n, col) in enumerate(rows):
        yy = 596 + i * 118
        cp = ease_out((p - 0.10 - i * 0.09) / 0.38)
        if cp <= 0:
            continue
        a255 = int(255 * min(1, cp))
        d.rounded_rectangle([96, yy, 984, yy + 96], radius=14,
                            fill=CARD + (a255,), outline=LINE + (a255,), width=2)
        d.text((124, yy + 32), name, font=F_TK, fill=INK + (a255,))
        for k in range(n):
            kp = ease_out((p - 0.16 - i * 0.09 - k * 0.018) / 0.34)
            if kp <= 0:
                continue
            x0 = 292 + k * 56
            hh = int(38 * min(1, kp))
            d.rounded_rectangle([x0, yy + 48 - hh // 2, x0 + 40, yy + 48 + hh // 2],
                                radius=6, fill=col + (int(240 * min(1, kp)),))
    bp = ease_out((p - 0.62) / 0.35)
    if bp > 0:
        d.text((96, 966), "十几版了，还不对", font=F_D, fill=CORAL + (int(255 * bp),))
    d.line([(64, 440), (64, 1020)], fill=BLUE_D + (150,), width=4)
    return im

def comp_num(im, d, t, shot, p):
    """D 档数字 + 小时刻度条：三四个小时白折腾，看得见耗掉多少"""
    d.text((96, 448), "打磨耗时", font=F_TK, fill=BLUE + (255,))
    e = ease_out(p)
    val = 4 * ease_out((p - 0.05) / 0.40)
    s = "3-%d" % int(round(val)) if val < 3.6 else "3-4"
    if val < 0.35:
        s = "0"
    d.text((96, 500 - 26 * e), s, font=F_NUM, fill=BLUE + (255,))
    wn = tw(d, s, F_NUM)
    up = ease_back((p - 0.28) / 0.40)
    if up > 0:
        d.text((96 + wn + 18, 640), shot["b"], font=F_UNIT, fill=INK + (int(255 * min(1, up)),))
    # 24 格小时刻度：亮 8 格 = 耗掉的
    d.text((96, 800), "按小时算，就这么没了", font=F_TK, fill=INK2 + (255,))
    for i in range(24):
        xxx = 96 + i * 37
        on = i < 8
        cp = ease_out((p - 0.34 - i * 0.012) / 0.30)
        if cp <= 0:
            continue
        col = CORAL if on else LINE
        d.rounded_rectangle([xxx, 856, xxx + 26, 900], radius=5,
                            fill=col + (int(240 * min(1, cp)),))
    p2 = ease_back((p - 0.55) / 0.38)
    if p2 > 0:
        d.text((96, 936), shot["a2"], font=F_M, fill=CORAL + (int(255 * min(1, p2)),))
    d.line([(64, 434), (64, 1030)], fill=BLUE_D + (150,), width=4)
    return im

def comp_list(im, d, t, shot, p):
    """M 档清单：逐行上浮，行距大（疏的中段）
    注：小标不得与底部字幕重复（42号 §十一.11）"""
    d.text((96, 452), "翻记录，看这三处", font=F_TK, fill=BLUE + (255,))
    y0 = 520
    for i, it in enumerate(shot["items"]):
        cp = ease_out((p - 0.12 - i * 0.13) / 0.42)
        if cp <= 0:
            continue
        a255 = int(255 * min(1, cp))
        y = y0 + i * 160 + (1 - min(1, cp)) * 32
        d.text((96, y), "%02d" % (i + 1), font=F_LIS2, fill=BLUE + (a255,))
        d.text((160, y - 10), it, font=F_LIST, fill=INK + (a255,))
        d.line([(96, y + 86), (96 + 700 * ease_out((p - 0.18 - i * 0.13) / 0.45), y + 86)],
               fill=LINE_D + (a255,), width=2)
    d.line([(64, 434), (64, 1010)], fill=BLUE_D + (150,), width=4)
    return im

def comp_inset(im, d, t, shot, p):
    """M 档旧画面插屏卡：白卡 + 缩略图位 + 元信息（卡内不重复口播）"""
    e = ease_out(p / 0.42)
    bx0, by0, bx1, by1 = 96, 420, 984, 900
    yy = by0 + (1 - e) * 28
    sc = 0.95 + 0.05 * e
    cw, chh = (bx1 - bx0), (by1 - by0)
    card = Image.new("RGBA", (cw, chh), (0, 0, 0, 0))
    cd = ImageDraw.Draw(card)
    a255 = int(250 * e)
    # 极浅阴影（阴影与卡体同尺寸+偏移，Loomy 坑）
    sh = Image.new("RGBA", (cw + 24, chh + 24), (0, 0, 0, 0))
    sd = ImageDraw.Draw(sh)
    sd.rounded_rectangle([0, 0, cw + 15, chh + 15], radius=22, fill=(120, 110, 92, int(26 * e)))
    sh = sh.filter(ImageFilter.GaussianBlur(14))
    cd.rounded_rectangle([0, 0, cw - 1, chh - 1], radius=20, fill=CARD + (a255,),
                         outline=LINE + (a255,), width=2)
    # 左：缩略图位
    tx0, ty0, tx1, ty1 = 28, 28, 268, 268
    cd.rounded_rectangle([tx0, ty0, tx1, ty1], radius=12, fill=(236, 240, 245, a255),
                         outline=LINE_D + (a255,), width=2)
    for k in range(4):
        cd.line([(tx0 + 30, ty0 + 60 + k * 44), (tx1 - 30, ty0 + 60 + k * 44)],
                fill=(206, 214, 224, a255), width=6)
    cd.text((tx0 + 30, ty1 - 42), "旧视频帧", font=F_BAD, fill=INK2 + (a255,))
    # 右：标题 + 元信息
    cd.text((300, 34), shot["a"], font=F_CT, fill=INK + (a255,))
    cd.text((300, 96), shot["b"], font=F_CB, fill=BLUE_D + (a255,))
    cd.line([(300, 144), (cw - 32, 144)], fill=LINE + (a255,), width=2)
    cd.text((300, 166), "来源：昨天的成片 · 真人出镜", font=F_CB, fill=INK2 + (a255,))
    cd.text((300, 206), "换素材 → 改素材表一行", font=F_CB, fill=INK2 + (a255,))
    cd.text((300, 246), "状态：改了 16 版 · 仍不对", font=F_CB, fill=CORAL + (a255,))
    # 中分隔线：把"信息区"与"演示位"分开，卡内不留空洞
    cd.line([(28, 316), (cw - 28, 316)], fill=LINE + (a255,), width=2)
    # 演示位（占满下区，不是贴底一条）
    cd.rounded_rectangle([28, 336, cw - 28, chh - 26], radius=12,
                         fill=(247, 249, 251, a255), outline=LINE_D + (a255,), width=2)
    cd.text((52, 356), "演示位", font=F_BAD, fill=BLUE_D + (a255,))
    cd.text((52, 396), "这条视频的旧画面，将插在这里", font=F_CB, fill=INK2 + (a255,))
    if sc != 1.0:
        card = card.resize((int(cw * sc), int(chh * sc)), Image.LANCZOS)
        ox = bx0 + (cw - card.width) // 2
        oy = int(yy) + (chh - card.height) // 2
    else:
        ox, oy = bx0, int(yy)
    im.alpha_composite(sh, (ox - 12, oy - 12))
    im.alpha_composite(card, (ox, oy))
    # 左侧竖标
    d.line([(64, 404), (64, 916)], fill=BLUE_D + (150,), width=4)
    return im

COMPS = {
    "hero": comp_hero,
    "hero2": comp_hero2,
    "tracks": comp_tracks,
    "num": comp_num,
    "list": comp_list,
    "inset": comp_inset,
}

# ---------------- 框架层（全片常驻 · Loomy 原则）----------------
def frame_layer(im, t, shot):
    d = ImageDraw.Draw(im)
    lv = shot["lv"]
    # 顶部胶囊
    label = {"D": "高清演示 · 逐句推进", "M": "中段 · 慢下来", "S": "留白 · 一句一屏"}[lv]
    tl = tw(d, label, F_BAD)
    pw = tl + 86
    d.rounded_rectangle([58, 96, 58 + pw, 96 + 56], radius=28, fill=CARD + (240,),
                        outline=LINE + (255,), width=2)
    d.ellipse([78, 116, 92, 130], fill=BLUE + (255,))
    d.text((106, 113), label, font=F_BAD, fill=INK + (240,))
    # 密度条：D=4 M=2 S=1（视觉轴，看得见的疏密）
    lit = {"D": 4, "M": 2, "S": 1}[lv]
    for i in range(4):
        x0 = 58 + i * 44
        col = BLUE if i < lit else (232, 236, 241)
        d.rounded_rectangle([x0, 186, x0 + 32, 204], radius=5, fill=col + (255,))
    # 右上角标（不压右下小窗）
    tag = "谋事者AI / 第16版"
    t2 = tw(d, tag, F_BAD)
    d.text((W - 58 - t2, 108), tag, font=F_BAD, fill=INK2 + (200,))
    # 底部字幕：深墨字 + 白底圆角条
    sub = shot["sub"]
    if sub:
        n = len(sub)
        size = 50 if n <= 15 else 44
        f = Ft(size)
        t3 = tw(d, sub, f)
        bx0 = max(48, (W - t3) / 2 - 36)
        bx1 = min(W - 48, (W + t3) / 2 + 36)
        d.rounded_rectangle([bx0, 1742, bx1, 1838], radius=16, fill=CARD + (238,))
        d.text(((W - t3) / 2, 1754), sub, font=f, fill=INK + (255,))
    # 进度线
    pgs = (t - T0) / (T1 - T0)
    d.rounded_rectangle([0, H - 10, int(W * pgs), H - 2], radius=4, fill=BLUE + (255,))
    return im

def render_main(t, idx):
    shot = SHOTS[idx]
    im = bg(t, shot)
    d = ImageDraw.Draw(im)
    span = max(0.001, shot["t1"] - shot["t0"])
    p_raw = (t - shot["t0"]) / span
    p = min(1.0, p_raw / 0.55)          # 句内动画只占前 55%，后 45% 静止给读字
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
            prev = render_main(SHOTS[i]["t0"] - 0.02, i - 1)
            k = ease_out(el / WIPE)
            # 纵向擦除：新画面从下往上推入（贴合抖音上滑手势）
            edge = int(H * k)
            out = prev.copy()
            if edge > 0:
                out.paste(cur.crop((0, H - edge, W, H)), (0, H - edge))
            if 0 < edge < H:
                dd = ImageDraw.Draw(out)
                dd.line([(0, H - edge), (W, H - edge)], fill=BLUE + (150,), width=8)
            return out.convert("RGB")
    return cur.convert("RGB")

def self_check():
    """下线闸门：组件内文字不得与底部字幕重复。
    42号 §十一.11 这个坑在 v1、v2 各犯一次（第 2 次），根因是"靠人眼记"，
    故固化为机器检查：完全包含且长度 ≥ max(4, 0.6×字幕长) 即判重复。
    """
    bad = []
    for s in SHOTS:
        sub = s.get("sub", "")
        if not sub:
            continue
        cands = [s.get("a", ""), s.get("b", ""), s.get("a2", "")] + list(s.get("items", []))
        for c in cands:
            if not c:
                continue
            if (c in sub or sub in c) and len(c) >= max(4, 0.6 * len(sub)):
                bad.append((s["t0"], c, sub))
    return bad

def main():
    bad = self_check()
    if bad:
        print("SELF_CHECK_FAIL 组件文字与字幕重复：", flush=True)
        for b in bad:
            print("  t=%.2f  组件[%s]  字幕[%s]" % b, flush=True)
        sys.exit(2)
    print("self_check OK", flush=True)
    n = int((T1 - T0) * FPS)
    print("frames", n, flush=True)
    cmd = [FF, "-y", "-v", "error",
           "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
           "-ss", str(T0), "-i", SRC,
           "-filter_complex",
           "[1:v]crop=680:960:200:330,scale=333:495,setsar=1,"
           "pad=345:507:6:6:color=0xFFFFFF,"
           "drawbox=x=0:y=0:w=iw:h=ih:color=0x5B9BD5@1.0:t=5[pip];"
           "[0:v][pip]overlay=694:1184[v]",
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
