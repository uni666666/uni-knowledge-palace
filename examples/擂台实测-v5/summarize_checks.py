"""把一次测试集检查的结果汇总成一个 JSON。用法：python summarize_checks.py <runs目录> <输出.json>"""
import json, glob, os, sys
rows = []
for f in sorted(glob.glob(os.path.join(sys.argv[1], "*", "run*", "check.json"))):
    r = json.load(open(f, encoding="utf-8"))
    rows.append({"case": r["case"], "run": r["run"], "pass": r["pass"], "banned_hits": r["banned_hits"],
                 "first_round_chars": r["first_round_chars"], "judge_tokens": r["judge_tokens"],
                 "fails": [{"item": v["item"], "reason": v["reason"]} for v in r["judge"] if v.get("verdict") == "fail"]})
cases = sorted({r["case"] for r in rows})
by_case = {c: all(r["pass"] for r in rows if r["case"] == c) for c in cases}
out = {"runs_pass": f"{sum(r['pass'] for r in rows)}/{len(rows)}", "cases_pass_both_runs": f"{sum(by_case.values())}/{len(cases)}",
       "by_case": by_case, "rows": rows}
json.dump(out, open(sys.argv[2], "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print(out["runs_pass"], out["cases_pass_both_runs"])
