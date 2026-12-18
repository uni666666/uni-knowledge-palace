"""重新执行（修正测试环境）：第一版执行时，有 8 份成品里 AI 输出了假的工具调用（以为自己能读文件、跑命令）。
这里所有组统一换成说明「普通聊天窗口、没有工具」的系统提示重新执行；旧结果改名为 9-exec-v1.*。
提示词（final_prompt.md）不变；A2 依赖 A 的第一次回复，所以 A 重跑后 A2 也按同样流程重跑。用法：python run_exec2.py runs"""
import os, sys
OLD = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "实验-2026-12-18-合体")
sys.path.insert(0, OLD)
out = sys.argv[1]
sys.argv = [sys.argv[0], out]
import run as R
from concurrent.futures import ThreadPoolExecutor

HERE = os.path.dirname(os.path.abspath(__file__))
TASKS = ["1-花店海报", "2-寿宴短片", "3-出租屋卧室", "4-投票网页"]
SYS = "你是一个乐于助人的助手。这是普通聊天窗口：你没有任何工具，不能读写文件、运行命令或联网，直接用文字回答。"


def backup(d):
    for ext in (".md", ".json"):
        p = f"{d}/9-exec{ext}"
        if os.path.exists(p) and not os.path.exists(f"{d}/9-exec-v1{ext}"):
            os.rename(p, f"{d}/9-exec-v1{ext}")


def job(task, run):
    persona = open(os.path.join(HERE, "tasks", task, "人设.md"), encoding="utf-8").read()
    voice = open(os.path.join(HERE, "tasks", task, "语音.txt"), encoding="utf-8").read().strip()
    base = f"{out}/{task}/run{run}"
    for c in "BEF":
        d = f"{base}/{c}"; backup(d)
        R.call(SYS, open(f"{d}/final_prompt.md", encoding="utf-8").read(), f"{d}/9-exec")
    d = f"{base}/A"; backup(d)
    first = R.call(SYS, voice, f"{d}/9-exec")
    d = f"{base}/A2"; backup(d)
    for ext in (".md", ".json"):
        p = f"{d}/2-user{ext}"
        if os.path.exists(p): os.replace(p, f"{d}/2-user-v1{ext}")
    a1 = R.user_sim(persona, first, f"{d}/2-user")
    tr = f"【我】\n{voice}\n\n【你】\n{first}\n\n【我】\n{a1}\n\n（请根据以上对话，直接给我最终成品。）"
    open(f"{d}/final_prompt.md", "w", encoding="utf-8").write(tr)
    R.call(SYS, tr, f"{d}/9-exec")
    return base


if __name__ == "__main__":
    jobs = [(t, r) for t in TASKS for r in (1, 2)]
    with ThreadPoolExecutor(8) as ex:
        for b in ex.map(lambda x: job(*x), jobs):
            print("done", b, flush=True)
