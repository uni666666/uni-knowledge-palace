"""敏感性检验：严格模拟用户（更像真正的外行）。
原人设规定「被问到相关问题才说」，但第一版模拟用户常常没被问就主动说出全部隐藏需求。
这里把规则写死：只答被问到的；没问到的不主动提，唯一例外是 AI 方案里明确写了和自己需求直接冲突的东西。
A2s / Es / Fs 三组复用第一版的「AI 第一轮」（A 的回复、E/F 的反问），只换模拟用户，再定稿/执行。用法：python run_strict.py runs"""
import os, sys
OLD = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "实验-2026-12-18-合体")
sys.path.insert(0, OLD)
out = sys.argv[1]
sys.argv = [sys.argv[0], out]
import run as R
import run_lite as L
from concurrent.futures import ThreadPoolExecutor

HERE = os.path.dirname(os.path.abspath(__file__))
TASKS = ["1-花店海报", "2-寿宴短片", "3-出租屋卧室", "4-投票网页"]
SYS = "你是一个乐于助人的助手。这是普通聊天窗口：你没有任何工具，不能读写文件、运行命令或联网，直接用文字回答。"
STRICT = ("你在扮演一个外行普通用户，正在用语音回答 AI 助手。严格遵守：\n"
          "1. AI 明确问到的问题，按人设回答；人设里没有的，答「都行」或「你看着办」，不要编。\n"
          "2. AI 没问到的事，不要主动提——外行根本想不到要说这些。\n"
          "3. 唯一例外：AI 给出的方案里明确写了一个和你心里想要的直接冲突的东西（例如方案写了用电脑软件，而你只会用手机），可以指出这一处。\n"
          "4. 口语化、简短。只输出你的回答。\n\n")


def strict_user(persona, ai_msg, log):
    return R.call(STRICT + persona, "AI 助手对你说：\n\n" + ai_msg, log)


def lite_strict(voice, persona, src, d, draft=None):
    u1 = voice if not draft else voice + "\n\n（我之前用别的工具整理过一版提示词草稿，供你参考：）\n" + draft
    s1 = open(f"{src}/1-ask.md", encoding="utf-8").read()  # 复用第一版的反问
    a1 = strict_user(persona, s1, f"{d}/2-user")
    tr = f"【用户语音】\n{u1}\n\n【助手】\n{s1}\n\n【用户回答】\n{a1}\n\n【用户】够了，定稿。"
    s3 = R.call(L.LITE + R.HARNESS + "\n（测试要求：把最终提示词放在 <final_prompt></final_prompt> 标签里，代替代码块。）", tr, f"{d}/3-final")
    return R.final_prompt(s3)


def job(task, run):
    voice = open(os.path.join(HERE, "tasks", task, "语音.txt"), encoding="utf-8").read().strip()
    persona = open(os.path.join(HERE, "tasks", task, "人设.md"), encoding="utf-8").read()
    base = f"{out}/{task}/run{run}"
    for c in ("A2s", "Es", "Fs"):
        os.makedirs(f"{base}/{c}", exist_ok=True)
    first = open(f"{base}/A/9-exec.md", encoding="utf-8").read()
    a1 = strict_user(persona, first, f"{base}/A2s/2-user")
    tr = f"【我】\n{voice}\n\n【你】\n{first}\n\n【我】\n{a1}\n\n（请根据以上对话，直接给我最终成品。）"
    open(f"{base}/A2s/final_prompt.md", "w", encoding="utf-8").write(tr)
    R.call(SYS, tr, f"{base}/A2s/9-exec")
    pe = lite_strict(voice, persona, f"{base}/E", f"{base}/Es")
    open(f"{base}/Es/final_prompt.md", "w", encoding="utf-8").write(pe); R.call(SYS, pe, f"{base}/Es/9-exec")
    pb = open(f"{base}/B/final_prompt.md", encoding="utf-8").read()
    pf = lite_strict(voice, persona, f"{base}/F", f"{base}/Fs", draft=pb)
    open(f"{base}/Fs/final_prompt.md", "w", encoding="utf-8").write(pf); R.call(SYS, pf, f"{base}/Fs/9-exec")
    return base


if __name__ == "__main__":
    jobs = [(t, r) for t in TASKS for r in (1, 2)]
    with ThreadPoolExecutor(8) as ex:
        for b in ex.map(lambda x: job(*x), jobs):
            print("done", b, flush=True)
