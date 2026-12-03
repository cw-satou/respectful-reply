#!/usr/bin/env python3
"""会話の例(tests/cases.json)を検査に通し、期待と合うかを見る。

  RESPECTFUL_REPLY_LLM_CMD="..." python tests/run_tests.py [--jobs 6] [--report report.md]

cases.json の各件:
  id, aim(狙い), user(ユーザーの発言), draft(返事の例), expect("pass"|"fail"),
  fixed(直した案。expect が fail の件のうち、直し案があるものだけ。再検査して pass を期待する)
結果の判定は文脈で行われる。この試験は、検査の精度を測る目安であって、保証ではない。
"""
import argparse
import json
import os
import sys
from concurrent.futures import ThreadPoolExecutor

HERE = os.path.dirname(os.path.abspath(__file__))
TIMEOUT = 120
RETRIES = 2
sys.path.insert(0, os.path.join(HERE, "..", "scripts"))
import check_reply  # noqa: E402


def judged(user, draft, cmd):
    """判定エラー(コマンド失敗・答えがJSONで読めない)は、2回までやり直す。判定の中身には手を出さない"""
    r = check_reply.check(user, draft, cmd, timeout=TIMEOUT)
    for _ in range(RETRIES):
        if r["status"] != "error":
            break
        r = check_reply.check(user, draft, cmd, timeout=TIMEOUT)
    return r


def run_one(args):
    case, cmd = args
    first = judged(case["user"], case["draft"], cmd)
    fixed = None
    if case.get("fixed"):
        fixed = judged(case["user"], case["fixed"], cmd)
    return case, first, fixed


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--cmd", default=os.environ.get("RESPECTFUL_REPLY_LLM_CMD", ""))
    ap.add_argument("--jobs", type=int, default=4)
    ap.add_argument("--report", default="")
    ap.add_argument("--timeout", type=int, default=120, help="1回の判定の打ち切り秒数(遅いAIは長くする)")
    a = ap.parse_args()
    global TIMEOUT
    TIMEOUT = a.timeout
    if not a.cmd:
        print("判定に使うAIのコマンドが要る(--cmd か RESPECTFUL_REPLY_LLM_CMD)", file=sys.stderr)
        return 2
    with open(os.path.join(HERE, "cases.json"), encoding="utf-8") as fh:
        cases = json.load(fh)
    with ThreadPoolExecutor(a.jobs) as ex:
        results = list(ex.map(run_one, [(c, a.cmd) for c in cases]))
    mismatch = errors = 0
    lines = ["# 試験結果", "", "| 番号 | 狙い | 期待 | 結果 | 該当した型 | 直し案の再検査 |", "|---|---|---|---|---|---|"]
    for case, first, fixed in results:
        st = first["status"]
        if st == "error":
            errors += 1
        ok = (st == case["expect"])
        if not ok and st != "error":
            mismatch += 1
        fx = "-" if fixed is None else ("pass" if fixed["status"] == "pass" else fixed["status"])
        if fixed is not None and fixed["status"] != "pass":
            mismatch += 1
        mark = "" if ok else " ★ズレ"
        rule = first.get("rule", "")
        if st == "error":
            rule = first.get("reason", "")[:40]
        lines.append("| %s | %s | %s | %s%s | %s | %s |" % (case["id"], case["aim"], case["expect"], st, mark, rule, fx))
        print(case["id"], case["expect"], "->", st, mark, "| 直し案:", fx)
    summary = "件数 %d / ズレ %d / 判定エラー %d" % (len(cases), mismatch, errors)
    print(summary)
    if a.report:
        with open(a.report, "w", encoding="utf-8") as fh:
            fh.write("\n".join(lines) + "\n\n" + summary + "\n")
    return 0 if (mismatch == 0 and errors == 0) else 1


if __name__ == "__main__":
    sys.exit(main())
