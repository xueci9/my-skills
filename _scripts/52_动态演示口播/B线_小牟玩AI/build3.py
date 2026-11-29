# -*- coding: utf-8 -*-
"""v3：音频切成 7 个完整语义块；画面在块内切 23 镜。"""
import subprocess, os, sys

FF = r"C:\Users\%USERNAME%\.local\bin\ffmpeg.exe"
FP = r"C:\Users\%USERNAME%\.local\bin\ffprobe.exe"
SRC = r"C:\Users\%USERNAME%\Desktop\成片_口播精剪_151秒_v3.mp4"
WORK, OUT = sys.argv[1], sys.argv[2]
FPS = 30
SEG = os.path.join(WORK, "segs3"); os.makedirs(SEG, exist_ok=True)
CARDIR = os.path.join(WORK, "cards2")

# (id, 类型, 源起点, 时长, 卡片)
PLAN = [
    ("01", "card",   0.0,  2.20, "c01"),
    ("02", "talk",   2.2,  4.00, None),
    ("03", "talk",  10.0,  4.00, None),
    ("04", "card",  14.0,  2.50, "c02"),
    ("05", "talk",  16.5,  4.00, None),
    ("06", "card",  20.5,  3.50, "c03"),
    ("07", "talk",  46.0,  4.00, None),
    ("08", "card",  50.0,  4.00, "c04"),
    ("09", "talk",  54.0,  5.00, None),
    ("10", "card",  59.0,  3.00, "c05"),
    ("11", "talk",  62.0,  5.00, None),
    ("12", "card",  67.0,  3.50, "c06"),
    ("13", "talk",  70.5,  4.50, None),
    ("14", "card",  75.0,  3.00, "c07"),
    ("15", "card",  78.0,  4.00, "c08"),
    ("16", "talk",  82.0,  4.00, None),
    ("17", "card", 120.0,  3.00, "c09"),
    ("18", "talk", 123.0,  5.00, None),
    ("19", "card", 128.0,  4.00, "c10"),
    ("20", "talk", 132.0,  4.00, None),
    ("21", "card", 136.0,  4.00, "c11"),
    ("22", "talk", 140.0,  4.00, None),
    ("23", "talk", 144.0,  7.00, None),
]

VENC = ["-c:v", "libx264", "-preset", "medium", "-crf", "18", "-pix_fmt", "yuv420p",
        "-r", str(FPS), "-g", "30", "-keyint_min", "30", "-sc_threshold", "0"]
AENC = ["-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-ac", "2"]

def run(cmd, tag):
    p = subprocess.run(cmd, capture_output=True)
    if p.returncode != 0:
        print("FAIL", tag); print(p.stderr.decode("utf-8", "ignore")[-1500:]); sys.exit(1)

def build_talk(sid, ss, dur):
    out = os.path.join(SEG, f"f{sid}.mp4"); e = ss + dur
    flt = (f"[0:v]trim=start={ss:.3f}:end={e:.3f},setpts=PTS-STARTPTS,fps={FPS}[v];"
           f"[0:a]atrim=start={ss:.3f}:end={e:.3f},asetpts=PTS-STARTPTS,aresample=48000[a]")
    run([FF, "-y", "-i", SRC, "-filter_complex", flt, "-map", "[v]", "-map", "[a]"] + VENC + AENC + [out], f"talk{sid}")
    return out

def build_card(sid, ss, dur, card):
    cv = os.path.join(CARDIR, card + ".mp4"); out = os.path.join(SEG, f"f{sid}.mp4")
    e = ss + dur
    af = f"atrim=start={ss:.3f}:end={e:.3f},asetpts=PTS-STARTPTS,aresample=48000"
    run([FF, "-y", "-i", cv, "-i", SRC, "-map", "0:v", "-map", "1:a",
         "-c:v", "copy", "-af", af] + AENC + [out], f"card{sid}")
    return out

files = []
for (sid, kind, ss, dur, card) in PLAN:
    files.append(build_talk(sid, ss, dur) if kind == "talk" else build_card(sid, ss, dur, card))

print("--- 段时长核对 ---")
tot = 0.0; bad = 0
for f, (sid, kind, ss, dur, card) in zip(files, PLAN):
    p = subprocess.run([FP, "-v", "error", "-show_entries", "format=duration",
                        "-of", "default=nw=1:nk=1", f], capture_output=True)
    d = float(p.stdout.decode().strip()); tot += d
    mark = ""
    if abs(d - dur) > 0.04:
        mark = f"  <<< 偏差 {d-dur:+.3f}"; bad += 1
    print(f"{sid} {kind:4s} 计划{dur:.2f} 实际{d:.3f}{mark}")
print(f"总长 {tot:.3f}s，偏差段 {bad}")

n = len(files)
cmd = [FF, "-y"]
for f in files: cmd += ["-i", f]
cmd += ["-filter_complex", "".join(f"[{i}:v][{i}:a]" for i in range(n)) + f"concat=n={n}:v=1:a=1[v][a]",
        "-map", "[v]", "-map", "[a]"] + VENC + AENC + ["-movflags", "+faststart", "-b:v", "8M", OUT]
run(cmd, "concat")
print("DONE", OUT, round(os.path.getsize(OUT) / 1048576, 2), "MB")
