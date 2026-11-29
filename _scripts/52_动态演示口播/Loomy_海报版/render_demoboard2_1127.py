# -*- coding: utf-8 -*-
"""
演示板奶白版 第2条（RS-2026-1127-04）—— 20s 样片，组合全换招
规范卡 v2 框架层锁死；四层组合 vs 首条：
  文字: 字距展开/错位入场/逐行上浮   主体: 描边生长/矩形裁切展开/素材悬浮
  背景: 柔光呼吸                      演示: 横向时间轴/弹幕式批注
  备转场: 滑动推入（首条为缩放聚焦）
"""
from PIL import Image, ImageDraw, ImageFont, ImageFilter
import numpy as np, os

W, H, FPS = 1080, 1920, 30
CREAM, CREAM2 = (255,249,242), (255,239,230)
RED, INK, GREY = (232,40,30), (31,35,40), (74,80,84)
LGREY, BORDER, WHITE = (154,158,162), (240,228,214), (255,255,255)
BOLD = "C:/Windows/Fonts/SourceHanSansCNBold.ttf"
REG  = "C:/Windows/Fonts/SourceHanSansCNRegular.ttf"
f_cap  = ImageFont.truetype(BOLD, 44)
f_h1   = ImageFont.truetype(BOLD, 120)
f_h2   = ImageFont.truetype(BOLD, 88)
f_h3   = ImageFont.truetype(BOLD, 76)
f_note = ImageFont.truetype(REG, 40)
f_node = ImageFont.truetype(BOLD, 40)
f_sub2 = ImageFont.truetype(REG, 44)
f_tag  = ImageFont.truetype(BOLD, 40)
f_sub  = ImageFont.truetype(BOLD, 54)
f_live = ImageFont.truetype(REG, 26)
f_bul  = ImageFont.truetype(REG, 34)

FR = r"C:\Users\%USERNAME%\Documents\Loomy Workspace\渲染样片_1127\frames20"
OUT = r"C:\Users\%USERNAME%\Documents\Loomy Workspace\渲染样片_1127"
N = 600

def ease(p):
    if p<=0: return 0.0
    if p>=1: return 1.0
    return p*p*(3-2*p)
def seg(t,a,b): return ease((t-a)/(b-a)) if b>a else (1.0 if t>=a else 0.0)
def tw(font,s): return ImageDraw.Draw(Image.new("RGBA",(10,10))).textlength(s,font=font)
def pa(img,l,pos): img.paste(l,pos,l)
def lay(): return Image.new("RGBA",(W,H),(0,0,0,0))
def rr(d,box,r,fill=None,outline=None,width=1):
    d.rounded_rectangle(box,radius=r,fill=fill,outline=outline,width=width)

# ---------- 底图 ----------
rng = np.random.default_rng(7)
noise = (rng.normal(0,6,(H,W,1))).repeat(3,axis=2)
grad = np.linspace(0,1,H).reshape(H,1,1)
arr = np.zeros((H,W,3))
for c in range(3): arr[:,:,c]=CREAM[c]+(CREAM2[c]-CREAM[c])*grad[:,:,0]
BASE = Image.fromarray(np.clip(arr+noise,0,255).astype(np.uint8)).convert("RGBA")
# 柔光呼吸：右上暖光晕（半径/透明度随 t 呼吸）
def glow_layer(t):
    ph = (np.sin(t*2*np.pi/3.0)+1)/2  # 3s 周期
    a = int(14+8*ph); r = 300+40*ph
    g = Image.new("RGBA",(W,H),(0,0,0,0))
    gd = ImageDraw.Draw(g)
    gd.ellipse((820-r,220-r,820+r,220+r),fill=(255,220,190,a))
    return g.filter(ImageFilter.GaussianBlur(90))

# ---------- 框架层 ----------
def pill(text,font,fg,bg,outline=None,pad=(34,18),ow=0):
    w=int(tw(font,text)+pad[0]*2); h=int(font.size+pad[1]*2)
    img=Image.new("RGBA",(w+ow*2,h+ow*2),(0,0,0,0)); d=ImageDraw.Draw(img)
    rr(d,(ow,ow,w+ow-1,h+ow-1),h//2,fill=bg,outline=outline,width=ow if ow else 1)
    d.text((ow+pad[0],ow+pad[1]-font.size*0.12),text,font=font,fill=fg)
    return img
pill_zhen = pill("真实踩坑",f_cap,WHITE+(255,),RED+(255,))
pill_live = pill("直播中",f_live,WHITE+(255,),RED+(255,),pad=(16,8))
PILL_POS=(72,170)

SUBS = [
 (0.00,1.60,[("你有没有让AI ",0),("改一个东西",1)]),
 (1.60,3.20,[("他改了 ",0),("十几版",1),(" 还不对",0)]),
 (3.20,5.00,[("三四个小时 ",0),("白折腾",1)]),
 (5.00,6.80,[("你现在能 ",0),("翻记录",1),(" 的话",0)]),
 (6.80,8.80,[("可以去 ",0),("翻一下",1),(" 你要AI",0)]),
 (8.80,10.50,[("改的 ",0),("最多的",1),(" 一个东西",0)]),
 (10.50,11.60,[("就像我拿我自己 ",0),("来举例",1)]),
 (11.60,13.00,[("我昨天让AI",0)]),
 (13.00,14.20,[("让他修一个 ",0),("口播",1)]),
 (14.20,16.50,[("就是我 ",0),("昨天发的",1),(" 那个视频",0)]),
 (16.50,18.20,[("他自己倒是 很容易",0)]),
 (18.20,20.00,[("自我逻辑 ",0),("闭环",1),(" 的说",0)]),
]
sub_layers=[]
for t0,t1,parts in SUBS:
    total=sum(tw(f_sub,s) for s,_ in parts)
    img=lay(); d=ImageDraw.Draw(img)
    x=(W-total)/2
    for s,isr in parts:
        d.text((x,1720),s,font=f_sub,fill=(RED if isr else WHITE)+(255,),
               stroke_width=6,stroke_fill=(20,22,26,255))
        x+=tw(f_sub,s)
    sub_layers.append((t0,t1,img))

def get_pip(idx):
    src=Image.open(os.path.join(FR,f"f{idx+1:05d}.jpg"))
    crop=src.crop((160,120,1040,1293)).resize((330,440),Image.LANCZOS).convert("RGBA")
    layer=lay(); d=ImageDraw.Draw(layer)
    d.rounded_rectangle((705,1183,1047,1641),radius=26,fill=(150,60,50,80))
    mask=Image.new("L",(330,440),0)
    ImageDraw.Draw(mask).rounded_rectangle((0,0,329,439),radius=24,fill=255)
    layer.paste(crop,(714,1192),mask)
    d.rounded_rectangle((710,1188,1042,1636),radius=24,outline=RED+(255,),width=4)
    return layer

# ---------- 场景1（0-5s）：字距展开 + 扫光 + AI图标描边生长 ----------
T1 = "改一个东西"
def s1_title(spacing, mark_red=False):
    """spacing=字间距px; mark_red=True 时「东西」红"""
    img=lay(); d=ImageDraw.Draw(img)
    f=f_h1; xs=[]
    total=sum(tw(f,ch) for ch in T1)+spacing*(len(T1)-1)
    x=(W-total)/2
    colors=[INK,INK,INK,RED,RED] if mark_red else [INK]*5
    for ch,c in zip(T1,colors):
        d.text((x,700),ch,font=f,fill=c+(255,))
        xs.append(x); x+=tw(f,ch)+spacing
    return img,xs,total
def s1_sweep(x_left,x_right,px):
    """扫光带：px∈[0,1] 从左到右"""
    img=lay(); d=ImageDraw.Draw(img)
    cx=x_left+(x_right-x_left)*px
    d.rectangle((cx-40,690,cx+40,880),fill=RED+(55,))
    return img
def s1_icon(progress):
    """AI 机器人线稿描边生长：progress∈[0,1] 逐段画"""
    img=lay(); d=ImageDraw.Draw(img)
    x0,y0=760,340; w=200; h=170
    segs=[
        ((x0,y0+h),(x0,y0+40)),          # 左边
        ((x0,y0+40),(x0+40,y0)),         # 左肩
        ((x0+40,y0),(x0+w-40,y0)),       # 顶
        ((x0+w-40,y0),(x0+w,y0+40)),     # 右肩
        ((x0+w,y0+40),(x0+w,y0+h)),      # 右边
        ((x0,y0+h),(x0+w,y0+h)),         # 底
        ((x0+w//2,y0-26),(x0+w//2,y0)),  # 天线杆
        ((x0+w//2-12,y0-44),(x0+w//2+12,y0-20)),  # 天线球(近似)
    ]
    n=len(segs); total_len=0; lens=[]
    for s in segs:
        l=((s[1][0]-s[0][0])**2+(s[1][1]-s[0][1])**2)**0.5
        lens.append(l); total_len+=l
    draw_len=progress*total_len
    acc=0
    for s,l in zip(segs,lens):
        if draw_len<=acc: break
        frac=min(1,(draw_len-acc)/l)
        ex=s[0][0]+(s[1][0]-s[0][0])*frac
        ey=s[0][1]+(s[1][1]-s[0][1])*frac
        d.line((s[0][0],s[0][1],ex,ey),fill=INK+(255,),width=4)
        acc+=l
    if progress>=1:  # 双眼+嘴
        d.ellipse((x0+52,y0+62,x0+82,y0+92),fill=RED+(255,))
        d.ellipse((x0+118,y0+62,x0+148,y0+92),fill=RED+(255,))
        d.line((x0+70,y0+120,x0+130,y0+120),fill=INK+(255,),width=4)
    return img

# ---------- 场景2（5.22-10.72s）：横向时间轴 ----------
AX_Y=760; AX_X0,AX_X1=100,980
def s2_title():
    img=lay(); d=ImageDraw.Draw(img)
    d.text(((W-tw(f_h2,"翻一下记录"))/2,410),"翻一下记录",font=f_h2,fill=INK+(255,))
    return img
def s2_axis(progress):
    """横轴从中心向两侧生长"""
    img=lay(); d=ImageDraw.Draw(img)
    cx=(AX_X0+AX_X1)/2; half=(AX_X1-AX_X0)/2*progress
    d.line((cx-half,AX_Y,cx+half,AX_Y),fill=(206,196,184,255),width=3)
    for i in range(16):  # 16 个刻度点
        x=AX_X0+(AX_X1-AX_X0)*i/15
        if abs(x-cx)<=half:
            d.ellipse((x-3,AX_Y-3,x+3,AX_Y+3),fill=(206,196,184,255))
    return img
def s2_node(i,pop):
    """节点 v0i+1 点亮：pop∈[0,1]，5 节点均布全轴"""
    img=lay(); d=ImageDraw.Draw(img)
    x=AX_X0+(AX_X1-AX_X0)*i/4
    y=AX_Y
    r=10+4*pop
    d.ellipse((x-r,y-r,x+r,y+r),fill=RED+(int(255*pop),))
    d.text((x-tw(f_node,f"第{i+1}版")/2,y-64),f"第{i+1}版",font=f_node,fill=INK+(int(255*pop),))
    d.text((x-tw(f_sub2,"不对")/2,y+26),"不对",font=f_sub2,fill=GREY+(int(230*pop),))
    return img
def s2_arrow(p):
    img=lay(); d=ImageDraw.Draw(img)
    x=AX_X1
    d.polygon((x-6,AX_Y-14,x-6,AX_Y+14,x+18+p*10,AX_Y),fill=RED+(int(255*p),))
    if p>0.5:
        d.text((x-40,AX_Y+64),"还有 11 版…",font=f_sub2,fill=GREY+(int(255*((p-0.5)*2)),))
    return img

# ---------- 场景3（10.72-16.5s）：视频卡矩形裁切展开 ----------
CIX0,CIY0,CIX1,CIY1=96,560,984,1060
vid_src=Image.open(os.path.join(FR,"f00390.jpg")).crop((110,600,970,1084)).resize((CIX1-CIX0,CIY1-CIY0),Image.LANCZOS).convert("RGBA")
def s3_card(clip_p):
    """矩形裁切展开：从中心竖缝向两侧展开"""
    img=lay(); d=ImageDraw.Draw(img)
    w=int((CIX1-CIX0)*clip_p)
    if w<=2: return img
    cx=(CIX0+CIX1)/2
    x0,x1=int(cx-w/2),int(cx+w/2)
    piece=vid_src.crop((int((CIX1-CIX0)*(x0-CIX0)/(CIX1-CIX0)),0,
                        int((CIX1-CIX0)*(x1-CIX0)/(CIX1-CIX0)),CIY1-CIY0))
    m=Image.new("L",(x1-x0,CIY1-CIY0),0)
    ImageDraw.Draw(m).rounded_rectangle((0,0,x1-x0-1,CIY1-CIY0-1),
        radius=24 if clip_p>=1 else 0,fill=255)
    img.paste(piece,(x0,CIY0),m)
    d=ImageDraw.Draw(img)
    if clip_p>=1:
        d.rounded_rectangle((CIX0,CIY0,CIX1,CIY1),radius=24,outline=BORDER+(255,),width=2)
    return img
def s3_playbtn(p):
    img=lay(); d=ImageDraw.Draw(img)
    cx,cy=(CIX0+CIX1)//2,(CIY0+CIY1)//2
    d.ellipse((cx-52*p,cy-52*p,cx+52*p,cy+52*p),fill=WHITE+(238,))
    s=p  # 顶点偏移系数：p=1 时三角约 24px，正常播放键尺寸
    d.polygon((cx-12*s,cy-20*s,cx-12*s,cy+20*s,cx+24*s,cy),fill=INK+(255,))
    return img
def s3_underline(p):
    img=lay(); d=ImageDraw.Draw(img)
    d.line((CIX0,CIY1+14,CIX0+(CIX1-CIX0)*p,CIY1+14),fill=RED+(255,),width=2)
    return img
def s3_tag(p):
    img=lay(); d=ImageDraw.Draw(img)
    s="02:29 · 昨天发布"
    d.text((CIX1-tw(f_tag,s)-24,CIY1-64),s,font=f_tag,fill=WHITE+(int(255*p),),
           stroke_width=3,stroke_fill=(20,22,26,int(220*p)))
    return img
def s3_hover(t):
    """素材悬浮：微缩放呼吸"""
    ph=(np.sin(t*2*np.pi/2.6)+1)/2
    return 1.0+0.015*ph

def paste_center_scale(img, layer, scale):
    if scale==1.0:
        pa(img,layer,(0,0)); return
    w2,h2=int(W*scale),int(H*scale)
    l2=layer.resize((w2,h2),Image.LANCZOS)
    pa(img,l2,(int((W-w2)/2),int((H-h2)/2)))

# ---------- 场景4（16.72-20s）：错位入场 + 弹幕式批注 ----------
def s4_lines(p):
    """两行错位入场：上行先、下行延迟+x偏移"""
    img=lay(); d=ImageDraw.Draw(img)
    p1=seg(p,0,0.7); p2=seg(p,0.25,0.95)
    if p1>0:
        d.text(((W-tw(f_h3,"他自己倒是"))/2,int(18*(1-p1))+430),"他自己倒是",font=f_h3,fill=GREY+(int(235*p1),))
    if p2>0:
        d.text(((W-tw(f_h3,"很容易自我闭环"))/2+int(26*(1-p2)),540),"很容易自我闭环",font=f_h3,fill=INK+(int(255*p2),))
    return img
def s4_bullet(text, t, y, speed, x_start):
    """弹幕批注：从右向左飘"""
    img=lay(); d=ImageDraw.Draw(img)
    w=int(tw(f_bul,text))+56
    x=x_start-(t*speed)
    if x+w<0: return img
    d.rounded_rectangle((x-2,y-2,x+w+2,y+58),radius=18,fill=(150,60,50,70))
    rr(d,(x,y,x+w,y+56),18,fill=WHITE+(240,),outline=RED+(200,),width=2)
    d.text((x+28,y+10),text,font=f_bul,fill=RED+(255,))
    return img

# ---------- 合成 ----------
of=os.path.join(OUT,"render_v4"); os.makedirs(of,exist_ok=True)
# 缓存标题层（字距为定值时）
s1_static={}
for idx in range(N):
    t=idx/FPS
    img=BASE.copy()
    pa(img,glow_layer(t),(0,0))  # 背景柔光呼吸

    # ===== 场景1 =====
    if t<5.22:
        psp=seg(t,0.3,1.1)
        if psp>0:
            sp=40-32*psp
            key=round(sp,1)
            if key not in s1_static:
                s1_static[key]=s1_title(sp)[0]
            pa(img,s1_static[key],(0,0))
            # 记录首字左缘/末字右缘供扫光
        if psp>=1:
            mr=seg(t,1.8,2.0)
            l=s1_title(8,mark_red=mr>=1)[0]
            pa(img,l,(0,0))
        if 1.2<=t<=2.0:
            ttl,xs,total=s1_title(8)
            xl=(W-total)/2-60; xr=(W+total)/2+60
            pa(img,s1_sweep(xl,xr,seg(t,1.2,2.0)),(0,0))
        pic=seg(t,2.0,3.0)
        if pic>0:
            pa(img,s1_icon(pic),(0,0))

    # ===== 场景2 =====
    if 5.0<=t<10.72:
        pti=seg(t,5.4,5.9)
        if pti>0:
            l=s2_title(); l.putalpha(l.getchannel("A").point(lambda a:int(a*pti)))
            pa(img,l,(0,int(20*(1-pti))))
        pax=seg(t,6.0,6.4)
        if pax>0: pa(img,s2_axis(pax),(0,0))
        for i in range(5):
            pp=seg(t,6.5+i*0.5,6.85+i*0.5)
            if pp>0: pa(img,s2_node(i,pp),(0,0))
        par=seg(t,9.3,10.0)
        if par>0: pa(img,s2_arrow(par),(0,0))

    # ===== 场景3（10.72-16.5，擦除后进场景4）=====
    if 10.5<=t<16.5:
        pti=seg(t,11.0,11.4)
        if pti>0:
            l=lay(); d=ImageDraw.Draw(l)
            d.text(((W-tw(f_sub2,"拿我自己举例"))/2,398),"拿我自己举例",font=f_sub2,fill=GREY+(int(235*pti),))
            pa(img,l,(0,int(12*(1-pti))))
        ptt=seg(t,11.3,11.7)
        if ptt>0:
            l=lay(); d=ImageDraw.Draw(l)
            w1=tw(f_h3,"让 AI 修")
            d.text(((W-(w1+tw(f_h3,"一个口播")))/2,462),"让 AI 修",font=f_h3,fill=INK+(int(255*ptt),))
            d.text(((W-(w1+tw(f_h3,"一个口播")))/2+w1,462),"一个口播",font=f_h3,fill=RED+(int(255*ptt),))
            pa(img,l,(0,int(16*(1-ptt))))
        pcp=seg(t,12.0,12.8)
        if pcp>0:
            card=s3_card(pcp)
            pa(img,card,(0,0))
            if pcp>=1:
                ppb=seg(t,12.9,13.2)
                if ppb>0: pa(img,s3_playbtn(ppb),(0,0))
                pun=seg(t,13.0,13.5)
                if pun>0: pa(img,s3_underline(pun),(0,0))
                ptg=seg(t,13.5,13.9)
                if ptg>0: pa(img,s3_tag(ptg),(0,0))

    # ===== 转场（擦除主 + 16.5-16.95） =====
    for (ta,tb) in [(5.0,5.45),(10.5,10.95),(16.5,16.95)]:
        p=(t-ta)/(tb-ta)
        if 0<=p<=1:
            wipe=lay(); dw=ImageDraw.Draw(wipe)
            if p<=0.5: dw.rectangle((0,0,W*p*2,H),fill=CREAM+(255,))
            else: dw.rectangle((W*(2*p-1),0,W,H),fill=CREAM+(255,))
            pa(img,wipe,(0,0))
    # 备转场：滑动推入（场景4 进入 16.5-16.95 用左推）
    p4=(t-16.5)/0.45
    if 0<=p4<=1:
        sl=lay(); dsl=ImageDraw.Draw(sl)
        if p4<=0.5:
            dsl.rectangle((W*p4*2,0,W,H),fill=CREAM+(255,))
        else:
            dsl.rectangle((0,0,W*(2*p4-1),H),fill=CREAM+(255,))
        pa(img,sl,(0,0))

    # ===== 场景4 =====
    if t>=16.72:
        pl=seg(t,17.0,17.8)
        if pl>0: pa(img,s4_lines(pl),(0,0))
        # 弹幕批注：18.6 起持续飘（速度保证 20s 前三条全部进画）
        if t>=18.6:
            pa(img,s4_bullet("我这里改对了 ✓",t-18.6,600,460,1150),(0,0))
            pa(img,s4_bullet("那里改对了 ✓",t-18.9,700,420,1450),(0,0))
            pa(img,s4_bullet("肯定没问题",t-19.2,650,600,1400),(0,0))

    # ===== 框架层 =====
    pp=seg(t,0.15,0.45)
    if pp>0:
        pip=get_pip(idx)
        pip.putalpha(pip.getchannel("A").point(lambda a:int(a*pp)))
        pa(img,pip,(0,int(30*(1-pp))))
        if pp>=1: pa(img,pill_live,(920,1206))
    pc2=seg(t,0.1,0.4)
    if pc2>0:
        l=pill_zhen.copy(); l.putalpha(l.getchannel("A").point(lambda a:int(a*pc2)))
        pa(img,l,PILL_POS)
    ps=seg(t,0.2,0.5)
    for t0,t1_,sl in sub_layers:
        if t0<=t<t1_:
            l=sl.copy()
            l.putalpha(l.getchannel("A").point(lambda a:int(a*(ps if t0<0.5 else 1.0))))
            pa(img,l,(0,0)); break

    img.convert("RGB").save(os.path.join(of,f"r{idx:05d}.jpg"),quality=92)
    if idx%150==0: print(f"frame {idx}/{N}")

print("done:",of)
