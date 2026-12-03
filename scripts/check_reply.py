#!/usr/bin/env python3
"""respectful-reply: 返事の下書きを、ユーザーの発言と並べて、文脈で検査する(任意の道具)。

どのAIでも使える。判定に使うAIは、コマンドとして渡す(標準入力に検査文を渡し、標準出力から答えを読む)。
  例  RESPECTFUL_REPLY_LLM_CMD="claude -p --no-session-persistence --tools \"\""
      RESPECTFUL_REPLY_LLM_CMD="codex exec -"
      RESPECTFUL_REPLY_LLM_CMD="gemini -p"
  どれも、使うツールの現行の引数に合わせて調整すること。標準入力を読まないツールは、ラッパーを1枚書く。

使い方
  python check_reply.py --user "発言" --draft "返事の下書き"
  python check_reply.py --json input.json        # {"user": "...", "draft": "...", "history": "..."}
  python check_reply.py --print-prompt ...       # 検査文だけを出す(自分のAIに貼って使う場合)

終了コード: 0=合格 1=不合格 2=判定できなかった(コマンド失敗・形式不正)
標準ライブラリだけで動く。判定は文脈で行う。語の一覧で当てる処理は持たない。
"""
import argparse
import json
import os
import re
import shlex
import shutil
import subprocess
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
PROMPT_FILE = os.path.join(HERE, "judge_prompt.md")
USER_QUOTE_RULES = {1, 2, 4, 5, 6, 8}  # 引用は発言から。それ以外は下書きから


def build_prompt(user, draft, history=""):
    with open(PROMPT_FILE, encoding="utf-8") as fh:
        text = fh.read()
    hist = ""
    if history.strip():
        hist = "[前のやり取り(参考。検査の対象ではない)]\n" + history.strip()[-3000:] + "\n"
    return (text.replace("{{HISTORY}}", hist)
                .replace("{{USER}}", user.strip()[-3000:])
                .replace("{{DRAFT}}", draft.strip()[:6000]))


def call_llm(prompt, cmd, timeout=120):
    argv = shlex.split(cmd)
    # Windows では npm 経由のコマンド(codex など)が .cmd の形で入っており、名前だけでは見つからない。実体のパスへ直す
    argv[0] = shutil.which(argv[0]) or argv[0]
    proc = subprocess.Popen(argv, stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                            cwd=tempfile.gettempdir())
    try:
        out, _ = proc.communicate(prompt.encode("utf-8"), timeout=timeout)
    except subprocess.TimeoutExpired:
        # 打ち切るときは、子の子まで止める(Windows では、親だけ止めても出力の口が開いたまま残り、待ち続けることがある)
        if os.name == "nt":
            subprocess.run(["taskkill", "/F", "/T", "/PID", str(proc.pid)], capture_output=True)
        else:
            proc.kill()
        try:
            proc.communicate(timeout=10)
        except Exception:
            pass
        raise
    return out.decode("utf-8", "replace")


def parse_verdict(output):
    m = re.search(r"\{.*\}", output, re.S)
    if not m:
        return None
    try:
        return json.loads(m.group(0))
    except ValueError:
        return None


def _squash(s):
    return re.sub(r"\s+", "", s or "")


def quote_exists(verdict, user, draft):
    """不合格の根拠の引用が原文にそのまま有るか。無ければ判定側の作り話なので通す"""
    quote = _squash(str(verdict.get("quote") or ""))
    if len(quote) < 2:
        return False
    source = user if verdict.get("rule") in USER_QUOTE_RULES else draft
    return quote in _squash(source)


def check(user, draft, cmd, history="", timeout=120):
    """戻り値: {"status": "pass"|"fail"|"error", ...}"""
    prompt = build_prompt(user, draft, history)
    try:
        out = call_llm(prompt, cmd, timeout)
    except (OSError, subprocess.TimeoutExpired) as e:
        return {"status": "error", "reason": "判定のコマンドを実行できなかった: %s" % e}
    verdict = parse_verdict(out)
    if verdict is None:
        return {"status": "error", "reason": "判定の答えがJSONで読めなかった", "raw": out[:300]}
    if verdict.get("ok", True):
        return {"status": "pass"}
    if not quote_exists(verdict, user, draft):
        return {"status": "pass", "note": "引用が原文に無いので通した"}
    return {"status": "fail", "rule": verdict.get("rule"), "quote": verdict.get("quote"),
            "reason": verdict.get("reason")}


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--user")
    ap.add_argument("--draft")
    ap.add_argument("--history", default="")
    ap.add_argument("--json", help="入力のJSONファイル")
    ap.add_argument("--cmd", default=os.environ.get("RESPECTFUL_REPLY_LLM_CMD", ""))
    ap.add_argument("--timeout", type=int, default=120)
    ap.add_argument("--print-prompt", action="store_true")
    a = ap.parse_args()
    user, draft, history = a.user, a.draft, a.history
    if a.json:
        with open(a.json, encoding="utf-8") as fh:
            d = json.load(fh)
        user, draft, history = d.get("user", ""), d.get("draft", ""), d.get("history", "")
    if not user or not draft:
        ap.error("--user と --draft(または --json)が要る")
    if a.print_prompt:
        print(build_prompt(user, draft, history))
        return 0
    if not a.cmd:
        print("判定に使うAIのコマンドが無い。--cmd か環境変数 RESPECTFUL_REPLY_LLM_CMD を指定する。"
              "コマンド無しで使うなら --print-prompt で検査文を出し、自分のAIに貼る。", file=sys.stderr)
        return 2
    r = check(user, draft, a.cmd, history, a.timeout)
    print(json.dumps(r, ensure_ascii=False, indent=2))
    return {"pass": 0, "fail": 1}.get(r["status"], 2)


if __name__ == "__main__":
    sys.exit(main())
