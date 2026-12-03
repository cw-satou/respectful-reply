#!/usr/bin/env python3
"""Antigravity(agy)を判定役にするための橋渡し。

check_reply.py は検査文を標準入力で渡すが、agy の1回実行は検査文を引数で受け取るため、これを間に挟む。

  python scripts/check_reply.py --cmd "python scripts/judge_via_agy.py" --user "…" --draft "…"

--cmd に相対パスを書くと、判定は一時フォルダで実行されるので見つからない。絶対パスで書くこと。
"""
import shutil
import subprocess
import sys

prompt = sys.stdin.buffer.read().decode("utf-8")
agy = shutil.which("agy") or "agy"
res = subprocess.run([agy, "-p", prompt], capture_output=True, timeout=300)
sys.stdout.buffer.write(res.stdout)
