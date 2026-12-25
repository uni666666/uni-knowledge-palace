"""迷你擂台盲评：v4.2 一键版 vs v5 一键版，4 个跨行任务、严格用户、各 2 次，共 16 份成品。
打乱编号后按任务分 4 批交给 Codex，用擂台 v2 的 26 分标准（通用评分标准.md + 各任务评分表）打分。
token 只算执行方（贴一键版、反问器各轮、新窗口执行），不算模拟用户，和擂台 v2 一样。
用法：python arena_judge.py runs-v4.2 runs-v5.0 [标签]"""
import json, os, random, re, sys, glob, statistics
import run_v5 as R

A, B = sys.argv[1], sys.argv[2]
TAG = sys.argv[3] if len(sys.argv) > 3 else ""
TASKS = ["cross-1-花店海报", "cross-2-寿宴短片", "cross-3-出租屋卧室", "cross-4-投票网页"]
GEN = open(os.path.join(R.ROOT, "examples", "擂台实测-跨行", "通用评分标准.md"), encoding="utf-8").read()


def tokens(d):
    tin = tout = 0; cost = 0.0
    for f in glob.glob(os.path.join(d, "*.json")):
        b = os.path.basename(f)
        if "user" in b or "作废" in b or b in ("transcript.json", "check.json"):
            continue
        r = json.load(open(f, encoding="utf-8")); u = r.get("usage", {})
        tin += u.get("input_tokens", 0) + u.get("cache_creation_input_tokens", 0) + u.get("cache_read_input_tokens", 0)
        tout += u.get("output_tokens", 0); cost += r.get("cost", 0) or 0
    return tin + tout, round(cost, 4)


random.seed(20261225 + len(TAG))
items = []
for label, root in (("v4.2", A), ("v5", B)):
    for t in TASKS:
        for k in (1, 2):
            d = os.path.join(root, t, f"run{k}")
            tok, cost = tokens(d)
            items.append({"version": label, "task": t, "run": k, "dir": d, "tokens": tok, "cost_usd": cost,
                          "executed": os.path.exists(os.path.join(d, "final_prompt.md")),
                          "product": open(os.path.join(d, "product.md"), encoding="utf-8").read()})
random.shuffle(items)
for i, it in enumerate(items, 1):
    it["id"] = f"{i:02d}"

judge_tokens = 0
scores = {}
for t in TASKS:
    src = os.path.join(R.TASKDIR, t.replace("cross-", ""))
    rub = open(os.path.join(src, "评分表.md"), encoding="utf-8").read()
    per = open(os.path.join(src, "人设.md"), encoding="utf-8").read()
    voice = open(os.path.join(src, "语音.txt"), encoding="utf-8").read()
    group = [it for it in items if it["task"] == t]
    prompt = ("你是盲评评委。下面是同一个任务的 4 份成品（来源已隐去、顺序已打乱），请按评分标准逐份打分。"
              "只看成品里实际写了什么；成品很长时看完整体再判。\n\n"
              f"【通用评分标准】\n{GEN}\n\n【本任务评分表（任务对表 8 条）】\n{rub}\n\n【用户人设（含隐藏需求）】\n{per}\n\n【用户原话】\n{voice}\n\n"
              + "\n\n".join(f"===== 成品 {it['id']} =====\n{it['product'][:15000]}" for it in group)
              + "\n\n只输出 JSON：{\"scores\":[{\"id\":\"编号\",\"task_scores\":[8 个 0/0.5/1],\"p_scores\":[8 个 0/1/2],"
                "\"newbie\":0-2,\"note\":\"两句英文或中文说明\"}]}")
    js, tk = R.codex(prompt, f"arena{TAG}{t[6]}")
    judge_tokens += tk
    for s in (js or {}).get("scores", []):
        scores[s["id"]] = s

rows = []
for it in items:
    s = scores.get(it["id"])
    if not s:
        print("missing score", it["id"]); continue
    ts, ps = s["task_scores"], s["p_scores"]
    rows.append({k: it[k] for k in ("id", "version", "task", "run", "tokens", "cost_usd", "executed")} |
                {"task_scores": ts, "p_scores": ps, "newbie": s["newbie"], "hidden": sum(ts[4:8]),
                 "total": sum(ts) + sum(ps) + s["newbie"], "note": s.get("note", "")})
summary = {}
for v in ("v4.2", "v5"):
    g = [r for r in rows if r["version"] == v]
    if not g:
        continue
    avg = lambda f: round(sum(f(r) for r in g) / len(g), 2)
    summary[v] = {"n": len(g), "total": avg(lambda r: r["total"]), "pct": round(avg(lambda r: r["total"]) / 26 * 100, 1),
                  "hidden": avg(lambda r: r["hidden"]), "task8": avg(lambda r: sum(r["task_scores"])),
                  "p16": avg(lambda r: sum(r["p_scores"])), "newbie": avg(lambda r: r["newbie"]),
                  "tokens_median": int(statistics.median(r["tokens"] for r in g)),
                  "per_task": {t: [r["total"] for r in sorted(g, key=lambda x: x["run"]) if r["task"] == t] for t in TASKS}}
out = {"summary": summary, "judge_tokens": judge_tokens, "rows": sorted(rows, key=lambda r: r["id"])}
json.dump(out, open(os.path.join(R.HERE, f"迷你擂台结果{TAG}.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print(json.dumps(summary, ensure_ascii=False, indent=1), "judge_tokens", judge_tokens)
