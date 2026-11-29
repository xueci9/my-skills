# -*- coding: utf-8 -*-
"""背景光感强度：取无内容区算亮度起伏
区域 y1250-1650 x80-640（避开人像/字幕/内容块）
输出：均值、std、min-max 差
std 越大 = 光团越明显；接近 0 = 一张平纸
"""
import sys, os
from PIL import Image, ImageFilter
import numpy as np

def flat(path, y0=1250, y1=1650, x0=80, x1=640):
    # 先大模糊抹掉纸纹噪点（σ6），只留下光团这种低频起伏
    im = Image.open(path).convert("L").filter(ImageFilter.GaussianBlur(9))
    a = np.asarray(im, dtype=np.float32)[y0:y1, x0:x1]
    return a.mean(), a.std(), a.max() - a.min(), np.percentile(a, 5), np.percentile(a, 95)

if __name__ == "__main__":
    for p in sys.argv[1:]:
        m, s, rng, p5, p95 = flat(p)
        print("%-22s mean=%.1f std=%.2f range=%.0f  p5=%.0f p95=%.0f  p95-p5=%.0f" % (
            os.path.basename(p), m, s, rng, p5, p95, p95 - p5))
