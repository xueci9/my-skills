# -*- coding: utf-8 -*-
"""v2：用 trim/atrim 滤镜按绝对时间精确切段，避免 -ss 输出端时间戳偏移。"""
import subprocess, os, sys

FF = r"C:\Users\%USERNAME%\.local\bin\ffmpeg.exe"
FP = r"C:\Users\%USERNAME%\.local\bin\ffprobe.exe"
SRC = r"C:\Users\%USERNAME%\Desktop\成片_口播精剪_151秒_v3.mp4"
WORK = sys.argv[1]
OUT = sys.argv[2]
FPS = 30
SEGDIR = os.path.join(WORK, "segs2")
os.makedirs(SEGDIR, exist_ok=True)

# (seg_id, 类型, 源起始秒, 时长秒, 卡片名)
PLAN = [
    ("01", "card",  0.0,   2.0, "card01"),
    ("02", "talk",  2.0,   4.5, None),
    ("03", "talk", 18.0,   4.0, None),
    ("04", "card", 22.0,   2.0, "card02"),
    ("05", "talk", 26.0,   5.5, None),
    ("06", "talk", 48.0,   3.0, None),
    ("07", "card", 51.0,   3.0, "card03"),
    ("08", "talk", 58.0,   4.0, None),
    ("09", "card", 68.0,   3.0, "card04"),
    ("10", "talk", 71.0,   4.0, None),
    ("11", "card", 78.0,   4.0, "card05"),
    ("12", "talk", 82.0,   4.0, None),
    ("13", "talk", 132.0,  4.0, None),
    ("14", "card", 136.0,  3.0, "card06"),
    ("15", "talk", 139.0,  4.0, None),
    ("16", "talk", 144.0,  7.0, None),
]

VENC = ["-c:v", "libx264", "-preset", "medium", "-crf", "18", "-pix_fmt", "yuv420p",
        "-r", str(FPS), "-g", "30", "-keyint_min", "30", "-sc_threshold", "0"]
AENC = ["-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-ac", "2"]

def run(cmd, tag):
    p = subprocess.run(cmd, capture_output=True)
    if p.returncode != 0:
        print("FAIL", tag)
        print(p.stderr.decode("utf-8", "ignore")[-1500:])
        sys.exit(1)

def build_talk(sid, ss, dur):
    out = os.path.join(SEGDIR, f"fin{sid}.mp4")
    e = ss + dur
    flt = (f"[0:v]trim=start={ss:.3f}:end={e:.3f},setpts=PTS-STARTPTS,fps={FPS}[v];"
           f"[0:a]atrim=start={ss:.3f}:end={e:.3f},asetpts=PTS-STARTPTS,aresample=48000[a]")
    run([FF, "-y", "-i", SRC, "-filter_complex", flt, "-map", "[v]", "-map", "[a]"]
        + VENC + AENC + [out], f"talk {sid}")
    return out

def build_card(sid, ss, dur, card):
    cv = os.path.join(WORK, "cards", card + ".mp4")
    out = os.path.join(SEGDIR, f"fin{sid}.mp4")
    e = ss + dur
    af = f"atrim=start={ss:.3f}:end={e:.3f},asetpts=PTS-STARTPTS,aresample=48000"
    run([FF, "-y", "-i", cv, "-i", SRC, "-map", "0:v", "-map", "1:a",
         "-c:v", "copy", "-af", af] + AENC + [out], f"card {sid}")
    return out

files = []
for (sid, kind, ss, dur, card) in PLAN:
    files.append(build_talk(sid, ss, dur) if kind == "talk" else build_card(sid, ss, dur, card))

print("--- 每段实际时长（目标 = 计划）---")
tot = 0.0
for (f, (sid, kind, ss, dur, card)) in zip(files, PLAN):
    p = subprocess.run([FP, "-v", "error", "-show_entries", "format=duration",
                        "-of", "default=nw=1:nk=1", f], capture_output=True)
    d = float(p.stdout.decode().strip())
    tot += d
    flag = "" if abs(d - dur) < 0.04 else "  <<< 偏差"
    print(f"seg{sid} {kind:5s} 计划{dur:.2f} 实际{d:.3f}{flag}")
print(f"计划总长 {sum(x[3] for x in PLAN):.2f} / 实际合计 {tot:.3f}")

n = len(files)
cmd = [FF, "-y"]
for f in files:
    cmd += ["-i", f]
parts = "".join(f"[{i}:v][{i}:a]" for i in range(n))
cmd += ["-filter_complex", f"{parts}concat=n={n}:v=1:a=1[v][a]",
        "-map", "[v]", "-map", "[a]"] + VENC + AENC + \
       ["-movflags", "+faststart", "-b:v", "8M", OUT]
run(cmd, "concat")
print("DONE", OUT, round(os.path.getsize(OUT) / 1048576, 2), "MB")
