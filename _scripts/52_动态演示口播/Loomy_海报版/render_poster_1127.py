# -*- coding: utf-8 -*-
"""
海报风动态演示样片 v1 —— RS-2026-1127-03（20s）
风格真源：人设号奶白鲜红左栏海报定稿（非演示板样片）
版式逻辑：海报左栏动态化——内容锁左侧 44%，右侧留白；红竖线/红角框/胶囊/期号/细线清单
画面表达全新：不用前两版任何组件（无版本网格/三轨/时间轴/气泡/大数字水印）
框架层：踩坑实录胶囊（白底红字）+ 真人右下小窗（细描边+实拍标）+ 白衬底字幕条 + 左栏期号行
"""
from PIL import Image, ImageDraw, ImageFont, ImageFilter
import numpy as np, os

W, H, FPS = 1080, 1920, 30
CREAM, CREAM2 = (255,249,242), (255,239,230)
RED, INK, GREY = (232,40,30), (31,35,40), (74,80,84)
LGREY, BORDER, WHITE = (154,158,162), (240,228,214), (255,255,255)
BOLD = "C:/Windows/Fonts/SourceHanSansCNBold.ttf"
REG  = "C:/Windows/Fonts/SourceHanSansCNRegular.ttf"
f_cap   = ImageFont.truetype(BOLD, 40)    # 顶部胶囊
f_h1    = ImageFont.truetype(BOLD, 110)   # 场景1 主钩
f_h2    = ImageFont.truetype(BOLD, 88)    # 场景2 主钩
f_h3    = ImageFont.truetype(BOLD, 72)    # 场景3 主钩
f_sub2  = ImageFont.truetype(BOLD, 52)    # 副钩
f_red48 = ImageFont.truetype(BOLD, 48)    # 红强调行
f_caps  = ImageFont.truetype(BOLD, 40)    # 红底胶囊
f_note  = ImageFont.truetype(REG, 36)     # 说明行
f_num   = ImageFont.truetype(BOLD, 40)    # 清单序号
f_list  = ImageFont.truetype(REG, 40)     # 清单文字
f_x5    = ImageFont.truetype(BOLD, 64)
f_quote = ImageFont.truetype(BOLD, 120)   # 大引号
f_quote2= ImageFont.truetype(BOLD, 48)    # 引用文字
f_iss   = ImageFont.truetype(REG, 32)     # 期号
f_tag   = ImageFont.truetype(BOLD, 26)    # 实拍标
f_sub   = ImageFont.truetype(BOLD, 52)    # 字幕
f_cnt   = ImageFont.truetype(REG, 40)     # 卡内时长

FR = r"C:\Users\%USERNAME%\Documents\Loomy Workspace\渲染样片_1127\frames20"
OUT = r"C:\Users\%USERNAME%\Documents\Loomy Workspace\渲染样片_1127"
N = 600  # 20s

def ease(p):
    if p<=0: return 0.0
    if p>=1: return 1.0
    return p*p*(3-2*p)
def seg(t,a,b): return ease((t-a)/(b-a)) if b>a else (1.0 if t>=a else 0.0)
def tw(font,s):
    return ImageDraw.Draw(Image.new("RGBA",(10,10))).textlength(s,font=font)
def pa(img,l,pos): img.paste(l,pos,l)
def lay(): return Image.new("RGBA",(W,H),(0,0,0,0))
def rr(d,box,r,fill=None,outline=None,width=1):
    d.rounded_rectangle(box,radius=r,fill=fill,outline=outline,width=width)

# ---------- 底图 ----------
rng = np.random.default_rng(11)
noise = (rng.normal(0,6,(H,W,1))).repeat(3,axis=2)
grad = np.linspace(0,1,H).reshape(H,1,1)
arr = np.zeros((H,W,3))
for c in range(3): arr[:,:,c]=CREAM[c]+(CREAM2[c]-CREAM[c])*grad[:,:,0]
BASE = Image.fromarray(np.clip(arr+noise,0,255).astype(np.uint8)).convert("RGBA")
# 左栏右缘分隔线（极浅，海报"栏"感）
col_line = lay(); d=ImageDraw.Draw(col_line)
d.line((544,200,544,1620),fill=(210,196,180,70),width=1)

# ---------- 框架层 ----------
def pill(text,font,fg,bg,outline=None,pad=(30,16),ow=0):
    w=int(tw(font,text)+pad[0]*2); h=int(font.size+pad[1]*2)
    img=Image.new("RGBA",(w+ow*2,h+ow*2),(0,0,0,0)); d=ImageDraw.Draw(img)
    rr(d,(ow,ow,w+ow-1,h+ow-1),h//2,fill=bg,outline=outline,width=ow if ow else 1)
    d.text((ow+pad[0],ow+pad[1]-font.size*0.12),text,font=font,fill=fg)
    return img
cap_top  = pill("踩坑实录",f_cap,RED+(255,),WHITE+(235,),outline=RED+(255,),ow=3)
pill_ship= pill("实拍",f_tag,RED+(255,),WHITE+(240,),pad=(16,8))
pill_16  = pill("改了 16 版",f_caps,WHITE+(255,),RED+(255,))

# 字幕（白衬底条+炭黑字+红词）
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
    bw=int(total+72)
    img=Image.new("RGBA",(W,H),(0,0,0,0)); d=ImageDraw.Draw(img)
    rr(d,((W-bw)/2,1686,(W+bw)/2,1778),24,fill=WHITE+(205,))
    x=(W-total)/2
    for s,isr in parts:
        d.text((x,1712),s,font=f_sub,fill=(RED if isr else INK)+(255,))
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
    d.rounded_rectangle((710,1188,1042,1636),radius=24,outline=RED+(255,),width=2)  # 细描边=海报细线
    return layer

# ---------- 场景1（0-5s）：主钩 + 角框 + 竖线 ----------
s1_vline = lay()  # 竖线动态画（生长）
s1_h1a = lay(); d=ImageDraw.Draw(s1_h1a); d.text((56,486),"改一个",font=f_h1,fill=INK+(255,))
s1_h1b = lay(); d=ImageDraw.Draw(s1_h1b); d.text((56,616),"东西",font=f_h1,fill=RED+(255,))
s1_corner = lay(); d=ImageDraw.Draw(s1_corner)  # 红L角框（海报角框语言）
d.line((44,486,44,576),fill=RED+(255,),width=3)
d.line((44,486,194,486),fill=RED+(255,),width=3)
s1_sub = lay(); d=ImageDraw.Draw(s1_sub); d.text((56,780),"十几版 · 还不对",font=f_red48,fill=RED+(255,))
s1_note = lay(); d=ImageDraw.Draw(s1_note); d.text((56,972),"白折腾 3-4 小时",font=f_note,fill=GREY+(255,))
PILL16_POS=(56,864)

# ---------- 场景2（5.22-10.72）：细线清单 ----------
s2_h1 = lay(); d=ImageDraw.Draw(s2_h1); d.text((56,392),"翻一下记录",font=f_h2,fill=INK+(255,))
LIST_Y=[590,700,810,920,1030]
s2_axis = lay(); d=ImageDraw.Draw(s2_axis)
for y in LIST_Y: d.line((56,y+56,480,y+56),fill=(214,202,188,255),width=2)
def row_layer(i):
    img=lay(); d=ImageDraw.Draw(img)
    y=LIST_Y[i]
    d.text((56,y-6),f"0{i+1}",font=f_num,fill=RED+(255,))
    d.text((150,y-2),"不对",font=f_list,fill=GREY+(255,))
    return img
s2_x5 = lay(); d=ImageDraw.Draw(s2_x5); d.text((56,1148),"×5",font=f_x5,fill=RED+(255,))
s2_note = lay(); d=ImageDraw.Draw(s2_note); d.text((170,1162),"改的最多的 一个东西",font=f_note,fill=GREY+(255,))

# ---------- 场景3（10.72-20）：引用卡 + AI闭环 ----------
s3_h1 = lay(); d=ImageDraw.Draw(s3_h1); d.text((56,372),"拿我自己举例",font=f_h3,fill=INK+(255,))
s3_h2 = lay(); d=ImageDraw.Draw(s3_h2)
w1=tw(f_sub2,"让 ")
d.text((56,462),"让 ",font=f_sub2,fill=INK+(255,))
d.text((56+w1,462),"AI",font=f_sub2,fill=RED+(255,))
d.text((56+w1+tw(f_sub2,"AI"),462)," 修一个口播",font=f_sub2,fill=INK+(255,))
vid_card = Image.new("RGBA",(584,360),(0,0,0,0))
d=ImageDraw.Draw(vid_card)
d.rounded_rectangle((6,8,590,336),radius=24,fill=(150,140,130,45))
src=Image.open(os.path.join(FR,"f00390.jpg")).crop((110,470,968,952)).resize((584,328),Image.LANCZOS).convert("RGBA")
cm=Image.new("L",(584,328),0); ImageDraw.Draw(cm).rounded_rectangle((0,0,583,327),radius=20,fill=255)
vid_card.paste(src,(0,0),cm)
d.rounded_rectangle((0,0,583,327),radius=20,outline=BORDER+(255,),width=2)
d.ellipse((252,124,332,204),fill=WHITE+(238,))
d.polygon((284,144,284,184,316,164),fill=INK+(255,))
d.text((16,270),"02:29",font=f_cnt,fill=WHITE+(255,),stroke_width=3,stroke_fill=(20,22,26,220))
CARD_X,CARD_Y=56,560
s3_tagline = lay(); d=ImageDraw.Draw(s3_tagline); d.text((56,942),"昨天发的那个视频 · 02:29",font=f_note,fill=GREY+(255,))
s3_quote = lay(); d=ImageDraw.Draw(s3_quote); d.text((40,996),"\u201c",font=f_quote,fill=RED+(230,))
s3_q1 = lay(); d=ImageDraw.Draw(s3_q1); d.text((112,1108),"这里改对了，",font=f_quote2,fill=INK+(255,))
s3_q2 = lay(); d=ImageDraw.Draw(s3_q2); d.text((112,1178),"那里改对了。",font=f_quote2,fill=INK+(255,))
s3_sign = lay(); d=ImageDraw.Draw(s3_sign); d.text((112,1262),"—— AI 的自我闭环",font=ImageFont.truetype(REG,36),fill=RED+(255,))
iss = lay(); d=ImageDraw.Draw(iss); d.text((56,1560),"谋事者AI · 第 1127 期",font=f_iss,fill=GREY+(230,))

# ---------- 合成 ----------
of=os.path.join(OUT,"render_v3"); os.makedirs(of,exist_ok=True)
for idx in range(N):
    t=idx/FPS
    img=BASE.copy()
    pa(img,col_line,(0,0)) if t>0.4 else None

    # ===== 场景1 =====
    if t<5.22:
        pv=seg(t,0.3,0.8)
        if pv>0:
            vl=lay(); d=ImageDraw.Draw(vl)
            d.line((56,300,56,300+186*pv),fill=RED+(255,),width=4)
            pa(img,vl,(0,0))
        # 主钩逐字浮现
        pcha=seg(t,0.5,1.3)
        if pcha>0:
            nch=int(3*pcha)
            l=lay(); d=ImageDraw.Draw(l)
            d.text((56,486),"改一个"[:nch],font=f_h1,fill=INK+(255,))
            pa(img,l,(0,0))
        pchb=seg(t,0.9,1.6)
        if pchb>0:
            nch=int(2*pchb)
            l=lay(); d=ImageDraw.Draw(l)
            d.text((56,616),"东西"[:nch],font=f_h1,fill=RED+(255,))
            pa(img,l,(0,0))
        pco=seg(t,0.6,1.0)
        if pco>0:
            l=s1_corner.copy(); l.putalpha(l.getchannel("A").point(lambda a:int(a*pco)))
            pa(img,l,(0,0))
        ps=seg(t,1.8,2.3)
        if ps>0:
            l=s1_sub.copy(); l.putalpha(l.getchannel("A").point(lambda a:int(a*ps)))
            pa(img,l,(0,int(16*(1-ps))))
        ppc=seg(t,2.3,2.8)
        if ppc>0:
            pa_a=seg(t,2.3,2.45)  # 淡入快速完成，避免红底中间态发粉
            sc=0.8+0.2*ppc
            l=pill_16.copy()
            l=l.resize((int(l.width*sc),int(l.height*sc)),Image.LANCZOS)
            l.putalpha(l.getchannel("A").point(lambda a:int(a*pa_a)))
            pa(img,l,(PILL16_POS[0]+int((pill_16.width-l.width)/2),PILL16_POS[1]+int((pill_16.height-l.height)/2)))
        pn=seg(t,3.4,3.9)
        if pn>0:
            l=s1_note.copy(); l.putalpha(l.getchannel("A").point(lambda a:int(a*pn)))
            pa(img,l,(0,int(12*(1-pn))))

    # ===== 场景2 =====
    if 5.0<=t<10.72:
        pti=seg(t,5.4,5.9)
        if pti>0:
            l=s2_h1.copy(); l.putalpha(l.getchannel("A").point(lambda a:int(a*pti)))
            pa(img,l,(0,int(24*(1-pti))))
        pax=seg(t,5.6,6.0)
        if pax>0:
            l=s2_axis.copy(); l.putalpha(l.getchannel("A").point(lambda a:int(a*pax)))
            pa(img,l,(0,0))
        for i in range(5):
            pr=seg(t,5.9+i*0.6,6.25+i*0.6)  # 划线
            if pr>0:
                ll=lay(); d=ImageDraw.Draw(ll)
                d.line((56,LIST_Y[i]+56,56+(480-56)*pr,LIST_Y[i]+56),fill=RED+(255,),width=3)
                pa(img,ll,(0,0))
            pt=seg(t,5.95+i*0.6,6.3+i*0.6)
            if pt>0:
                l=row_layer(i).copy(); l.putalpha(l.getchannel("A").point(lambda a:int(a*pt)))
                pa(img,l,(0,int(14*(1-pt))))
        px=seg(t,9.0,9.5)
        if px>0:
            l=s2_x5.copy(); l.putalpha(l.getchannel("A").point(lambda a:int(a*px)))
            pa(img,l,(0,int(16*(1-px))))
            l=s2_note.copy(); l.putalpha(l.getchannel("A").point(lambda a:int(a*px)))
            pa(img,l,(0,int(10*(1-px))))

    # ===== 场景3 =====
    if t>=10.5:
        pti=seg(t,10.9,11.3)
        if pti>0:
            l=s3_h1.copy(); l.putalpha(l.getchannel("A").point(lambda a:int(a*pti)))
            pa(img,l,(0,int(18*(1-pti))))
        ps2=seg(t,11.4,11.9)
        if ps2>0:
            l=s3_h2.copy(); l.putalpha(l.getchannel("A").point(lambda a:int(a*ps2)))
            pa(img,l,(0,int(14*(1-ps2))))
        pcard=seg(t,12.5,13.1)
        if pcard>0:
            pa(img,vid_card,(CARD_X-int(60*(1-pcard)),CARD_Y))
        ptg=seg(t,13.4,13.8)
        if ptg>0:
            l=s3_tagline.copy(); l.putalpha(l.getchannel("A").point(lambda a:int(a*ptg)))
            pa(img,l,(0,int(10*(1-ptg))))
        pq=seg(t,16.9,17.3)
        if pq>0:
            l=s3_quote.copy(); l.putalpha(l.getchannel("A").point(lambda a:int(a*pq)))
            pa(img,l,(0,int(14*(1-pq))))
        pq1=seg(t,17.3,17.8)
        if pq1>0:
            l=s3_q1.copy(); l.putalpha(l.getchannel("A").point(lambda a:int(a*pq1)))
            pa(img,l,(0,int(12*(1-pq1))))
        pq2=seg(t,18.0,18.5)
        if pq2>0:
            l=s3_q2.copy(); l.putalpha(l.getchannel("A").point(lambda a:int(a*pq2)))
            pa(img,l,(0,int(12*(1-pq2))))
        psg=seg(t,19.2,19.6)
        if psg>0:
            l=s3_sign.copy(); l.putalpha(l.getchannel("A").point(lambda a:int(a*psg)))
            pa(img,l,(0,int(10*(1-psg))))

    # ===== 转场：纵向擦除（下→上，海报翻页感） =====
    for (ta,tb) in [(5.0,5.45),(10.5,10.95)]:
        p=(t-ta)/(tb-ta)
        if 0<=p<=1:
            wipe=lay(); dw=ImageDraw.Draw(wipe)
            if p<=0.5: dw.rectangle((0,H-(H*p*2),W,H),fill=CREAM+(255,))
            else: dw.rectangle((0,0,W,H*(2*p-1)),fill=CREAM+(255,))
            pa(img,wipe,(0,0))

    # ===== 框架层 =====
    pp=seg(t,0.15,0.45)
    if pp>0:
        pip=get_pip(idx)
        pip.putalpha(pip.getchannel("A").point(lambda a:int(a*pp)))
        pa(img,pip,(0,int(30*(1-pp))))
        if pp>=1: pa(img,pill_ship,(928,1206))
    pis=seg(t,0.6,0.9)
    if pis>0:
        l=iss.copy(); l.putalpha(l.getchannel("A").point(lambda a:int(a*pis)))
        pa(img,l,(0,0))
    ps2=seg(t,0.1,0.4)
    if ps2>0:
        l=cap_top.copy(); l.putalpha(l.getchannel("A").point(lambda a:int(a*ps2)))
        pa(img,l,(56,180))
    ps3=seg(t,0.2,0.5)
    for t0,t1_,sl in sub_layers:
        if t0<=t<t1_:
            l=sl.copy()
            l.putalpha(l.getchannel("A").point(lambda a:int(a*(ps3 if t0<0.5 else 1.0))))
            pa(img,l,(0,0)); break

    img.convert("RGB").save(os.path.join(of,f"r{idx:05d}.jpg"),quality=92)
    if idx%150==0: print(f"frame {idx}/{N}")

print("done:",of)
