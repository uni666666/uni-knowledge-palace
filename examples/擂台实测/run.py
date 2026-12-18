"""实验运行脚本：A 原话 / B pstack / C 合体 / D 反问器。用法：python run.py <输出目录>"""
import json, os, re, subprocess, sys, random
from concurrent.futures import ThreadPoolExecutor

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = sys.argv[1]
EMPTY = os.environ.get("EXP_EMPTY_DIR")  # 空目录，避免加载任何项目设置
MODEL = "sonnet"


def body(path):
    s = open(path, encoding="utf-8").read()
    if s.startswith("---"):
        s = s.split("---", 2)[2]
    return s.strip()


REFRAME = body(os.path.join(HERE, "pstack", "reframe.md"))
SHARPEN = body(os.path.join(HERE, "pstack", "sharpen.md"))
UNIASK = body(os.path.join(HERE, "反问器-SKILL-快照.md"))
HARNESS = "\n\n（自动测试说明：这是单次对话接口，不能联网，看不到用户记忆，「我参考了」一行写「没找到你的旧资料」。）"


def call(system, user, log):
    p = subprocess.run(
        ["claude", "-p", "--model", MODEL, "--output-format", "json",
         "--system-prompt", system, "--tools", ""],
        input=user, capture_output=True, text=True, encoding="utf-8", cwd=EMPTY, timeout=900)
    try:
        d = json.loads(p.stdout)
    except Exception:
        d = {"result": "", "error": p.stdout[-2000:] + p.stderr[-2000:]}
    rec = {"system": system, "user": user, "result": d.get("result", ""),
           "usage": d.get("usage", {}), "cost": d.get("total_cost_usd", 0), "error": d.get("error")}
    os.makedirs(os.path.dirname(log), exist_ok=True)
    json.dump(rec, open(log + ".json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    open(log + ".md", "w", encoding="utf-8").write(rec["result"])
    return rec["result"]


def final_prompt(text):
    m = re.findall(r"<final_prompt>(.*?)</final_prompt>", text, re.S)
    return m[-1].strip() if m else text.strip()


def user_sim(persona, ai_msg, log):
    sys_p = ("你在扮演一个普通用户，正在用语音回答 AI 助手的问题。只能根据下面的人设回答；"
             "人设里没有的信息，回答「都行」或「你看着办」，不要编。口语化、简短。只输出你的回答。\n\n" + persona)
    return call(sys_p, "AI 助手对你说：\n\n" + ai_msg, log)


def pstack(voice, d):
    r = call(REFRAME + "\n\n用中文回答。", voice, f"{d}/1-reframe")
    s = call(SHARPEN + "\n\n用中文回答。把改写后的提示词完整放在 <final_prompt></final_prompt> 标签里。",
             "下面是我用 reframe 整理过的需求（第 4 部分是用新词改写后的描述）。这就是我的提示词：\n\n" + r,
             f"{d}/2-sharpen")
    return final_prompt(s)


def uniask(voice, persona, d, draft=None):
    u1 = voice if not draft else voice + "\n\n（我之前用别的工具整理过一版提示词草稿，供你参考：）\n" + draft
    s1 = call(UNIASK + HARNESS + "\n本轮只做第 0-2 步（需求骨架、重点分级、小样、反问），问完就停。", u1, f"{d}/1-ask")
    a1 = user_sim(persona, s1, f"{d}/2-user")
    tr = f"【用户语音】\n{u1}\n\n【助手】\n{s1}\n\n【用户回答】\n{a1}\n\n【用户】够了，定稿。"
    s3 = call(UNIASK + HARNESS + "\n本轮直接做第 3 步，只输出压缩提示词，放在 <final_prompt></final_prompt> 标签里，不要输出成品，也不要做陌生人测试（会在新会话单独做）。",
              tr, f"{d}/3-compress")
    p1 = final_prompt(s3)
    g = call("你没有任何背景信息。", "只读下面这段提示词，不要执行它。回答两件事：\n我会这样做：（2-3 行）\n我得靠猜的地方：最多 3 处，每处写成一个问用户的问题。\n\n<prompt>\n" + p1 + "\n</prompt>",
             f"{d}/4-stranger")
    a2 = user_sim(persona, "定稿前确认几个地方：\n" + g, f"{d}/5-user")
    s6 = call(UNIASK + HARNESS + "\n本轮：下面是压缩提示词、陌生人测试（在新会话里做的）结果和用户的回答。把能补的补进提示词，输出最终版，放在 <final_prompt></final_prompt> 标签里，只输出这个。",
              f"【压缩提示词】\n{p1}\n\n【陌生人测试】\n{g}\n\n【用户回答】\n{a2}", f"{d}/6-revise")
    return final_prompt(s6)


def execute(prompt, d):
    open(f"{d}/final_prompt.md", "w", encoding="utf-8").write(prompt)
    return call("你是一个乐于助人的助手。", prompt, f"{d}/9-exec")


def job(task, run):
    voice = open(os.path.join(HERE, "tasks", task, "语音.txt"), encoding="utf-8").read().strip()
    persona = open(os.path.join(HERE, "tasks", task, "人设.md"), encoding="utf-8").read()
    base = f"{OUT}/{task}/run{run}"
    for c in "ABCD":
        os.makedirs(f"{base}/{c}", exist_ok=True)
    execute(voice, f"{base}/A")
    pb = pstack(voice, f"{base}/B"); execute(pb, f"{base}/B")
    pc = uniask(voice, persona, f"{base}/C", draft=pb); execute(pc, f"{base}/C")
    pd = uniask(voice, persona, f"{base}/D"); execute(pd, f"{base}/D")
    return base


if __name__ == "__main__":
    jobs = [(t, r) for t in ["1-读书会文案", "2-周报"] for r in (1, 2)]
    with ThreadPoolExecutor(4) as ex:
        for b in ex.map(lambda x: job(*x), jobs):
            print("done", b, flush=True)
