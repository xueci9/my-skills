# -*- coding: utf-8 -*-
"""
谋事者AI · v10 ｜ v8/v9 之上只做 §8.11 的书面补位方案（横向占用）
════════════════════════════════════════════════════════════
v9 实测：R/L 0.04–0.72，6 镜中 4 镜 FAIL。根因＝右半只有"线"没有"面"。
本版按 skill §8.11「待落地的补位方案」逐镜补深色面：
  num  → 浅格加深描边 + 右端 ≈4h 深墨标注
  stack→ 每行右侧 x620–996 检查条（浅槽+红填充）
  pair → 卡内右端竖向状态条 + 底部右对齐对比行、行槽加深
  card → 卡内右侧 02:29 时间戳大字 + 分隔线
  hero2→ 右侧大问号（深色反诘）+ 说明
版式/字号/时序/配色零改动。

原 v7 说明：版式 = v4 原封不动（用户认可的那版），只换"质地"
════════════════════════════════════════════════════════════
【这一版的原则】不碰版式。v4 的所有坐标、字号、层级一律保留。
只做四项质地升级，每项都有实测依据，不是感觉：

1) 字体  微软雅黑 Bold → 思源黑体 Bold（SourceHanSansCNBold）
  依据：Loomy 规范卡写明"思源黑体 Bold/Regular"；系统字体目录实测存在。
       微软雅黑笔画圆钝粗壮，思源更锐利，中文字面更"瘦高"。

2) 颗粒  6000 点稀疏撒点（覆盖 0.3%，等于没做）→ 逐像素高斯噪点 σ=6
  依据：三条片实测"高频细节"指标 Loomy=17.03 / 谋事者v13=3.32 / 我v4=3.72。
       σ 标定实验：原帧 4.36 → σ5=15.46 / σ6=17.67 / σ8=21.89。取 6。

3) 背景  单层暖晕 → 粉/橘/蓝三层异频呼吸（超出画面的圆心）
  依据：谋事者 v11 §4 三层光晕 alpha70–115 / blur150–170 / 异频 0.12+0.09。
       alpha 按我的暖底 #F6EFE3 下调到 45–80，避免偏粉。

4) 小窗  蓝直角框 → 圆角 24 + 红框 4px + 右上「直播中」胶囊
  依据：Loomy 规范卡"圆角 24px、红描边 4px、右上内侧直播中胶囊"，五份样片一致。

5) 编码  crf19/978kb/s → crf16
  依据：Loomy 3877kb/s、yuvj420p(pc)。噪点会把码率自然推高，crf 同步放宽。

6) 动态  内容层整体 ±3px / 周期 4s 浮动（v5 已验证能过动态判据）

被明确否掉的东西（不写进来）：
  ✗ 书脊轴线、内容下移、卡片加高（v6 试过，用户判定"排版丢了"）
  ✗ 16 段刻度尺（需要解释的填充 = 装饰）
  ✗ 蓝直角小窗、深墨字 (30,27,23)

2026-11-28
"""
import math, subprocess, sys, os, random
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter

W, H, FPS = 1080, 1920, 30
SRC = r"C:\Users\%USERNAME%\Desktop\成片_口播精剪_149秒_音画同步.mp4"
OUT = r"C:\Users\%USERNAME%\Desktop\样片_谋事者AI_v10_横向补位_20秒.mp4"
PIP_PNG = r"C:\Users\%USERNAME%\AppData\Local\DoubaoWork\User Data\Default\.doubaowork\agent_mode\workspace\.sessions\38456948741251330\agents\m_0cwG7rI1sWK\pip_frame_v8.png"
T0, T1 = 0.0, 20.0
FF = r"C:\Users\%USERNAME%\.local\bin\ffmpeg.exe"

F_BOLD = r"C:\Windows\Fonts\SourceHanSansCNBold.ttf"
F_REG  = r"C:\Windows\Fonts\SourceHanSansCNRegular.ttf"

# ---- 口播所指那条（11-26 已发布）的海报（旧画面演示位真图）----
# 真源：11-26 已发布那条的抖音封面（免费AI上岗第一天·第10期，152s=02:32）
# 口播于 11-27 19:44 录制，其中的"昨天"= 11-26 发布的这条，故不用 11-27 封面（那是本条自己的）
POSTER = r"C://Users//%USERNAME%//Desktop//今日抖音小红书素材//抖音_谋事者AI//11-26_Loomy上岗第一天//封面_抖音//第10条_Loomy上岗_封面_竖版3比4.png"

# ---- 色板：仍取自封面（不改，这是账号真源）----
BG    = (246, 239, 227)
CARD  = (252, 247, 238)
INK   = (43, 40, 35)       # 由 (30,27,23) 提亮到 43 档：暖白底上纯黑对比过硬，43 更"纸"
INK2  = (110, 96, 82)
RED   = (184, 78, 50)
RED_D = (146, 58, 36)
BLUE  = (94, 133, 168)     # #5E85A8（S44% V66%，和谐条款合格样本）
BLUE_D= (70, 104, 134)
LINE  = (222, 210, 192)

def Ft(sz, bold=True):
    return ImageFont.truetype(F_BOLD if bold else F_REG, sz)

F_H1 = Ft(132); F_H2 = Ft(112); F_N = Ft(210)
F_L  = Ft(94);  F_M  = Ft(58);  F_S = Ft(44)
F_SUB= Ft(48, False); F_T = Ft(26, False); F_T2 = Ft(30)

def _poster_tile(w=180, h=240, r=10):
    """裁成 3:4 整张（不裁掉海报上的字），圆角遮罩；失败返回 None。"""
    if not os.path.exists(POSTER):
        return None
    try:
        im = Image.open(POSTER).convert("RGB")
    except Exception:
        return None
    sw, sh = im.size
    scale = min(w / sw, h / sh)
    im = im.resize((max(1, int(sw * scale)), max(1, int(sh * scale))), Image.LANCZOS)
    tile = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    tile.paste(im, ((w - im.size[0]) // 2, (h - im.size[1]) // 2))
    mask = Image.new("L", (w, h), 0)
    ImageDraw.Draw(mask).rounded_rectangle([0, 0, w - 1, h - 1], radius=r, fill=255)
    tile.putalpha(mask)
    return tile

POSTER_TILE = _poster_tile()

SHOTS = [
 dict(t0=0.37, t1=2.53,  lv="S", kind="hero",  a="改一个东西", tag="第 1 版", sub="你有没有让AI改一个东西"),
 dict(t0=2.53, t1=4.53,  lv="D", kind="wrong", a="还不对", tag="第 16 版", sub="他改了十几版还不对的情况"),
 dict(t0=4.53, t1=6.51,  lv="D", kind="num",   a="3-4", b="小时", a2="白折腾", tag="按小时算", sub="三四个小时白折腾"),
 dict(t0=6.51, t1=9.85,  lv="M", kind="stack", tag="翻记录，看这三处",
      items=["你让它改最多的","那个东西","现在还在不在"], sub="你现在能翻记录的话"),
 dict(t0=9.85, t1=11.97, lv="M", kind="pair",  a="改得最多", b="那一个", tag="我说的就是我", sub="你让AI改的最多的一个东西"),
 dict(t0=11.97,t1=17.13, lv="M", kind="card",  a="11.26 那条口播", b="我让它修", tag="案例", sub="就像我拿我自己来举例"),
 dict(t0=17.13,t1=19.11, lv="M", kind="card",  a="11.26 发的那条", b="就是它", tag="案例", sub="就是我昨天发的那个视频"),
 dict(t0=19.11,t1=20.00, lv="S", kind="hero2", a="它说改对了", a2="你信吗", tag="", sub=""),
]
for i, s in enumerate(SHOTS):
    if i + 1 < len(SHOTS):
        s["t1"] = SHOTS[i + 1]["t0"]
SHOTS[-1]["t1"] = T1

# ══════ 背景：暖白底 + 三层异频光晕 + 逐像素纸纹 ══════
def glow(cx, cy, rx, ry, col, peak, blur):
    im = Image.new("L", (W, H), 0)
    ImageDraw.Draw(im).ellipse([cx - rx, cy - ry, cx + rx, cy + ry], fill=peak)
    im = im.filter(ImageFilter.GaussianBlur(blur))
    lay = Image.new("RGBA", (W, H), col + (0,))
    lay.putalpha(im)
    return lay

# 三个圆心故意出画（负坐标），光从画外来才自然
G_PINK = glow(-180, -200, 620, 620, (255, 232, 236), 72, 150)
G_WARM = glow(600, 220, 1400, 1400, (255, 240, 214), 80, 170)
G_COOL = glow(-160, 1100, 700, 700, (222, 234, 248), 45, 160)

_v = Image.new("L", (W, H), 0)
ImageDraw.Draw(_v).ellipse([-260, -400, W + 260, H + 400], fill=255)
_v = _v.filter(ImageFilter.GaussianBlur(240))
VIGN = Image.new("RGBA", (W, H), (150, 130, 104, 0))
VIGN.putalpha(Image.eval(_v, lambda v: int((255 - v) * 0.05)))   # 由 0.09 减到 0.05（Loomy 更亮）

# 逐像素纸纹：固定种子、灰度噪点（非彩噪），全片一张，像纸不像沙
NOISE = np.random.default_rng(1128).normal(0, 6.0, (H, W, 1)).astype(np.int16)

def bg(t):
    im = Image.new("RGBA", (W, H), BG + (255,))
    # 三层异频漂移（谋事者 v11：0.12 / 0.09 异频，同频会整张闪）
    im.alpha_composite(G_PINK, (int(30 * math.sin(0.12 * t)), int(22 * math.sin(0.09 * t + 0.3))))
    im.alpha_composite(G_WARM, (int(-26 * math.sin(0.10 * t + 1.2)), int(18 * math.sin(0.13 * t))))
    im.alpha_composite(G_COOL, (int(22 * math.sin(0.085 * t + 2.0)), int(-20 * math.sin(0.11 * t + 0.8))))
    im.alpha_composite(VIGN, (0, 0))
    arr = np.asarray(im.convert("RGB"), dtype=np.int16) + NOISE
    return Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8)).convert("RGBA")

def eo(p):
    p = max(0.0, min(1.0, p)); return 1 - (1 - p) ** 3
def eb(p, c=1.70158):
    p = max(0.0, min(1.0, p)); return 1 + (c + 1) * (p - 1) ** 3 + c * (p - 1) ** 2
def tw(d, s, f):
    return d.textlength(s, font=f)

X0 = 84

# ══════ 组件：坐标与 v4 完全一致，仅字色/字体随全局变 ══════
def c_hero(im, d, shot, p, t):
    a = shot["a"]; f = F_H1
    y = 660 - 18 * eo(p)
    acc = 0.0
    for i, ch in enumerate(a):
        cp = eb((p - i * 0.04) / 0.42)
        if cp <= 0: continue
        cw = tw(d, ch, f)
        d.text((X0 + acc, y + (1 - cp) * 42), ch, font=f, fill=INK + (int(255 * min(1, cp)),))
        acc += cw
    total = tw(d, a, f)
    d.rectangle([X0, y + 168, X0 + int(total * eo((p - 0.14) / 0.46)), y + 176], fill=RED + (255,))
    d.rectangle([X0 - 22, y - 34, X0 - 18, y + 176], fill=BLUE + (175,))
    if shot.get("tag"):
        d.text((X0, y - 74), shot["tag"], font=F_T, fill=INK2 + (int(255 * eo(p / 0.3)),))
    # 手段3：末位红点呼吸（表示"还在改"）
    br = 0.55 + 0.45 * (0.5 + 0.5 * math.sin(t * 2 * math.pi / 1.6))
    d.ellipse([X0 + total + 18, y + 164, X0 + total + 28, y + 174], fill=RED + (int(200 * br),))
    return im

def c_hero2(im, d, shot, p, t):
    a = shot["a"]; f = F_H1
    e = eo(p)
    d.text((X0, 676 - 20 * e), a, font=f, fill=RED + (int(255 * eo(p / 0.34)),))
    if shot.get("a2"):
        p2 = eo((p - 0.30) / 0.40)
        if p2 > 0:
            d.text((X0 + 4, 850), shot["a2"], font=F_T2, fill=INK2 + (int(255 * p2),))
    d.rectangle([X0 - 22, 648, X0 - 18, 862], fill=BLUE + (175,))
    # §8.11 补位：右侧大问号（"它说改对了，你信吗"的视觉反诘）
    pq = eo((p - 0.34) / 0.36)
    if pq > 0:
        cx, cy, r = 872, 748, 112
        d.ellipse([cx - r, cy - r, cx + r, cy + r], outline=RED + (int(200 * pq),), width=8)
        fq = Ft(184)
        wq = tw(d, "?", fq)
        d.text((cx - wq / 2, cy - 112), "?", font=fq, fill=RED + (int(230 * pq),))
        cap = "没验证 = 不算改对"
        fc = Ft(30)
        d.text((cx - tw(d, cap, fc) / 2, cy + r + 22), cap, font=fc, fill=INK2 + (int(235 * pq),))
    return im

def c_wrong(im, d, shot, p, t):
    d.text((X0, 470), shot["tag"], font=F_T, fill=INK2 + (int(255 * eo(p / 0.26)),))
    a = shot["a"]; f = F_H1
    cp = eo((p - 0.06) / 0.42)
    if cp > 0:
        d.text((X0, 516 + (1 - cp) * 24), a, font=f, fill=INK + (int(255 * min(1, cp)),))
    w = tw(d, a, f)
    d.rectangle([X0, 682, X0 + int(w * eo((p - 0.28) / 0.34)), 690], fill=RED + (255,))
    for i in range(16):
        tt = eo((p - 0.38 - i * 0.011) / 0.28)
        if tt <= 0: continue
        row, ci = i // 8, i % 8
        xx, yy = X0 + ci * 108, 780 + row * 56
        if i < 13:
            col, al = RED, 245
        elif i == 13:
            br = 0.30 + 0.70 * (0.5 + 0.5 * math.sin(t * 2 * math.pi / 1.2))
            col, al = RED, int(245 * br)
        else:
            col, al = (232, 222, 206), 245
        hh = int(11 * min(1, tt))
        d.rectangle([xx, yy - hh, xx + 28, yy + hh], fill=col + (int(al * min(1, tt)),))
    d.text((X0, 906), "每次都说改好了", font=F_M, fill=RED + (int(255 * eo((p - 0.62) / 0.3)),))
    # §8.11 补位：右侧版次刻度（16 条深色条＝16 版，末 3 条红＝还没对）
    lb = eo((p - 0.30) / 0.34)
    if lb > 0:
        d.text((700, 446), "版次记录 · 16 版", font=Ft(26), fill=INK2 + (int(215 * lb),))
        for i in range(16):
            bi = eo((p - 0.30 - i * 0.012) / 0.26)
            if bi <= 0: continue
            yy = 486 + i * 12.6
            d.rectangle([700, int(yy), 700 + int(296 * bi), int(yy) + 6],
                        fill=INK2 + (int(170 * bi),))
        d.text((996, 694), "每一条 = 一版", font=Ft(26), fill=INK2 + (int(215 * lb),), anchor="ra")
    d.rectangle([X0 - 22, 452, X0 - 18, 980], fill=BLUE + (175,))
    return im

def c_num(im, d, shot, p, t):
    d.text((X0, 452), shot["tag"], font=F_T, fill=INK2 + (int(255 * eo(p / 0.26)),))
    val = 4 * eo((p - 0.04) / 0.38)
    s = "3-%d" % int(round(val)) if val < 3.6 else "3-4"
    if val < 0.32: s = "0"
    d.text((X0, 494 - 14 * eo(p)), s, font=F_N, fill=RED + (255,))
    wn = tw(d, s, F_N)
    if eo((p - 0.26) / 0.38) > 0:
        d.text((X0 + wn + 12, 626), shot["b"], font=F_L, fill=INK + (int(255 * eo((p - 0.26) / 0.38)),))
    for i in range(20):
        tt = eo((p - 0.34 - i * 0.011) / 0.28)
        if tt <= 0: continue
        xx, yy = X0 + i * 38, 796
        if i < 8:
            d.rectangle([xx, yy - 20, xx + 26, yy + 20], fill=RED + (int(245 * min(1, tt)),))
        else:
            d.rectangle([xx, yy - 20, xx + 26, yy + 20], fill=(206, 192, 172) + (int(245 * min(1, tt)),),
                        outline=INK2 + (int(215 * min(1, tt)),), width=2)
    # §8.11 补位：右端 ≈4h 深墨标注（浅格子撑满但压不住，必须补深色面）
    pr = eo((p - 0.46) / 0.32)
    if pr > 0:
        # 右上方读数组：≈4h 大字 + 四段返工条 + 说明（整块落在格阵上方，不横穿）
        d.text((996, 502), "≈4h", font=Ft(118), fill=INK + (int(238 * pr),), anchor="ra")
        bx, bw4, gap = 700, 68, 8
        for k in range(4):
            x = bx + k * (bw4 + gap)
            d.rectangle([x, 656, x + bw4, 686], fill=(206, 192, 172) + (int(240 * pr),),
                        outline=INK2 + (int(170 * pr),), width=1)
            if eo((p - 0.52 - k * 0.05) / 0.20) > 0:
                d.rectangle([x, 656, x + bw4, 686], fill=RED + (int(240 * pr),))
        d.text((996, 696), "四次返工 = 一天没了", font=Ft(26), fill=INK2 + (int(230 * pr),), anchor="ra")
    d.text((X0, 846), "按小时算，就这么没了", font=F_T2, fill=INK2 + (int(255 * eo((p - 0.5) / 0.3)),))
    p2 = eb((p - 0.6) / 0.36)
    if p2 > 0:
        d.text((X0, 890), shot["a2"], font=F_L, fill=RED + (int(255 * min(1, p2)),))
    d.rectangle([X0 - 22, 434, X0 - 18, 1004], fill=BLUE + (175,))
    return im

def c_stack(im, d, shot, p, t):
    """M 档：复选框列表（谋事者图形组件 + 我的对角线版式）
    每行：方框滑入 → 画勾 → 文字右滑入 → 行线生长。勾是两个线段依次画，不是贴图。"""
    d.text((X0, 452), shot["tag"], font=F_T, fill=INK2 + (int(255 * eo(p / 0.26)),))
    fb = Ft(62)
    for i, it in enumerate(shot["items"]):
        cp = eo((p - 0.08 - i * 0.13) / 0.34)
        if cp <= 0: continue
        dx = int((1 - min(1, cp)) * 90)
        a255 = int(255 * min(1, cp))
        y = 540 + i * 158
        bx, by = X0 + dx, y + 20
        d.rounded_rectangle([bx, by, bx + 38, by + 38], radius=7,
                            outline=RED + (a255,), width=3)
        tp = eo((p - 0.26 - i * 0.13) / 0.22)
        if tp > 0:
            x1, y1 = bx + 9, by + 20
            x2, y2 = bx + 16, by + 28
            x3, y3 = bx + 29, by + 11
            if tp <= 0.45:
                q = tp / 0.45
                d.line([(x1, y1), (x1 + (x2 - x1) * q, y1 + (y2 - y1) * q)],
                       fill=RED + (a255,), width=5)
            else:
                q = (tp - 0.45) / 0.55
                d.line([(x1, y1), (x2, y2)], fill=RED + (a255,), width=5)
                d.line([(x2, y2), (x2 + (x3 - x2) * q, y2 + (y3 - y2) * q)],
                       fill=RED + (a255,), width=5)
        d.text((X0 + 64 + dx, y), it, font=fb, fill=INK + (a255,))
        lw = eo((p - 0.14 - i * 0.13) / 0.40)
        if lw > 0:
            d.rectangle([X0, y + 112, X0 + int((W - 84 - X0) * lw), y + 114],
                        fill=LINE + (a255,))
            if lw >= 1:   # 行线到右边界收红点，右端才有"落点"
                d.ellipse([W - 88, y + 107, W - 80, y + 115], fill=RED + (255,))
        # §8.11 补位：短文字屏必须配横贯图形——每行右侧检查条
        bp = eo((p - 0.30 - i * 0.13) / 0.34)
        if bp > 0:
            by = y + 78
            d.rectangle([620, by, 996, by + 22], fill=(206, 192, 172) + (int(240 * bp),))
            d.rectangle([620, by, 620 + int(376 * bp), by + 22], fill=RED + (int(245 * bp),))
            d.rectangle([620, by, 996, by + 22], outline=INK2 + (int(170 * bp),), width=2)
            lab = ["查过", "改过", "还在"][i] if i < 3 else "已查"
            d.text((996 - tw(d, lab, Ft(26)), by - 34), lab, font=Ft(26), fill=INK2 + (int(220 * bp),))
    d.rectangle([X0 - 22, 434, X0 - 18, 990], fill=BLUE + (175,))
    return im

def c_pair(im, d, shot, p, t):
    """M 档：大字 + 一张双行对比卡（卡内两条进度随 p 生长，谋事者 cards 手法）"""
    d.text((X0, 470), shot["tag"], font=F_T, fill=INK2 + (int(255 * eo(p / 0.26)),))
    e = eo(p)
    d.text((X0, 540 - 16 * e), shot["a"], font=F_H2, fill=INK + (int(255 * eo(p / 0.32)),))
    w = tw(d, shot["a"], F_H2)
    d.rectangle([X0, 518, X0 + int(w * eo(p / 0.44)), 526], fill=RED + (255,))

    bx0, by0, bw, bh = X0, 700, W - 84 - X0, 256
    ce = eo((p - 0.18) / 0.40)
    if ce > 0:
        dx = int((1 - ce) * 120)
        card = Image.new("RGBA", (bw, bh), (0, 0, 0, 0))
        cd = ImageDraw.Draw(card)
        a255 = int(253 * ce)
        cd.rounded_rectangle([0, 0, bw - 1, bh - 1], radius=16, fill=CARD + (a255,),
                             outline=LINE + (a255,), width=2)
        rows = [("那一个", 0.30, "100%"), ("现在还在不在", 0.58, "约一半")]
        fr = Ft(44)
        for k, (txt, st, pct) in enumerate(rows):
            yy = 26 + k * 88
            cd.text((30, yy), txt, font=fr, fill=INK + (a255,))
            pw = tw(cd, pct, fr)
            cd.text((bw - 30 - pw, yy), pct, font=fr, fill=INK2 + (a255,))
            pg = eo((p - st) / 0.30)
            cd.rectangle([30, yy + 60, bw - 66, yy + 74], fill=(206, 192, 172, a255),
                         outline=INK2 + (150,), width=1)
            cd.rectangle([30, yy + 60, 30 + int((bw - 96) * pg), yy + 74], fill=RED + (a255,))
        # §8.11 补位：卡内右端竖向状态条（深色面）+ 底部右对齐对比行
        cd.rectangle([bw - 30, 24, bw - 16, bh - 74], fill=(206, 192, 172, a255))
        cd.rectangle([bw - 30, 24 + int((bh - 98) * (1 - eo((p - 0.34) / 0.30))), bw - 16, bh - 74],
                     fill=RED + (235,))
        if p > 0.5:
            summ = "两轮对比 · 差一半"
            fs2 = Ft(28)
            cd.text((bw - 66 - tw(cd, summ, fs2), bh - 44), summ, font=fs2, fill=INK + (235,))
        sh = Image.new("RGBA", (bw + 30, bh + 30), (0, 0, 0, 0))
        ImageDraw.Draw(sh).rounded_rectangle([0, 0, bw, bh], radius=16,
                                             fill=(150, 128, 100, int(22 * ce)))
        sh = sh.filter(ImageFilter.GaussianBlur(14))
        im.alpha_composite(sh, (bx0 + 6 + dx, by0 + 10))
        im.alpha_composite(card, (bx0 + dx, by0))
    d.rectangle([X0 - 22, 500, X0 - 18, 920], fill=BLUE + (175,))
    return im

def c_card(im, d, shot, p, t):
    d.text((X0, 470), shot["tag"], font=F_T, fill=INK2 + (int(255 * eo(p / 0.26)),))
    e = eo(p / 0.42)
    bx0, by0, bx1, by1 = X0, 510, 996, 950
    cw, chh = bx1 - bx0, by1 - by0
    yy = by0 + (1 - e) * 26
    card = Image.new("RGBA", (cw, chh), (0, 0, 0, 0))
    cd = ImageDraw.Draw(card)
    a255 = int(253 * e)
    cd.rounded_rectangle([0, 0, cw - 1, chh - 1], radius=16, fill=CARD + (a255,),
                         outline=LINE + (a255,), width=2)
    if POSTER_TILE is not None:
        # 真海报：随卡淡入（alpha 乘 e），圆角已带；外描边 2px 与卡同语言
        tw_, th_ = POSTER_TILE.size
        px_ = 32 + (240 - tw_) // 2
        m = POSTER_TILE.split()[3].point(lambda v: int(v * e))
        card.paste(POSTER_TILE.convert("RGB"), (px_, 32), m)
        cd.rectangle([px_, 32, px_ + tw_, 32 + th_], outline=LINE + (a255,), width=2)
    else:
        cd.rectangle([32, 32, 272, 272], fill=(238, 231, 218, a255), outline=LINE + (a255,), width=2)
        for k in range(4):
            cd.line([(62, 92 + k * 46), (242, 92 + k * 46)], fill=(206, 196, 180, a255), width=5)
        cd.text((62, 238), "旧画面", font=F_T, fill=INK2 + (a255,))
    cd.text((304, 40), shot["a"], font=Ft(46), fill=INK + (a255,))
    cd.text((304, 104), shot["b"], font=F_T2, fill=RED + (a255,))
    cd.rectangle([304, 152, cw - 38, 155], fill=RED + (a255,))
    # 卡内只用观众向事实，禁内部制作话术（坑#305：换素材只改一行/演示位属内部纪律）
    cd.text((304, 180), "真人出镜 · 口播实录", font=F_T, fill=INK2 + (a255,))
    cd.text((304, 222), "发布于 11.26", font=F_T, fill=INK2 + (a255,))
    cd.text((cw - 40, 30), "02:32", font=Ft(84), fill=INK + (a255,), anchor="ra")
    cd.rectangle([cw - 232, 134, cw - 40, 138], fill=RED + (a255,))
    cd.text((cw - 40, 148), "11.26 · 已发布", font=F_T, fill=INK2 + (a255,), anchor="ra")
    cd.text((cw - 40, 186), "第 10 条", font=Ft(30), fill=INK + (a255,), anchor="ra")
    cd.rectangle([cw - 168, 226, cw - 40, 230], fill=RED + (a255,))
    cd.rectangle([32, 316, cw - 32, 318], fill=LINE + (a255,))
    cd.rectangle([32, 338, 36, 370], fill=BLUE + (a255,))   # 蓝只做结构竖标（和谐条款）
    cd.text((46, 340), "画面来源", font=F_T, fill=INK2 + (a255,))
    cd.text((32, 374), "11.26 那条的封面原图", font=F_T, fill=INK2 + (a255,))
    # 手段2：播放条持续走（不在 55% 停）
    prog = max(0.0, min(1.0, (t - shot["t0"]) / max(0.001, shot["t1"] - shot["t0"])))
    cd.rectangle([32, chh - 26, cw - 32, chh - 22], fill=(230, 222, 208, a255))
    cd.rectangle([32, chh - 26, 32 + int((cw - 64) * prog), chh - 22], fill=RED + (a255,))
    sh = Image.new("RGBA", (cw + 34, chh + 34), (0, 0, 0, 0))
    ImageDraw.Draw(sh).rounded_rectangle([0, 0, cw, chh], radius=16,
                                         fill=(150, 128, 100, int(24 * e)))
    sh = sh.filter(ImageFilter.GaussianBlur(16))
    im.alpha_composite(sh, (bx0 + 8, int(yy) + 12))
    im.alpha_composite(card, (bx0, int(yy)))
    d.rectangle([X0 - 22, 492, X0 - 18, 966], fill=BLUE + (175,))
    return im

COMPS = {"hero": c_hero, "hero2": c_hero2, "wrong": c_wrong,
         "num": c_num, "stack": c_stack, "pair": c_pair, "card": c_card}

def frame(im, t, shot):
    d = ImageDraw.Draw(im)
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
    # ── 统一页脚带（§8.11 横向撑住）──
    # 每镜同一条：横线 X0→996（3px，深墨半透）+ 右上镜序「03 / 08」。
    # 线上方放镜序而不是线下方，是为了不越出内容带 y1150、也不撞字幕。
    fe = eo((p - 0.02) / 0.30)
    if fe > 0:
        d.rectangle([X0, 1138, X0 + int((W - 84 - X0) * fe), 1141],
                    fill=INK2 + (int(105 * fe),))
        d.ellipse([X0 - 4, 1135, X0 + 4, 1143], fill=RED + (int(255 * fe),))
        seq = "%02d / %02d" % (idx + 1, len(SHOTS))
        fs = Ft(24)
        ws = tw(d, seq, fs)
        d.text((W - 84 - ws, 1104), seq, font=fs, fill=INK2 + (int(165 * fe),))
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

# ══════ 小窗贴图：圆角 24 + 红框 4px + 直播中胶囊（Loomy 做法）══════
# 只生成"小窗局部"尺寸的贴图，overlay 到 (702,1192)。
# 绝不能用全屏尺寸 —— 上一版把整张画布贴满底色，把内容层全盖掉了。
PIP = (702, 1192, 1043, 1695)
def build_pip_png():
    x0, y0, x1, y1 = PIP
    w, h = x1 - x0, y1 - y0
    r = 24
    mask = Image.new("L", (w, h), 0)
    ImageDraw.Draw(mask).rounded_rectangle([0, 0, w - 1, h - 1], radius=r, fill=255)
    inv = Image.eval(mask, lambda v: 255 - v)          # 只有四角是 255，其余为 0
    lay = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    base = Image.new("RGBA", (w, h), BG + (255,))
    lay.paste(base, (0, 0), inv)                        # 仅四角被底色啃成圆弧
    d = ImageDraw.Draw(lay)
    d.rounded_rectangle([0, 0, w - 1, h - 1], radius=r, outline=RED + (255,), width=4)
    lab = "直播中"
    f = Ft(24, False)
    tw_ = d.textlength(lab, font=f)
    px1, py0 = w - 10, 10
    px0, py1 = px1 - tw_ - 28, py0 + 40
    d.rounded_rectangle([px0, py0, px1, py1], radius=20, fill=RED + (255,))
    d.text((px0 + 14, py0 + 6), lab, font=f, fill=(252, 247, 238, 255))
    lay.save(PIP_PNG)
    return PIP_PNG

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
    build_pip_png()
    print("pip png OK", os.path.getsize(PIP_PNG), "bytes", flush=True)
    # 可选：环境变量覆盖输出/编码，用于编码参数标定实验
    out = os.environ.get("V7_OUT", OUT)
    venc = os.environ.get("V7_VENC", "-c:v libx264 -preset medium -crf 16").split()
    n = int((T1 - T0) * FPS)
    print("frames", n, "->", out, flush=True)
    cmd = [FF, "-y", "-v", "error",
           "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
           "-ss", str(T0), "-i", SRC,
           "-i", PIP_PNG,
           "-filter_complex",
           "[1:v]crop=680:960:200:330,scale=333:495,setsar=1[src];"
           "[0:v][src]overlay=706:1196[v1];"
           "[v1][2:v]overlay=702:1192[v]",
           "-map", "[v]", "-map", "1:a:0",
           "-t", str(T1 - T0), "-r", str(FPS)] + venc + [
           "-pix_fmt", "yuv420p",
           "-c:a", "copy", out]
    p = subprocess.Popen(cmd, stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
    for i in range(n):
        p.stdin.write(render_frame(T0 + i / FPS).tobytes())
    p.stdin.close()
    err = p.stderr.read().decode("utf-8", "ignore")
    rc = p.wait()
    if rc:
        print("FFMPEG_FAIL", err[-3000:]); sys.exit(rc)
    print("OK", out, os.path.getsize(out), "bytes")

if __name__ == "__main__":
    main()
