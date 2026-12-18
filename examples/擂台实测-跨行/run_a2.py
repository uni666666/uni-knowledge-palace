"""补充组 A2：原话 + 正常聊一轮（不用任何工具）。
AI 先对原话正常回复（复用 A 组那次回复）→ 模拟用户按人设回一次 → AI 给最终成品。用法：python run_a2.py runs"""
import os, sys
OLD = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "实验-2026-12-18-合体")
sys.path.insert(0, OLD)
out = sys.argv[1]
sys.argv = [sys.argv[0], out]
import run as R
from concurrent.futures import ThreadPoolExecutor

HERE = os.path.dirname(os.path.abspath(__file__))
TASKS = ["1-花店海报", "2-寿宴短片", "3-出租屋卧室", "4-投票网页"]


def job(task, run):
    voice = open(os.path.join(HERE, "tasks", task, "语音.txt"), encoding="utf-8").read().strip()
    persona = open(os.path.join(HERE, "tasks", task, "人设.md"), encoding="utf-8").read()
    base = f"{out}/{task}/run{run}"
    d = f"{base}/A2"
    os.makedirs(d, exist_ok=True)
    first = open(f"{base}/A/9-exec.md", encoding="utf-8").read()
    a1 = R.user_sim(persona, first, f"{d}/2-user")
    tr = f"【我】\n{voice}\n\n【你】\n{first}\n\n【我】\n{a1}\n\n（请根据以上对话，直接给我最终成品。）"
    open(f"{d}/final_prompt.md", "w", encoding="utf-8").write(tr)
    R.call("你是一个乐于助人的助手。", tr, f"{d}/9-exec")
    return d


if __name__ == "__main__":
    jobs = [(t, r) for t in TASKS for r in (1, 2)]
    with ThreadPoolExecutor(8) as ex:
        for b in ex.map(lambda x: job(*x), jobs):
            print("done", b, flush=True)
