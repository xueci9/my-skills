# -*- coding: utf-8 -*-
"""
三线合一 · A线规范卡002号 · 对角线版式首跑（20s 样片）
依据：skills/42 §〇三段式 + §七7步 + §八对角线硬坐标 + A线规范卡v1（天蓝秩序感）
疏密双轴：8 事件 D/M/S（节奏轴=句数，视觉轴=密度条格数）
文字层换招（避001 逐字/弹跳/打字机）：字距展开/高亮扫过/错位入场
演示层换招（避001 路径追踪/圈选）：版本计数条/UI指令贴纸/编号清单
背景层换招（避001 柔光呼吸连用）：暗角呼吸+细颗粒噪点
曲线：cubic-bezier(0.22,1,0.36,1) ≈ outCubic
"""
from PIL import Image, ImageDraw, ImageFont, ImageFilter
import numpy as np, os

W, H, FPS = 1080, 1920, 30
BG, SKY, GREYBLUE = (247,249,252), (91,155,213), (143,168,200)
INK, AMBER, WHITE = (31,42,61), (245,166,35), (255,255,255)
CARD = (255,255,255)
BOLD = "C:/Windows/Fonts/SourceHanSansCNBold.ttf"
REG  = "C:/Windows/Fonts/SourceHanSansCNRegular.ttf"
f_cap  = ImageFont.truetype(BOLD, 40)
f_h1   = ImageFont.truetype(BOLD, 116)   # §8.3 大字 116
f_h2   = ImageFont.truetype(BOLD, 72)
f_sub2 = ImageFont.truetype(REG, 44)
f_note = ImageFont.truetype(REG, 36)
f_node = ImageFont.truetype(REG, 34)
f_tag  = ImageFont.truetype(REG, 38)
f_sub  = ImageFont.truetype(BOLD, 52)
f_live = ImageFont.truetype(REG, 26)
f_bul  = ImageFont.truetype(REG, 34)
f_cnt  = ImageFont.truetype(REG, 40)

FR = r"C:\Users\%USERNAME%\Documents\Loomy Workspace\渲染样片_1127\frames20"
OUT = r"C:\Users\%USERNAME%\Documents\Loomy Workspace\渲染样片_1127"
N = 600

def ease(p):                       # cubic-bezier(0.22,1,0.36,1) ≈ outCubic
    if p<=0: return 0.0
    if p>=1: return 1.0
    return 1-(1-p)**3
def seg(t,a,b): return ease((t-a)/(b-a)) if b>a else (1.0 if t>=a else 0.0)
def tw(font,s): return ImageDraw.Draw(Image.new("RGBA",(10,10))).textlength(s,font=font)
def pa(img,l,pos): img.paste(l,pos,l)
def lay(): return Image.new("RGBA",(W,H),(0,0,0,0))

# ---------- 底图：暖白 + 细噪点 + 暗角 ----------
rng = np.random.default_rng(2026)
noise = (rng.normal(0,4,(H,W,1))).repeat(3,axis=2)
base_arr = np.full((H,W,3), BG, dtype=np.float64)
yy,xx = np.mgrid[0:H,0:W]
vig = 1 - 0.10*np.clip(((xx-W/2)/(W/2))**2*0.5 + ((yy-H/2)/(H/2))**2*0.8, 0, 1.4)  # 暗角
base_arr *= vig[:,:,None]
BASE = Image.fromarray(np.clip(base_arr+noise,0,255).astype(np.uint8)).convert("RGBA")

# ---------- 框架层（§8.2 硬坐标）----------
def pill(text,font,fg,bg,pad=(30,16)):
    w=int(tw(font,text)+pad[0]*2); h=int(font.size+pad[1]*2)
    img=Image.new("RGBA",(w,h),(0,0,0,0)); d=ImageDraw.Draw(img)
    d.rounded_rectangle((0,0,w-1,h-1),radius=12,fill=bg)
    d.text((pad[0],pad[1]-font.size*0.12),text,font=font,fill=fg)
    return img
pill_cap  = pill("AI 实测踩坑",f_cap,WHITE+(255,),SKY+(255,))       # (58,96)
pill_live = pill("实拍",f_live,WHITE+(255,),SKY+(255,),pad=(16,8))

def density_layer(t, level):
    """密度条 (58,186)：D=4 / M=2 / S=1 亮格"""
    img=lay(); d=ImageDraw.Draw(img)
    lit={"D":4,"M":2,"S":1}[level]
    for i in range(4):
        x=58+i*44
        c = SKY+(220,) if i<lit else (205,212,222,180)
        d.rounded_rectangle((x,186,x+36,200),radius=6,fill=c)
    return img

def progress_line(t):
    img=lay(); d=ImageDraw.Draw(img)
    d.line((0,H-8,W,H-8),fill=(205,212,222,200),width=4)
    d.line((0,H-8,W*t/20.0,H-8),fill=SKY+(255,),width=4)
    return img

SUBS = [
 (0.00,1.60,[("你有没有让AI ",0),("改一个东西",0)]),
 (1.60,3.20,[("他改了 ",0),("十几版",1),(" 还不对",1)]),
 (3.20,5.00,[("三四个小时 ",0),("白折腾",1)]),
 (5.00,6.80,[("你现在能 ",0),("翻记录",0),(" 的话",0)]),
 (6.80,8.80,[("可以去 ",0),("翻一下",0),(" 你要AI",0)]),
 (8.80,10.50,[("改的 ",0),("最多的",0),(" 一个东西",0)]),
 (10.50,11.60,[("就像我拿我自己 ",0),("来举例",0)]),
 (11.60,13.00,[("我昨天让AI",0)]),
 (13.00,14.20,[("让他修一个 ",0),("口播",0)]),
 (14.20,16.50,[("就是我 ",0),("昨天发的",0),(" 那个视频",0)]),
 (16.50,18.20,[("他自己倒是 很容易",0)]),
 (18.20,20.00,[("自我逻辑 ",0),("闭环",1),(" 的说",0)]),
]
sub_layers=[]
for t0,t1,parts in SUBS:   # 制式：白衬底条 + 深墨字 + 琥珀强调（盖原字幕区）
    total=sum(tw(f_sub,s) for s,_ in parts)
    bw=int(total+72)
    img=Image.new("RGBA",(W,H),(0,0,0,0)); d=ImageDraw.Draw(img)
    d.rounded_rectangle(((W-bw)/2,1742,(W+bw)/2,1838),24,fill=WHITE+(215,))
    x=(W-total)/2
    for s,isr in parts:
        d.text((x,1766),s,font=f_sub,fill=(AMBER if isr else INK)+(255,))
        x+=tw(f_sub,s)
    sub_layers.append((t0,t1,img))

def get_pip(idx):
    src=Image.open(os.path.join(FR,f"f{idx+1:05d}.jpg"))
    crop=src.crop((200,330,880,1290)).resize((333,495),Image.LANCZOS).convert("RGBA")  # v11 crop=680:960:200:330
    layer=lay(); d=ImageDraw.Draw(layer)
    d.rounded_rectangle((694,1184,1039,1691),radius=12,fill=(90,110,140,60))
    mask=Image.new("L",(333,495),0)
    ImageDraw.Draw(mask).rounded_rectangle((0,0,332,494),radius=12,fill=255)
    layer.paste(crop,(700,1190),mask)
    d.rounded_rectangle((700,1190,1033,1685),radius=12,outline=SKY+(255,),width=6)  # 蓝框 t=6
    return layer

# ---------- 事件元素 ----------
X0=96  # §8.2 内容左边界

def e1_title(spacing, p_mark):   # 字距展开 40→6 + 琥珀定格「东西」
    img=lay(); d=ImageDraw.Draw(img)
    T="改一个东西"; f=f_h1
    total=sum(tw(f,ch) for ch in T)+spacing*4
    x=X0; colors=[INK,INK,INK]+[AMBER]*2 if p_mark else [INK]*5
    for ch,c in zip(T,colors):
        d.text((x,560),ch,font=f,fill=c+(255,)); x+=tw(f,ch)+spacing
    return img

def e1_sweep(xl,xr,px):
    img=lay(); d=ImageDraw.Draw(img)
    cx=xl+(xr-xl)*px
    d.rectangle((cx-36,548,cx+36,724),fill=SKY+(45,))
    return img

def counter_layer(lit, p):       # §8.4 版本计数条 y880-940，16格×48px
    img=lay(); d=ImageDraw.Draw(img)
    for i in range(16):
        x=X0+i*48
        c = AMBER+(int(255*p),) if i<lit else (226,231,238,255)
        d.rounded_rectangle((x,880,x+40,940),radius=8,fill=c)
    d.text((X0,952),f"已改 {lit:02d} 版",font=f_cnt,fill=GREYBLUE+(int(255*p),))
    return img

def e3_big(p):
    img=lay(); d=ImageDraw.Draw(img)
    d.text((X0,int(24*(1-p))+430),"白折腾",font=f_h1,fill=AMBER+(int(255*p),))
    d.text((X0,620),"3-4 小时 · 一无所获",font=f_sub2,fill=GREYBLUE+(int(235*p),))
    return img

def e4_title(p):
    img=lay(); d=ImageDraw.Draw(img)
    d.text((X0,int(20*(1-p))+392),"翻一下记录",font=f_h2,fill=INK+(int(255*p),))
    return img

def e4_list(p):                  # 编号清单（M 档 2 行）
    img=lay(); d=ImageDraw.Draw(img)
    rows=[("01","翻你要改最多的"),("02","看它改到第几版")]
    for i,(no,tx) in enumerate(rows):
        pr=seg(p,i*0.4,i*0.4+0.5)
        y=560+i*170
        d.text((X0,y),no,font=f_sub2,fill=SKY+(int(255*pr),))
        d.text((176,y),tx,font=f_sub2,fill=INK+(int(235*pr),))
        d.line((X0,y+74,812,y+74),fill=(203,213,226,int(255*pr)),width=2)
    return img

def e5_most(p):
    """E5 主区重排：标题+划线全部 y≤1030（§8.6.3 中段留白禁填）"""
    img=lay(); d=ImageDraw.Draw(img)
    d.text((X0,742),"改的最多的一个东西",font=f_h2,fill=INK+(int(255*p),))
    d.line((X0,842,X0+tw(f_h2,"改的最多的一个东西")*p,842),fill=AMBER+(255,),width=3)
    return img

def e6_card(pclip, p_all):
    """卡片 x96-812 y400-830（§8.3 禁横跨右缘），矩形裁切展开"""
    img=lay(); d=ImageDraw.Draw(img)
    CX0,CY0,CX1,CY1=96,400,812,830
    w=int((CX1-CX0)*pclip)
    cx=(CX0+CX1)/2; x0,x1=int(cx-w/2),int(cx+w/2)
    src=Image.open(os.path.join(FR,"f00390.jpg")).crop((110,638,970,1122)).resize((CX1-CX0,CY1-CY0-52),Image.LANCZOS).convert("RGBA")
    mask=Image.new("L",(CX1-CX0,CY1-CY0-52),0)
    ImageDraw.Draw(mask).rounded_rectangle((0,0,CX1-CX0-1,CY1-CY0-53),radius=12,fill=255)
    if w>2:
        piece=src.crop((x0-CX0,0,x1-CX0,CY1-CY0-52))
        m=mask.crop((x0-CX0,0,x1-CX0,CY1-CY0-52))
        img.paste(piece,(x0,CY0),m)
    if pclip>=1:
        d.rounded_rectangle((CX0,CY0,CX1,CY1),radius=12,outline=GREYBLUE+(255,),width=2)
        d.text((CX0+16,CY1-44),"02:29 · 昨天发布",font=f_node,fill=INK+(int(255*p_all),))
    return img

def e7_cmd(p):
    """UI 指令贴纸（信息贴纸家族）：打字机→禁用，改错位入场"""
    img=lay(); d=ImageDraw.Draw(img)
    w=int(tw(f_tag,"任务：修复 口播.mp4"))+56
    x=X0; y=868
    d.rounded_rectangle((x,y,x+w,y+58),radius=6,fill=WHITE+(245,),outline=SKY+(255,),width=2)
    d.text((x+28,y+12),"任务：修复 ",font=f_tag,fill=INK+(255,))
    d.text((x+28+tw(f_tag,"任务：修复 "),y+12),"口播.mp4",font=f_tag,fill=SKY+(255,))
    return img

def e8_big(t):
    """S 档：错位入场两行 + 琥珀下划"""
    img=lay(); d=ImageDraw.Draw(img)
    p1=seg(t,16.9,17.6); p2=seg(t,17.4,18.1)
    if p1>0:
        d.text((X0,int(18*(1-p1))+400),"他自己倒是",font=f_h2,fill=GREYBLUE+(int(235*p1),))
    if p2>0:
        d.text((X0+int(22*(1-p2)),508),"很容易自我闭环",font=f_h2,fill=INK+(int(255*p2),))
    pu=seg(t,18.3,18.8)
    if pu>0:
        d.line((X0,640,X0+tw(f_h2,"很容易自我闭环")*pu,640),fill=AMBER+(255,),width=3)
    return img

# ---------- 真源视频卡帧 ----------
of=os.path.join(OUT,"render_v5"); os.makedirs(of,exist_ok=True)
s1_cache={}
for idx in range(N):
    t=idx/FPS
    img=BASE.copy()

    # === E1 (0-1.6) D：字距展开+扫光 ===
    if t<1.6:
        psp=seg(t,0.15,0.9)
        if psp>0:
            key=round(40-34*psp,1)
            if key not in s1_cache: s1_cache[key]=e1_title(key,False)
            pa(img,s1_cache[key],(0,0))
        if 0.9<=t<=1.5:
            ttl=e1_title(6,False)
            total=sum(tw(f_h1,ch) for ch in "改一个东西")+6*4
            pa(img,e1_sweep(X0-40,X0+total+40,seg(t,0.9,1.5)),(0,0))
        pa(img,density_layer(t,"D"),(0,0))

    # === E2 (1.6-3.2) D：计数条滚动 ===
    if 1.6<=t<3.2:
        lit=max(1,min(16,int((t-1.6)/1.4*15)+1))
        pa(img,counter_layer(lit,seg(t,1.6,1.85)),(0,0))
        if lit>=16:
            l=lay(); d=ImageDraw.Draw(l)
            d.text((X0,1010),"十几版 · 还不对",font=f_sub2,fill=AMBER+(int(255*seg(t,3.0,3.2)),))
            pa(img,l,(0,0))
        pa(img,density_layer(t,"D"),(0,0))

    # === E3 (3.2-5.0) S：大字 ===
    if 3.2<=t<5.0:
        pa(img,e3_big(seg(t,3.3,3.9)),(0,0))
        pa(img,density_layer(t,"S"),(0,0))

    # === E4 (5.0-8.8) M：标题+清单 ===
    if 5.0<=t<8.8:
        pt=seg(t,5.1,5.6)
        if pt>0: pa(img,e4_title(pt),(0,0))
        pl=seg(t,5.6,7.0)
        if pl>0: pa(img,e4_list(pl),(0,0))
        pa(img,density_layer(t,"M"),(0,0))

    # === E5 (8.8-10.5) D：计数条满格复现+划线 ===
    if 8.8<=t<10.5:
        pm=seg(t,8.9,9.4)
        if pm>0:
            pa(img,counter_layer(16,1.0),(0,0))
            pa(img,e5_most(pm),(0,0))
        pa(img,density_layer(t,"D"),(0,0))

    # === E6 (10.5-13.0) M：卡片裁切展开 ===
    if 10.5<=t<13.0:
        pg=seg(t,10.6,11.0)
        if pg>0:
            l=lay(); d=ImageDraw.Draw(l)
            d.text((X0,342),"拿我自己举例",font=f_note,fill=GREYBLUE+(int(235*pg),))
            pa(img,l,(0,int(10*(1-pg))))
        pc=seg(t,11.2,11.9)
        if pc>0:
            pa(img,e6_card(pc,seg(t,12.2,12.5)),(0,0))
        pa(img,density_layer(t,"M"),(0,0))

    # === E7 (13.0-16.5) D：卡片+指令贴纸 ===
    if 13.0<=t<16.5:
        pa(img,e6_card(1.0,1.0),(0,0))
        pc=seg(t,13.2,13.6)
        if pc>0:
            l=e7_cmd(pc).copy(); l.putalpha(l.getchannel("A").point(lambda a:int(a*pc)))
            pa(img,l,(0,int(14*(1-pc))))
        pa(img,density_layer(t,"D"),(0,0))

    # === E8 (16.5-20) S：闭环大字 ===
    if t>=16.5:
        pa(img,e8_big(t),(0,0))
        pa(img,density_layer(t,"S"),(0,0))

    # === 转场（遮罩擦除，吸附字幕切点 5.0/10.5/16.5）===
    for (ta,tb) in [(5.0,5.4),(10.5,10.9),(16.5,16.9)]:
        p=(t-ta)/(tb-ta)
        if 0<=p<=1:
            w=lay(); dw=ImageDraw.Draw(w)
            if p<=0.5: dw.rectangle((0,0,W*2*p,H),fill=BG+(255,))
            else: dw.rectangle((W*(2*p-1),0,W,H),fill=BG+(255,))
            pa(img,w,(0,0))

    # === 框架层 ===
    pa(img,progress_line(t),(0,0))
    pp=seg(t,0.15,0.45)
    if pp>0:
        pip=get_pip(idx)
        pip.putalpha(pip.getchannel("A").point(lambda a:int(a*pp)))
        pa(img,pip,(0,int(24*(1-pp))))
        if pp>=1: pa(img,pill_live,(940,1204))
    pc2=seg(t,0.1,0.4)
    if pc2>0:
        l=pill_cap.copy(); l.putalpha(l.getchannel("A").point(lambda a:int(a*pc2)))
        pa(img,l,(58,96))
    # 左侧竖标 x=72 蓝 4px alpha160（§8.2）
    vl=lay(); dvl=ImageDraw.Draw(vl)
    dvl.line((72,380,72,380+int(650*seg(t,0.3,1.0))),fill=SKY+(160,),width=4)
    pa(img,vl,(0,0))
    ps=seg(t,0.2,0.5)
    for t0,t1_,sl in sub_layers:
        if t0<=t<t1_:
            l=sl.copy()
            l.putalpha(l.getchannel("A").point(lambda a:int(a*(ps if t0<0.5 else 1.0))))
            pa(img,l,(0,0)); break

    img.convert("RGB").save(os.path.join(of,f"r{idx:05d}.jpg"),quality=92)
    if idx%150==0: print(f"frame {idx}/{N}")

print("done:",of)
