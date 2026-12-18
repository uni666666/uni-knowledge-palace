"""打包盲评材料 + 统计 token。用法：python pack.py <runs目录> <盲评目录>"""
import json, os, random, sys, glob, shutil

RUNS, JUDGE = sys.argv[1], sys.argv[2]
HERE = os.path.dirname(os.path.abspath(__file__))
random.seed(20261218)
items, stats = [], []
for task in sorted(os.listdir(RUNS)):
    for run in sorted(os.listdir(os.path.join(RUNS, task))):
        for c in "ABCD":
            d = os.path.join(RUNS, task, run, c)
            out = open(os.path.join(d, "9-exec.md"), encoding="utf-8").read()
            fp = open(os.path.join(d, "final_prompt.md"), encoding="utf-8").read()
            tin = tout = cost = 0
            exec_in = exec_out = 0
            for f in glob.glob(os.path.join(d, "*.json")):
                r = json.load(open(f, encoding="utf-8"))
                u = r.get("usage", {})
                i = u.get("input_tokens", 0) + u.get("cache_creation_input_tokens", 0) + u.get("cache_read_input_tokens", 0)
                o = u.get("output_tokens", 0)
                tin += i; tout += o; cost += r.get("cost", 0) or 0
                if f.endswith("9-exec.json"):
                    exec_in, exec_out = i, o
            items.append((task, run, c, out))
            stats.append({"task": task, "run": run, "group": c, "prompt_chars": len(fp), "output_chars": len(out),
                          "pipeline_in_tokens": tin, "pipeline_out_tokens": tout, "exec_in_tokens": exec_in,
                          "exec_out_tokens": exec_out, "cost_usd": round(cost, 4)})
random.shuffle(items)
os.makedirs(JUDGE, exist_ok=True)
mapping = {}
for k, (task, run, c, out) in enumerate(items, 1):
    tid = f"{k:02d}"
    mapping[tid] = {"task": task, "run": run, "group": c}
    td = os.path.join(JUDGE, task)
    os.makedirs(td, exist_ok=True)
    open(os.path.join(td, f"成品-{tid}.md"), "w", encoding="utf-8").write(out)
for task in os.listdir(os.path.join(HERE, "tasks")):
    for f in ("评分表.md", "人设.md", "语音.txt"):
        shutil.copy(os.path.join(HERE, "tasks", task, f), os.path.join(JUDGE, task, f))
json.dump(mapping, open(os.path.join(HERE, "盲评编号对照-评完再看.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
json.dump(stats, open(os.path.join(HERE, "token统计.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print(len(items), "items packed")
