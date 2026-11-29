# -*- coding: utf-8 -*-
# ---------- 字幕 ----------
BOUNDS = [0.100, 5.780, 7.570, 14.050, 27.410, 32.920, 36.970, 43.260,
          54.600, 58.450, 61.610, 69.310, 80.250, 85.220, 86.630, 112.560,
          114.250, 120.650, 140.110, 144.380, 148.100]

LINE_SUBS = [
    [[("你有没有让 AI ", C_W), ("改一个东西", C_R)],
     [("它改了 ", C_W), ("十几版", C_R), (" 还不对的情况", C_W)]],
    [[("三四个小时", C_R), ("白折腾", C_W)]],
    [[("你现在能", C_W), ("翻记录", C_R), ("的话", C_W)],
     [("你让 AI 改的", C_W), ("最多的一个东西", C_R)]],
    [[("就像我拿我自己", C_W), ("来举例", C_R)],
     [("我昨天让 AI ", C_W), ("修一个口播", C_R)],
     [("就是我昨天发的", C_W), ("那个视频", C_R)]],
    [[("结果到了", C_W), ("第 16 版", C_R)],
     [("它给我来一句", C_W)],
     [("字幕轨", C_R), ("用错了", C_W)]],
    [[("因为我现在剪视频", C_W), ("靠的是它自己本地", C_R)]],
    [[("先把声音", C_W), ("转成音频", C_R)],
     [("一个字一个字", C_W), ("对齐", C_R)],
     [("再来", C_W), ("毫秒级切分", C_R)]],
    [[("最基础的", C_W), ("字幕、音频轨道", C_R), ("都用错了", C_W)],
     [("用错的基础", C_W), ("剪正确的视频", C_R)],
     [("怎么会对呢", C_W)]],
    [[("越改越接近时", C_W), ("你只改那一处", C_R)]],
    [[("只会在原来基础上", C_W), ("越做越错", C_R)]],
    [[("错误版本太多", C_R)],
     [("一直不符合要求", C_W)]],
    [[("第一件事", C_W), ("先停手", C_R)],
     [("看他的", C_W), ("方向有没有做错", C_R)],
     [("模板有没有用错", C_R)]],
    [[("不改那十几个版本", C_W)],
     [("拆架子", C_R), ("重画", C_R)]],
    [[("因为什么呢", C_W)]],
    [[("这种时候", C_W), ("认错", C_R), ("比撑面子更值", C_W)],
     [("每一次对话", C_W), ("都在烧 token", C_R)],
     [("都是白花花的银子", C_R)],
     [("时间花了就是花了", C_W)],
     [("结果却没有", C_R)],
     [("先让他深刻复盘", C_W)]],
    [[("当然", C_W), ("AI 也有它不懂的时候", C_R)]],
    [[("你说的", C_W), ("深度", C_R)],
     [("到底怎么算", C_W), ("深度", C_R)]],
    [[("给它一个", C_W), ("固定指令", C_R)],
     [("以产业链路", C_W), ("和基础为百分比", C_R)],
     [("结尾回复我的时候", C_W)],
     [("用数据告诉我", C_W), ("扫描的百分比", C_R)],
     [("和内容范围", C_W)]],
    [[("你在用 AI 的时候", C_W)],
     [("会有什么样的问题", C_R)]],
    [[("关注我", C_R)],
     [("我是谋事者", C_W)],
     [("用 AI 谋取每一件小事", C_W)]],
]

SUBS = []
for i, segs_list in enumerate(LINE_SUBS):
    t0, t1 = BOUNDS[i], BOUNDS[i + 1]
    wts = [sum(len(s) for s, _ in segs) for segs in segs_list]
    tot = max(1, sum(wts))
    cur = t0
    for segs, w in zip(segs_list, wts):
        dd = (t1 - t0) * w / tot
        SUBS.append((cur, cur + dd, segs))
        cur += dd

def draw_sub(d, t):
    for (a, b, segs) in SUBS:
        if a <= t < b:
            total = sum(tw(s, 52) for s, _ in segs)
            x = (W - total) / 2
            y = 1790
            fo = ease(min((b - t) / 0.12, 1))
            for i, (s, c) in enumerate(segs):
                w = tw(s, 52)
                ap = ease((t - a - i * 0.04) / 0.20) * fo
                text(d, s, x, y + 10 * (1 - ap), 52, c, ap, anchor="lm",
                     stroke=5, stroke_fill=(0, 0, 0))
                x += w
            break

# ---------- 分镜路由 ----------
SEGS = [
    (0.100,  5.780, "q",      dict(big="改一个", small="你有没有让 AI", red="东西")),
    (5.780,  7.570, "time",   dict(title="时间成本", big="三四个小时", red="白折腾", hours=3.0)),
    (7.570, 14.050, "grid",   dict(title="翻一下版本记录", bad_from=15)),
    (14.050, 20.600, "tracks", dict(title="拿我自己举例", marks=[None, None, None])),
    (20.600, 27.410, "tracks", dict(title="它说都改对了", marks=["ok", "ok", "ok"])),
    (27.410, 32.920, "tracks", dict(title="第 16 版才说实话", marks=["bad", "ok", "ok"])),
    (32.920, 36.970, "flow",  dict(steps=[("本地素材", "口播原片，151 秒"), ("本机转写", "不上传，不花钱")])),
    (36.970, 43.260, "flow",  dict(steps=[("音频转文字", "逐字定位"), ("毫秒级切分", "按气口下刀"), ("成片", "字幕贴着人声")])),
    (43.260, 48.500, "marklist", dict(title="它用的是什么基础？",
                                      rows=[("字幕轨：错的那条", False), ("音频轨：错的那条", False)])),
    (48.500, 54.600, "marklist", dict(title="用错的基础剪正片",
                                      rows=[("正确的视频", True), ("剪完的结果", False)])),
    (54.600, 58.450, "patchstack", dict(title="你只改它那一处")),
    (58.450, 61.610, "patchstack", dict(title="结果呢？")),
    (61.610, 69.310, "grid",  dict(title="错误版本太多", bad_from=1)),
    (69.310, 80.250, "stopcheck", dict()),
    (80.250, 85.220, "rebuild", dict()),
    (85.220, 86.630, "q",     dict(big="因为", small="那为什么不继续改", red="什么呢")),
    (86.630, 95.500, "q",     dict(big="认错比", small="这种时候", red="撑面子更值")),
    (95.500, 104.000, "tokencost", dict(mode="money")),
    (104.000, 112.560, "tokencost", dict(mode="time")),
    (112.560, 114.250, "q",   dict(big="也有", small="当然，AI", red="不懂的时候")),
    (114.250, 120.650, "gauge", dict()),
    (120.650, 130.000, "prompt", dict(textline="以产业链路和基础为百分比", pct=None)),
    (130.000, 140.110, "prompt", dict(textline="结尾回复我：深度扫描百分比", pct=92)),
    (140.110, 144.380, "q",   dict(big="什么样", small="你用 AI 的时候", red="的问题")),
    (144.380, 148.100, "outro", dict()),
]

BOUNDS_FLASH = [s[0] for s in SEGS[1:]]

def route(d, t, img):
    for (t0, t1, name, kw) in SEGS:
        if t0 <= t < t1:
            lt = t - t0
            D = t1 - t0
            if name == "q":
                q(d, lt, D, kw["big"], kw["small"], kw.get("red"))
            elif name == "time":
                timebar(d, lt, D, kw["title"], kw["big"], kw["red"], kw["hours"])
            elif name == "grid":
                grid16(d, lt, D, kw["title"], kw.get("bad_from"))
            elif name == "tracks":
                tracks(d, lt, D, kw["title"], kw["marks"])
            elif name == "flow":
                flow(d, lt, D, kw["steps"])
            elif name == "marklist":
                marklist(d, lt, D, kw["title"], kw["rows"])
            elif name == "patchstack":
                patchstack(d, lt, D, kw["title"])
            elif name == "stopcheck":
                stopcheck(d, lt, D)
            elif name == "rebuild":
                rebuild(d, lt, D)
            elif name == "tokencost":
                tokencost(d, lt, D, kw["mode"])
            elif name == "gauge":
                gauge(d, lt, D)
            elif name == "prompt":
                promptbox(d, lt, D, kw["textline"], kw.get("pct"))
            elif name == "outro":
                outro(d, lt, D)
            return

def compose(t, person, gi):
    img = BG_FRAMES[gi].copy()
    d = ImageDraw.Draw(img)
    for (px_, py_, r_, spd, ph) in PARTS:
        y = (py_ - t * spd) % (H + 40) - 20
        al = 0.16 + 0.14 * math.sin(t * 1.6 + ph)
        d.ellipse([px_ - r_, y - r_, px_ + r_, y + r_],
                  fill=(150, 180, 225, int(255 * max(al, 0.03))))
    sy = int(((t % 5.0) / 5.0) * (H + 560)) - 560
    if -560 < sy < H:
        y0, y1 = max(sy, 0), min(sy + 560, H)
        region = img.crop((0, y0, W, y1)).convert("RGBA")
        region.alpha_composite(SCAN.crop((0, y0 - sy, W, y1 - sy)))
        img.paste(region.convert("RGB"), (0, y0))
    d = ImageDraw.Draw(img)

    route(d, t, img)
    d = ImageDraw.Draw(img)

    br = 1.0 + 0.008 * math.sin(t * 1.5)
    pw2, ph2 = int(PW * br), int(PH * br)
    pimg = person.resize((pw2, ph2), Image.BILINEAR)
    ox, oy = PX + (PW - pw2) // 2, PY + (PH - ph2) // 2
    img.paste(pimg, (ox, oy), mask_for(pw2, ph2))
    d.rounded_rectangle([ox, oy, ox + pw2 - 1, oy + ph2 - 1], radius=30,
                        outline=(255, 70, 70), width=3)
    d.rounded_rectangle([ox + PW - 96, oy + 14, ox + PW - 14, oy + 62], radius=10,
                        fill=(255, 59, 59, 235))
    dot = 0.5 + 0.5 * math.sin(t * 6)
    d.ellipse([ox + PW - 88, oy + 32, ox + PW - 76, oy + 44],
              fill=(255, 255, 255, int(150 + 105 * dot)))
    text(d, "直播中", ox + PW - 55, oy + 38, 26, (255, 255, 255))

    for b in BOUNDS_FLASH:
        dtt = abs(t - b)
        if dtt < 0.16:
            al = int(255 * 0.13 * (1 - dtt / 0.16))
            key = max(1, al // 6)
            mk = FLASH.get(key)
            if mk is None:
                mk = Image.new("L", (W, H), min(255, key * 6))
                FLASH[key] = mk
            img.paste(FLASH_RED, (0, 0), mk)
            d = ImageDraw.Draw(img)

    hud(d, t)
    draw_sub(d, t)
    return img

def main():
    out = sys.argv[1]
    t0 = float(sys.argv[2]) if len(sys.argv) > 2 else 0.0
    t1 = float(sys.argv[3]) if len(sys.argv) > 3 else DUR
    span = t1 - t0
    rd = subprocess.Popen([FF, "-v", "error", "-ss", f"{t0:.3f}", "-t", f"{span:.3f}", "-i", SRC,
                           "-vf", f"crop=760:1118:160:180,scale={PW}:{PH},fps={FPS}", "-f", "rawvideo",
                           "-pix_fmt", "rgb24", "-"], stdout=subprocess.PIPE)
    wr = subprocess.Popen([FF, "-v", "error", "-y", "-f", "rawvideo", "-vcodec", "rawvideo",
                           "-s", f"{W}x{H}", "-pix_fmt", "rgb24", "-r", str(FPS), "-i", "-",
                           "-i", SRC,
                           "-map", "0:v", "-map", "1:a",
                           "-af", f"atrim=start={t0:.3f}:end={t1:.3f},asetpts=PTS-STARTPTS,aresample=48000",
                           "-c:v", "libx264", "-preset", "medium", "-crf", "19",
                           "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k",
                           "-ar", "48000", "-ac", "2", "-movflags", "+faststart", out],
                          stdin=subprocess.PIPE, stdout=subprocess.DEVNULL, stderr=subprocess.PIPE)
    n = int(span * FPS)
    fsz = PW * PH * 3
    nb = len(BG_FRAMES)
    for i in range(n):
        buf = rd.stdout.read(fsz)
        if len(buf) < fsz:
            break
        person = Image.frombytes("RGB", (PW, PH), buf)
        frame = compose(t0 + i / FPS, person, (int(t0 * FPS) + i) % nb)
        wr.stdin.write(frame.tobytes())
        if i % 150 == 0:
            print(f"f{i}/{n}", flush=True)
    wr.stdin.close()
    err = wr.stderr.read().decode("utf-8", "ignore")
    rc = wr.wait(); rd.wait()
    if rc != 0:
        print("FAIL", err[-1200:]); sys.exit(1)
    print("OK", out, round(os.path.getsize(out) / 1048576, 2), "MB")

if __name__ == "__main__":
    main()
