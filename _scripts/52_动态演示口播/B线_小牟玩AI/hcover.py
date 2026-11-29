# -*- coding: utf-8 -*-
"""横向占用判据实测（§8.11）
对每张帧：算灰度<200 的暗像素在 x 上的分布
- 左半 x84-540 / 右半 x540-996 暗像素数
- 右端 x>=940 是否存在暗像素
判据：右半 >= 左半*0.40 且 x>=940 有暗像素
"""
import sys, os
from PIL import Image
import numpy as np

def measure(path, y0=430, y1=1150):
    """只统计内容带 y430-1150：右下小窗(y1192+)与底部字幕(y1700+)必须排除，
    否则小窗常驻右半会把一行行空白的帧也刷成 PASS（已踩过）。"""
    im = Image.open(path).convert("L")
    a = np.asarray(im, dtype=np.uint8)[y0:y1]
    dark = a < 200
    left = dark[:, 84:540].sum()
    right = dark[:, 540:996].sum()
    tail = dark[:, 940:996].sum()
    ratio = right / max(left, 1)
    ok = (ratio >= 0.40) and (tail > 0)
    return left, right, tail, ratio, ok

if __name__ == "__main__":
    for p in sys.argv[1:]:
        l, r, t, ra, ok = measure(p)
        print("%-28s L=%-7d R=%-7d tail=%-5d R/L=%.2f  %s" % (
            os.path.basename(p), l, r, t, ra, "PASS" if ok else "FAIL"))
