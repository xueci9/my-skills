# -*- coding: utf-8 -*-
"""把 6 张字卡 + 10 段口播 (源成片) 拼成动态演示版。"""
import subprocess, os, sys

FF = r"C:\Users\%USERNAME%\.local\bin\ffmpeg.exe"
SRC = r"C:\Users\%USERNAME%\Desktop\成片_口播精剪_151秒_v3.mp4"
WORK = sys.argv[1]
OUT = sys.argv[2]
FPS = 30
SEGDIR = os.path.join(WORK, "segs")
os.makedirs(SEGDIR, exist_ok=True)

# (seg_id, 类型, 源起始秒, 时长秒, 帧数)
PLAN = [
    ("01", "card",  0.0,   2.0, 60,  "card01"),
    ("02", "talk",  2.0,   4.5, 135, None),
    ("03", "talk", 18.0,   4.0, 120, None),
    ("04", "card", 22.0,   2.0, 60,  "card02"),
    ("05", "talk", 26.0,   5.5, 165, None),
    ("06", "talk", 48.0,   3.0, 90,  None),
    ("07", "card", 51.0,   3.0, 90,  "card03"),
    ("08", "talk", 58.0,   4.0, 120, None),
    ("09", "card", 68.0,   3.0, 90,  "card04"),
    ("10", "talk", 71.0,   4.0, 120, None),
    ("11", "card", 78.0,   4.0, 120, "card05"),
    ("12", "talk", 82.0,   4.0, 120, None),
    ("13", "talk", 132.0,  4.0, 120, None),
    ("14", "card", 136.0,  3.0, 90,  "card06"),
    ("15", "talk", 139.0,  4.0, 120, None),
    ("16", "talk", 144.0,  7.0, 210, None),
]

VENC = ["-c:v", "libx264", "-preset", "medium", "-crf", "18", "-pix_fmt", "yuv420p",
        "-r", str(FPS), "-g", "60", "-keyint_min", "60", "-sc_threshold", "0"]
AENC = ["-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-ac", "2"]

def run(cmd, tag):
    p = subprocess.run(cmd, capture_output=True)
    if p.returncode != 0:
        print("FAIL", tag)
        print(p.stderr.decode("utf-8", "ignore")[-1200:])
        sys.exit(1)

def build_talk(sid, ss, dur, nfr):
    out = os.path.join(SEGDIR, f"seg{sid}.mp4")
    cmd = [FF, "-y", "-i", SRC, "-ss", f"{ss:.3f}", "-t", f"{dur:.3f}",
           "-frames:v", str(nfr), "-an"] + VENC + [out]
    run(cmd, f"mix-video {sid}")
    tmp = os.path.join(SEGDIR, f"a{sid}.m4a")
    run([FF, "-y", "-i", SRC, "-ss", f"{ss:.3f}", "-t", f"{dur:.3f}", "-vn",
         "-af", "aresample=48000"] + AENC + [tmp], f"mix-audio {sid}")
    fin = os.path.join(SEGDIR, f"fin{sid}.mp4")
    run([FF, "-y", "-i", out, "-i", tmp, "-map", "0:v", "-map", "1:a",
         "-c:v", "copy", "-c:a", "copy", "-shortest", fin], f"mix-mux {sid}")
    return fin

def build_card(sid, ss, dur, card):
    cv = os.path.join(WORK, "cards", card + ".mp4")
    out = os.path.join(SEGDIR, f"fin{sid}.mp4")
    cmd = [FF, "-y", "-i", cv, "-ss", f"{ss:.3f}", "-t", f"{dur:.3f}", "-i", SRC,
           "-map", "0:v", "-map", "1:a", "-c:v", "copy"] + AENC + \
          ["-af", "aresample=48000", "-t", f"{dur:.3f}", out]
    run(cmd, f"card {sid}")
    return out

files = []
for (sid, kind, ss, dur, nfr, card) in PLAN:
    if kind == "talk":
        files.append(build_talk(sid, ss, dur, nfr))
    else:
        files.append(build_card(sid, ss, dur, card))
    print("built", sid, kind)

# 统一检查每段时长
for f in files:
    p = subprocess.run([r"C:\Users\%USERNAME%\.local\bin\ffprobe.exe", "-v", "error",
                        "-show_entries", "format=duration", "-of", "default=nw=1:nk=1", f],
                       capture_output=True)
    print(os.path.basename(f), p.stdout.decode().strip())

# concat filter 重编码一次，保证无缝
n = len(files)
cmd = [FF, "-y"]
for f in files:
    cmd += ["-i", f]
parts = "".join(f"[{i}:v][{i}:a]" for i in range(n))
flt = f"{parts}concat=n={n}:v=1:a=1[v][a]"
cmd += ["-filter_complex", flt, "-map", "[v]", "-map", "[a]"] + VENC + AENC + \
       ["-movflags", "+faststart", "-b:v", "8M", OUT]
run(cmd, "concat")
print("DONE", OUT, os.path.getsize(OUT) / 1024 / 1024, "MB")
