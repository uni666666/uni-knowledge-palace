"""打包盲评材料（ASCII 路径，Codex 在本机处理中文路径会失败）+ 统计 token。
用法：python pack_cross.py runs C:/Users/47441/AppData/Local/Temp/expjudge2"""
import json, os, random, sys, glob, shutil

RUNS, JUDGE = sys.argv[1], sys.argv[2]
GROUPS = sys.argv[3].split(",") if len(sys.argv) > 3 else ["A", "A2", "B", "E", "F"]
TAG = sys.argv[4] if len(sys.argv) > 4 else ""
HERE = os.path.dirname(os.path.abspath(__file__))
TASKS = {"1-花店海报": "task1", "2-寿宴短片": "task2", "3-出租屋卧室": "task3", "4-投票网页": "task4"}
random.seed(20261219 + len(TAG))
items, stats = [], []
for task in TASKS:
    for run in sorted(os.listdir(os.path.join(RUNS, task))):
        for c in GROUPS:
            d = os.path.join(RUNS, task, run, c)
            out = open(os.path.join(d, "9-exec.md"), encoding="utf-8").read()
            fp = open(os.path.join(d, "final_prompt.md"), encoding="utf-8").read()
            tin = tout = cost = 0
            files = glob.glob(os.path.join(d, "*.json"))
            if c in ("A2", "A2s"):  # A2 的第一轮就是 A 那次回复，token 一起算
                files += glob.glob(os.path.join(RUNS, task, run, "A", "*.json"))
            for f in files:
                if "user" in os.path.basename(f):  # 模拟用户不算
                    continue
                r = json.load(open(f, encoding="utf-8"))
                u = r.get("usage", {})
                tin += u.get("input_tokens", 0) + u.get("cache_creation_input_tokens", 0) + u.get("cache_read_input_tokens", 0)
                tout += u.get("output_tokens", 0); cost += r.get("cost", 0) or 0
            items.append((task, run, c, out))
            stats.append({"task": task, "run": run, "group": c, "prompt_chars": len(fp), "output_chars": len(out),
                          "real_tokens": tin + tout, "in_tokens": tin, "out_tokens": tout, "cost_usd": round(cost, 4)})
random.shuffle(items)
if os.path.exists(JUDGE):
    shutil.rmtree(JUDGE)
mapping = {}
for k, (task, run, c, out) in enumerate(items, 1):
    tid = f"{k:02d}"
    mapping[tid] = {"task": task, "run": run, "group": c}
    td = os.path.join(JUDGE, TASKS[task])
    os.makedirs(td, exist_ok=True)
    open(os.path.join(td, f"out-{tid}.md"), "w", encoding="utf-8").write(out)
for task, t in TASKS.items():
    for f, g in (("评分表.md", "rubric.md"), ("人设.md", "persona.md"), ("语音.txt", "voice.txt")):
        shutil.copy(os.path.join(HERE, "tasks", task, f), os.path.join(JUDGE, t, g))
shutil.copy(os.path.join(HERE, "通用评分标准.md"), os.path.join(JUDGE, "general_rubric.md"))
json.dump(mapping, open(os.path.join(HERE, f"盲评编号对照-评完再看{TAG}.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
json.dump(stats, open(os.path.join(HERE, f"token统计{TAG}.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print(len(items), "items packed")
