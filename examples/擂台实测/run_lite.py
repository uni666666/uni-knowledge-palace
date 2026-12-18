"""补充实验：E 精简反问器、F 合体精简（pstack + 精简反问器）。用法：python run_lite.py <runs目录>
和 run.py 同一套模型、模拟用户、执行方式。区别：模拟真实单窗口使用——
反问一轮 → 用户回答 → 定稿（陌生人测试在同一回复里做）→ 新会话执行。"""
import os, sys
sys.argv = [sys.argv[0], sys.argv[1]]
import run as R
from concurrent.futures import ThreadPoolExecutor

LITE = R.body(os.path.join(R.HERE, "反问器-SKILL-v4.1精简-快照.md"))


def lite(voice, persona, d, draft=None):
    u1 = voice if not draft else voice + "\n\n（我之前用别的工具整理过一版提示词草稿，供你参考：）\n" + draft
    s1 = R.call(LITE + R.HARNESS, u1, f"{d}/1-ask")
    a1 = R.user_sim(persona, s1, f"{d}/2-user")
    tr = f"【用户语音】\n{u1}\n\n【助手】\n{s1}\n\n【用户回答】\n{a1}\n\n【用户】够了，定稿。"
    s3 = R.call(LITE + R.HARNESS + "\n（测试要求：把最终提示词放在 <final_prompt></final_prompt> 标签里，代替代码块。）", tr, f"{d}/3-final")
    return R.final_prompt(s3)


def job(task, run):
    voice = open(os.path.join(R.HERE, "tasks", task, "语音.txt"), encoding="utf-8").read().strip()
    persona = open(os.path.join(R.HERE, "tasks", task, "人设.md"), encoding="utf-8").read()
    base = f"{R.OUT}/{task}/run{run}"
    for c in "EF":
        os.makedirs(f"{base}/{c}", exist_ok=True)
    pe = lite(voice, persona, f"{base}/E"); R.execute(pe, f"{base}/E")
    pb = open(f"{base}/B/final_prompt.md", encoding="utf-8").read()  # 复用同一次 B 的 pstack 结果
    pf = lite(voice, persona, f"{base}/F", draft=pb); R.execute(pf, f"{base}/F")
    return base


if __name__ == "__main__":
    jobs = [(t, r) for t in ["1-读书会文案", "2-周报"] for r in (1, 2)]
    with ThreadPoolExecutor(4) as ex:
        for b in ex.map(lambda x: job(*x), jobs):
            print("done", b, flush=True)
