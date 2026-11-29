# -*- coding: utf-8 -*-
import re
src = open('full.py', encoding='utf-8').read()
i = src.index('SEGS = [')
j = src.index('\n]\n', i)
blk = src[i:j]
rows = re.findall(r'\(\s*([0-9.]+),\s*([0-9.]+),\s*"(\w+)"', blk)
ds = [(float(b) - float(a)) for a, b, _ in rows]
print(f'镜头数 {len(rows)}  平均 {sum(ds)/len(ds):.2f}s  最长 {max(ds):.2f}s')
print('超过 6 秒：')
for (a, b, n), d in zip(rows, ds):
    if d > 6:
        print(f'  {a}-{b}  {n:10s} {d:.2f}s')
