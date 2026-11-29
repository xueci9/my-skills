# -*- coding: utf-8 -*-
# ---------- 场景组件 ----------
def _q_bg(d, lt):
    qs = int(360 + 120 * ease(min(lt / 3.0, 1)))
    text(d, "?", W / 2 - 20, 1255, qs, (36, 16, 21), 0.9)

def q(d, lt, D, big, small, red=None, tag="真实踩坑"):
    _q_bg(d, lt)
    pill(d, 170, 300, tag, C_R, ease(lt / 0.3))
    t_rise(d, small, W / 2, 618, 58, C_DIM, lt, 0.0)
    if red:
        p = ease_back((lt - 0.18) / 0.45)
        if p > 0:
            sz = int(118 * (0.78 + 0.22 * p))
            wa = tw(big, sz)
            wb = tw(red, sz)
            x = (W - (wa + wb)) / 2
            text(d, big, x, 762, sz, C_W, min(1.0, p), anchor="lm", stroke=6, stroke_fill=(0, 0, 0))
            text(d, red, x + wa, 762, sz, C_R, min(1.0, p), anchor="lm", stroke=6, stroke_fill=C_R_D)
    else:
        t_pop(d, big, W / 2, 762, 122, C_W, lt, 0.18)
    lw = 540 * ease_out((lt - 0.5) / 0.5)
    if lw > 2:
        d.rounded_rectangle([W / 2 - lw / 2, 852, W / 2 + lw / 2, 860], radius=4,
                            fill=(C_R[0], C_R[1], C_R[2], 235))
        d.ellipse([W / 2 + lw / 2 - 5, 850, W / 2 + lw / 2 + 5, 862], fill=(255, 220, 220, 255))

def timebar(d, lt, D, title, big, red, hours, tag="真实踩坑"):
    a = 0.25 + 0.75 * ease(lt / 0.3)
    pill(d, 170, 300, tag, C_R, 1.0)
    text(d, title, W / 2, 590, 54, C_DIM, a)
    t_rise(d, big, W / 2, 700, 104, C_W, lt, 0.05, alpha=a)
    bx0, bx1, by = 120, W - 120, 862
    d.rounded_rectangle([bx0, by, bx1, by + 44], radius=22, fill=(22, 28, 40, int(255 * a)))
    prog = ease_out(min(lt / max(D * 0.55, 0.6), 1))
    fw = (bx1 - bx0 - 8) * prog
    if fw > 8:
        d.rounded_rectangle([bx0 + 4, by + 4, bx0 + 4 + fw, by + 40], radius=18,
                            fill=(C_R[0], C_R[1], C_R[2], int(255 * a)))
        sp = (lt * 1.7) % 1.0
        sx = bx0 + 4 + fw * sp
        d.ellipse([sx - 20, by + 10, sx + 20, by + 34], fill=(255, 255, 255, 70))
        d.ellipse([bx0 + fw - 4, by + 14, bx0 + fw + 12, by + 30], fill=(255, 235, 235, 220))
    for i in range(1, 4):
        x = bx0 + (bx1 - bx0) * i / 4
        on = prog >= i / 4
        d.line([(x, by + 62), (x, by + 78)],
               fill=(255, 90, 90, 210) if on else (70, 80, 96, 200), width=2)
    text(d, f"{hours * prog:.1f}h", bx1, by - 46, 42, C_DIM, a, anchor="rm")
    t_pop(d, red, W / 2 - 40, 1046, 124, C_R, lt, D * 0.4)

def grid16(d, lt, D, title, bad_from=None, tag="真实踩坑"):
    a = 0.25 + 0.75 * ease(lt / 0.3)
    pill(d, 170, 300, tag, C_R, 1.0)
    text(d, title, W / 2, 470, 54, C_DIM, a)
    cols, bw, gap = 4, 180, 22
    total = cols * bw + (cols - 1) * gap
    x0, y0 = (W - total) / 2, 600
    bh, vgap = 104, 18
    step = min(0.42, D * 0.55 / 16)
    for i in range(16):
        r, c = divmod(i, cols)
        x = x0 + c * (bw + gap)
        y = y0 + r * (bh + vgap)
        app = ease((lt - step * i) / 0.26)
        if app <= 0:
            continue
        bad = (bad_from is not None and i >= bad_from)
        sc = 0.58 + 0.42 * app
        cx, cy = x + bw / 2, y + bh / 2
        hw, hh = bw * sc / 2, bh * sc / 2
        jx = 3 * math.sin(lt * 20 + i) if (bad and lt > D * 0.75) else 0
        d.rounded_rectangle([cx - hw + jx, cy - hh, cx + hw + jx, cy + hh], radius=16,
                            fill=(38, 14, 18, int(255 * app)) if bad else (14, 19, 28, int(255 * app)),
                            outline=(C_R[0], C_R[1], C_R[2], int(245 * app)) if bad else (40, 52, 70, int(255 * app)),
                            width=3 if bad else 2)
        text(d, f"v{i+1:02d}", cx + jx, cy, int(40 * sc),
             C_R if bad else C_W, app)
    text(d, f"已改 {min(16, int(lt / step) + 1 if step > 0 else 16):02d} 版", 150, 1210, 44, C_DIM, a, anchor="lm")
    pw = 470
    d.rounded_rectangle([150, 1258, 150 + pw, 1268], radius=5, fill=(24, 30, 42, int(255 * a)))
    p = ease_out(min(lt / max(D * 0.5, 0.8), 1))
    if p > 0.01:
        d.rounded_rectangle([150, 1258, 150 + pw * p, 1268], radius=5,
                            fill=(C_R[0], C_R[1], C_R[2], int(240 * a)))

def tracks(d, lt, D, title, marks, tag="真实踩坑"):
    a = 0.25 + 0.75 * ease(lt / 0.3)
    pill(d, 170, 300, tag, C_R, 1.0)
    text(d, title, W / 2, 450, 50, C_DIM, a)
    t_rise(d, "让 AI 修一个口播", W / 2, 556, 82, C_W, lt, 0.05, alpha=a)
    labs = ["字幕轨", "音频轨", "视频轨"]
    by = 690
    for i, name in enumerate(labs):
        app = ease((lt - 0.2 - i * 0.13) / 0.34)
        if app <= 0:
            continue
        off = 34 * (1 - app)
        y = by + i * 128 + off
        mk = marks[i] if i < len(marks) else None
        line = (C_R if mk == "bad" else (C_G if mk == "ok" else (32, 42, 58)))
        fillc = (34, 14, 18) if mk == "bad" else ((13, 26, 22) if mk == "ok" else (14, 19, 28))
        d.rounded_rectangle([110, y, W - 110, y + 110], radius=20,
                            fill=(fillc[0], fillc[1], fillc[2], int(255 * app)),
                            outline=(line[0], line[1], line[2], int(255 * app)), width=2)
        text(d, name, 200, y + 55, 42, C_W, app, anchor="lm")
        bx0, bx1 = 340, W - 210
        for k in range(6):
            bwk = (bx1 - bx0 - 5 * 8) / 6
            x = bx0 + k * (bwk + 8)
            al = app * (0.35 + 0.25 * ((k + i) % 3))
            if (k + i) % 4 == 0 and lt < D * 0.6:
                al *= 0.5 + 0.5 * math.sin(lt * 6 + k)
            col = C_R if mk == "bad" else (C_G if mk == "ok" else C_B)
            d.rounded_rectangle([x, y + 34, x + bwk, y + 62], radius=8,
                                fill=(col[0], col[1], col[2], int(120 * al)))
        if mk:
            check_mark(d, W - 160, y + 55, 52, mk == "ok",
                       C_G if mk == "ok" else C_R, ease((lt - 0.5 - i * 0.12) / 0.3))

def flow(d, lt, D, steps, tag="真实踩坑"):
    a = 0.25 + 0.75 * ease(lt / 0.3)
    pill(d, 170, 300, tag, C_R, 1.0)
    text(d, "本地剪口播的流程", W / 2, 470, 52, C_DIM, a)
    n = len(steps)
    y0 = 640
    for i, (lab, sub) in enumerate(steps):
        app = ease((lt - 0.18 - i * 0.5) / 0.4)
        if app <= 0:
            continue
        y = y0 + i * 190
        x0, x1 = 130, W - 150
        d.rounded_rectangle([x0, y, x1, y + 152], radius=22,
                            fill=(14, 19, 28, int(255 * app)),
                            outline=(C_B[0], C_B[1], C_B[2], int(90 * app)), width=2)
        text(d, f"{i+1}", x0 + 54, y + 76, 56, C_B, app)
        text(d, lab, x0 + 130, y + 58, 46, C_W, app, anchor="lm")
        text(d, sub, x0 + 130, y + 108, 32, C_DIM, app, anchor="lm")
        if i < n - 1:
            ay = y + 162
            d.line([(W / 2, ay), (W / 2, ay + 26)], fill=(70, 86, 110, int(200 * app)), width=3)
            d.polygon([(W / 2 - 9, ay + 22), (W / 2 + 9, ay + 22), (W / 2, ay + 34)],
                      fill=(120, 140, 170, int(220 * app)))

def marklist(d, lt, D, title, rows, tag="真实踩坑"):
    a = 0.25 + 0.75 * ease(lt / 0.3)
    pill(d, 170, 300, tag, C_R, 1.0)
    t_wipe(d, title, W / 2, 470, 60, C_W, lt, 0.0, alpha=a)
    for i, (lab, ok) in enumerate(rows):
        app = ease((lt - 0.3 - i * 0.32) / 0.36)
        if app <= 0:
            continue
        y = 640 + i * 168
        line = C_G if ok else C_R
        d.rounded_rectangle([110, y, W - 110, y + 140], radius=22,
                            fill=(13, 26, 22, int(255 * app)) if ok else (34, 14, 18, int(255 * app)),
                            outline=(line[0], line[1], line[2], int(240 * app)), width=3)
        text(d, lab, 155, y + 70, 46, C_W, app, anchor="lm")
        check_mark(d, W - 180, y + 70, 64, ok, line, ease((lt - 0.55 - i * 0.32) / 0.3))

def patchstack(d, lt, D, title, tag="真实踩坑"):
    a = 0.25 + 0.75 * ease(lt / 0.3)
    pill(d, 170, 300, tag, C_R, 1.0)
    text(d, title, W / 2, 460, 56, C_DIM, a)
    n = 8
    for i in range(n):
        app = ease((lt - 0.15 - i * 0.22) / 0.3)
        if app <= 0:
            continue
        y = 620 + i * 66
        drift = i * 16 - 56
        x0, x1 = 170 + drift, W - 190 + drift
        col = C_R if i >= n - 2 else (48, 60, 78)
        d.rounded_rectangle([x0, y, x1, y + 84], radius=16,
                            fill=(20, 24, 34, int(255 * app)),
                            outline=(col[0], col[1], col[2], int(220 * app)), width=2)
        text(d, f"第 {i+1} 版补丁", x0 + 24, y + 44, 32, C_DIM, app, anchor="lm")
    text(d, "越改越歪", W / 2 - 30, 1290, 96, C_R,
         ease((lt - D * 0.55) / 0.4), stroke=6, stroke_fill=C_R_D)

def stopcheck(d, lt, D, tag="真实踩坑"):
    a = 0.25 + 0.75 * ease(lt / 0.3)
    pill(d, 170, 300, tag, C_R, 1.0)
    # 暂停符号
    p = ease_back((lt - 0.1) / 0.4)
    if p > 0:
        cy = 600
        s = 66 * p
        d.rounded_rectangle([W / 2 - s * 1.3, cy - s, W / 2 - s * 0.25, cy + s], radius=14,
                            fill=(255, 59, 59, int(245 * min(1, p))))
        d.rounded_rectangle([W / 2 + s * 0.25, cy - s, W / 2 + s * 1.3, cy + s], radius=14,
                            fill=(255, 59, 59, int(245 * min(1, p))))
    t_pop(d, "先停手", W / 2, 790, 132, C_W, lt, 0.3)
    text(d, "别急着改第 17 版", W / 2, 900, 44, C_DIM, ease((lt - 0.6) / 0.4))
    rows = [("方向有没有做错", False), ("模板有没有用错", False)]
    for i, (lab, ok) in enumerate(rows):
        app = ease((lt - 0.9 - i * 0.4) / 0.4)
        if app <= 0:
            continue
        y = 1000 + i * 150
        d.rounded_rectangle([130, y, W - 130, y + 126], radius=20,
                            fill=(34, 14, 18, int(255 * app)),
                            outline=(C_R[0], C_R[1], C_R[2], int(220 * app)), width=3)
        text(d, lab, W / 2, y + 63, 46, C_W, app)

def rebuild(d, lt, D, tag="真实踩坑"):
    a = 0.25 + 0.75 * ease(lt / 0.3)
    pill(d, 170, 300, tag, C_R, 1.0)
    text(d, "不改第 17 版", W / 2, 450, 52, C_DIM, a)
    t_pop(d, "拆架子重画", W / 2, 570, 118, C_R, lt, 0.15)
    # 旧版碎块四散
    for i in range(7):
        app = ease((lt - 0.5 - i * 0.06) / 0.5)
        if app <= 0:
            continue
        bx = 190 + (i % 4) * 180 + i * 14
        by = 800 + (i // 4) * 150 + i * 22
        rot = (lt - 0.5) * 1.6 * (1 if i % 2 == 0 else -1)
        w = 150 - i * 8
        h = 96
        cx, cy = bx + w / 2, by + h / 2
        dx, dy = 60 * math.sin(rot), 40 * math.cos(rot)
        d.rectangle([cx - w / 2 + dx, cy - h / 2 + dy, cx + w / 2 + dx, cy + h / 2 + dy],
                    fill=(30, 34, 44, int(160 * app * (1 - min(1, (lt - 0.5) / 1.6)))),
                    outline=(70, 82, 104, int(200 * app * (1 - min(1, (lt - 0.5) / 1.6)))))
    # 新框架：4 块亮起
    base_app = ease((lt - D * 0.42) / 0.5)
    if base_app > 0:
        for i in range(4):
            app = ease((lt - D * 0.42 - i * 0.16) / 0.3)
            if app <= 0:
                continue
            x = 190 + (i % 2) * 360
            y = 820 + (i // 2) * 190
            d.rounded_rectangle([x, y, x + 320, y + 160], radius=20,
                                fill=(13, 26, 22, int(240 * app)),
                                outline=(C_G[0], C_G[1], C_G[2], int(230 * app)), width=3)
            check_mark(d, x + 160, y + 80, 62, True, C_G, app)

def tokencost(d, lt, D, mode, tag="真实踩坑"):
    a = 0.25 + 0.75 * ease(lt / 0.3)
    pill(d, 170, 300, tag, C_R, 1.0)
    if mode == "money":
        text(d, "每一次对话都在烧", W / 2, 470, 50, C_DIM, a)
        p = ease_out(min(lt / max(D * 0.7, 0.8), 1))
        tok = int(2400 * p)
        t_pop(d, f"{tok:,}", W / 2, 660, 168, C_R, lt, 0.1)
        text(d, "tokens", W / 2, 790, 48, C_DIM, ease((lt - 0.3) / 0.4))
        t_rise(d, "都是白花花的银子", W / 2 - 20, 920, 84, C_W, lt, D * 0.5)
        for i in range(9):
            app = ease((lt - D * 0.45 - i * 0.07) / 0.4)
            if app <= 0:
                continue
            x = 150 + i * 88
            y = 1030 + 26 * math.sin(lt * 3 + i)
            d.ellipse([x, y, x + 58, y + 58],
                      fill=(255, 200, 90, int(150 * app)),
                      outline=(255, 230, 160, int(200 * app)), width=2)
    else:
        text(d, "时间花了", W / 2, 470, 52, C_DIM, a)
        bx0, bx1, by = 120, W - 120, 640
        d.rounded_rectangle([bx0, by, bx1, by + 46], radius=23, fill=(22, 28, 40, int(255 * a)))
        prog = ease_out(min(lt / max(D * 0.6, 0.8), 1))
        fw = (bx1 - bx0 - 8) * prog
        if fw > 8:
            d.rounded_rectangle([bx0 + 4, by + 4, bx0 + 4 + fw, by + 42], radius=19,
                                fill=(C_R[0], C_R[1], C_R[2], int(255 * a)))
        text(d, f"{3.0 * prog:.1f}h / 3h", W / 2, by - 50, 44, C_DIM, a)
        t_wipe(d, "结果却没有", W / 2, 820, 112, C_W, lt, D * 0.42)
        t_pop(d, "白花", W / 2, 980, 120, C_R, lt, D * 0.68)

def gauge(d, lt, D, tag="真实踩坑"):
    a = 0.25 + 0.75 * ease(lt / 0.3)
    pill(d, 170, 300, tag, C_R, 1.0)
    text(d, "你说的深度", W / 2, 450, 52, C_DIM, a)
    t_pop(d, "到底怎么算？", W / 2, 570, 104, C_W, lt, 0.15)
    cx, cy, r = W / 2, 980, 250
    d.arc([cx - r, cy - r, cx + r, cy + r], 180, 360, fill=(38, 46, 60, int(255 * a)), width=26)
    prog = ease_out(min(lt / max(D * 0.6, 0.8), 1))
    if prog > 0.02:
        d.arc([cx - r, cy - r, cx + r, cy + r], 180, 180 + 180 * prog,
              fill=(C_R[0], C_R[1], C_R[2], int(240 * a)), width=26)
    text(d, f"{int(100 * prog)}%", cx, cy - 40, 96, C_W, a)
    text(d, "AI 自己也不知道", cx, cy + 60, 34, C_DIM, ease((lt - 0.5) / 0.4))

def promptbox(d, lt, D, textline, pct, tag="真实踩坑"):
    a = 0.25 + 0.75 * ease(lt / 0.3)
    pill(d, 170, 300, tag, C_R, 1.0)
    text(d, "给一个固定指令", W / 2, 450, 52, C_DIM, a)
    x0, y0, x1, y1 = 90, 540, W - 90, 790
    d.rounded_rectangle([x0, y0, x1, y1], radius=24, fill=(14, 19, 28, int(250 * a)),
                        outline=(60, 74, 96, int(230 * a)), width=2)
    # 提示点
    for i, cc in enumerate([(255, 95, 86), (255, 189, 46), (39, 201, 63)]):
        d.ellipse([x0 + 26 + i * 34, y0 + 24, x0 + 46 + i * 34, y0 + 44],
                  fill=(cc[0], cc[1], cc[2], int(220 * a)))
    t_type(d, textline, W / 2, y0 + 150, 40, C_W, lt, 0.25, cps=13, alpha=a)
    if pct is not None:
        p = ease_out(min((lt - D * 0.45) / 0.8, 1))
        if p > 0.02:
            by = 1010
            d.rounded_rectangle([120, by, W - 120, by + 40], radius=20, fill=(22, 28, 40, int(255 * a)))
            fw = (W - 240 - 8) * p
            if fw > 8:
                d.rounded_rectangle([124, by + 4, 124 + fw, by + 36], radius=16,
                                    fill=(C_G[0], C_G[1], C_G[2], int(240 * a)))
            text(d, f"深度扫描 {int(pct * p)}%", W / 2, by - 46, 46, C_W, a)
            text(d, "和内容范围", W / 2, by + 96, 40, C_DIM, ease((lt - D * 0.62) / 0.4))

def outro(d, lt, D, tag="关注我"):
    a = ease(lt / 0.4)
    pill(d, W / 2, 320, tag, C_R, a)
    t_pop(d, "我是谋事者", W / 2, 620, 108, C_W, lt, 0.1)
    t_rise(d, "用 AI 谋取每一件小事", W / 2, 760, 62, C_R, lt, 0.45)
    t_rise(d, "谋事在人，成事在天", W / 2, 860, 44, C_DIM, lt, 0.75)
    p = ease((lt - 1.0) / 0.5)
    if p > 0:
        d.rounded_rectangle([W / 2 - 210, 960, W / 2 + 210, 1066], radius=53,
                            fill=(255, 59, 59, int(240 * p)))
        text(d, "点个关注", W / 2, 1013, 52, (255, 255, 255), p)
