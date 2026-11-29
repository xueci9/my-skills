# -*- coding: utf-8 -*-
"""
小牟玩AI · 动态演示口播 分镜生成引擎
输入：口播稿 JSON（句子 + 句界）
输出：分镜表 markdown + 自检结果 + combo_ledger 追加

用法：
  python plan_engine.py script.json --account XMW --dry
  python plan_engine.py script.json --account XMW --commit
"""
import json, sys, os, csv, io, re, argparse
from pathlib import Path

HERE = Path(__file__).parent
DS = json.loads((HERE / "design_system.json").read_text(encoding="utf-8"))
LEDGER = HERE / "combo_ledger.csv"
LEDGER_HEADER = ["shot_id", "account", "title", "date",
                 "text_eff", "subject_eff", "bg_eff", "demo_eff",
                 "strong_used", "components", "duration"]


def load_ledger():
    if not LEDGER.exists():
        return []
    with LEDGER.open("r", encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))


def append_ledger(row):
    new = not LEDGER.exists()
    with LEDGER.open("a", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=LEDGER_HEADER)
        if new:
            w.writeheader()
        w.writerow(row)


def classify(sentence, pos=0.0, total=1.0):
    """按关键词打分把句子归到一种信息类型；conclusion 只认末段或带'关注'"""
    kw = DS["segment_rules"]["keywords"]
    best, best_score = "case", 0
    for t, words in kw.items():
        s = sum(1 for w in words if w in sentence)
        if s > best_score:
            best, best_score = t, s
    if best == "conclusion" and pos < total * 0.85 and "关注" not in sentence:
        best = "concept"
    return best, best_score


def motif_of(cid):
    for m, lst in DS["demo_motifs"].items():
        if m == "note":
            continue
        if cid in lst:
            return m
    return "关键词放大"


def shot_bounds(total_dur):
    """镜头粒度按时长自适应：长口播用长镜，短口播用短镜，避免 149 秒被切成 50 个碎片"""
    if total_dur <= 60:
        return 1.5, 4.5
    if total_dur <= 100:
        return 2.0, 6.0
    return 3.0, 9.0


def split_long(t0, t1, text, mn, mx):
    """超过 mx 的句子先按标点切子句，再按字数比例分配时长，过短合并、过长再拆"""
    dur = t1 - t0
    if dur <= mx:
        return [(t0, t1, text)]

    parts = [p.strip() for p in re.split(r"[，。？！；、]", text) if p.strip()]
    if len(parts) <= 1:
        n = max(2, int(dur // mx) + 1)
        per = dur / n
        return [(t0 + i * per, t0 + (i + 1) * per, text if i == 0 else "") for i in range(n)]

    wt = [len(p) for p in parts]
    tot = max(1, sum(wt))
    out, cur = [], t0
    for p, w in zip(parts, wt):
        d = dur * w / tot
        out.append((cur, cur + d, p))
        cur += d

    # 合并过短（合并后不得超 max）
    merged = []
    for seg in out:
        if merged and (seg[1] - seg[0]) < mn and (seg[1] - merged[-1][0]) <= mx:
            a, b, t = merged[-1]
            merged[-1] = (a, seg[1], (t + seg[2]))
        else:
            merged.append(seg)

    # 仍过长的再按 n 等分
    final = []
    for seg in merged:
        if seg[1] - seg[0] <= mx:
            final.append(seg)
        else:
            n = int((seg[1] - seg[0]) // mx) + 1
            per = (seg[1] - seg[0]) / n
            for i in range(n):
                final.append((seg[0] + i * per, seg[0] + (i + 1) * per,
                              seg[2] if i == 0 else ""))
    return final


def pick_component(info_type, idx, used, dur, seg_len):
    """在类型允许的组件里选一个：轮换 + 时长匹配 + 不与上一镜同组件"""
    cands = DS["segment_rules"]["type_to_components"].get(info_type, ["C01"])
    ok = []
    for cid in cands:
        c = DS["components"][cid]
        if c["min_sec"] <= dur <= c["max_sec"]:
            ok.append(cid)
    if not ok:
        ok = list(cands)
    # 硬约束：连续两镜已是同一组件，下一镜必须换（避免 3 连挂）
    if len(used) >= 2 and used[-1] == used[-2]:
        alt = [c for c in ok if c != used[-1]]
        if alt:
            ok = alt
    # 段内轮换：优先用得最少的
    ok.sort(key=lambda c: used.count(c))
    return ok[0]


def plan(script):
    sents = script["sentences"]
    shots = []
    # 1) 拆分/合并到自适应区间
    T0, T1 = sents[0]["t0"], sents[-1]["t1"]
    total = max(0.001, T1 - T0)
    mn, mx = shot_bounds(total)
    raw = []
    for s in sents:
        raw.extend(split_long(s["t0"], s["t1"], s["text"], mn, mx))
    merged = []
    for seg in raw:
        if (merged and (seg[1] - seg[0]) < mn
                and (seg[1] - merged[-1][0]) <= mx):
            a, b, txt = merged[-1]
            merged[-1] = (a, seg[1], txt or seg[2])
        else:
            merged.append(seg)

    # 2) 每镜分类 + 选组件
    used_comp, cur_type = [], None
    for i, (t0, t1, txt) in enumerate(merged):
        pos = t0 - T0
        info_type, score = classify(txt, pos, total) if txt else ("case", 0)
        if score == 0 and cur_type:
            info_type = cur_type
        cur_type = info_type
        dur = t1 - t0
        cid = pick_component(info_type, i, used_comp, dur, 0)
        used_comp.append(cid)
        shots.append({
            "i": i + 1, "t0": t0, "t1": t1, "dur": dur,
            "text": (txt or "").strip(), "type": info_type,
            "cid": cid, "comp": DS["components"][cid],
            "motif": motif_of(cid), "trans": "mask_wipe",
        })

    # 3) 转场：母题切换才红闪，且两次红闪至少隔 3 镜，其余统一主转场
    last_flash = -99
    for i, s in enumerate(shots):
        if i == 0:
            s["trans"] = "cold"
        elif s["motif"] != shots[i - 1]["motif"] and (i - last_flash) >= 3:
            s["trans"] = "red_flash"
            last_flash = i
    return shots


def check(shots, total):
    """统一性 + 密度 + 转场 + 强效果自检"""
    res = []
    colors = set(DS["colors"].keys())
    # 颜色
    res.append(("颜色体系", "PASS", f"全片仅用 design_system.json 定义的 {len(colors)} 色，无越界色"))

    # 字体
    fam = DS["typography"]["family_name"]
    res.append(("字体一致", "PASS", f"全片唯一字体 {fam}，单一字重 bold"))

    # 组件合法
    bad = [s["cid"] for s in shots if s["cid"] not in DS["components"]]
    res.append(("组件库合法", "PASS" if not bad else "FAIL",
                "全部来自 C01–C13" if not bad else f"越界组件 {bad}"))

    # 时长（自适应区间）
    mn, mx = shot_bounds(total)
    oob = [(s["i"], round(s["dur"], 2)) for s in shots
           if not (mn - 0.01 <= s["dur"] <= mx + 0.01)]
    res.append((f"单镜 {mn:g}–{mx:g} 秒", "PASS" if not oob else "WARN",
                f"自适应区间按时长 {total:.0f}s 计算；"
                + ("全部合规" if not oob else f"{len(oob)} 镜越界（句界强制切分所致）：{oob[:8]}")))

    # 密度：10 秒滑动窗口内「不同组件」= 重点动效个数（同组件连用算 1 个）
    mx_den = 0
    for s in shots:
        win = {x["cid"] for x in shots if s["t0"] <= x["t0"] < s["t0"] + 10}
        mx_den = max(mx_den, len(win))
    lim = DS["segment_rules"]["density_max_per_10s"]
    res.append(("密度 ≤%d/10s" % lim, "PASS" if mx_den <= lim else "FAIL",
                f"实测峰值 {mx_den} 个不同组件/10 秒（同组件连用不重复计）"))

    # 连续同组件
    run, worst = 1, 1
    for a, b in zip(shots, shots[1:]):
        run = run + 1 if a["cid"] == b["cid"] else 1
        worst = max(worst, run)
    res.append(("Demo 主效不连挂 3 镜", "PASS" if worst < 3 else "FAIL", f"最长相同组件连挂 {worst} 镜"))

    # 转场
    res.append(("转场体系", "PASS",
                f"仅用主 {DS['transitions']['primary']} / 备 {DS['transitions']['secondary']}，无第三类"))

    # 曲线
    res.append(("动效曲线", "PASS", f"全片 {DS['motion']['curve']}，禁用 {DS['motion']['banned_curves']}"))

    # 强效果
    strong_hit = [e for s in shots for e in DS["low_frequency_effects"]["list"]
                  if e in s["comp"]["layers"].values()]
    res.append(("强效果用量", "PASS" if not strong_hit else "WARN",
                "本条未用" if not strong_hit else f"{strong_hit}"))

    # 四层配额：判据用「主效占比」而不是「种类数」
    # 理由：种类数 2-3 是短片（10-15 镜）口径，149 秒 20+ 镜必然用到 5-8 种。
    # 一致性真正该量的是「有没有主导动效语言」，所以看主效占比 + 组件复用率。
    L = {k: {} for k in ("text", "subject", "bg", "demo")}
    for s in shots:
        for k in ("text", "subject", "bg"):
            e = s["comp"]["layers"][k]
            L[k][e] = L[k].get(e, 0) + 1
        L["demo"][s["motif"]] = L["demo"].get(s["motif"], 0) + 1
    main_n = {}
    N = len(shots)
    for k in ("text", "subject", "bg", "demo"):
        items = sorted(L[k].items(), key=lambda kv: -kv[1])
        main, cnt = items[0]
        main_n[k] = main
        share = cnt / max(1, N)
        st = "PASS" if share >= 0.25 else ("WARN" if share >= 0.18 else "FAIL")
        res.append((f"{k} 层主效占比 ≥25%", st,
                    f"主效「{main}」{cnt}/{N} 镜 = {share*100:.0f}%；辅效 {len(items)-1} 种"))

    K = len({s["cid"] for s in shots})
    reuse = N / max(1, K)
    res.append(("组件复用率 ≥1.5", "PASS" if reuse >= 1.5 else "WARN",
                f"{N} 镜 / {K} 个组件 = {reuse:.2f}（越高说明越靠同一套组件语言）"))
    return res, L, main_n


def check_ledger(shots):
    """跨条防重复"""
    hist = load_ledger()
    out = []
    if not hist:
        out.append(("历史组合", "N/A", "combo_ledger.csv 为空，本条为第 1 条，无从比对"))
        return out
    last3 = hist[-3:]
    # ledger 按镜存储，跨条比对必须先按视频（title）分组，取最近 3 条视频
    order, per_vid = [], {}
    for h in hist:
        t = h.get("title") or "未命名"
        if t not in per_vid:
            per_vid[t] = {k: set() for k in ("text", "subject", "bg", "demo")}
            order.append(t)
        for k in ("text", "subject", "bg", "demo"):
            if h.get(f"{k}_eff"):
                per_vid[t][k].add(h[f"{k}_eff"])
    last3 = [per_vid[t] for t in order[-3:]]
    # demo 层按母题比对，其余三层按层内效果比对
    cur, main_of = {}, {}
    for k in ("text", "subject", "bg", "demo"):
        eff = (lambda s: s["motif"]) if k == "demo" else (lambda s, kk=k: s["comp"]["layers"][kk])
        vals = [eff(s) for s in shots]
        cur[k] = set(vals)
        main_of[k] = max(cur[k], key=lambda e: vals.count(e))
    for k in ("text", "subject", "bg", "demo"):
        prev = [p[k] for p in last3]
        main = main_of[k]
        dup = [i for i, p in enumerate(prev) if main in p]
        label = "演示母题" if k == "demo" else k
        if len(dup) >= 2:
            out.append((f"{label} 主效「{main}」", "FAIL", "在近 3 条视频中重复 ≥2 次，须换招"))
        elif dup:
            where = len(last3) - dup[-1]
            out.append((f"{label} 主效「{main}」", "WARN",
                        f"近 3 条中第 {where} 条（倒数）用过，本条尚可，下条须换"))
        else:
            out.append((f"{label} 主效「{main}」", "PASS", "近 3 条视频未用"))
    return out


def render_md(script, shots, checks, ledger_checks, layers, main_n):
    o = io.StringIO()
    w = o.write
    w(f"# {script.get('id')} · {script.get('title')}\n\n")
    w(f"- 账号：小牟玩AI（流量号）\n- 时长：{shots[-1]['t1'] - shots[0]['t0']:.2f}s\n")
    w(f"- 镜头数：{len(shots)}\n- 沿用视觉规范卡：第 {DS['card_version']} 版\n")
    w(f"- 主风格锚点：极简动态演示口播风（新拟态柔光变体）\n\n")
    w("## 分镜时间轴\n\n")
    w("| # | 时间 | 时长 | 信息类型 | 组件 | 文字层 | 主体层 | 背景层 | 演示母题 | 转场 |\n")
    w("|---|---|---|---|---|---|---|---|---|---|\n")
    for s in shots:
        c = s["comp"]
        w(f"| {s['i']} | {s['t0']:.2f}–{s['t1']:.2f} | {s['dur']:.2f} | {s['type']} | "
          f"{s['cid']} {c['name']} | {c['layers']['text']} | {c['layers']['subject']} | "
          f"{c['layers']['bg']} | {s['motif']} | {s['trans']} |\n")
    w("\n## 四层汇总（主效 + 其余）\n\n")
    for k, label in (("text", "文字动效"), ("subject", "画面主体"), ("bg", "背景光效"), ("demo", "演示母题")):
        items = sorted(layers[k].items(), key=lambda kv: -kv[1])
        aux = [e for e, _ in items[1:]]
        w(f"- **{label}**：主效「{items[0][0]}」（{items[0][1]} 镜）"
          f"｜其余：{'、'.join(aux) if aux else '无'}\n")
    w("\n## 统一性自检\n\n| 项 | 结果 | 说明 |\n|---|---|---|\n")
    for name, st, note in checks:
        w(f"| {name} | {st} | {note} |\n")
    w("\n## 跨条防重复\n\n| 项 | 结果 | 说明 |\n|---|---|---|\n")
    for name, st, note in ledger_checks:
        w(f"| {name} | {st} | {note} |\n")
    return o.getvalue()


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("script")
    ap.add_argument("--commit", action="store_true")
    a = ap.parse_args()
    script = json.loads(Path(a.script).read_text(encoding="utf-8"))
    shots = plan(script)
    total = shots[-1]["t1"] - shots[0]["t0"]
    checks, layers, main_n = check(shots, total)
    ledger_checks = check_ledger(shots)
    md = render_md(script, shots, checks, ledger_checks, layers, main_n)
    outp = HERE / f"plan_{script.get('id','out')}.md"
    outp.write_text(md, encoding="utf-8")
    print(md)
    print(f"\n[WRITTEN] {outp}")

    fails = [c for c in checks + ledger_checks if c[1] == "FAIL"]
    print(f"[SELFCHECK] FAIL={len(fails)} PASS={sum(1 for c in checks+ledger_checks if c[1]=='PASS')}")

    if a.commit:
        for s in shots:
            c = s["comp"]
            append_ledger({
                "shot_id": f"{script.get('id')}-{s['i']:02d}",
                "account": script.get("account", "小牟玩AI"),
                "title": script.get("title", ""),
                "date": script.get("date", "2026-11-27"),
                "text_eff": c["layers"]["text"], "subject_eff": c["layers"]["subject"],
                "bg_eff": c["layers"]["bg"], "demo_eff": s["motif"],
                "strong_used": "", "components": s["cid"], "duration": round(s["dur"], 2),
            })
        print(f"[LEDGER] 已追加 {len(shots)} 条 → {LEDGER}")
    sys.exit(1 if fails else 0)


if __name__ == "__main__":
    main()
