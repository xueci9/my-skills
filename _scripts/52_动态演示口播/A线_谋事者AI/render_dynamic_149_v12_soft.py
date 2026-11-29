# -*- coding: utf-8 -*-
"""v11：旧画面插屏——口播提到"昨天那个视频/截图/以前视频"时弹出画面提示卡。

作者23:09原话：口播里有一句"昨天那个版本视频"，豆包和Loomy版本都有
"昨天的画面视频提示"，要求加上；以后做视频会用截图/旧视频做演示，这个效果得有。
质感沿用v10（作者本轮："还可以，比之前好一些"）。

插屏 = 数据表驱动：INSET_SOURCES 里每条 = 触发关键词列表 + 素材图路径 + 底部说明。
命中主标题/字幕中任一关键词 → 该事件段内弹出插屏卡（左侧真实旧视频帧 + 右侧说明）。
扩展只改 INSET_SOURCES 一行，不动渲染逻辑。

v10 保留：多层径向光晕背景 + 句内关键词双色 + D/M/S疏密 + 音轨copy。

对照豆包原片实测拆解的质感手法（全部复刻）：
1) 背景：暖白底 + 多层大半径高斯模糊彩色光晕(粉/橘/蓝)缓慢呼吸 + 细颗粒噪点
2) 句内双色：主标题/字幕同句内关键词单独朱红（豆包"改一个东西"的"东西"红）
3) 关键词自动提取：数字+量词、程度词、核心名词，不硬编码
4) 保留 v9：D/M/S疏密曲线、PIL逐帧、圆角卡阴影、音轨copy

真源：asr.json 67句；构图沿用豆包v3(暖白+朱红+右下画中画)。"""
import json, math, os, sys, subprocess, random
from PIL import Image, ImageDraw, ImageFont, ImageFilter

ASR = r"C:/Users/%USERNAME%/Desktop/今日抖音小红书素材/抖音_谋事者AI/11-27_第1次尝试改16版/_中间产物_1127/asr.json"
SRC = r"C:/Users/%USERNAME%/Desktop/成片_口播精剪_149秒_音画同步.mp4"
OUT = r"C:/Users/%USERNAME%/Desktop/样片_v12_柔和版_20秒.mp4"
W, H, FPS = 1080, 1920, 30
DUR = 20.0

# 旧画面插屏素材表：命中任一关键词 → 弹该素材卡。扩展只加一行。
ASSETS = r"D:/WorkBuddy工作区/2026-11-27-21-29-34/assets"
INSET_SOURCES = [
    {"kw": ["昨天", "发的那个视频", "那个视频", "之前的视频", "旧视频", "截图"],
     "img": ASSETS + "/yesterday_thumb_square.png",
     "cap": "昨天发的那条视频", "note": "（旧画面演示位）"},
]
_INSET_IMG = {}
def inset_img(path):
    if path not in _INSET_IMG and os.path.isfile(path):
        _INSET_IMG[path] = Image.open(path).convert("RGB")
    return _INSET_IMG.get(path)
FB = "C:/Windows/Fonts/msyhbd.ttc"
FR = "C:/Windows/Fonts/msyh.ttc"

RED = (228, 86, 72)
BLUE = (104, 146, 212)
INK = (43, 43, 43)
GREY = (120, 118, 116)
WHITE = (255, 255, 255)
SHADOW = (222, 216, 206)

_fc = {}
def font(sz, bold=False):
    k = (sz, bold)
    if k not in _fc: _fc[k] = ImageFont.truetype(FB if bold else FR, sz)
    return _fc[k]

T2S = str.maketrans({
    "讓":"让","個":"个","幾":"几","還":"还","對":"对","視":"视","頻":"频","過":"过",
    "與":"与","後":"后","裡":"里","這":"这","騰":"腾","記":"记","錄":"录","輯":"辑",
    "閉":"闭","環":"环","認":"认","錯":"错","場":"场","時":"时","間":"间","問":"问",
    "題":"题","麼":"么","樣":"样","據":"据","關":"关","於":"于","並":"并","說":"说",
    "話":"话","價":"价","錢":"钱","銀":"银","為":"为","從":"从","會":"会","東":"东",
    "開":"开","嚐":"尝","執":"执","機":"机","軟":"软","條":"条","進":"进","點":"点",
    "線":"线","準":"准","備":"备","務":"务","細":"细","沒":"没","況":"况","現":"现",
    "來":"来","舉":"举","發":"发","邏":"逻","覺":"觉","撐":"撑","國":"国","幹":"干",
    "買":"买","應":"应","當":"当","們":"们","數":"数","訴":"诉","範":"范","謀":"谋",
    "違":"违","證":"证","實":"实","氣":"气","嘗":"尝","訪":"访",
})
def cn(s): return s.translate(T2S)

def ease_out(t):
    t = max(0.0, min(1.0, t)); return 1 - (1 - t) ** 3
def ease_back(t):
    t = max(0.0, min(1.0, t)); c = 1.70158
    return 1 + (c+1)*(t-1)**3 + c*(t-1)**2
def ease_sine(t):
    t = max(0.0, min(1.0, t)); return -(math.cos(math.pi*t)-1)/2

# 关键词：数字量词 / 程度词 / 核心名词 —— 豆包式"改一个东西"的"东西"
KW_WORDS = ["东西","十几版","第16版","三四个小时","记录","最多","举例","口播","视频",
            "逻辑闭环","闭环","结果","深度","范围","指令","数据","错了","正确","方向",
            "模板","停手","架子","认错","面子","成本","时间","银子","复盘","问题",
            "AI","剪辑","字幕","音频","轨道","对话","扫描","产业链路","基础","百分比"]
NUM_RE = None
def highlight(text):
    """返回 (前, 关键词, 后)：优先命中KW_WORDS，否则取含数字/量词的尾部。"""
    for kw in KW_WORDS:
        i = text.find(kw)
        if i >= 0:
            return text[:i], kw, text[i+len(kw):]
    # 兜底：含数字则取数字前后4字
    import re
    m = re.search(r"[0-9零一二三四五六七八九十]+", text)
    if m:
        a = max(0, m.start()-2); b = min(len(text), m.end()+2)
        return text[:a], text[a:b], text[b:]
    if len(text) > 4:
        return text[:-3], text[-3:], ""
    return "", text, ""

def shadow_card(img, box, radius=22, fill=WHITE, border=None, bw=3, off=(6, 8)):
    d = ImageDraw.Draw(img); x0,y0,x1,y1 = box
    d.rounded_rectangle((x0+off[0],y0+off[1],x1+off[0],y1+off[1]), radius=radius, fill=SHADOW)
    d.rounded_rectangle(box, radius=radius, fill=fill, outline=border, width=bw)

def txt(img, s, xy, sz, color=INK, bold=False, anchor="la"):
    ImageDraw.Draw(img).text(xy, s, font=font(sz, bold), fill=color, anchor=anchor)

def bicolor_line(img, text, xy, sz, anchor="la", base=INK, kw=RED, bold=True):
    """句内双色排版：关键词红色，其余主色。返回总宽度。"""
    pre, key, post = highlight(text)
    f = font(sz, bold)
    d = ImageDraw.Draw(img)
    segs = [(pre, base), (key, kw), (post, base)]
    x, y = xy
    widths = [d.textlength(s, font=f) for s, _ in segs]
    total = sum(widths)
    if anchor == "ma": x -= total / 2
    elif anchor == "ra": x -= total
    for (s, c), w in zip(segs, widths):
        if s: d.text((x, y), s, font=f, fill=c)
        x += w
    return total

# ---------- 背景：多层径向光晕（绸缎核心） ----------
def make_bg(t):
    img = Image.new("RGBA", (W, H), (250, 247, 241, 255))
    # 三层大半径柔光，缓慢呼吸漂移
    glows = [
        (-180, -200, 620, (255, 214, 220, 115), 150),   # 粉（左上）
        (600, 220, 1400, (255, 236, 205, 95), 170),      # 暖橘（右中）
        (-160, 1100, 700, (215, 232, 250, 70), 160),     # 淡蓝（左下）
    ]
    for gx, gy, r, col, blur in glows:
        layer = Image.new("RGBA", (W, H), (0,0,0,0))
        d = ImageDraw.Draw(layer)
        dx = 30*ease_sine((t*0.12)%1); dy = 22*ease_sine((t*0.09+0.3)%1)
        d.ellipse((gx+dx-r, gy+dy-r, gx+dx+r, gy+dy+r), fill=col)
        layer = layer.filter(ImageFilter.GaussianBlur(blur))
        img = Image.alpha_composite(img, layer)
    # 细颗粒噪点（低强度，增加材质感）
    import random
    random.seed(7)
    noise = Image.new("RGBA", (W, H), (0,0,0,0))
    nd = ImageDraw.Draw(noise)
    for _ in range(900):
        x = random.randint(0, W); y = random.randint(0, H)
        nd.point((x,y), fill=(120,110,100,random.randint(12,30)))
    img = Image.alpha_composite(img, noise)
    return img.convert("RGB")

# ---------- 语义疏密：沿用 v9 ----------
LEVELS = ["D","D","D","M","M","D","M","M","M","M","S","S","S","D","D","D","M","M","M","M","S","S","S","M","M","S","S","S","S","S","M","M","D","D","D","M","D","D","D","M","D","M","M","S","S","S","S","M","D","D","M","M","M","S","S","S","S","M","M","D","D","D","D","D","M","M","M","M"]
COMPS = ["tracks","number","cards","grid","list","tracks","cards","number","grid","list"]

def build_events(dur):
    segs = json.load(open(ASR, encoding="utf-8"))
    segs = [s for s in segs if s["s"] < dur]
    ev, i = [], 0
    while i < len(segs):
        lv = LEVELS[i] if i < len(LEVELS) else "M"
        span = {"D":1,"M":2,"S":3}[lv]
        grp = segs[i:i+span]
        ev.append({"a":grp[0]["s"], "b":min(grp[-1]["e"],dur), "lv":lv,
                   "title":cn(grp[0]["t"]), "subs":[cn(g["t"]) for g in grp],
                   "comp":COMPS[len(ev)%len(COMPS)]})
        i += span
    return ev

def cur_event(t, evs):
    if not evs: return None
    for e in evs:
        if e["a"] <= t < e["b"]: return e
    return evs[0] if t < evs[0]["a"] else evs[-1]

def sub_at(e, t):
    r = max(0.0, min(0.999999, (t-e["a"])/max(0.01,e["b"]-e["a"])))
    return e["subs"][min(len(e["subs"])-1, int(r*len(e["subs"])))]

def comp_tracks(img, e, t, p, dense):
    d = ImageDraw.Draw(img)
    for k in range(3 if dense else 2):
        y = 590 + k*112
        pk = ease_back(max(0,min(1,p*1.6-k*0.18))); x = int(90+(1-pk)*900)
        d.rounded_rectangle((x+4,y+6,x+884,y+100), radius=16, fill=SHADOW)
        d.rounded_rectangle((x,y,x+880,y+94), radius=18, fill=WHITE, outline=RED if k==0 else BLUE, width=2)
        bicolor_line(img, ["字幕轨","音频轨","视频轨"][k], (x+26,y+30), 30, base=INK, kw=RED, bold=True)
        for g in range(7 if dense else 5):
            gp = ease_out(max(0,min(1,(p*1.6-k*0.18-0.2-g*0.06)*4)))
            if gp<=0: continue
            gx=x+210+g*92; col=RED if k==0 else BLUE
            d.rounded_rectangle((gx,y+26,gx+int(74*gp),y+62), radius=8, fill=col)

def comp_cards(img, e, t, p, dense):
    d = ImageDraw.Draw(img)
    for k in range(2 if dense else 1):
        pk = ease_back(max(0,min(1,p*1.5-k*0.2))); x=int(90+(1-pk)*900); y=600+k*128
        shadow_card(img,(x,y,x+880,y+108),18,WHITE,RED if k==0 else BLUE,3)
        d.rounded_rectangle((x+22,y+36,x+22+int(800*ease_out(max(0,p-k*0.2))),y+76),radius=10,
                            fill=RED if k==0 else BLUE)

def comp_number(img, e, t, p, dense):
    d = ImageDraw.Draw(img)
    shadow_card(img,(330,590,750,800),24,WHITE,RED,4)
    stages=["1.0","1.3","1.6"] if dense else ["1.0","1.6"]
    q=min(len(stages)-1,int(p*len(stages))); sz=96+int(6*math.sin(t*3))
    txt(img,stages[q],(540,632),sz,RED,True,"ma")

def comp_grid(img, e, t, p, dense):
    d=ImageDraw.Draw(img); rows,cols=(2,6) if dense else (1,6)
    for r in range(rows):
        for c in range(cols):
            k=r*cols+c; gp=ease_out(max(0,min(1,(p*1.8-k*0.055)*4)))
            if gp<=0: continue
            col=RED if k%3==0 else BLUE; x,y=160+c*130,600+r*142
            w_,h_=int(108*gp),int(122*gp)
            soft=tuple(min(255,int(v+(255-v)*0.55)) for v in col)
            d.rounded_rectangle((x-7,y-7,x+w_+7,y+h_+7),radius=30,fill=soft)
            d.rounded_rectangle((x,y,x+w_,y+h_),radius=24,fill=col,outline=tuple(min(255,int(v+(255-v)*0.35)) for v in col),width=2)

def comp_list(img, e, t, p, dense):
    d=ImageDraw.Draw(img)
    items=["先停手","看方向","拆架子重画"] if dense else ["先停手","看方向"]
    for k,it in enumerate(items):
        pk=ease_back(max(0,min(1,p*1.6-k*0.22)))
        if pk<=0: continue
        x=int(90+(1-pk)*800); y=610+k*132
        txt(img,f"0{k+1}",(x,y),46,RED,True); txt(img,it,(x+96,y+4),42,INK,True)

COMPS_FN={"tracks":comp_tracks,"cards":comp_cards,"number":comp_number,"grid":comp_grid,"list":comp_list}

def match_inset(e):
    """当前事件标题/字幕命中哪条旧画面素材；返回该条或 None。"""
    text = e["title"] + "".join(e["subs"])
    for src in INSET_SOURCES:
        if any(kw in text for kw in src["kw"]):
            return src
    return None

def comp_inset(img, e, t, p, src):
    """旧画面插屏卡：左侧真实旧视频帧 + 右侧说明 + 底部演示位；ease_back 弹入。
    位置 y=600..1080，避开顶部标题(y480)与底部字幕(y1824)与右下画中画(y1186+)。"""
    d = ImageDraw.Draw(img)
    pk = ease_back(max(0, min(1, p * 1.5)))
    x0, x1 = 70, 1010
    y0 = int(1080 - 480 * pk)          # 从下方弹入
    y1 = y0 + 480
    if y1 <= 600: return
    shadow_card(img, (x0, y0, x1, y1), 26, WHITE, RED, 4, (8, 11))
    # 顶部标签
    d.rounded_rectangle((x0+24, y0+22, x0+196, y0+72), radius=22, fill=RED)
    txt(img, "旧画面", (x0+42, y0+32), 26, WHITE, True)
    # 左侧真实旧视频帧缩略图
    thumb = inset_img(src["img"])
    if thumb:
        tw = 300; th = 300
        tx, ty = x0+28, y0+96
        img.paste(thumb.resize((tw, th)), (tx, ty))
        d.rounded_rectangle((tx, ty, tx+tw, ty+th), radius=14, outline=RED, width=2)
    else:
        tx, ty = x0+28, y0+96
        d.rounded_rectangle((tx, ty, tx+300, ty+300), radius=12, fill=(238,232,224), outline=GREY, width=3)
        txt(img, "素材缺失", (tx+70, ty+130), 28, GREY, True)
    # 右侧说明
    rx = x0+360
    bicolor_line(img, src["cap"], (rx, y0+120), 44, base=INK, kw=RED, bold=True)
    # 素材来源说明（不重复底部字幕那句口播——同帧两句口播会让人困惑）
    txt(img, "来源：昨天的成片 · 真人出镜", (rx, y0+196), 30, GREY)
    txt(img, src["note"], (rx, y0+248), 30, RED, True)
    # 底部演示位（留白提示：以后换截图/旧视频只改素材表一行）
    d.line((x0+360, y0+320, x1-28, y0+320), fill=(226,220,212), width=2)
    txt(img, "换截图 / 旧视频 → 改素材表一行", (rx, y0+340), 24, GREY)

_BG_CACHE = {}
def cached_bg(t):
    # 光晕每0.5秒重算一次即可（变化极缓），缓存复用避免每帧3次高斯模糊
    key = int(t * 2)
    if key not in _BG_CACHE:
        if len(_BG_CACHE) > 8:
            _BG_CACHE.clear()
        _BG_CACHE[key] = make_bg(key / 2.0)
    return _BG_CACHE[key].copy()

def render_frame(t, events):
    img = cached_bg(t)
    d = ImageDraw.Draw(img)
    # 顶部进度条
    d.rounded_rectangle((0,0,int(W*min(1,t/DUR)),8),radius=4,fill=RED)
    # 顶部胶囊
    shadow_card(img,(48,84,236,142),28,RED,None,0,(4,6))
    txt(img,"真实踩坑",(70,98),28,WHITE,True)
    txt(img,"谋事者AI / 第16版",(W-48,104),24,GREY,False,"ra")
    e = cur_event(t, events)
    if e:
        dense = e["lv"]=="D"
        p = max(0,min(1,(t-e["a"])/max(0.5,(e["b"]-e["a"])*0.55)))
        # 主标题：句内双色（关键词红），密=大+弹入
        sz = 78 if dense else (64 if e["lv"]=="M" else 54)
        pk = ease_back(p) if dense else ease_out(p)
        ty = int(480-60*pk)
        bicolor_line(img, e["title"], (70,ty), sz, base=INK, kw=RED, bold=True)
        ul = 70+int((sz*len(e["title"])*0.9+40)*ease_out(p))
        d.rounded_rectangle((70,ty+sz+24,ul,ty+sz+32),radius=4,fill=RED)
        # 组件：命中旧画面素材 → 插屏卡替换普通组件（不与画中画/字幕重叠）
        src = match_inset(e)
        if src:
            comp_inset(img, e, t, p, src)
        else:
            COMPS_FN[e["comp"]](img,e,t,p,dense)
    # 画中画框
    shadow_card(img,(697,1186,1040,1691),22,WHITE,RED,2,(10,12))
    d.rounded_rectangle((925,1138,1030,1178),radius=12,fill=RED)
    txt(img,"直播中",(940,1143),24,WHITE,True)
    # 底部字幕：句内关键词双色（豆包"十几版"红）
    d.line((48,1790,W-48,1790),fill=RED,width=2)
    if e:
        bicolor_line(img, sub_at(e,t), (W//2,1824), 40, anchor="ma", base=INK, kw=RED, bold=True)
    return img

def main():
    if not os.path.isfile(SRC): print("SRC_MISSING"); sys.exit(2)
    if not os.path.isfile(ASR): print("ASR_MISSING"); sys.exit(2)
    events = build_events(DUR)
    print("EVENTS",len(events),[(e["lv"],e["comp"]) for e in events])
    fc=("[1:v]crop=680:960:200:330,scale=333:495,setsar=1[pip];"
        "[0:v][pip]overlay=701:1190:enable='gte(t,0)'[v]")
    cmd=["ffmpeg","-y","-v","error",
         "-f","rawvideo","-pix_fmt","rgb24","-s",f"{W}x{H}","-r",str(FPS),"-i","-",
         "-i",SRC,"-filter_complex",fc,"-map","[v]","-map","1:a:0",
         "-c:v","libx264","-preset","veryfast","-crf","19","-pix_fmt","yuv420p",
         "-r",str(FPS),"-c:a","copy","-t",str(DUR),OUT]
    p=subprocess.Popen(cmd,stdin=subprocess.PIPE,stdout=subprocess.DEVNULL,stderr=subprocess.PIPE)
    n=int(DUR*FPS)
    for i in range(n):
        p.stdin.write(render_frame(i/FPS,events).tobytes())
        if i%150==0: print("frame",i,"/",n)
    p.stdin.close(); err=p.stderr.read().decode("utf-8","replace"); rc=p.wait()
    if rc: print("FFMPEG_FAIL",err[-3000:]); sys.exit(rc)
    print("OUT",OUT,os.path.getsize(OUT),"bytes")

if __name__=="__main__": main()
