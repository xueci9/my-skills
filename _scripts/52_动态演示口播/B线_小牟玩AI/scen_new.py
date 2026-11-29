# ---------- 场景 ----------
def sc_ask(d, t):
    """0.0-2.2 你有没有让 AI 改一个东西"""
    a1 = ease(t / 0.45)
    a2 = ease((t - 0.25) / 0.5)
    # 背景巨型问号，作为水印压在下半区
    qs = int(380 + 50 * ease(t / 2.2))
    text(d, "?", W / 2 - 40, 1230, qs, (30, 14, 18), 0.95)
    pill(d, 170, 300, "真实踩坑", C_R, ease(t / 0.35))
    text(d, "你有没有让 AI", W / 2, 620, 62, C_DIM, a1)
    text(d, "改一个东西", W / 2, 760, 132, C_W, a2, stroke=6, stroke_fill=(0, 0, 0))
    lw = 520 * ease_out((t - 0.55) / 0.6)
    if lw > 2:
        d.rounded_rectangle([W / 2 - lw / 2, 850, W / 2 + lw / 2, 858], radius=4,
                            fill=(C_R[0], C_R[1], C_R[2], int(230 * a2)))

def sc_counter(d, t, lt):
    """2.2-4.6 从 01 数到 16 再落定"""
    pill(d, 170, 300, "真实踩坑", C_R, 1.0)
    text(d, "AI 一共改了", W / 2, 580, 58, C_DIM, 1.0)
    n = min(16, 1 + int(round(15 * ease_out(min(lt / 1.0, 1)))))
    if n < 16:
        text(d, f"{n:02d}", W / 2, 800, 300, C_W, 1.0, stroke=8, stroke_fill=(0, 0, 0))
    else:
        pulse = 1 + 0.014 * math.sin((lt - 1.0) * 9)
        text(d, "16", W / 2, 800, int(336 * pulse), C_R, 1.0, stroke=12, stroke_fill=C_R_D)
    text(d, "版，还是不对", W / 2, 1030, 84, C_W, ease((lt - 1.0) / 0.3),
         stroke=5, stroke_fill=(0, 0, 0))

def sc_time(d, t, lt):
    """4.6-6.1 三四个小时的时间条被耗尽"""
    a = 0.25 + 0.75 * ease(lt / 0.3)
    pill(d, 170, 300, "真实踩坑", C_R, 1.0)
    text(d, "时间成本", W / 2, 590, 56, C_DIM, a)
    text(d, "三四个小时", W / 2, 730, 104, C_W, a, stroke=6, stroke_fill=(0, 0, 0))
    bx0, bx1, by = 120, W - 120, 880
    d.rounded_rectangle([bx0, by, bx1, by + 44], radius=22, fill=(22, 28, 40, int(255 * a)))
    prog = ease_out(min(lt / 1.0, 1))
    fw = (bx1 - bx0 - 8) * prog
    if fw > 8:
        d.rounded_rectangle([bx0 + 4, by + 4, bx0 + 4 + fw, by + 40], radius=18,
                            fill=(C_R[0], C_R[1], C_R[2], int(255 * a)))
    for i in range(1, 4):
        x = bx0 + (bx1 - bx0) * i / 4
        d.line([(x, by + 62), (x, by + 78)], fill=(70, 80, 96, int(255 * a)), width=2)
    text(d, f"{3.0 * prog:.1f}h", bx1, by - 48, 42, C_DIM, a, anchor="rm")
    text(d, "白折腾", W / 2, 1090, 140, C_R, ease((lt - 0.22) / 0.32),
         stroke=8, stroke_fill=C_R_D)

def sc_log(d, t, lt):
    """6.1-10.8 16 个版本格子逐个亮起"""
    a = 0.25 + 0.75 * ease(lt / 0.3)
    pill(d, 170, 300, "真实踩坑", C_R, 1.0)
    text(d, "翻一下版本记录", W / 2, 470, 56, C_DIM, a)
    cols, bw, gap = 4, 180, 22
    total = cols * bw + (cols - 1) * gap
    x0, y0 = (W - total) / 2, 600
    bh, vgap = 104, 18
    for i in range(16):
        r, c = divmod(i, cols)
        x = x0 + c * (bw + gap)
        y = y0 + r * (bh + vgap)
        app = ease((lt - 0.10 * i) / 0.24)
        if app <= 0:
            continue
        last = (i == 15)
        d.rounded_rectangle([x, y, x + bw, y + bh], radius=16,
                            fill=(38, 14, 18, int(255 * app)) if last else (14, 19, 28, int(255 * app)),
                            outline=(C_R[0], C_R[1], C_R[2], int(245 * app)) if last else (40, 52, 70, int(255 * app)),
                            width=3 if last else 2)
        text(d, f"v{i+1:02d}", x + bw / 2, y + bh / 2, 40,
             C_R if last else C_W, app)
    # 计数条
    cnt = min(16, int(lt / 0.10) + 1)
    text(d, f"已改 {cnt:02d} 版", W / 2, 1210, 44, C_DIM, a)
    # 进度条
    pw = 700
    px0 = (W - pw) / 2
    d.rounded_rectangle([px0, 1258, px0 + pw, 1268], radius=5, fill=(24, 30, 42, int(255 * a)))
    p = ease_out(min(lt / 1.6, 1))
    if p > 0.01:
        d.rounded_rectangle([px0, 1258, px0 + pw * p, 1268], radius=5,
                            fill=(C_R[0], C_R[1], C_R[2], int(240 * a)))

def sc_case(d, t, lt, img):
    """10.8-16.5 拿自己举例：修一个口播"""
    a = 0.25 + 0.75 * ease(lt / 0.35)
    pill(d, 170, 300, "真实踩坑", C_R, 1.0)
    text(d, "拿我自己举例", W / 2, 450, 50, C_DIM, a)
    text(d, "让 AI 修一个口播", W / 2, 560, 84, C_W, a, stroke=6, stroke_fill=(0, 0, 0))
    labs = ["字幕轨", "音频轨", "视频轨"]
    by = 700
    for i, name in enumerate(labs):
        app = ease((lt - 0.25 - i * 0.14) / 0.32)
        if app <= 0:
            continue
        y = by + i * 132
        d.rounded_rectangle([110, y, W - 110, y + 112], radius=20,
                            fill=(14, 19, 28, int(255 * app)),
                            outline=(32, 42, 58, int(255 * app)), width=2)
        text(d, name, 200, y + 56, 42, C_W, app, anchor="lm")
        bx0, bx1 = 350, W - 150
        for k in range(6):
            bwk = (bx1 - bx0 - 5 * 8) / 6
            x = bx0 + k * (bwk + 8)
            al = app * (0.35 + 0.25 * ((k + i) % 3))
            d.rounded_rectangle([x, y + 34, x + bwk, y + 62], radius=8,
                                fill=(C_B[0], C_B[1], C_B[2], int(120 * al)))
    # 14.1 之后浮出真实缩略（左下方，避开右下角小窗）
    if lt > 3.25:
        ap = ease((lt - 3.25) / 0.45)
        dx0, dy0 = 110, 1140
        tw_, th_ = 400, 520
        th_img = THUMB.resize((tw_, th_), Image.LANCZOS)
        mask = Image.new("L", (tw_, th_), 0)
        ImageDraw.Draw(mask).rounded_rectangle([0, 0, tw_ - 1, th_ - 1], radius=20, fill=int(255 * ap))
        img.paste(th_img, (dx0, dy0), mask)
        d.rounded_rectangle([dx0 - 3, dy0 - 3, dx0 + tw_ + 3, dy0 + th_ + 3], radius=23,
                            outline=(255, 70, 70, int(255 * ap)), width=3)
        d.rounded_rectangle([dx0 + 18, dy0 + th_ - 68, dx0 + 300, dy0 + th_ - 18], radius=11,
                            fill=(255, 59, 59, int(235 * ap)))
        text(d, "昨天发的那个视频", dx0 + 158, dy0 + th_ - 43, 27, (255, 255, 255), ap)
