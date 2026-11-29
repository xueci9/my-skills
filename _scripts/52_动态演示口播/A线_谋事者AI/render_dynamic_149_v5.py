# -*- coding: utf-8 -*-
"""动态演示板 v5：基于桌面真人口播片 149s，沿用 v4 深色+红+画中画风格。
音轨原样抽取不重编码；只叠视频层。零计费，本地 ffmpeg 渲染。
分镜锚点来自 v4 十帧抽帧读出的真实字幕内容（非硬套 asr.json）。"""
import subprocess, os, sys

SRC = r"C:/Users/%USERNAME%/Desktop/成片_口播精剪_149秒_音画同步.mp4"
OUT = r"C:/Users/%USERNAME%/Desktop/成片_动态演示板_149秒_v5.mp4"
FONT = r"C:/Windows/Fonts/msyh.ttc"
FONT_BD = r"C:/Windows/Fonts/msyhbd.ttc"
W, H = 1080, 1920
FPS = 30
DUR = 149.138

# 分镜：(起始秒, 主标题, 副标题, 底部字幕, 强调样式)
# 内容逐字取自 v4 抽帧和真人片字幕，不编造
SHOTS = [
    (0,   "你有没有让 AI", "改一个东西", "它改了十几版 还不对的情况", "accent"),
    (15,  "拿我自己举例", "让 AI 修一个口播", "就像我拿我自己来举例", "plain"),
    (30,  "第 16 版才说实话", "让 AI 修一个口播", "它给我来一句", "accent"),
    (45,  "它用的是什么基础？", "字幕 / 音频 都错了", "最基础的字幕、音频轨道都用错了", "plain"),
    (60,  "结果呢？", "第 1-7 条 修了", "只会在原来基础上越改越错", "plain"),
    (75,  "先停手", "别急着改 17 版", "看他的方向有没有做错", "accent"),
    (90,  "认错比撑面子更值", "这种时候", "这种时候认错比撑面子更值", "accent"),
    (105, "时间花了", "花了 1.6 小时", "时间花了就是花了", "plain"),
    (120, "你说的深度", "到底怎么算？", "到底怎么算深度  AI自己也不知道", "accent"),
    (135, "给一个固定指令", "深度扫描 64%", "用数据告诉我扫描的百分比", "plain"),
]

def esc(s):
    # ffmpeg drawtext：反斜杠、%(格式符)、单引号都需转义；冒号在单引号内不需转义
    return s.replace("\\", "\\\\").replace("%", "\\%").replace("'", "\\'")

# 字体路径冒号必须转义（在单引号外解析）
FFONT = FONT.replace(":", "\\:")
FFONT_BD = FONT_BD.replace(":", "\\:")

def drawtext(text, size, color, y, s, e, bold=False):
    ff = FFONT_BD if bold else FFONT
    return (f"drawtext=fontfile='{ff}':text='{esc(text)}':fontcolor={color}:fontsize={size}:"
            f"x=(w-text_w)/2:y={y}:enable='between(t,{s},{e})'")

def build_filter(dur=None):
    global DUR
    dur = dur or DUR
    shots = [sh for sh in SHOTS if sh[0] < dur]
    # 1) 深色背景：用 color 源铺底，再叠真人画中画
    parts = []
    # 底：近黑蓝 #0B1020
    parts.append(f"color=c=0x0B1020:s={W}x{H}:r={FPS}:d={dur}[bg]")
    # 真人片缩放为画中画（右下 360x640，圆角用 crop 近似直角色块描边）
    # 换根因：不再猜字幕y坐标，直接取人脸特写区(原片中部 y=200..1100)，底部字幕必不在内
    parts.append(f"[0:v]crop=900:900:90:350,scale=360:640,setsar=1[pip]")
    # 叠画中画到 x=700 y=1080（右下），加红框
    parts.append(f"[bg][pip]overlay=700:1080:enable='gte(t,0)'[v0]")
    cur = "v0"
    # 顶部红标签"真实案例"每帧固定
    parts.append(f"[{cur}]drawbox=x=40:y=90:w=150:h=44:color=0xE63946:t=fill:enable='gte(t,0)'[tagbox]")
    cur = "tagbox"
    parts.append(f"[{cur}]drawtext=fontfile='{FFONT}':text='真实案例':fontcolor=white:fontsize=26:x=62:y=96:enable='gte(t,0)'[tagtxt]")
    cur = "tagtxt"
    # 画中画红框
    parts.append(f"[{cur}]drawbox=x=698:y=1078:w=364:h=644:color=0xE63946:t=6:enable='gte(t,0)'[pipframe]")
    cur = "pipframe"
    # 逐段标题+副标题+底部字幕
    for i, (st, title, sub, bot, style) in enumerate(shots):
        en = shots[i+1][0] if i+1 < len(shots) else dur
        # 主标题（强调段用红色）
        tc = "0xFF4D5A" if style == "accent" else "white"
        parts.append(f"[{cur}]{drawtext(title, 68, tc, 560, st, en, bold=True)}[t{i}]")
        cur = f"t{i}"
        # 副标题
        parts.append(f"[{cur}]{drawtext(sub, 46, '0xC9D2E0', 690, st, en)}[s{i}]")
        cur = f"s{i}"
        # 底部字幕条
        parts.append(f"[{cur}]drawbox=x=0:y=1720:w={W}:h=120:color=0x000000@0.55:t=fill:enable='between(t,{st},{en})'[b{i}a]")
        cur = f"b{i}a"
        parts.append(f"[{cur}]{drawtext(bot, 34, 'white', 1756, st, en)}[b{i}]")
        cur = f"b{i}"
    parts.append(f"[{cur}]null[vout]")
    return ";".join(parts), "vout"

def main():
    if not os.path.isfile(SRC):
        print("SRC_MISSING", SRC); sys.exit(2)
    fc, vmap = build_filter(DUR)
    cmd = [
        "ffmpeg", "-y", "-v", "error",
        "-i", SRC,
        "-filter_complex", fc,
        "-map", f"[{vmap}]", "-map", "0:a:0",
        "-c:v", "libx264", "-preset", "veryfast", "-crf", "20",
        "-pix_fmt", "yuv420p", "-r", str(FPS),
        "-c:a", "copy", "-t", str(DUR),
        OUT,
    ]
    print("RUN ffmpeg ...")
    r = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8", errors="replace")
    if r.returncode:
        print("FFMPEG_FAIL", r.stderr[-2000:]); sys.exit(r.returncode)
    print("OUT", OUT, os.path.getsize(OUT), "bytes")

if __name__ == "__main__":
    main()
