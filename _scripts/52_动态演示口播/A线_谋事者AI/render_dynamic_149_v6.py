# -*- coding: utf-8 -*-
"""动态演示板 v6：按作者自己的审美出一版。
视觉系统沿用账号海报（暖米白底 + 朱红强调 + 黑粗体左对齐 + 胶囊标签 + 红下划线 + 画中画 + 底部朱红线）——海报视频风格统一硬约束。
三处改进（作者勾选）：①首帧即出钩子标题（v3 开头 0-5s 空白）②画中画缩小上移不遮底部字幕 ③动态组件增多（编号卡/红下划线/色块衬底/顶部进度条）。
音轨原样复制不重编码；只叠视频层。零计费，本地 ffmpeg 渲染。
分镜内容取自真人片字幕，不编造。DUR/OUT 可覆盖以先出样片。"""
import subprocess, os, sys

SRC = r"C:/Users/%USERNAME%/Desktop/成片_口播精剪_149秒_音画同步.mp4"
OUT = r"C:/Users/%USERNAME%/Desktop/样片_动态演示板_我的审美_20秒.mp4"
FONT = r"C:/Windows/Fonts/msyh.ttc"
FONT_BD = r"C:/Windows/Fonts/msyhbd.ttc"
W, H = 1080, 1920
FPS = 30
DUR = 20.0  # 样片20秒；确认后改 149.138 渲全长

# (起始秒, 主标题, 强调词(朱红), 副标题, 底部字幕, 编号)
SHOTS = [
    (0,   "你有没有让 AI", "改一个东西", "它改了十几版还是不对",   "它改了十几版 还不对的情况",       "01"),
    (15,  "拿我自己举例", "让 AI 修口播", "改到第 16 版才说实话",   "就像我拿我自己来举例",           "02"),
    (30,  "第 16 版才说实话", "它才承认", "最基础的东西全错了",     "它给我来一句",                   "03"),
    (45,  "它用的是什么基础", "字幕 / 音频", "两条轨道都用错了",     "最基础的字幕、音频轨道都用错了", "04"),
    (60,  "结果呢", "越改越错", "第 1-7 条全修了",               "只会在原来基础上越改越错",         "05"),
    (75,  "先停手", "别改 17 版", "看方向有没有做错",             "看他的方向有没有做错",           "06"),
    (90,  "认错比撑面子", "更值", "这种时候",                     "这种时候认错比撑面子更值",       "07"),
    (105, "时间花了", "1.6 小时", "花了就是花了",                 "时间花了就是花了",               "08"),
    (120, "你说的深度", "到底怎么算", "AI 自己也不知道",           "到底怎么算深度 AI自己也不知道", "09"),
    (135, "给一个固定指令", "深度扫描 %", "用数据告诉我百分比",   "用数据告诉我扫描的百分比",       "10"),
]

def esc(s):
    # ffmpeg drawtext：反斜杠、%(格式符)、单引号都需转义；冒号在单引号内不需转义
    return s.replace("\\", "\\\\").replace("%", "\\%").replace("'", "\\'")

FFONT = FONT.replace(":", "\\:")
FFONT_BD = FONT_BD.replace(":", "\\:")

def drawtext(text, size, color, x, y, s, e, bold=False):
    ff = FFONT_BD if bold else FFONT
    return (f"drawtext=fontfile='{ff}':text='{esc(text)}':fontcolor={color}:fontsize={size}:"
            f"x={x}:y={y}:enable='between(t,{s},{e})'")

def build_filter(dur=None):
    global DUR
    dur = dur or DUR
    shots = [sh for sh in SHOTS if sh[0] < dur]
    parts = []
    # 底：暖米白（海报同款）
    parts.append(f"color=c=0xF6F1E7:s={W}x{H}:r={FPS}:d={dur}[bg]")
    cur = "bg"
    # 画中画：人脸特写区，缩小上移，不遮底部字幕（字幕 y=1736）
    parts.append(f"[0:v]crop=620:1000:230:300,scale=300:484,setsar=1[pip]")
    parts.append(f"[{cur}][pip]overlay=760:950:enable='gte(t,0)'[p0]")
    cur = "p0"
    parts.append(f"[{cur}]drawbox=x=758:y=948:w=304:h=488:color=0xE63926:t=5:enable='gte(t,0)'[pf]")
    cur = "pf"
    # 顶部胶囊标签"真实案例"（海报同款）
    parts.append(f"[{cur}]drawbox=x=60:y=84:w=176:h=54:color=0xE63926:t=fill:enable='gte(t,0)'[tag]")
    cur = "tag"
    parts.append(f"[{cur}]drawtext=fontfile='{FFONT}':text='真实案例':fontcolor=white:fontsize=28:x=84:y=97:enable='gte(t,0)'[tagt]")
    cur = "tagt"
    # 顶部进度条：朱红线随时间从左生长（0→满宽）
    parts.append(f"[{cur}]drawbox=x=0:y=0:w='min(t*{W/dur:.3f},{W})':h=8:color=0xE63926:t=fill:enable='gte(t,0)'[prog]")
    cur = "prog"
    # 底部朱红细线（海报同款）
    parts.append(f"[{cur}]drawbox=x=0:y=1720:w={W}:h=3:color=0xE63926:t=fill:enable='gte(t,0)'[bline]")
    cur = "bline"
    # 逐段：编号卡 + 主标题(黑粗) + 强调词(朱红) + 红下划线 + 副标题 + 底部字幕
    for i, (st, title, hi, sub, bot, num) in enumerate(shots):
        en = shots[i+1][0] if i+1 < len(shots) else dur
        # 编号卡（右上朱红描边方框）
        parts.append(f"[{cur}]drawbox=x=880:y=84:w=140:h=54:color=0xE63926:t=4:enable='between(t,{st},{en})'[n{i}a]")
        cur = f"n{i}a"
        parts.append(f"[{cur}]drawtext=fontfile='{FFONT_BD}':text='{num}':fontcolor=0xE63926:fontsize=32:x=910:y=94:enable='between(t,{st},{en})'[n{i}]")
        cur = f"n{i}"
        # 主标题：首帧即出（st=0 从 0 开始），黑色粗体左对齐
        parts.append(f"[{cur}]{drawtext(title, 72, '0x1A1A1A', 60, 500, st, en, bold=True)}[t{i}]")
        cur = f"t{i}"
        # 强调词：朱红，稍晚 0.4s 出现（首帧标题先出，强调词紧接着）
        hs = st + 0.4
        parts.append(f"[{cur}]{drawtext(hi, 84, '0xE63926', 60, 600, hs, en, bold=True)}[h{i}]")
        cur = f"h{i}"
        # 红下划线（强调词下方，海报同款）
        parts.append(f"[{cur}]drawbox=x=60:y=706:w=520:h=6:color=0xE63926:t=fill:enable='between(t,{hs},{en})'[u{i}]")
        cur = f"u{i}"
        # 副标题
        parts.append(f"[{cur}]{drawtext(sub, 44, '0x444444', 60, 760, st+0.2, en)}[s{i}]")
        cur = f"s{i}"
        # 底部字幕（深灰，朱红线上方）
        parts.append(f"[{cur}]{drawtext(bot, 36, '0x222222', 60, 1764, st, en)}[b{i}]")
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
        print("FFMPEG_FAIL", r.stderr[-3000:]); sys.exit(r.returncode)
    print("OUT", OUT, os.path.getsize(OUT), "bytes")

if __name__ == "__main__":
    main()
