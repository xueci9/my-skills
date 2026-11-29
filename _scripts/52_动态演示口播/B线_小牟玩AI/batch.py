# -*- coding: utf-8 -*-
import subprocess, os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
PY = sys.executable
FULL = os.path.join(HERE, "full.py")
parts = [(0.0, 38.0), (38.0, 76.0), (76.0, 114.0), (114.0, 149.2)]
outs = []
for i, (a, b) in enumerate(parts, 1):
    o = os.path.join(HERE, f"p{i}.mp4")
    if os.path.exists(o) and os.path.getsize(o) > 100000:
        print("skip", o, flush=True); outs.append(o); continue
    r = subprocess.run([PY, FULL, o, f"{a}", f"{b}"], capture_output=True, text=True)
    print(f"part{i}", r.returncode, (r.stdout or "").strip().splitlines()[-1:] , flush=True)
    if r.returncode != 0:
        print((r.stderr or "")[-800:], flush=True)
        sys.exit(1)
    outs.append(o)

lst = os.path.join(HERE, "list.txt")
with open(lst, "w", encoding="utf-8") as f:
    for o in outs:
        f.write("file '%s'\n" % o.replace("\\", "/"))
final = os.path.join(HERE, "final.mp4")
FF = r"C:\Users\%USERNAME%\.local\bin\ffmpeg.exe"
r = subprocess.run([FF, "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", lst,
                    "-c", "copy", "-movflags", "+faststart", final], capture_output=True, text=True)
print("concat", r.returncode, (r.stderr or "")[-500:], flush=True)
print("DONE", final, round(os.path.getsize(final) / 1048576, 2), "MB", flush=True)
