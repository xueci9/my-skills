# -*- coding: utf-8 -*-
"""动态演示口播 · 特效原语库（2026-11-28 落地）
来源：42号 skill §十.5 查表A 的 92 项词库；本模块只收 PIL+ffmpeg 能确定实现的项。
统一接口：effect(img: ImageRGBA, p: float, **kw) -> ImageRGBA；p∈[0,1] 为该镜进度。
自验：python effects_primitives.py --selftest → 每项 p=0.02 vs p=1.0 必须有可见像素差。
真源色板：谋事者AI 封面 #F6EFE3 / #B84E32 / #5E85A8（42号 §〇.3）。
"""
import math, os, json, random
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageChops, ImageStat

BG    = (246, 239, 227)
CARD  = (252, 247, 238)
INK   = (43, 40, 35)
INK2  = (110, 96, 82)
RED   = (184, 78, 50)
BLUE  = (94, 133, 168)
LINE  = (222, 210, 192)
FONT_BOLD = r"C:\Windows\Fonts\SourceHanSansCNBold.ttf"
FONT_REG  = r"C:\Windows\Fonts\SourceHanSansCNRegular.ttf"

def A(rgb, a=255): return tuple(rgb) + (int(a),)
def F(sz, bold=True):
    return ImageFont.truetype(FONT_BOLD if bold else FONT_REG, max(8, int(sz)))
def eo(p):
    p = max(0.0, min(1.0, p)); return 1 - (1 - p) ** 3

def _blank(w=260, h=390):
    return Image.new("RGBA", (w, h), BG + (255,))

# ───────── ① 文字动效（14） ─────────
def typewriter(img, p, text="让AI改一个东西", xy=(20, 36), sz=28):
    d = ImageDraw.Draw(img)
    n = max(1, int(len(text) * eo(p)))
    d.text(xy, text[:n], font=F(sz), fill=A(INK)); return img

def char_pop(img, p, text="还不对", xy=(20, 70), sz=34):
    d = ImageDraw.Draw(img); x, y = xy
    for i, ch in enumerate(text):
        q = eo((p - i * 0.08) / 0.42)
        if q <= 0: continue
        f = F(sz * (1 + 0.28 * (1 - q)))
        d.text((x, y + (1 - q) * 18), ch, font=f, fill=A(RED, 255 * q))
        x += d.textlength(ch, font=F(sz)) + 2
    return img

def outline_write(img, p, text="描边", xy=(20, 110), sz=32):
    ImageDraw.Draw(img).text(xy, text, font=F(sz), fill=A(INK, 0),
                             stroke_width=max(1, int(3 * eo(p))), stroke_fill=A(RED)); return img

def mask_wipe(img, p, text="擦除", xy=(20, 150), sz=32):
    lay = Image.new("RGBA", img.size, (0,0,0,0))
    ImageDraw.Draw(lay).text(xy, text, font=F(sz), fill=A(INK))
    w = max(1, int(img.size[0] * eo(p)))
    m = Image.new("L", img.size, 0)
    ImageDraw.Draw(m).rectangle((0, 0, w, img.size[1]), fill=255)
    lay.putalpha(ImageChops.multiply(lay.getchannel("A"), m))
    img.alpha_composite(lay); return img

def weight_breath(img, p, text="字重呼吸", xy=(20, 190), sz=28):
    sw = 1 + int(2 * (0.5 + 0.5 * math.sin(2 * math.pi * p)))
    ImageDraw.Draw(img).text(xy, text, font=F(sz), fill=A(INK),
                             stroke_width=sw, stroke_fill=A(INK, 90)); return img

def tracking_open(img, p, text="字距展开", xy=(20, 230), sz=26):
    d = ImageDraw.Draw(img); gap = int(14 * eo(p)); x, y = xy
    for ch in text:
        d.text((x, y), ch, font=F(sz), fill=A(INK)); x += d.textlength(ch, font=F(sz)) + gap
    return img

def stagger_in(img, p, text="错位入场", xy=(20, 270), sz=22):
    d = ImageDraw.Draw(img)
    for i in range(3):
        q = eo((p - i * 0.16) / 0.45)
        if q > 0:
            d.text((xy[0] + int((1-q)*70), xy[1] + i * 34), text, font=F(sz), fill=A(INK, 255*q))
    return img

def highlight_sweep(img, p, text="高亮扫过", xy=(20, 320), sz=26):
    d = ImageDraw.Draw(img); f = F(sz); w = d.textlength(text, font=f)
    lay = Image.new("RGBA", img.size, (0,0,0,0))
    ImageDraw.Draw(lay).rectangle((xy[0]-4, xy[1]-4, xy[0]+w+4, xy[1]+sz+6), fill=A((255,214,150), 220*eo(p)))
    img.alpha_composite(lay)
    ImageDraw.Draw(img).text(xy, text, font=f, fill=A(INK)); return img

def number_roll(img, p, value=16, xy=(20, 350), sz=30):
    n = int(value * eo(p))
    ImageDraw.Draw(img).text(xy, "改到第 %d 版" % n, font=F(sz), fill=A(RED)); return img

def keyword_scale(img, p, text="东西", xy=(150, 30), sz=30):
    f = F(sz * (1 + 0.55 * eo(p)))
    ImageDraw.Draw(img).text(xy, text, font=f, fill=A(RED)); return img

def underline_grow(img, p, text="下划线生长", xy=(20, 60), sz=26):
    d = ImageDraw.Draw(img); f = F(sz); w = d.textlength(text, font=f)
    d.text(xy, text, font=f, fill=A(INK))
    d.rounded_rectangle((xy[0], xy[1]+sz+6, xy[0]+int(w*eo(p)), xy[1]+sz+10), radius=2, fill=A(RED))
    return img

def color_block_slide(img, p, text="色块衬底", xy=(20, 100), sz=26):
    d = ImageDraw.Draw(img); f = F(sz); w = d.textlength(text, font=f)
    x = xy[0] - int(120 * (1 - eo(p)))
    d.rounded_rectangle((x, xy[1]-4, x+w+12, xy[1]+sz+8), radius=10, fill=A(RED, 215))
    d.text((x+6, xy[1]), text, font=f, fill=A((255,250,242))); return img

def line_float(img, p, text="逐行上浮", xy=(20, 140), sz=22):
    d = ImageDraw.Draw(img)
    for i in range(3):
        q = eo((p - i*0.12)/0.5)
        if q > 0: d.text((xy[0], xy[1]+i*32+(1-q)*28), text, font=F(sz), fill=A(INK, 255*q))
    return img

def soft_fade(img, p, text="柔光淡入", xy=(20, 240), sz=26):
    lay = Image.new("RGBA", img.size, (0,0,0,0)); ImageDraw.Draw(lay).text(xy, text, font=F(sz), fill=A(INK,255))
    lay = lay.filter(ImageFilter.GaussianBlur(8 * (1 - eo(p))))
    img.alpha_composite(lay); return img

# ───────── ② 画面主体（10） ─────────
def card_push(img, p, x=30, y=160, w=200, h=120):
    d = ImageDraw.Draw(img); dx = int(-w * (1 - eo(p)))
    d.rounded_rectangle((x+dx+5, y+7, x+dx+w+5, y+h+7), radius=14, fill=A((150,128,100),28))
    d.rounded_rectangle((x+dx, y, x+dx+w, y+h), radius=14, fill=A(CARD), outline=A(LINE), width=2)
    d.text((x+dx+16, y+18), "卡片推入", font=F(22), fill=A(INK)); return img

def split_slide(img, p, y=300, h=60):
    d = ImageDraw.Draw(img); q = eo(p); w = img.size[0]
    d.rectangle((int(-w*0.4*(1-q)), y, int(w*0.5 - w*0.1*(1-q)), y+h), fill=A(RED,210))
    d.rectangle((int(w*0.5 + w*0.1*(1-q)), y, int(w + w*0.4*(1-q)), y+h), fill=A(BLUE,190))
    return img

def icon_outline(img, p, cx=60, cy=390, r=24):
    d = ImageDraw.Draw(img); q = eo(p)
    d.arc((cx-r, cy-r, cx+r, cy+r), 90, 90 + 360*q, fill=A(RED), width=4)
    if q > 0.6:
        s = (q-0.6)/0.4
        d.line((cx-10, cy, cx-10+10*s, cy+10*s), fill=A(RED), width=4)
        d.line((cx-10+10*s, cy+10*s, cx+14, cy-14*s), fill=A(RED), width=4)
    return img

def geo_morph(img, p, cx=140, cy=390, r=22):
    d = ImageDraw.Draw(img); q = eo(p); rad = int(r*q*3); hh = max(4, int(r*(0.12+0.88*q)))
    d.rounded_rectangle((cx-r, cy-hh, cx+r, cy+hh), radius=min(rad, r), fill=A(BLUE,220)); return img

def parallax(img, p):
    d = ImageDraw.Draw(img); q = eo(p)
    for k in range(5): d.line((0, 40+k*14+q*12, img.size[0], 40+k*14+q*12), fill=A(LINE,160), width=2)
    d.rounded_rectangle((40+q*30, 90+q*45, 200+q*30, 170+q*45), radius=10, fill=A(RED,210)); return img

def zoom_focus(img, p, cx=130, cy=250, w=120, h=70):
    sc = 1 + 0.5 * eo(p); w2, h2 = int(w*sc), int(h*sc)
    lay = Image.new("RGBA", img.size, (0,0,0,0)); ImageDraw.Draw(lay).rounded_rectangle(
        (cx-w//2, cy-h//2, cx+w//2, cy+h//2), radius=10, fill=A(CARD), outline=A(RED), width=3)
    crop = lay.crop((cx-w//2, cy-h//2, cx+w//2, cy+h//2)).resize((w2,h2), Image.LANCZOS)
    img.alpha_composite(crop, (cx-w2//2, cy-h2//2)); return img

def path_link(img, p):
    d = ImageDraw.Draw(img); pts = [(20,330),(80,300),(140,340),(210,300)]; q = eo(p)
    draw = max(1, int((len(pts)-1)*q))
    for i in range(draw): d.line((pts[i], pts[i+1]), fill=A(RED), width=3)
    return img

def chart_grow(img, p, y=360):
    d = ImageDraw.Draw(img)
    for i in range(6):
        h = int(60 * eo(max(0, min(1, (p - i*0.07)/0.5))))
        d.rectangle((20+i*36, y-h, 44+i*36, y), fill=A(RED if i<3 else BLUE, 220))
    return img

def spotlight_follow(img, p):
    lay = Image.new("RGBA", img.size, (0,0,0,0))
    x = int(img.size[0]*(0.25+0.5*p)); y = 250
    ImageDraw.Draw(lay).ellipse((x-60,y-60,x+60,y+60), fill=A((255,240,190),150))
    img.alpha_composite(lay.filter(ImageFilter.GaussianBlur(45))); return img

def glow_breath(img, p):
    lay = Image.new("RGBA", img.size, (0,0,0,0))
    a = int(40 + 80*(0.5+0.5*math.sin(2*math.pi*p)))
    ImageDraw.Draw(lay).ellipse((-40,-40,180,180), fill=A((255,214,220),a))
    img.alpha_composite(lay.filter(ImageFilter.GaussianBlur(60))); return img

def grain_texture(img, p):
    random.seed(1128); lay = Image.new("RGBA", img.size, (0,0,0,0)); d = ImageDraw.Draw(lay)
    for _ in range(4200):
        x = random.randrange(img.size[0]); y = random.randrange(img.size[1])
        d.point((x,y), fill=A(INK, int(10+70*p)))
    img.alpha_composite(lay); return img

def circle_expand(img, p, cx=130, cy=190, r=80):
    lay = Image.new("RGBA", img.size, (0,0,0,0)); ImageDraw.Draw(lay).text((cx-44,cy-16),"展开",font=F(28),fill=A(RED))
    rr = max(1, int(r*eo(p))); m = Image.new("L", img.size, 0)
    ImageDraw.Draw(m).ellipse((cx-rr,cy-rr,cx+rr,cy+rr), fill=255)
    lay.putalpha(ImageChops.multiply(lay.getchannel("A"), m))
    img.alpha_composite(lay); return img

# ───────── ③ 背景光效（6） ─────────
def gradient_flow(img, p):
    lay = Image.new("RGBA", img.size, (0,0,0,0)); d = ImageDraw.Draw(lay)
    for i in range(12):
        a = int(20 + 30*eo(max(0,1-abs(i/11-p))))
        d.rectangle((0, i*img.size[1]//12, img.size[0], (i+1)*img.size[1]//12), fill=A((255,232,236),a))
    img.alpha_composite(lay); return img

def grid_light(img, p):
    d = ImageDraw.Draw(img)
    for i in range(8):
        d.line((0, 20+i*44+int(10*p), img.size[0], 20+i*44+int(10*p)), fill=A(BLUE, int(90*eo(p))), width=1)
    return img

def dust_motes(img, p):
    random.seed(7); d = ImageDraw.Draw(img)
    for _ in range(80):
        x = random.randrange(img.size[0]); y = int(random.randrange(img.size[1]) - 30*p) % img.size[1]
        d.ellipse((x,y,x+2,y+2), fill=A(INK2, int(30+90*p)))
    return img

def vignette_breath(img, p):
    lay = Image.new("RGBA", img.size, (0,0,0,0)); d = ImageDraw.Draw(lay)
    d.ellipse((-60,-60,img.size[0]+60,img.size[1]+60), fill=(150,130,104,0))
    d.rectangle((0,0,img.size[0],img.size[1]), fill=A((150,130,104), int(40*p)))
    img.alpha_composite(lay.filter(ImageFilter.GaussianBlur(70))); return img

def light_band(img, p):
    lay = Image.new("RGBA", img.size, (0,0,0,0)); d = ImageDraw.Draw(lay)
    x = int(-160 + (img.size[0]+320)*p)
    d.polygon([(x,0),(x+50,0),(x+210,img.size[1]),(x+160,img.size[1])], fill=A((255,246,214),70))
    img.alpha_composite(lay.filter(ImageFilter.GaussianBlur(18))); return img

def lowfreq_flicker(img, p):
    lay = Image.new("RGBA", img.size, (0,0,0,0))
    a = int(18 + 34*(0.5+0.5*math.sin(2*math.pi*p*2)))
    ImageDraw.Draw(lay).ellipse((-60,20,img.size[0]+60,img.size[1]-20), fill=A((255,236,214),a))
    img.alpha_composite(lay.filter(ImageFilter.GaussianBlur(80))); return img

def halo(img, p):
    lay = Image.new("RGBA", img.size, (0,0,0,0))
    r = int(30+90*eo(p)); cx, cy = 190, 110
    ImageDraw.Draw(lay).ellipse((cx-r,cy-r,cx+r,cy+r), fill=A((255,224,226), int(90*eo(p))))
    img.alpha_composite(lay.filter(ImageFilter.GaussianBlur(45))); return img

# ───────── ④ 动态演示（6） ─────────
def keyword_card(img, p, x=20, y=20, w=220, h=90):
    d = ImageDraw.Draw(img); q = eo(p)
    d.rounded_rectangle((x, y+(1-q)*30, x+w, y+h+(1-q)*30), radius=14, fill=A(CARD), outline=A(LINE), width=2)
    d.text((x+16, y+16+(1-q)*30), "关键词", font=F(22), fill=A(INK))
    d.text((x+16, y+48+(1-q)*30), "改到第16版", font=F(26), fill=A(RED)); return img

def step_flow(img, p):
    d = ImageDraw.Draw(img)
    d.line((40, 150, 40, 150+int(130*eo(p))), fill=A(LINE), width=3)
    for i in range(3):
        q = eo((p-i*0.2)/0.45)
        if q <= 0: continue
        y = 150+i*65
        d.ellipse((32,y-8,48,y+8), fill=A(RED))
        d.text((60,y-12),"第 %d 步" % (i+1), font=F(20), fill=A(INK,255*q))
    return img

def compare_split(img, p, y=250):
    d = ImageDraw.Draw(img); q = eo(p); w = img.size[0]
    d.rectangle((20,y,20+int((w-40)*q),y+34), fill=A(RED,190))
    d.rectangle((w-20-int((w-40)*q),y+40,w-20,y+74), fill=A(BLUE,170))
    d.text((28,y+6),"改前",font=F(20),fill=A((255,250,242)))
    d.text((w-92,y+46),"改后",font=F(20),fill=A((255,250,242))); return img

def gauge(img, p, cx=130, cy=330, r=50):
    d = ImageDraw.Draw(img); q = eo(p)
    d.arc((cx-r,cy-r,cx+r,cy+r), 180, 180+180*q, fill=A(RED), width=8)
    ang = math.pi + math.pi*q
    d.line((cx,cy,cx+int(r*0.8*math.cos(ang)),cy+int(r*0.8*math.sin(ang))), fill=A(INK), width=3)
    return img

def progress_bar(img, p, x=20, y=370, w=220):
    d = ImageDraw.Draw(img)
    for k in range(8):
        q = eo(max(0,min(1,(p-k*0.06)/0.4)))
        d.rounded_rectangle((x+k*28, y, x+k*28+22, y+18), radius=4,
                            fill=A(RED if q>0.5 else LINE, 230))
    return img

def timeline(img, p, y=300):
    d = ImageDraw.Draw(img); w = img.size[0]-40
    d.line((20,y,20+int(w*eo(p)),y), fill=A(INK2), width=2)
    for i in range(4):
        if eo(p) >= i/3: d.ellipse((20+w*i/3-6, y-6, 20+w*i/3+6, y+6), fill=A(RED))
    return img

def focus_box(img, p, x=20, y=20, w=200, h=70):
    d = ImageDraw.Draw(img); q = eo(p)
    pad = int(12*(1-q)); d.text((x+16,y+20),"重点句",font=F(26),fill=A(INK))
    d.rounded_rectangle((x-pad,y-pad,x+w+pad,y+h+pad), radius=12, outline=A(RED,255*q), width=3)
    return img

def magnifier(img, p, cx=170, cy=220, r=40):
    d = ImageDraw.Draw(img); q = eo(p); rr = int(r*q)
    if rr > 4:
        d.ellipse((cx-rr,cy-rr,cx+rr,cy+rr), outline=A(RED), width=4)
        d.line((cx+rr*0.7,cy+rr*0.7,cx+rr*1.3,cy+rr*1.3), fill=A(RED), width=5)
        d.text((cx-20,cy-14),"?",font=F(int(20*q)),fill=A(RED))
    return img

EFFECTS = {
    "逐字浮现": typewriter, "关键词弹跳": char_pop, "描边书写": outline_write, "遮罩擦除": mask_wipe,
    "字重呼吸": weight_breath, "字距展开": tracking_open, "错位入场": stagger_in, "高亮扫过": highlight_sweep,
    "数字滚动": number_roll, "关键词放大": keyword_scale, "下划线生长": underline_grow,
    "色块衬底滑入": color_block_slide, "逐行上浮": line_float, "柔光淡入": soft_fade,
    "卡片推入": card_push, "分屏滑入": split_slide, "图标描边生长": icon_outline, "几何变形": geo_morph,
    "图层视差": parallax, "缩放聚焦": zoom_focus, "路径连线": path_link, "数据图表生长": chart_grow,
    "聚光跟随": spotlight_follow, "柔光呼吸": glow_breath, "噪点纹理": grain_texture, "圆形展开": circle_expand,
    "渐变流动": gradient_flow, "网格光": grid_light, "粒子微尘": dust_motes, "暗角呼吸": vignette_breath,
    "流动光带": light_band, "低频闪烁光": lowfreq_flicker, "圆形光晕": halo,
    "关键词卡片": keyword_card, "步骤流程": step_flow, "对比分屏": compare_split, "数据仪表": gauge,
    "进度条": progress_bar, "时间轴": timeline, "重点框选": focus_box, "放大镜": magnifier,
}

def selftest(out_dir=None):
    out_dir = out_dir or os.path.dirname(os.path.abspath(__file__))
    os.makedirs(out_dir, exist_ok=True)
    report, tiles = [], []
    for name, fn in EFFECTS.items():
        try:
            a = _blank(); b = _blank()
            fn(a, 0.02); fn(b, 1.0)
            diff = ImageStat.Stat(ImageChops.difference(a.convert("RGB"), b.convert("RGB"))).mean
            score = sum(diff)/3
            ok = score >= 0.25
            report.append({"效果": name, "函数": fn.__name__, "p0_p1平均像素差": round(score,2), "可见变化": ok})
            mid = _blank(); fn(mid, 0.6)
            ImageDraw.Draw(mid).text((6, 362), name, font=F(16), fill=A(INK))
            tiles.append(mid)
            print(("PASS " if ok else "FAIL ") + name + " diff=%.2f" % score)
        except Exception as e:
            report.append({"效果": name, "函数": fn.__name__, "错误": repr(e), "可见变化": False})
            print("ERROR", name, repr(e))
    cols = 8; rows = (len(tiles)+cols-1)//cols
    sheet = Image.new("RGB", (260*cols, 390*rows), BG)
    for i, t in enumerate(tiles): sheet.paste(t.convert("RGB"), ((i%cols)*260, (i//cols)*390))
    sheet_path = os.path.join(out_dir, "effects_contact_sheet.png"); sheet.save(sheet_path)
    manifest_path = os.path.join(out_dir, "effects_manifest.json")
    json.dump(report, open(manifest_path, "w", encoding="utf-8"), ensure_ascii=False, indent=2)
    bad = [r for r in report if not r["可见变化"]]
    print("总计 %d 项；失败 %d；contact=%s" % (len(EFFECTS), len(bad), sheet_path))
    return bad

if __name__ == "__main__":
    import sys
    bad = selftest()
    sys.exit(1 if bad else 0)
