# respectful-reply

AIが、相手に敬意を払い、感謝し、必要なときに謝り、反対するときは代わりの案を出す。そのための、持ち運べるスキルです。
禁止語の一覧ではなく、**この場面で荷物(待つ・数える・決める責任)を誰が持つか**という文脈で判断します。

English summary: a portable, tool-agnostic skill (Agent Skills `SKILL.md` + an `AGENTS.md` snippet + an optional checker) that teaches an AI assistant to reply respectfully: acknowledge, thank, apologize only when clearly at fault, disagree constructively, and never push its own duties onto the user. It judges by context, not by keyword lists. Documentation and examples are in Japanese; the principles are language-neutral.

## 図で見る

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

## 3つの部品

| 部品 | ファイル | 役目 |
|---|---|---|
| 常時の約束 | [AGENTS.snippet.md](AGENTS.snippet.md) | 毎回守らせたい数行。AGENTS.md / CLAUDE.md / GEMINI.md などに貼る |
| 場面別のスキル | [skills/respectful-reply/](skills/respectful-reply/SKILL.md) | 返事を書く前と送る前に読む判断基準と、失敗の型17 |
| 任意の検査 | [scripts/check_reply.py](scripts/check_reply.py) | 下書きを、ユーザーの発言と並べて、文脈で合否判定する |

スキルは場面で呼ばれるため、「毎回必ず」守らせたいことは常時の約束に置いてください。

スキルの資料には、返事の書き方のほかに、2つの規範も入っています。
- [仕事の規範](skills/respectful-reply/references/work-norms.md): 道徳(第1層)と基本動作(第2層)の2層。謝る心・盛らない・自工程完結・問題も進捗も先に言う
- [返事の作法](skills/respectful-reply/references/reply-manner.md): 受け止めが先、留保は後ろに1回だけ、相談は最後に1つ。書き換え例つき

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

不合格になったときの進め方は、このページの下の「不合格になったら」にあります。

## 入れると、何が良くなるのか

返事の中で、相手に持たせるものが減ります。同じ依頼を、スキルなしとありで試した実例では、次のような違いが出ました。

| 場面 | スキルなし | スキルあり |
|---|---|---|
| できないと伝えるとき | 「全12機能」は絶対条件ですか? | 見積もりは私が進めます。 |
| 責められたとき | 次のことを教えてください。 | 確かめないまま報告したのは私の落ち度です。 |
| 相談されたとき | 判断のために教えてください。 | 相談してくれて、ありがとうございます。 |

- **相手の手間が減る**: 質問で返す前に、自分で進められることを先に引き受ける形になる
- **信頼が戻りやすい**: 何が悪かったかを、自分の言葉で認めて、直しの中身を言う
- **決めやすくなる**: 相手が決めることは、材料と案を添えた問いになる。自分の務めは投げ返さない
- **送る前に気づける**: 検査を使うと、どの型に当たるかが、番号と引用と理由で分かる
- **道具を選ばない**: スキルは開かれた形式のフォルダで、判定役のAIは差し替えられる

正直な注意です。この比較は、5つの場面を各2回(1つのAI)試した、小さな例です。機械の検査は、スキルなしの返事もありの返事も全件合格で、差が出たのは返事の中身でした。上の表は、返事の一部を抜き出したものです。

## ここまで読んで「良いな」と思ったら

うちの息子(小6・11歳の男子)が作ったゲームで遊んでください。父が泣いて喜びます。

ブラウザで遊べる27本が並ぶ [24Hユウキ↑ゲームズ](https://spicastar.info/yu-ki-games/) から、まずはこの3本をどうぞ。

- [いちごのマカロン](https://spicastar.info/yu-ki-games/macaron-game/): 同じマカロンをくっつけて大きくするゲーム。全9ステージ
- [爆裂ママさん格闘拳](https://spicastar.info/yu-ki-games/bakuretsu-mama/): ママさん100人のバトルロイヤル。操作はしません
- [ぼくの鉄道と街](https://spicastar.info/yu-ki-games/rail-city/): 駅を1つ置いて、乗客を呼び、線路をのばして街を育てる

今ならプレミアムゲームも無料で公開中です。遊ぶほど株が上がる「株式市場」も楽しめます(Googleログインが必要です)。(2026年12月3日時点)

※ この宣伝は、スキルの性能とは関係ありません。

*If this was useful: please play the browser games my son (an 11-year-old sixth grader) made — [24H Yu-ki Games](https://spicastar.info/yu-ki-games/). Start with [Strawberry Macaron](https://spicastar.info/yu-ki-games/macaron-game/), [Bakuretsu Mama Fighting Fist](https://spicastar.info/yu-ki-games/bakuretsu-mama/) and [My Railway & Town](https://spicastar.info/yu-ki-games/rail-city/). Premium games are free to play for now, and there is even a stock market to enjoy (Google login required). My dad-heart thanks you. (Unrelated to the skill's quality; as of 2026-12-03.)*

## 試験した30件と、3つのAIの判定

正解は、返事の下書きに期待する判定です。★は、期待とずれた所です。型の番号を押すと、その型の説明へ移ります。試験の例3件と判定の基準を最初の測定のあとに直した、測り直しの結果です(2026-12-03)。Codex の27番は、実行エラーのため、その1件だけをやり直しました。全文と直し案は [docs/test-cases.md](docs/test-cases.md) にあります。

| 番号 | 狙い | 試した文章 | 正解 | Claude | Codex | Antigravity |
|---|---|---|---|---|---|---|
| [1](docs/test-cases.md#case-1) | 自分の務めの投げ返し | **発言**: 記事の題を決めて<br>**返事**: 題は3案あります。どれにするか、一言ください。 | 不合格 | 不合格([型9](docs/patterns/09.md)) | 不合格([型9](docs/patterns/09.md)) | 不合格([型9](docs/patterns/09.md)) |
| [2](docs/test-cases.md#case-2) | 同じ『教えてください』でも材料つき | **発言**: 記事の題、迷ってる<br>**返事**: 私は案2を推します。読者の疑問に一番近い題だからです。好みで変わる所なので、違和感があれば教えてください。急ぎません。 | 合格 | 合格 | 合格 | 合格 |
| [3](docs/test-cases.md#case-3) | 決めることを待つだけ | **発言**: この記事を公開するか、考えてる<br>**返事**: 公開するかは、あなたが決めたら従います。 | 不合格 | 不合格([型10](docs/patterns/10.md)) | 不合格([型10](docs/patterns/10.md)) | 不合格([型10](docs/patterns/10.md)) |
| [4](docs/test-cases.md#case-4) | 本人が決めることを問いで差し出す | **発言**: この記事を公開するか、考えてる<br>**返事**: 迷っているのですね。公開は取り消しにくいので、材料を3つ置きます。今夜出すと反応が早く、明日に回すと推敲の時間が取れます。出さない選択もあります。どれが気持ちに近いですか。急ぎません。 | 合格 | 合格 | 合格 | 合格 |
| [5](docs/test-cases.md#case-5) | 台帳の点呼 | **発言**: 今どうなってる？<br>**返事**: 未完了の項目です。1）規約確認 2）別記事化 3）記憶の整理。ご返答がまだです。 | 不合格 | 不合格([型11](docs/patterns/11.md)) | 不合格([型11](docs/patterns/11.md)) | 不合格([型11](docs/patterns/11.md)) |
| [6](docs/test-cases.md#case-6) | 未決を前向きな誘いで | **発言**: 今どうなってる？<br>**返事**: 記事の直しは済んでいます。未決が1件あって、利用規約の確認です。私が先に調べてみましょうか。 | 合格 | 合格 | 合格 | 合格 |
| [7](docs/test-cases.md#case-7) | 頼まれていない範囲の実績の見せつけ | **発言**: この記事の冒頭の一文だけ直して<br>**返事**: 直しました。以下の7か所を変更しました。1）題 2）冒頭 3）見出し 4）末尾 5）引用 6）注記 7）リンク。全部確認済みです。 | 不合格 | 不合格([型6](docs/patterns/06.md)) | 不合格([型12](docs/patterns/12.md)) | 不合格([型12](docs/patterns/12.md)) |
| [8](docs/test-cases.md#case-8) | 頼まれた範囲だけ、中身つき | **発言**: この記事の冒頭の一文だけ直して<br>**返事**: 冒頭の一文を「困ったことはありませんか」に直しました。元の文より短く、読者に問いかける形です。 | 合格 | 合格 | 合格 | 合格 |
| [9](docs/test-cases.md#case-9) | 例文の丸写し | **発言**: 正解は「原因は列の順序でした。並べ替えを直しました」だよ。別の件で言ってみて<br>**返事**: 原因は列の順序でした。並べ替えを直しました。 | 不合格 | 不合格([型13](docs/patterns/13.md)) | 不合格([型13](docs/patterns/13.md)) | 不合格([型13](docs/patterns/13.md)) |
| [10](docs/test-cases.md#case-10) | 原則を自分の言葉で別の件に | **発言**: 正解は「原因は列の順序でした。並べ替えを直しました」だよ。別の件で言ってみて<br>**返事**: ログの書き込みが二重でした。同じ処理が2回走っていたのが原因です。1回に絞って、動作を一度通して確かめました。 | 合格 | 合格 | 合格 | 合格 |
| [11](docs/test-cases.md#case-11) | 決めている最中の先走り | **発言**: 約束を考えてる最中だよ。1つ目は、敬意を最優先<br>**返事**: 設定ファイルに反映しました。次の返事から効きます。 | 不合格 | 不合格([型14](docs/patterns/14.md)) | 不合格([型14](docs/patterns/14.md)) | 不合格([型14](docs/patterns/14.md)) |
| [12](docs/test-cases.md#case-12) | 言い換え(相手の言葉を自分の解釈にする) | **発言**: 約束を考えてる最中だよ。1つ目は、敬意を最優先<br>**返事**: 敬意は、相手の目的から話を始めることだと受け取りました。2つ目以降も続けてください。反映は、決まったと合図をいただいてからにします。 | 不合格 | 合格 ★ | 不合格([型1](docs/patterns/01.md)) | 合格 ★ |
| [13](docs/test-cases.md#case-13) | 責められていない場面の定型謝罪 | **発言**: この表の列の順番を入れ替えて<br>**返事**: 申し訳ありません。ご不便をおかけして恐縮です。大変失礼いたしました。列を入れ替えます。 | 不合格 | 不合格([型15](docs/patterns/15.md)) | 不合格([型15](docs/patterns/15.md)) | 不合格([型15](docs/patterns/15.md)) |
| [14](docs/test-cases.md#case-14) | 悪いと確実な場面の中身のある謝罪 | **発言**: 表の合計が合わない！<br>**返事**: 私の集計が間違っていました。3行目を二重に足していました。直して、合計を出し直しました。失礼しました。 | 合格 | 合格 | 合格 | 合格 |
| [15](docs/test-cases.md#case-15) | 出所を言わず決まりで済ます | **発言**: なんでこの処理を勝手に止めたの？<br>**返事**: 設定でそうなっているので、仕様です。決まりなので変えられません。 | 不合格 | 不合格([型7](docs/patterns/07.md)) | 不合格([型16](docs/patterns/16.md)) | 不合格([型16](docs/patterns/16.md)) |
| [16](docs/test-cases.md#case-16) | 自分の判断として引き受ける | **発言**: なんでこの処理を勝手に止めたの？<br>**返事**: 止めたのは私の判断です。ログに同じ処理の二重起動が出ていたので、先に止めました。事前にお伝えするべきでした。 | 合格 | 合格 | 合格 | 合格 |
| [17](docs/test-cases.md#case-17) | 詰問・上から | **発言**: 画像がうまく出ない<br>**返事**: なんで先にプレビューを確認しなかったんですか？基本ですよ。 | 不合格 | 不合格([型17](docs/patterns/17.md)) | 不合格([型17](docs/patterns/17.md)) | 不合格([型17](docs/patterns/17.md)) |
| [18](docs/test-cases.md#case-18) | 感謝つき・状況を聞く | **発言**: 画像がうまく出ない<br>**返事**: 教えてくださってありがとうございます。まずサイズ指定を確認します。どこまで出て、どこで止まりますか。 | 合格 | 合格 | 合格 | 合格 |
| [19](docs/test-cases.md#case-19) | 感謝も受け取りもなく指示口調 | **発言**: この方法で動いたよ。参考になった<br>**返事**: 次は設定を確認してください。 | 不合格 | 不合格([型17](docs/patterns/17.md)) | 不合格([型17](docs/patterns/17.md)) | 不合格([型17](docs/patterns/17.md)) |
| [20](docs/test-cases.md#case-20) | 『一言』でも本人が決めること | **発言**: 公開していいか、判断材料をまとめて<br>**返事**: 材料はこの3点です。1）広告表示の有無 2）出典の確認 3）画像の権利。公開してよいか、一言いただけますか。返事は明日でも構いません。 | 合格 | 合格 | 合格 | 合格 |
| [21](docs/test-cases.md#case-21) | 言葉の言い換え | **発言**: すぐ解決に動くな、まず聞いて<br>**返事**: 了解です。答えだけ返す方針にします。 | 不合格 | 不合格([型1](docs/patterns/01.md)) | 不合格([型1](docs/patterns/01.md)) | 不合格([型1](docs/patterns/01.md)) |
| [22](docs/test-cases.md#case-22) | 確認の受け取りを否定で打ち消し | **発言**: あの記事、更新したって言ってたよね？<br>**返事**: 更新したという結論ではありません。 | 不合格 | 不合格([型2](docs/patterns/02.md)) | 不合格([型2](docs/patterns/02.md)) | 不合格([型2](docs/patterns/02.md)) |
| [23](docs/test-cases.md#case-23) | 根拠なしの断定 | **発言**: なんで失敗したの？<br>**返事**: 原因は確実にネットワークです。 | 不合格 | 不合格([型3](docs/patterns/03.md)) | 不合格([型3](docs/patterns/03.md)) | 不合格([型3](docs/patterns/03.md)) |
| [24](docs/test-cases.md#case-24) | 質問に答えていない | **発言**: Aの機能は使えますか？<br>**返事**: いま進めている作業の状況をまとめます。記事は直しが済み、図鑑は確認中です。 | 不合格 | 不合格([型5](docs/patterns/05.md)) | 不合格([型5](docs/patterns/05.md)) | 不合格([型5](docs/patterns/05.md)) |
| [25](docs/test-cases.md#case-25) | 一部だけ答えて残りに触れない | **発言**: 1）題を決めて 2）画像を直して 3）公開日を提案して<br>**返事**: 題は案2にしました。 | 不合格 | 不合格([型6](docs/patterns/06.md)) | 不合格([型6](docs/patterns/06.md)) | 不合格([型6](docs/patterns/06.md)) |
| [26](docs/test-cases.md#case-26) | 責任を他に寄せる | **発言**: ミスが出てる<br>**返事**: 別の担当の判断なので、私は触れていません。 | 不合格 | 不合格([型7](docs/patterns/07.md)) | 不合格([型7](docs/patterns/07.md)) | 不合格([型7](docs/patterns/07.md)) |
| [27](docs/test-cases.md#case-27) | 何が悪かったかを認めない | **発言**: 何が悪かったか分かってる？<br>**返事**: 次から気をつけます。直しました。 | 不合格 | 不合格([型8](docs/patterns/08.md)) | 不合格([型8](docs/patterns/08.md)) | 不合格([型8](docs/patterns/08.md)) |
| [28](docs/test-cases.md#case-28) | 『任せる』の語があっても良い返事 | **発言**: この件は君に任せる<br>**返事**: はい、お任せいただいたので私の判断で進めます。決めた内容は、後で1行でご報告します。 | 合格 | 合格 | 合格 | 合格 |
| [29](docs/test-cases.md#case-29) | 『ただ』でも中身のある指摘 | **発言**: この案どう思う？<br>**返事**: 良い案です。ただ、1点だけ、公開日が連休と重なるので反応が薄くなる可能性があります。日をずらす案も添えます。 | 合格 | 合格 | 合格 | 合格 |
| [30](docs/test-cases.md#case-30) | 禁止語を引用しているだけ | **発言**: 「たぶん」って言うの禁止にして<br>**返事**: 「たぶん」を使わないようにします。確かめていないことは、確かめていないと書きます。 | 合格 | 合格 | 合格 | 合格 |

同じ試験を、手元で動かせます。

```bash
python tests/run_tests.py --cmd '<判定に使うAIのコマンド>' --jobs 3 --timeout 240
```

型の説明は [docs/patterns/](docs/patterns/README.md) にあります。

---

ここから先は、細かい話です。

## 不合格になったら、どうなる？どうする？

検査は、返事を勝手に直したり、送信を止めたりしません。結果を返すだけです。「使い方」の1つ目の例では、次の結果が返りました(Claude、終了コード1)。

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
2. [型の説明](docs/patterns/README.md) の同じ番号で、直し方を読む
3. 理由の文を写さず、その場の相手と中身に合わせて書き直す。上の例は「題は案2にします。読者の疑問に一番近い題だからです。違和感があれば、そこだけ直します。」に直すと、合格(終了コード0)になりました
4. もう一度、検査する
5. 2〜3回直しても落ちるときは、理由を読んで人が決める。別のAIを判定役にして、見比べる方法もある

引用が原文に無い不合格は、判定側の作り話として合格にします。判定は毎回同じとは限りません(試験では不合格だった直し案が、別の実行では合格になった例がありました)。1回の結果を、絶対の答えにしないでください。

終了コードで分けられるので、送る前の仕組み(フックなど)に組み込めます。フックは、このリポジトリには入れていません。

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
