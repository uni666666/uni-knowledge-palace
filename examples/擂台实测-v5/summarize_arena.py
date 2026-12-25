"""汇总迷你擂台两轮盲评，token 重新统计：不算模拟用户、不算「贴一键版」那一次（有几次贴入调用出现与对话无关的 4-5 万缓存 token，见 README 局限）、不算作废文件。
用法：python summarize_arena.py"""
import json, glob, os, statistics
def tk(f):
    u = json.load(open(f, encoding="utf-8")).get("usage", {})
    return u.get("input_tokens", 0) + u.get("cache_creation_input_tokens", 0) + u.get("cache_read_input_tokens", 0) + u.get("output_tokens", 0)
def conv_tokens(d, paste=False):
    fs = [f for f in glob.glob(os.path.join(d, "*.json")) if "user" not in os.path.basename(f) and "作废" not in f
          and os.path.basename(f) not in ("transcript.json", "check.json") and (paste or not f.endswith("0-paste.json"))]
    return sum(tk(f) for f in fs)
ROOTS = {"v4.2": "runs-v4.2", "第1轮v5": "runs-v5.0", "第2轮v5": "runs-v5.0.2"}
out = {}
for name, f, v5root in (("第1轮（v4.2 vs v5.0）", "迷你擂台结果-第1轮.json", "runs-v5.0"), ("第2轮（v4.2 vs v5.0.2）", "迷你擂台结果-第2轮.json", "runs-v5.0.2")):
    d = json.load(open(f, encoding="utf-8")); out[name] = {}
    for v, root in (("v4.2", "runs-v4.2"), ("v5", v5root)):
        s = d["summary"][v]
        toks = [conv_tokens(os.path.join(root, t, f"run{k}")) for t in s["per_task"] for k in (1, 2)]
        tp = [conv_tokens(os.path.join(root, t, f"run{k}"), paste=True) for t in s["per_task"] for k in (1, 2)]
        out[name][v] = {k: s[k] for k in ("total", "pct", "hidden", "task8", "p16", "newbie", "per_task")} | {
            "tokens_median_不含贴入": int(statistics.median(toks)), "tokens_median_含贴入": int(statistics.median(tp))}
        print(name, v, out[name][v]["total"], out[name][v]["pct"], out[name][v]["hidden"], out[name][v]["newbie"], out[name][v]["tokens_median_不含贴入"], out[name][v]["tokens_median_含贴入"], out[name][v]["per_task"])
json.dump(out, open("迷你擂台汇总.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
