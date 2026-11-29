import os
from PIL import Image
from collections import Counter
files = [
 r"C:\Users\%USERNAME%\Desktop\AI改稿避坑_图1封面_清单卡_明亮3比4.png",
 r"C:\Users\%USERNAME%\Desktop\AI改稿避坑_图2清单_明亮3比4.png",
 r"C:\Users\%USERNAME%\Desktop\第27A条_成片代做避坑_封面_竖版3比4.png",
 r"C:\Users\%USERNAME%\Desktop\封面_抖音_3x4.png",
]
for f in files:
    if not os.path.exists(f):
        print("MISS", f); continue
    im = Image.open(f).convert("RGB").resize((160, 160))
    c = Counter(im.getdata())
    print("==", os.path.basename(f))
    for col, n in c.most_common(8):
        print("   #%02X%02X%02X" % col, round(n/25600*100, 1), "%")
