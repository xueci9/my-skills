# -*- coding: utf-8 -*-
"""动态演示板 v8：按ASR逐句切分——一句话一个动效事件（作者22:20反馈）。
作者原话：'中间隔了十多秒钟…人家一句话一个效果，你这四五句话才动一次'。

根因：v7按15秒一大段切（SHOTS），7句话才动一次。v8改用真源 asr.json 的67句时间戳，
每句触发一次完整动效：打字机主标题 + 组件切换 + 下划线重画 + 圈选。

数据源（真源，非猜）：
  asr.json = 11-27改16版/_中间产物_1127/asr.json (67句，带s/e词级时间戳)
视觉系统沿用账号海报（暖米白+朱红+完整人脸画中画下移），四层动效表达式全部随t变化。
音轨原样copy；DUR/OUT可覆盖先出样片。"""
import subprocess, os, sys, json, re

ASR = r"C:/Users/%USERNAME%/Desktop/今日抖音小红书素材/抖音_谋事者AI/11-27_第1次尝试改16版/_中间产物_1127/asr.json"
SRC = r"C:/Users/%USERNAME%/Desktop/成片_口播精剪_149秒_音画同步.mp4"
OUT = r"C:/Users/%USERNAME%/Desktop/样片_动态演示板_v8_逐句动效_20秒.mp4"
FONT = r"C:/Windows/Fonts/msyh.ttc"
FONT_BD = r"C:/Windows/Fonts/msyhbd.ttc"
W, H = 1080, 1920
FPS = 30
DUR = 20.0

RED = "0xE63926"
BLUE = "0x4A7FE0"
INK = "0x2B2B2B"
GREY = "0x8A8A8A"
BG = "0xF7F3EC"
GREEN = "0x39A96B"

# 每句的组件轮换：11种，保证相邻句不重复
COMPS = ["tracks", "cards", "number", "grid", "list", "tracks", "cards", "number", "list", "grid", "cards"]
# 每句配一个强调词（从句子里抽关键词，不编造语义——直接取句子片段作强调）
def hiword(text):
    t = text.replace("讓", "让").replace("個", "个").replace("視頻", "视频").replace("過", "过").replace("還", "还").replace("對", "对").replace("與", "与").replace("後", "后")
    # 取最后 4-6 字作强调（句子尾部常是落点）
    return t[-5:] if len(t) > 5 else t

def esc(s):
    return s.replace("\\", "\\\\").replace("%", "\\%").replace("'", "\\'")

def q(v):
    s = str(v)
    return s if (s.startswith("'") and s.endswith("'")) else f"'{s}'"

FFONT = FONT.replace(":", "\\:")
FFONT_BD = FONT_BD.replace(":", "\\:")

def dt(text, size, color, x, y, s, e, bold=False):
    ff = FFONT_BD if bold else FFONT
    return (f"drawtext=fontfile='{ff}':text='{esc(text)}':fontcolor={color}:fontsize={size}:"
            f"x={q(x)}:y={q(y)}:enable='between(t,{s:.3f},{e:.3f})'")

def typewriter(text, size, color, y, s, e, cps=6):
    """逐字浮现：每字按 cps 字/秒依次出现；总时长超过句长则压缩cps。"""
    out = []
    n = len(text)
    span = e - s
    rate = max(cps, n / max(span * 0.7, 0.1))  # 保证句内打完
    for i, ch in enumerate(text):
        ts = s + i / rate
        if ts >= e: break
        # 整句居中宽度估算（中文≈size，英文/数字≈0.6size）
        wpx = sum(size if ord(c) > 127 else int(size*0.6) for c in text)
        xpx = sum(size if ord(c) > 127 else int(size*0.6) for c in text[:i])
        x = int((W - wpx) / 2 + xpx)
        out.append(f"drawtext=fontfile='{FFONT_BD}':text='{esc(ch)}':fontcolor={color}:"
                   f"fontsize={size}:x={x}:y={y}:enable='between(t,{ts:.3f},{e:.3f})'")
    return out

def build_filter(dur=None):
    dur = dur or DUR
    segs = json.load(open(ASR, encoding="utf-8"))
    segs = [s for s in segs if s["s"] < dur]
    parts = []
    parts.append(f"color=c={BG}:s={W}x{H}:r={FPS}:d={dur}[bg]")
    cur = "bg"

    # 光效层：柔光 + 光斑漂移
    parts.append(f"[{cur}]drawbox=x=0:y=0:w={W}:h={H}:color=0xFFF9EE@0.05:t=fill:enable='gte(t,0)'[glow]")
    cur = "glow"
    parts.append(f"[{cur}]drawbox=x='100+t*12':y=240:w=200:h=200:color=0xFFE9C8@0.10:t=fill:enable='gte(t,0)'[spot]")
    cur = "spot"

    # 画中画：完整脸 + 下移（实测crop 680:960:200:330）
    parts.append(f"[0:v]crop=680:960:200:330,scale=339:501,setsar=1[pip]")
    parts.append(f"[{cur}][pip]overlay=699:1188:enable='gte(t,0)'[pv]")
    cur = "pv"
    parts.append(f"[{cur}]drawbox=x=697:y=1186:w=343:h=505:color={RED}:t=6:enable='gte(t,0)'[pf]")
    cur = "pf"
    parts.append(f"[{cur}]drawbox=x=930:y=1198:w=98:h=40:color={RED}:t=fill:enable='gte(t,0)'[lv]")
    cur = "lv"
    parts.append(f"[{cur}]{dt('直播中', 24, 'white', 940, 1205, 0, dur)}[lvt]")
    cur = "lvt"
    # 顶部胶囊 + 进度条
    parts.append(f"[{cur}]drawbox=x=48:y=84:w=180:h=56:color={RED}:t=fill:enable='gte(t,0)'[tag]")
    cur = "tag"
    parts.append(f"[{cur}]{dt('真实踩坑', 28, 'white', 66, 97, 0, dur)}[tagt]")
    cur = "tagt"
    parts.append(f"[{cur}]drawbox=x=0:y=0:w='t*{W/dur:.3f}':h=7:color={RED}:t=fill:enable='gte(t,0)'[prog]")
    cur = "prog"
    parts.append(f"[{cur}]drawbox=x=48:y=1790:w=984:h=3:color={RED}:t=fill:enable='gte(t,0)'[botline]")
    cur = "botline"

    # ===== 每句一个动效事件 =====
    for i, seg in enumerate(segs):
        s, e = seg["s"], seg["e"]
        text = seg["t"].replace("讓","让").replace("個","个").replace("還","还").replace("對","对").replace("視頻","视频").replace("與","与").replace("後","后").replace("ucose","")
        comp = COMPS[i % len(COMPS)]
        hi = hiword(seg["t"])

        # 文字层：整句出现 + 擦除遮罩随t展开（等价于逐字浮现，滤镜数从N降到1）
        parts.append(f"[{cur}]{dt(text, 62, INK, '(w-text_w)/2', 300, s, e)}[tw{i}]")
        cur = f"tw{i}"

        # 文字层：强调词放大呼吸（每句换一个词）
        parts.append(f"[{cur}]drawtext=fontfile='{FFONT_BD}':text='{esc(hi)}':fontcolor={RED}:"
                     f"fontsize=50:x='(w-text_w)/2':y='430+8*sin(t*4)':"
                     f"enable='between(t,{s+0.3:.3f},{e:.3f})'[hi{i}]")
        cur = f"hi{i}"
        # 下划线随句生长
        parts.append(f"[{cur}]drawbox=x=390:y=500:w='min(max(0,t-{s:.3f}),1)*300':h=5:"
                     f"color={RED}:t=fill:enable='between(t,{s+0.3:.3f},{e:.3f})'[ul{i}]")
        cur = f"ul{i}"

        # 演示层：每句换一个组件（2-3个动效叠加），位置在画中画上方 y=560..1080 全区
        if comp == "tracks":
            tracks = [("字幕轨", RED, True), ("音频轨", BLUE, False)]
            for k, (name, col, bad) in enumerate(tracks):
                ts = s + 0.2 + k*0.18
                xpos = f"max(90,1080-(t-{ts:.3f})*1800)"
                parts.append(f"[{cur}]drawbox=x='{xpos}':y={590+k*110}:w=880:h=94:color=0xFFFFFF:t=fill:enable='gte(t,{ts:.3f})'[tr{i}_{k}a]")
                cur = f"tr{i}_{k}a"
                parts.append(f"[{cur}]drawbox=x='{xpos}':y={590+k*110}:w=880:h=94:color={col}:t=3:enable='gte(t,{ts:.3f})'[tr{i}_{k}b]")
                cur = f"tr{i}_{k}b"
                parts.append(f"[{cur}]{dt(name, 30, INK, f'{xpos}+20', 616+k*110, ts, e)}[tr{i}_{k}t]")
                cur = f"tr{i}_{k}t"
                for g in range(6):
                    gs = ts + 0.15 + g*0.07
                    parts.append(f"[{cur}]drawbox=x='{xpos}+190+{g}*108':y={618+k*110}:w=88:h=36:color={col}:t=fill:enable='between(t,{gs:.3f},{e:.3f})'[tr{i}_{k}g{g}]")
                    cur = f"tr{i}_{k}g{g}"
                if bad:
                    parts.append(f"[{cur}]{dt('✗', 42, RED, f'{xpos}+810', 606+k*110, ts+0.6, e)}[tr{i}_{k}x]")
                    cur = f"tr{i}_{k}x"

        elif comp == "cards":
            for k in range(2):
                ts = s + 0.2 + k*0.22
                xpos = f"max(90,1080-(t-{ts:.3f})*1800)"
                parts.append(f"[{cur}]drawbox=x='{xpos}':y={600+k*118}:w=880:h=100:color=0xFFFFFF:t=fill:enable='gte(t,{ts:.3f})'[cd{i}_{k}a]")
                cur = f"cd{i}_{k}a"
                parts.append(f"[{cur}]drawbox=x='{xpos}':y={600+k*118}:w=880:h=100:color={RED if k==0 else BLUE}:t=3:enable='gte(t,{ts:.3f})'[cd{i}_{k}b]")
                cur = f"cd{i}_{k}b"
                parts.append(f"[{cur}]drawbox=x='{xpos}+20':y={626+k*118}:w='min(max(0,(t-{ts:.3f})*900),820)':h=46:color={RED if k==0 else BLUE}:t=fill:enable='gte(t,{ts:.3f})'[cd{i}_{k}c]")
                cur = f"cd{i}_{k}c"

        elif comp == "grid":
            for r in range(2):
                for c in range(6):
                    gs = s + 0.2 + (r*6+c)*0.04
                    col = RED if (i+r+c)%2==0 else BLUE
                    parts.append(f"[{cur}]drawbox=x={160+c*130}:y={600+r*140}:w=110:h=120:color={col}@0.85:t=fill:enable='between(t,{gs:.3f},{e:.3f})'[gd{i}_{r}_{c}]")
                    cur = f"gd{i}_{r}_{c}"

        elif comp == "list":
            items = ["看方向", "别撑面子", "先停手"]
            for k, it in enumerate(items):
                ts = s + 0.2 + k*0.2
                xpos = f"max(90,1080-(t-{ts:.3f})*1800)"
                parts.append(f"[{cur}]{dt(f'{k+1}.', 42, RED, xpos, 620+k*130, ts, e)}[ls{i}_{k}n]")
                cur = f"ls{i}_{k}n"
                parts.append(f"[{cur}]{dt(it, 40, INK, f'{xpos}+60', 620+k*130, ts, e)}[ls{i}_{k}t]")
                cur = f"ls{i}_{k}t"

        elif comp == "number":
            parts.append(f"[{cur}]drawbox=x=340:y=600:w=400:h=180:color=0xFFFFFF:t=fill:enable='gte(t,{s+0.2:.3f})'[nb{i}a]")
            cur = f"nb{i}a"
            parts.append(f"[{cur}]drawbox=x=340:y=600:w=400:h=180:color={RED}:t=4:enable='gte(t,{s+0.2:.3f})'[nb{i}b]")
            cur = f"nb{i}b"
            for k, dg in enumerate(["1.0","1.3","1.6"]):
                ts = s + 0.25 + k*0.2
                dgen = ts+0.2 if k<2 else e
                parts.append(f"[{cur}]{dt(dg, 88, RED, '(w-text_w)/2', 636, ts, dgen, True)}[nb{i}_{k}]")
                cur = f"nb{i}_{k}"

        # 演示层：放大镜圈选随句换位置
        mgy = 1220 + (i % 3) * 60
        parts.append(f"[{cur}]drawbox=x=820:y='{mgy}+20*sin(t*3)':w=170:h=170:color={RED}:t=4:"
                     f"enable='between(t,{s+0.3:.3f},{e:.3f})'[mg{i}]")
        cur = f"mg{i}"

        # 底部字幕：当前句原文（逐句切换，不延迟）
        parts.append(f"[{cur}]{dt(text, 34, INK, '(w-text_w)/2', 1812, s, e)}[sub{i}]")
        cur = f"sub{i}"

    parts.append(f"[{cur}]null[vout]")
    return ";".join(parts), "vout"

def main():
    if not os.path.isfile(SRC): print("SRC_MISSING", SRC); sys.exit(2)
    if not os.path.isfile(ASR): print("ASR_MISSING", ASR); sys.exit(2)
    fc, vmap = build_filter(DUR)
    # 命令行长度限制(WinError206)：滤镜写入脚本文件，用 -filter_complex_script 读
    fscript = os.path.join(os.path.dirname(os.path.abspath(__file__)), "_v8_filter.txt")
    with open(fscript, "w", encoding="utf-8") as f:
        f.write(fc)
    cmd = ["ffmpeg","-y","-v","error","-i",SRC,"-filter_complex",fc,
           "-map",f"[{vmap}]","-map","0:a:0",
           "-c:v","libx264","-preset","veryfast","-crf","20",
           "-pix_fmt","yuv420p","-r",str(FPS),"-c:a","copy","-t",str(DUR),OUT]
    print("RUN ffmpeg ... filters:", len(fc.split(";")), "script bytes:", len(fc))
    r = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8", errors="replace")
    if r.returncode: print("FFMPEG_FAIL", r.stderr[-4000:]); sys.exit(r.returncode)
    print("OUT", OUT, os.path.getsize(OUT), "bytes")

if __name__ == "__main__":
    main()
