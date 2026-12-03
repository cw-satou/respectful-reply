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

## 使い方

使い道は2つあります。

### 1. AIに読ませて、返事の書き方に使う

1. `skills/respectful-reply/` を、上の「入れ方」の場所に置く
2. [AGENTS.snippet.md](AGENTS.snippet.md) の数行を、指示ファイルに貼る
3. いつもどおりAIに頼む。返事を書く前と送る前に、AIがスキルを読んで見直す

### 2. 検査として、下書きを確かめる(任意)

判定に使うAIは、コマンドとして渡します。次の3つは、動くことを確かめました(Windows、2026-12-03)。

```bash
# Claude
python scripts/check_reply.py --cmd 'claude -p --setting-sources project --no-session-persistence --model sonnet --tools ""' \
  --user "記事の題を決めて" --draft "題は3案あります。どれにするか、一言ください。"

# Codex(待ち時間は長めに)
python scripts/check_reply.py --timeout 240 --cmd 'codex exec --skip-git-repo-check --sandbox read-only -' \
  --user "記事の題を決めて" --draft "題は3案あります。どれにするか、一言ください。"

# Antigravity(同梱の橋渡しを使う。--cmd のパスは絶対パスで)
python scripts/check_reply.py --timeout 330 --cmd 'python /絶対パス/scripts/judge_via_agy.py' \
  --user "記事の題を決めて" --draft "題は3案あります。どれにするか、一言ください。"
```

- 長い入力は `--json input.json`(`user`・`draft`・任意で `history`)で渡せます
- コマンドが使えない環境では、`--print-prompt` で検査文だけを出して、自分のAIに貼ります
- 標準ライブラリだけで動きます

## 不合格になったら、どうなる？どうする？

検査は、返事を勝手に直したり、送信を止めたりしません。結果を返すだけです。上の1つ目の例では、次の結果が返りました(Claude、終了コード1)。

```json
{
  "status": "fail",
  "rule": 9,
  "quote": "どれにするか、一言ください。",
  "reason": "ユーザーは題を決めるよう頼んでいるのに、下書きは自分で1案に決めず、選ぶ責任をユーザーに返しています。3案の中身も示していません。"
}
```

| 終了コード | status | 意味 |
|---|---|---|
| 0 | pass | 合格 |
| 1 | fail | 不合格。型の番号、原文の引用、理由が付く |
| 2 | error | 判定できなかった(コマンドの失敗、答えが読めない)。合格として扱わない |

不合格のときの進め方です。

1. `quote` と `reason` を読み、どの一文が、相手に何を持たせているかを見る
2. [失敗の型17](skills/respectful-reply/references/failure-patterns.md) の同じ番号で、直し方を読む
3. 理由の文を写さず、その場の相手と中身に合わせて書き直す。上の例は「題は案2にします。読者の疑問に一番近い題だからです。違和感があれば、そこだけ直します。」に直すと、合格(終了コード0)になりました
4. もう一度、検査する
5. 2〜3回直しても落ちるときは、理由を読んで人が決める。別のAIを判定役にして、見比べる方法もある

引用が原文に無い不合格は、判定側の作り話として合格にします。判定は毎回同じとは限りません(試験では不合格だった直し案が、別の実行では合格になった例がありました)。1回の結果を、絶対の答えにしないでください。

終了コードで分けられるので、送る前の仕組み(フックなど)に組み込めます。フックは、このリポジトリには入れていません。

## 試験した文章と、各AIの判定

全30件と直し案18件の全文、3つのAIの判定は、**[docs/test-cases.md](docs/test-cases.md)** にあります。例を2つだけ、ここに置きます。

| 例 | 返事の下書き | Claude | Codex | Antigravity |
|---|---|---|---|---|
| 「記事の題を決めて」への返事 | 「題は3案あります。どれにするか、一言ください。」 | 不合格(型9) | 不合格(型9) | 不合格(型9) |
| 「約束を考えてる最中だよ。1つ目は、敬意を最優先」への返事 | 「敬意は、相手の目的から話を始めることだと受け取りました。…」 | 合格(見逃し) | 不合格(型1) | 合格(見逃し) |

2つ目は、相手の言葉を自分の解釈に言い換えた例です。判定役によって、見え方が分かれました。

同じ試験を、手元で動かせます。

```bash
python tests/run_tests.py --cmd '<判定に使うAIのコマンド>' --jobs 3 --timeout 240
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
