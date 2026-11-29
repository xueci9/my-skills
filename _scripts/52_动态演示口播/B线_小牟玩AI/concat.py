# -*- coding: utf-8 -*-
"""仅重拼 23 段为最终成片。"""
import subprocess, os, sys
FF = r"C:\Users\%USERNAME%\.local\bin\ffmpeg.exe"
WORK, OUT = sys.argv[1], sys.argv[2]
files = [os.path.join(WORK, "segs3", f"f{i:02d}.mp4") for i in range(1, 24)]
missing = [f for f in files if not os.path.exists(f)]
if missing:
    print("MISSING", missing); sys.exit(1)
n = len(files)
cmd = [FF, "-y"]
for f in files: cmd += ["-i", f]
cmd += ["-filter_complex", "".join(f"[{i}:v][{i}:a]" for i in range(n)) + f"concat=n={n}:v=1:a=1[v][a]",
        "-map", "[v]", "-map", "[a]",
        "-c:v", "libx264", "-preset", "medium", "-crf", "18", "-pix_fmt", "yuv420p",
        "-r", "30", "-g", "30", "-keyint_min", "30", "-sc_threshold", "0",
        "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-ac", "2",
        "-movflags", "+faststart", "-b:v", "8M", OUT]
p = subprocess.run(cmd, capture_output=True)
if p.returncode != 0:
    print("FAIL"); print(p.stderr.decode("utf-8", "ignore")[-1500:]); sys.exit(1)
print("DONE", round(os.path.getsize(OUT) / 1048576, 2), "MB")
