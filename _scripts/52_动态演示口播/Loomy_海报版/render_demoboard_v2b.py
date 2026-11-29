# -*- coding: utf-8 -*-
"""
奶白演示板样片 v2（Loomy 审美版·杂志编辑感）—— RS-2026-1127-02
风格体系锁死同规范卡 v2；画面表达全新编排（非样片复刻）：
  场景1 左对齐大字阶梯 + 半出血大红数字滚动水印
  场景2 垂直刻度时间轴（节点逐个点亮+红线生长+×5计数）
  场景3 对话气泡流（打字机+光标闪烁）+ 16:9 视频横卡
框架层不变：真实踩坑胶囊 / 真人右下小窗 / 底部字幕；转场=遮罩擦除
"""
from PIL import Image, ImageDraw, ImageFont, ImageFilter
import numpy as np, os

W, H, FPS = 1080, 1920, 30
CREAM, CREAM2 = (255,249,242), (255,239,230)
RED, INK, GREY = (232,40,30), (31,35,40), (74,80,84)
LGREY, BORDER = (154,158,162), (240,228,214)
WHITE = (255,255,255)
BOLD = "C:/Windows/Fonts/SourceHanSansCNBold.ttf"
REG  = "C:/Windows/Fonts/SourceHanSansCNRegular.ttf"
f_cap   = ImageFont.truetype(BOLD, 44)
f_kick  = ImageFont.truetype(REG, 54)     # 场景1 引语
f_big   = ImageFont.truetype(BOLD, 150)   # 场景1 大标题
f_num   = ImageFont.truetype(BOLD, 560)   # 超大数字水印
f_note  = ImageFont.truetype(REG, 40)     # 小标注
f_h2    = ImageFont.truetype(BOLD, 72)    # 场景2 标题
f_node  = ImageFont.truetype(REG, 44)     # 时间轴节点文字
f_x5    = ImageFont.truetype(BOLD, 110)   # ×5 计数
f_small = ImageFont.truetype(REG, 32)     # 气泡角标/期号
f_bub   = ImageFont.truetype(REG, 44)     # 气泡文字
f_tag   = ImageFont.truetype(REG, 36)     # 视频卡标注
f_sub   = ImageFont.truetype(BOLD, 54)    # 字幕
f_live  = ImageFont.truetype(REG, 26)
f_cnt   = ImageFont.truetype(REG, 44)

FRAMES_DIR = r"C:\Users\%USERNAME%\Documents\Loomy Workspace\渲染样片_1127\frames"
OUT_DIR    = r"C:\Users\%USERNAME%\Documents\Loomy Workspace\渲染样片_1127"
N_FRAMES   = 495

def ease(p):
    if p <= 0: return 0.0
    if p >= 1: return 1.0
    return p*p*(3-2*p)
def seg(t, a, b):
    return ease((t-a)/(b-a)) if b > a else (1.0 if t >= a else 0.0)

def text_w(font, s):
    tmp = Image.new("RGBA",(10,10)); return ImageDraw.Draw(tmp).textlength(s, font=font)
def paste_alpha(img, layer, pos): img.paste(layer, pos, layer)
def lay(): return Image.new("RGBA",(W,H),(0,0,0,0))
def rounded(d, box, r, fill=None, outline=None, width=1):
    d.rounded_rectangle(box, radius=r, fill=fill, outline=outline, width=width)

# ---------- 底图（渐变+噪点） ----------
rng = np.random.default_rng(2028)
noise = (rng.normal(0,6,(H,W,1))).repeat(3,axis=2)
grad = np.linspace(0,1,H).reshape(H,1,1)
arr = np.zeros((H,W,3))
for c in range(3):
    arr[:,:,c] = CREAM[c] + (CREAM2[c]-CREAM[c])*grad[:,:,0]
BASE = Image.fromarray(np.clip(arr+noise,0,255).astype(np.uint8)).convert("RGBA")

# ---------- 常驻框架层 ----------
def make_pill(text, font, fg, bg, pad=(34,18)):
    tw = text_w(font,text); w=int(tw+pad[0]*2); h=int(font.size+pad[1]*2)
    img = Image.new("RGBA",(w,h),(0,0,0,0)); d=ImageDraw.Draw(img)
    rounded(d,(0,0,w-1,h-1),h//2,fill=bg)
    d.text((pad[0],pad[1]-font.size*0.12),text,font=font,fill=fg)
    return img
pill_zhen = make_pill("真实踩坑", f_cap, WHITE, RED+(255,))
pill_live = make_pill("直播中", f_live, WHITE, RED+(255,), pad=(16,8))
PILL_POS = (72,170)

SUBS = [
    (0.00, 1.60, [("你有没有让 AI ",0),("改一个东西",1)]),
    (1.60, 3.20, [("他改了 ",0),("十几版",1),(" 还不对",0)]),
    (3.20, 5.00, [("三四个小时 ",0),("白折腾",1)]),
    (5.00, 6.80, [("你现在能 ",0),("翻记录",1),(" 的话",0)]),
    (6.80, 8.80, [("可以去 ",0),("翻一下",1),(" 你要AI",0)]),
    (8.80, 10.50, [("改的 ",0),("最多的",1),(" 一个东西",0)]),
    (10.50, 11.60, [("就像我拿我自己 ",0),("来举例",1)]),
    (11.60, 13.00, [("我昨天让AI",0)]),
    (13.00, 14.20, [("让他修一个 ",0),("口播",1)]),
    (14.20, 16.50, [("就是我 ",0),("昨天发的",1),(" 那个视频",0)]),
]
sub_layers = []
for t0,t1,parts in SUBS:
    img = lay(); d = ImageDraw.Draw(img)
    total = sum(text_w(f_sub,s) for s,_ in parts)
    x = (W-total)/2
    for s,isr in parts:
        d.text((x,1720),s,font=f_sub,fill=(RED if isr else WHITE)+(255,),
               stroke_width=6,stroke_fill=(20,22,26,255))
        x += text_w(f_sub,s)
    sub_layers.append((t0,t1,img))

def get_pip(idx):
    src = Image.open(os.path.join(FRAMES_DIR,f"f{idx+1:05d}.jpg"))
    crop = src.crop((160,120,1040,1293)).resize((330,440),Image.LANCZOS).convert("RGBA")
    layer = lay(); d = ImageDraw.Draw(layer)
    d.rounded_rectangle((705,1183,1047,1641),radius=26,fill=(150,60,50,90))
    mask = Image.new("L",(330,440),0)
    ImageDraw.Draw(mask).rounded_rectangle((0,0,329,439),radius=24,fill=255)
    layer.paste(crop,(714,1192),mask)
    d.rounded_rectangle((710,1188,1042,1636),radius=24,outline=RED+(255,),width=4)
    return layer

# ---------- 场景1 元素（0-5s）：左对齐阶梯 + 超大数字水印 ----------
s1_kick = lay(); d = ImageDraw.Draw(s1_kick)
d.text((96,548),"你有没有让 AI",font=f_kick,fill=GREY+(255,))
s1_title = lay(); d = ImageDraw.Draw(s1_title)
w1 = text_w(f_big,"改一个")
d.text((90,660),"改一个",font=f_big,fill=INK+(255,))
d.text((90+w1,660),"东西",font=f_big,fill=RED+(255,))
s1_note = lay(); d = ImageDraw.Draw(s1_note)
d.ellipse((600,876,616,892),fill=RED+(255,))
d.text((632,858),"白折腾 3-4 小时",font=f_note,fill=GREY+(255,))

def num_layer(n):
    img = lay(); d = ImageDraw.Draw(img)
    d.text((560,240),f"{n:02d}",font=f_num,fill=RED+(26,))
    return img

# ---------- 场景2 元素（5-10.5s）：垂直时间轴 ----------
s2_title = lay(); d = ImageDraw.Draw(s2_title)
d.text((96,430),"翻一下版本记录",font=f_h2,fill=INK+(255,))
AXIS_X, AY0, AY1 = 140, 560, 1160
axis = lay(); d = ImageDraw.Draw(axis)
d.line((AXIS_X,AY0,AXIS_X,AY1),fill=(210,200,188,255),width=3)
node_txt = ["第 1 版 · 还不对","第 2 版 · 还不对","第 3 版 · 还不对","第 4 版 · 还不对","第 5 版 · 还不对"]
def node_layer(i):
    img = lay(); d = ImageDraw.Draw(img)
    ny = 600+i*140
    d.ellipse((AXIS_X-11,ny-11,AXIS_X+11,ny+11),fill=RED+(255,))
    d.text((190,ny-28),node_txt[i],font=f_node,fill=INK+(230,))
    return img
s2_x5 = lay(); d = ImageDraw.Draw(s2_x5)
d.text((720,1010),"×5",font=f_x5,fill=RED+(255,))
s2_x5cap = lay(); d = ImageDraw.Draw(s2_x5cap)
d.text((724,1136),"一路补丁，一路不对",font=f_note,fill=GREY+(255,))

# ---------- 场景3 元素（10.5-16.5s）：对话气泡流 + 视频横卡 ----------
s3_kick = lay(); d = ImageDraw.Draw(s3_kick)
d.text((96,398),"拿我自己举例",font=f_note,fill=GREY+(255,))
# 气泡1（我）
bub1_text = "把这条口播修一下"
bw1 = int(text_w(f_bub,bub1_text))+64
bub1 = Image.new("RGBA",(bw1,84),(0,0,0,0))
d = ImageDraw.Draw(bub1)
d.rounded_rectangle((6,8,bw1+6,92),radius=20,fill=(150,140,130,45))
rounded(d,(0,0,bw1-2,84),20,fill=WHITE+(255,),outline=BORDER+(255,),width=2)
bub1_x, bub1_y = 96, 470
bub1_tag = lay(); d = ImageDraw.Draw(bub1_tag)
d.text((104,432),"我",font=f_small,fill=GREY+(255,))
# 视频横卡 16:9
card = Image.new("RGBA",(888,500),(0,0,0,0))
src = Image.open(os.path.join(FRAMES_DIR,"f00361.jpg")).crop((96,380,984,879)).resize((888,470),Image.LANCZOS)
cm = Image.new("L",(888,470),0); ImageDraw.Draw(cm).rounded_rectangle((0,0,887,469),radius=24,fill=255)
d = ImageDraw.Draw(card)
card.paste(src,(0,15),cm.filter(ImageFilter.GaussianBlur(3)))
card.paste(src,(0,0),cm)
d.ellipse((394,185,494,285),fill=WHITE+(238,))
d.polygon((432,212,432,258,472,235),fill=INK+(255,))
d.text((24,414),"02:29",font=f_cnt,fill=WHITE+(255,),stroke_width=4,stroke_fill=(20,22,26,220))
CARD_X, CARD_Y = 96, 560
s3_tagline = lay(); d = ImageDraw.Draw(s3_tagline)
d.text((96,1092),"昨天发的那个视频 · 02:29",font=f_tag,fill=GREY+(255,))
# 气泡2（AI）
bub2_text = "收到，开始修复"
bw2 = int(text_w(f_bub,bub2_text))+64
bub2 = Image.new("RGBA",(bw2,84),(0,0,0,0))
d = ImageDraw.Draw(bub2)
d.rounded_rectangle((6,8,bw2+6,92),radius=20,fill=(150,60,50,45))
rounded(d,(0,0,bw2-2,84),20,fill=WHITE+(255,),outline=RED+(180,),width=2)
bub2_x, bub2_y = 976-bw2, 1074
bub2_tag = lay(); d = ImageDraw.Draw(bub2_tag)
d.text((976-24,1036),"AI",font=f_small,fill=RED+(255,))
dots_layer = lay(); d = ImageDraw.Draw(dots_layer)
for i in range(3):
    d.ellipse((976-bw2+64+text_w(f_bub,"收到，开始修复")+i*30- bw2+0, 1146-980, 0,0)) if False else None
# 省略号与光标实时画（需随 t 闪烁）

# 期号
vol = lay(); d = ImageDraw.Draw(vol)
d.text((866,60),"VOL.1127",font=ImageFont.truetype(BOLD,34),fill=RED+(210,))

# ---------- 合成 ----------
out_frames = os.path.join(OUT_DIR,"render_v2b")
os.makedirs(out_frames,exist_ok=True)
for idx in range(N_FRAMES):
    t = idx/FPS
    img = BASE.copy()

    # ===== 场景1（0-5.22） =====
    if t < 5.22:
        pk = seg(t,0.2,0.7)
        if pk>0:
            l=s1_kick.copy(); l.putalpha(l.getchannel("A").point(lambda a:int(a*pk)))
            paste_alpha(img,l,(0,int(16*(1-pk))))
        pt = seg(t,0.5,1.2)
        if pt>0:
            l=s1_title.copy(); l.putalpha(l.getchannel("A").point(lambda a:int(a*pt)))
            paste_alpha(img,l,(0,int(28*(1-pt))))
        # 数字滚动 1.6-3.0（口播「十几版」）
        if t >= 1.6:
            n = min(16, int((t-1.6)/1.4*15)+1)
            paste_alpha(img, num_layer(n), (0,0))
        pn = seg(t,3.4,4.0)
        if pn>0:
            l=s1_note.copy(); l.putalpha(l.getchannel("A").point(lambda a:int(a*pn)))
            paste_alpha(img,l,(0,int(14*(1-pn))))

    # ===== 场景2（5.22-10.72） =====
    if 5.0 <= t < 10.72:
        pti = seg(t,5.3,5.8)
        if pti>0:
            l=s2_title.copy(); l.putalpha(l.getchannel("A").point(lambda a:int(a*pti)))
            paste_alpha(img,l,(0,int(24*(1-pti))))
        pax = seg(t,5.5,6.0)
        if pax>0:
            l=axis.copy(); l.putalpha(l.getchannel("A").point(lambda a:int(a*pax)))
            paste_alpha(img,l,(0,0))
        for i in range(5):
            pa = seg(t,5.8+i*0.55,6.15+i*0.55)
            if pa>0:
                paste_alpha(img,node_layer(i),(0,int(18*(1-pa))))
        pr = seg(t,8.5,9.5)   # 红线沿轴生长
        if pr>0:
            rl = lay(); d=ImageDraw.Draw(rl)
            d.line((AXIS_X,AY0,AXIS_X,AY0+(AY1-AY0)*pr),fill=RED+(255,),width=3)
            paste_alpha(img,rl,(0,0))
        px = seg(t,9.2,9.8)
        if px>0:
            l=s2_x5.copy(); l.putalpha(l.getchannel("A").point(lambda a:int(a*px)))
            paste_alpha(img,l,(0,int(20*(1-px))))
            l=s2_x5cap.copy(); l.putalpha(l.getchannel("A").point(lambda a:int(a*px)))
            paste_alpha(img,l,(0,int(12*(1-px))))

    # ===== 场景3（10.5-16.5） =====
    if t >= 10.5:
        pk = seg(t,10.8,11.2)
        if pk>0:
            l=s3_kick.copy(); l.putalpha(l.getchannel("A").point(lambda a:int(a*pk)))
            paste_alpha(img,l,(0,int(12*(1-pk))))
        pb1 = seg(t,11.2,11.5)
        if pb1>0:
            l=bub1_tag.copy(); l.putalpha(l.getchannel("A").point(lambda a:int(a*pb1)))
            paste_alpha(img,l,(0,0))
            paste_alpha(img,bub1,(bub1_x,bub1_y+int(20*(1-pb1))))
            nch = int(len(bub1_text)*seg(t,11.5,12.5))
            tl = lay(); d=ImageDraw.Draw(tl)
            d.text((bub1_x+32,bub1_y+18),bub1_text[:nch],font=f_bub,fill=INK+(255,))
            paste_alpha(img,tl,(0,0))
        pcard = seg(t,12.7,13.3)
        if pcard>0:
            paste_alpha(img,card,(CARD_X+int(220*(1-pcard)),CARD_Y))
        ptg = seg(t,13.4,13.8)
        if ptg>0:
            l=s3_tagline.copy(); l.putalpha(l.getchannel("A").point(lambda a:int(a*ptg)))
            paste_alpha(img,l,(0,int(12*(1-ptg))))
        pb2 = seg(t,14.0,14.3)
        if pb2>0:
            paste_alpha(img,bub2,(bub2_x+int(40*(1-pb2)),bub2_y))
            l=bub2_tag.copy(); l.putalpha(l.getchannel("A").point(lambda a:int(a*pb2)))
            paste_alpha(img,l,(0,0))
            nch = int(len(bub2_text)*seg(t,14.3,15.1))
            tl = lay(); d=ImageDraw.Draw(tl)
            shown = bub2_text[:nch]
            d.text((bub2_x+32,bub2_y+18),shown,font=f_bub,fill=INK+(255,))
            # 省略号逐个 + 光标闪烁
            if t >= 15.1:
                nd = min(3,int((t-15.1)/0.25)+0)
                d.text((bub2_x+32+text_w(f_bub,shown)+8,bub2_y+18),"…"[:0],font=f_bub,fill=INK+(255,))
                dx = bub2_x+32+text_w(f_bub,shown)+10
                for i in range(min(3, max(0,int((t-15.1)/0.3)))):
                    d.ellipse((dx+i*26, bub2_y+58, dx+i*26+14, bub2_y+72),fill=GREY+(255,))
                blink = 255 if (t*2)%1 < 0.5 else 70
                d.rectangle((dx+3*26+6,bub2_y+16,dx+3*26+18,bub2_y+68),fill=RED+(blink,))
            paste_alpha(img,tl,(0,0))

    # ===== 转场遮罩擦除 =====
    for (ta,tb) in [(5.0,5.45),(10.5,10.95)]:
        p = (t-ta)/(tb-ta)
        if 0 <= p <= 1:
            wipe = lay(); dw=ImageDraw.Draw(wipe)
            if p <= 0.5: dw.rectangle((0,0,W*p*2,H),fill=CREAM+(255,))
            else: dw.rectangle((W*(2*p-1),0,W,H),fill=CREAM+(255,))
            paste_alpha(img,wipe,(0,0))

    # ===== 框架层 =====
    pp = seg(t,0.15,0.45)
    if pp>0:
        pip = get_pip(idx)
        pip.putalpha(pip.getchannel("A").point(lambda a:int(a*pp)))
        paste_alpha(img,pip,(0,int(30*(1-pp))))
        if pp>=1: paste_alpha(img,pill_live,(920,1206))
    pv = seg(t,0.6,0.9)
    if pv>0:
        l=vol.copy(); l.putalpha(l.getchannel("A").point(lambda a:int(a*pv)))
        paste_alpha(img,l,(0,0))
    pc2 = seg(t,0.1,0.4)
    if pc2>0:
        l=pill_zhen.copy(); l.putalpha(l.getchannel("A").point(lambda a:int(a*pc2)))
        paste_alpha(img,l,PILL_POS)
    ps = seg(t,0.2,0.5)
    for t0,t1_,sl in sub_layers:
        if t0 <= t < t1_:
            l = sl.copy()
            l.putalpha(l.getchannel("A").point(lambda a:int(a*(ps if t0<0.5 else 1.0))))
            paste_alpha(img,l,(0,0)); break

    img.convert("RGB").save(os.path.join(out_frames,f"r{idx:05d}.jpg"),quality=92)
    if idx%100==0: print(f"frame {idx}/{N_FRAMES}")

print("render done:",out_frames)
