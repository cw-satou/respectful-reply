# respectful-reply

<table>
  <tr>
    <td width="50%" align="center">
      <img src="docs/images/before-after.png" alt="スキルなしとありで、同じ依頼への返事を比べた3場面の実例" width="100%">
    </td>
    <td width="50%" align="center">
      <img src="docs/images/history-respect.png" alt="respectful-reply が生まれた経緯の4段と、尊敬を払うとは何かの5項目" width="100%">
    </td>
  </tr>
  <tr>
    <td align="center">スキルなし・ありで試した実例(5場面×各2回)</td>
    <td align="center">生まれた経緯と、「尊敬を払う」とは</td>
  </tr>
  <tr>
    <td width="50%" align="center">
      <img src="docs/images/test-spec.png" alt="試験の仕様。例の数、判定の流れ、判定役の差し替え" width="100%">
    </td>
    <td width="50%" align="center">
      <img src="docs/images/results.png" alt="Claude・Codex・Antigravityの3つのAIで測った結果の表" width="100%">
    </td>
  </tr>
  <tr>
    <td align="center">試験の仕様</td>
    <td align="center">AIごとの結果</td>
  </tr>
</table>

<p align="center"><b>English edition</b></p>

<table>
  <tr>
    <td width="50%" align="center">
      <img src="docs/images/en-before-after.png" alt="Three scenes comparing replies without and with the skill" width="100%">
    </td>
    <td width="50%" align="center">
      <img src="docs/images/en-history.png" alt="How the skill came about in four steps, and what showing respect means" width="100%">
    </td>
  </tr>
  <tr>
    <td align="center">Replies without and with the skill (5 scenarios, 2 runs each)</td>
    <td align="center">History, and what showing respect means</td>
  </tr>
  <tr>
    <td width="50%" align="center">
      <img src="docs/images/en-test-spec.png" alt="How the test is built: examples, how a judgment works, swappable judge" width="100%">
    </td>
    <td width="50%" align="center">
      <img src="docs/images/en-results.png" alt="Results table for three judging AIs: Claude, Codex and Antigravity" width="100%">
    </td>
  </tr>
  <tr>
    <td align="center">How the test is built</td>
    <td align="center">Results by AI</td>
  </tr>
</table>

AIが、相手に敬意を払い、感謝し、必要なときに謝り、反対するときは代わりの案を出す。そのための、持ち運べるスキルです。
禁止語の一覧ではなく、**この場面で荷物(待つ・数える・決める責任)を誰が持つか**という文脈で判断します。

English summary: a portable, tool-agnostic skill (Agent Skills `SKILL.md` + an `AGENTS.md` snippet + an optional checker) that teaches an AI assistant to reply respectfully: acknowledge, thank, apologize only when clearly at fault, disagree constructively, and never push its own duties onto the user. It judges by context, not by keyword lists. Documentation and examples are in Japanese; the principles are language-neutral.

## 3つの層

| 層 | ファイル | 役目 |
|---|---|---|
| 常時の約束 | [AGENTS.snippet.md](AGENTS.snippet.md) | 毎回守らせたい数行。AGENTS.md / CLAUDE.md / GEMINI.md などに貼る |
| 場面別のスキル | [skills/respectful-reply/](skills/respectful-reply/SKILL.md) | 返事を書く前と送る前に読む判断基準と、失敗の型17 |
| 任意の検査 | [scripts/check_reply.py](scripts/check_reply.py) | 下書きを、ユーザーの発言と並べて、文脈で合否判定する |

スキルは場面で呼ばれるため、「毎回必ず」守らせたいことは常時の層に置いてください。

## 入れ方

スキルの形式は、開かれた規格 [Agent Skills](https://agentskills.io/home)(SKILL.md を置いたフォルダ)です。
`skills/respectful-reply/` フォルダを、使うAIが読む場所へ置きます。

- Claude Code: `.claude/skills/respectful-reply/`
- Codex など多くのAI: `.agents/skills/respectful-reply/`
- Cursor: `.cursor/skills/respectful-reply/`
- Gemini / Antigravity ほか: そのツールの現行の手順を確認してください(スキルの読み込みは、Claude Code 以外では確かめていません。Gemini CLI は、個人向けではクライアントが使えなくなったことを2026-12-03に確認しました)

常時の約束は、[AGENTS.md](https://agents.md/) などの指示ファイルに、[AGENTS.snippet.md](AGENTS.snippet.md) を貼ります。

## 検査の使い方(任意)

判定に使うAIは、コマンドとして渡します。標準入力に検査文を渡し、標準出力から答えを読みます。

```
# 例(使うツールの現行の引数に合わせて調整してください)
export RESPECTFUL_REPLY_LLM_CMD='claude -p --no-session-persistence --tools ""'
python scripts/check_reply.py --user "ミスが出てる" --draft "別の担当の判断なので、私は触れていません。"
```

- 合格は終了コード0、不合格は1、判定できなかったときは2です。
- 不合格のときは、該当した型の番号、原文からの引用、理由が出ます。引用が原文に無いときは、判定側の作り話として通します。
- コマンドが使えない環境では、`--print-prompt` で検査文だけを出して、自分のAIに貼って使えます。
- 標準ライブラリだけで動きます。

## 試験

`tests/cases.json` に、会話の例30件(悪い返事18件・良い返事12件)と、悪い返事の直し案18件があります。

```
python tests/run_tests.py --cmd '<判定に使うAIのコマンド>' --jobs 4 --timeout 240
```

## 確かめた範囲と限界

- 試験は、Claude(sonnet)・Codex・Antigravity(agy)の3つを判定役にして測りました(2026-12-03)。悪い返事18件を不合格にできた数は、Claude 17、Codex 18、Antigravity 17。良い返事12件は、3つとも全件合格。直し案18件を合格にできた数は、Claude 18、Codex 17、Antigravity 18。見逃した1件は、Claude と Antigravity では「相手の言葉の言い換え」の例でした。
- この数字は、最初の測定のあとに、試験の例3件と判定の基準を直してから、測り直したものです。最初の測定では、Codex が良い返事12件のうち4件を誤って止めました。直した分だけ、数字が良く出ている可能性があります。
- 判定エラー(コマンドの失敗、答えが読めない)は、2回までやり直します。Codex の1件は、実行エラーのため、その1件だけを別にやり直しました。
- 例は作者が作った30件で、ユーザーの発言は1件ずつです。長い会話の流れを付けた精度は未測定です。
- スキルや約束を置いても、AIが必ず守る保証はありません。モデルによって差が出ます。検査は、守られたかを後から見るための補助です。
- 日本語の会話で作りました。ほかの言語では、原則はそのまま使えますが、例と検査文を言語に合わせて直してください。

## 広め方のメモ

どこに置くと見つけてもらいやすいかは、[docs/where-to-share.md](docs/where-to-share.md) にまとめました。

## ライセンス

MIT([LICENSE](LICENSE))。

## ここまで読んで「良いな」と思ったら

うちの息子(小6・11歳の男子)が作ったゲームで遊んでください。父が泣いて喜びます。

ブラウザで遊べる27本が並ぶ [24Hユウキ↑ゲームズ](https://spicastar.info/yu-ki-games/) から、まずはこの3本をどうぞ。

- [いちごのマカロン](https://spicastar.info/yu-ki-games/macaron-game/): 同じマカロンをくっつけて大きくするゲーム。全9ステージ
- [爆裂ママさん格闘拳](https://spicastar.info/yu-ki-games/bakuretsu-mama/): ママさん100人のバトルロイヤル。操作はしません
- [ぼくの鉄道と街](https://spicastar.info/yu-ki-games/rail-city/): 駅を1つ置いて、乗客を呼び、線路をのばして街を育てる

今ならプレミアムゲームも無料で公開中です。遊ぶほど株が上がる「株式市場」も楽しめます(Googleログインが必要です)。(2026年12月3日時点)

※ この宣伝は、スキルの性能とは関係ありません。

*If this was useful: please play the browser games my son (an 11-year-old sixth grader) made — [24H Yu-ki Games](https://spicastar.info/yu-ki-games/). Start with [Strawberry Macaron](https://spicastar.info/yu-ki-games/macaron-game/), [Bakuretsu Mama Fighting Fist](https://spicastar.info/yu-ki-games/bakuretsu-mama/) and [My Railway & Town](https://spicastar.info/yu-ki-games/rail-city/). Premium games are free to play for now, and there is even a stock market to enjoy (Google login required). My dad-heart thanks you. (Unrelated to the skill's quality; as of 2026-12-03.)*
