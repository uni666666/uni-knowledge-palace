"""跨行实验：A 原话 / B pstack / E 精简反问器 / F 合体精简。用法：python run_cross.py <runs目录>
复用 12-18 实验的 run.py / run_lite.py 同一套调用、模拟用户、执行方式。"""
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


def job(task, run):
    voice = open(os.path.join(HERE, "tasks", task, "语音.txt"), encoding="utf-8").read().strip()
    persona = open(os.path.join(HERE, "tasks", task, "人设.md"), encoding="utf-8").read()
    base = f"{out}/{task}/run{run}"
    for c in "ABEF":
        os.makedirs(f"{base}/{c}", exist_ok=True)
    R.execute(voice, f"{base}/A")
    pb = R.pstack(voice, f"{base}/B"); R.execute(pb, f"{base}/B")
    pe = L.lite(voice, persona, f"{base}/E"); R.execute(pe, f"{base}/E")
    pf = L.lite(voice, persona, f"{base}/F", draft=pb); R.execute(pf, f"{base}/F")
    return base


if __name__ == "__main__":
    jobs = [(t, r) for t in TASKS for r in (1, 2)]
    with ThreadPoolExecutor(8) as ex:
        for b in ex.map(lambda x: job(*x), jobs):
            print("done", b, flush=True)
