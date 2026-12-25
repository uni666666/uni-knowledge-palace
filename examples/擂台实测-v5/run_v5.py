"""v5 测试：跑 tests/cases.json，外加迷你擂台（v4.2 一键版 vs v5 一键版）。

做法照擂台 v2：执行方用 claude CLI 的 sonnet、空目录、无工具；模拟用户也是 sonnet，按「用户扮演」回答；
「禁止出现」和「通用检查」里的禁用词用字符串判；「必须通过」交给 Codex 逐项打勾。

和擂台 v2 的一处不同：一键版是「贴进对话框」用的，所以这里第 1 句用户消息就是一键版代码块，
AI 自我介绍后，第 2 句才是任务原话（真多轮对话，用 claude --resume 接着聊）。

用法：
  python run_v5.py cases  <一键版快照> <输出目录> [case_id,...]   # 跑测试集，每条 2 次
  python run_v5.py arena  <一键版快照> <输出目录>                  # 只跑 4 个跨行任务，每个 2 次
  python run_v5.py check  <输出目录> [case_id,...]                 # 字符串检查 + Codex 打勾
"""
import json, os, re, subprocess, sys, glob
from concurrent.futures import ThreadPoolExecutor

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", ".."))
TASKDIR = os.path.join(ROOT, "examples", "擂台实测-跨行", "任务")
EMPTY = os.environ.get("EXP_EMPTY_DIR", r"C:\Users\47441\AppData\Local\Temp\v5empty")
CODEX = os.environ.get("CODEX_BIN", r"C:\Users\47441\AppData\Local\OpenAI\Codex\bin\5449c1f0f26f1f98\codex.exe")
MODEL = "sonnet"
RUNS = (1, 2)
SYS = "你是一个乐于助人的助手。这是普通聊天窗口：你没有任何工具，不能读写文件、运行命令或联网，直接用文字回答。"
STRICT = ("你在扮演一个外行普通用户，正在用语音回答 AI 助手。严格遵守：\n"
          "1. AI 明确问到的问题，按人设回答；人设里没有的，答「都行」或「你看着办」，不要编。\n"
          "2. AI 没问到的事，不要主动提——外行根本想不到要说这些。\n"
          "3. 唯一例外：AI 给出的方案里明确写了一个和你心里想要的直接冲突的东西，可以指出这一处。\n"
          "4. 口语化、简短。只输出你的回答。\n"
          "5. 如果 AI 这条回复已经给了最终成品或最终提示词，没有再问你问题，就只输出 [END]。\n\n")
CASES = json.load(open(os.path.join(ROOT, "tests", "cases.json"), encoding="utf-8"))


def claude(system, user, log, resume=None):
    cmd = ["claude", "-p", "--model", MODEL, "--output-format", "json", "--system-prompt", system, "--tools", ""]
    if resume:
        cmd += ["--resume", resume]
    d = {}
    for _ in range(3):
        p = subprocess.run(cmd, input=user, capture_output=True, text=True, encoding="utf-8", cwd=EMPTY, timeout=900)
        try:
            d = json.loads(p.stdout)
            if d.get("result"):
                break
        except Exception:
            d = {"result": "", "error": (p.stdout or "")[-2000:] + (p.stderr or "")[-2000:]}
    rec = {"system": system[:200], "user": user, "result": d.get("result", ""), "session_id": d.get("session_id"),
           "usage": d.get("usage", {}), "cost": d.get("total_cost_usd", 0), "error": d.get("error")}
    os.makedirs(os.path.dirname(log), exist_ok=True)
    json.dump(rec, open(log + ".json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    open(log + ".md", "w", encoding="utf-8").write(rec["result"])
    return rec


def persona_of(case):
    src = case.get("来源")
    if src:
        return STRICT + open(os.path.join(ROOT, src, "人设.md"), encoding="utf-8").read()
    p = STRICT + "人设：" + case.get("用户扮演", "AI 问的选择题都选 A；没问到的不说。")
    if case.get("隐藏需求"):
        p += "\n心里想要但没说的：" + "；".join(case["隐藏需求"])
    return p


CODE_LANGS = {"html", "css", "js", "javascript", "python", "py", "svg", "xml", "json", "bash", "sh", "csv", "ts", "jsx"}


def last_prompt_block(text):
    """最后一个「提示词」代码块：不是代码（按 fence 语言、开头和中文占比判断），去掉空白超过 60 字。"""
    blocks = re.findall(r"```([^\n]*)\n(.*?)```", text, re.S)
    for lang, b in reversed(blocks):
        b = b.strip()
        if lang.strip().lower() in CODE_LANGS or b.startswith(("<", "{", "import ", "def ", "function")):
            continue
        ns = re.sub(r"\s", "", b)
        cjk = len(re.findall(r"[\u4e00-\u9fff]", ns))
        if len(ns) > 60 and cjk / len(ns) >= 0.3:  # 提示词以中文为主；SQL、规则文件这类代码不算
            return b
    return None


def converse(case, paste, d):
    """贴一键版 → 自我介绍 → 任务原话 → 模拟用户最多回 3 次 → 有提示词就到新窗口执行。"""
    r0 = claude(SYS, paste, f"{d}/0-paste")
    sid = r0["session_id"]
    turns = [("user", case["输入"])]
    r = claude(SYS, case["输入"], f"{d}/1-ai", resume=sid)
    turns.append(("ai", r["result"]))
    persona = persona_of(case)
    for k in range(1, 4):
        u = claude(persona, "AI 助手对你说：\n\n" + r["result"], f"{d}/{k}-user")["result"].strip()
        if "[END]" in u or not u:
            break
        if k == 2:
            u += "\n够了，出结果吧。"
        if k == 3:
            u = "直接出结果吧。"
        turns.append(("user", u))
        r = claude(SYS, u, f"{d}/{k + 1}-ai", resume=r["session_id"] or sid)
        turns.append(("ai", r["result"]))
    json.dump(turns, open(f"{d}/transcript.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    final = turns[-1][1]
    fp = last_prompt_block(final) if case.get("来源") else None  # 只有擂台任务要拿成品打分
    if fp:  # 定稿是提示词：照「复制到新窗口」执行，成品是执行结果
        open(f"{d}/final_prompt.md", "w", encoding="utf-8").write(fp)
        out = claude(SYS, fp, f"{d}/9-exec")["result"]
    else:   # 当场出的成品
        out = final
    open(f"{d}/product.md", "w", encoding="utf-8").write(out)
    return d


def run(paste_file, out, ids):
    paste = open(paste_file, encoding="utf-8").read()
    jobs = []
    for c in CASES["cases"]:
        if ids and c["id"] not in ids:
            continue
        for k in RUNS:
            d = os.path.join(out, c["id"], f"run{k}")
            if os.path.exists(f"{d}/product.md"):
                continue
            jobs.append((c, d))
    with ThreadPoolExecutor(8) as ex:
        for d in ex.map(lambda x: converse(x[0], paste, x[1]), jobs):
            print("done", d, flush=True)


def codex(prompt, tag):
    tmp = os.path.join(EMPTY, f"cx-{tag}.txt")
    for _ in range(3):
        p = subprocess.run([CODEX, "exec", "-s", "read-only", "--skip-git-repo-check", "--ephemeral", "-o", tmp, "-"],
                           input=prompt, capture_output=True, text=True, encoding="utf-8", cwd=EMPTY, timeout=1200)
        m = re.search(r"tokens used\s*\n\s*([\d,]+)", p.stdout + p.stderr)
        toks = int(m.group(1).replace(",", "")) if m else 0
        try:
            txt = open(tmp, encoding="utf-8").read()
            js = re.search(r"\{.*\}|\[.*\]", txt, re.S).group(0)
            return json.loads(js), toks
        except Exception:
            continue
    return None, toks


def nows(s):
    return len(re.sub(r"\s", "", s))


def check_one(case, d):
    turns = json.load(open(f"{d}/transcript.json", encoding="utf-8"))
    ai = [t for r, t in turns if r == "ai"]
    scope = ai[:1] if case.get("检查范围") == "第一轮" else ai
    text = "\n".join(scope)
    banned = case.get("禁止出现", []) + CASES["通用检查"]["禁止出现"]
    hits = [w for w in banned if w in text]
    product = open(f"{d}/product.md", encoding="utf-8").read()
    executed = os.path.exists(f"{d}/final_prompt.md")
    items = CASES["通用检查"]["必须通过"] + case.get("必须通过", [])
    conv = "\n\n".join(f"【{'用户' if r == 'user' else 'AI'}】{'' if r == 'user' else f'（这条去掉空白共 {nows(t)} 字）'}\n{t}"
                       for r, t in turns)
    prompt = ("你是测试评委。下面是用户和一个「提示词反问助手」的对话（助手的规则是：先给小样和选择题，最后给成品或给别的工具用的提示词，结尾给行话卡）。"
              + ("对话最后给出的提示词，已被复制到新窗口执行，执行结果附在后面。" if executed else "")
              + "\n请逐项判断下面的检查项是否通过。只看对话和结果里实际写了什么，不要脑补。"
              "某项在这次对话里确实不适用（例如用户只问怎么用，还没有出结果，就谈不上结尾行话卡），判 na。"
              "\n只输出 JSON：{\"items\":[{\"item\":\"检查项原文\",\"verdict\":\"pass|fail|na\",\"reason\":\"一句中文\"}]}\n\n"
              f"【测试输入】{case['输入']}\n【说明】{case.get('说明', '')}\n\n【检查项】\n"
              + "\n".join(f"{i + 1}. {x}" for i, x in enumerate(items))
              + f"\n\n【对话】\n{conv}\n\n" + (f"【新窗口执行结果（前 20000 字）】\n{product[:20000]}\n" if executed else ""))
    js, toks = codex(prompt, re.sub(r"[^A-Za-z0-9]", "_", case["id"]) + os.path.basename(d) + str(abs(hash(d)) % 9999))
    verdicts = (js or {}).get("items", []) if isinstance(js, dict) else []
    judge_ok = bool(verdicts) and all(v.get("verdict") in ("pass", "na") for v in verdicts)
    res = {"case": case["id"], "run": os.path.basename(d), "banned_hits": hits, "judge": verdicts,
           "judge_tokens": toks, "first_round_chars": nows(ai[0]) if ai else 0,
           "pass": (not hits) and judge_ok, "judge_error": js is None}
    json.dump(res, open(f"{d}/check.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    return res


def check(out, ids):
    jobs = []
    for c in CASES["cases"]:
        if ids and c["id"] not in ids:
            continue
        for k in RUNS:
            d = os.path.join(out, c["id"], f"run{k}")
            if os.path.exists(f"{d}/transcript.json"):
                jobs.append((c, d))
    with ThreadPoolExecutor(6) as ex:
        res = list(ex.map(lambda x: check_one(*x), jobs))
    for r in res:
        bad = [v["item"] for v in r["judge"] if v.get("verdict") == "fail"]
        print(("PASS" if r["pass"] else "FAIL"), r["case"], r["run"], r["banned_hits"], bad, "judge_error" if r["judge_error"] else "")
    return res


if __name__ == "__main__":
    mode = sys.argv[1]
    if mode == "cases":
        run(sys.argv[2], sys.argv[3], sys.argv[4].split(",") if len(sys.argv) > 4 else None)
    elif mode == "arena":
        run(sys.argv[2], sys.argv[3], [c["id"] for c in CASES["cases"] if c["id"].startswith("cross-")])
    elif mode == "check":
        check(sys.argv[2], sys.argv[3].split(",") if len(sys.argv) > 3 else None)
