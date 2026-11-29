# -*- coding: utf-8 -*-
import ast, re
from pathlib import Path

s = Path("full.py").read_text(encoding="utf-8")
ast.parse(s)
i = s.index("SEGS = [")
j = s.index("\n]\n", i)
rows = re.findall(r'\(\s*([0-9.]+),\s*([0-9.]+),\s*"(\w+)"', s[i:j])
ds = [float(b) - float(a) for a, b, _ in rows]
print(f"镜数 {len(rows)}  平均 {sum(ds)/len(ds):.2f}s  最长 {max(ds):.2f}s  最短 {min(ds):.2f}s")
print("超 6.6s：", [(a, b) for (a, b, _), d in zip(rows, ds) if d > 6.6] or "无")
print("断点：", [(rows[k][1], rows[k + 1][0]) for k in range(len(rows) - 1)
                if rows[k][1] != rows[k + 1][0]] or "连续")
print("首尾：", rows[0][0], "->", rows[-1][1])
