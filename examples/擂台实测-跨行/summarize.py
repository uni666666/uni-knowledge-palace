"""汇总两轮盲评。用法：python summarize.py"""
import json, collections
def load(sc, mp, tk):
    s = json.load(open(sc)); m = json.load(open(mp, encoding='utf-8')); t = json.load(open(tk, encoding='utf-8'))
    tkd = {(x['task'], x['run'], x['group']): x for x in t}
    G = collections.defaultdict(list)
    for x in s:
        mm = m[x['id']]; x.update(mm); x['tokens'] = tkd[(mm['task'], mm['run'], mm['group'])]['real_tokens']
        x['chars'] = tkd[(mm['task'], mm['run'], mm['group'])]['output_chars']; G[mm['group']].append(x)
    return G
out = {}
for name, sc, mp, tk in [("第1轮-宽松用户", "盲评结果/第1轮-宽松用户/scores.json", "盲评编号对照-评完再看.json", "token统计.json"),
                         ("第2轮-严格用户", "盲评结果/第2轮-严格用户/scores.json", "盲评编号对照-评完再看-严格用户.json", "token统计-严格用户.json")]:
    G = load(sc, mp, tk); out[name] = {}
    print("##", name)
    print("组 总分/26 百分 隐藏/4 任务对表/8 土豆姐八项/16 新手/2 token 字数 | 各任务")
    for g, v in G.items():
        n = len(v); avg = lambda f: round(sum(f(x) for x in v) / n, 2)
        row = {"total": avg(lambda x: x['total']), "pct": round(avg(lambda x: x['total']) / 26 * 100, 1), "hidden": avg(lambda x: x['hidden']),
               "task8": avg(lambda x: sum(x['task_scores'])), "p16": avg(lambda x: sum(x['p_scores'])), "newbie": avg(lambda x: x['newbie']),
               "tokens": round(avg(lambda x: x['tokens'])), "chars": round(avg(lambda x: x['chars'])),
               "per_task": {t: [x['total'] for x in sorted(v, key=lambda y: y['run']) if x['task'] == t] for t in sorted({x['task'] for x in v})},
               "p_each": [round(sum(x['p_scores'][i] for x in v) / n, 2) for i in range(8)]}
        out[name][g] = row
        print(g, row["total"], row["pct"], row["hidden"], row["task8"], row["p16"], row["newbie"], row["tokens"], row["chars"], "|", list(row["per_task"].values()))
    print()
json.dump(out, open("汇总.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
