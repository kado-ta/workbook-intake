---
status: done
created: 2026-11-29
---

# 試験記録

<a name="related"></a>

## 関連

- 計画: [plan.md](plan.md)
- 調査: [research-claude-code-docs.md](research-claude-code-docs.md)

<a name="checks"></a>

## 手元の検査

2026-11-29、ブランチ `docs/KAD-44-sandbox-retry-and-mods`、Claude の sandbox の中で実行した。

| コマンド | 結果 |
| --- | --- |
| `python3 -B -m unittest tests.test_readme`（Task 1 のテストを足した直後） | `test_required_settings_turn_off_unsandboxed_retry` が `None is not False : README.md` で失敗した。ループは最初の失敗で止まるので、README.ja.md の分は、読んでキーがないことを確かめた。`/review` の QA で、日英それぞれで落ちることを確かめ直した（下） |
| `python3 -B -m unittest discover -s tests -t .` | Task 1・2 の後は 374 件 OK、`/review` の直しの後は 375 件 OK。どちらも `sandbox-exec` を使う 26 件はスキップ（sandbox の中では入れ子で動かない。理由はすべて同じことを確かめた） |
| `/review` の直しで足した `test_another_folder_example_matches_required_settings` | 直す前に、`README.md` の例にキーがないことで失敗した。直した後に通った |
| 作業文書と README のアンカーとリンクの検査（アンカーの一意・英小文字と数字とハイフンだけ・文書内と文書間の参照先） | 問題 0 件（`/review` の直しの後にも確かめた） |

Plan の Task 1 の手順 5 で挙げた 3 か所に加えて、推奨の設定の節の「分けて置く書き方」の文（日本語の 212 行付近、英語の 206 行付近）も、同じ分け方を指しているので直した。手順 7 は、既存の項目に足さず、別の項目にした（既存の項目が長いため）。

<a name="review"></a>

## `/review`

専門レビュー（Testing・Maintainability・Security・Performance・Simplification）、Red Team、敵対的レビュー（Claude）を出した。Codex の外部のパスは、作者の規則（Codex は人が通常のターミナルで動かす）により、`/review` の中では動かしていない。ベースの取得は、sandbox が `~/.ssh` を読めないため失敗し、手元の `origin/main`（`6f2504b`）を使った。

| 指摘 | 出どころ | 採否 | 対応 |
| --- | --- | --- | --- |
| 「別の受取用フォルダを使う」の必須の設定の例に `allowUnsandboxedCommands` がない。分け方の文も古い | Security・敵対的 | 採用（人の判断 D1: テストも足す） | 日英の例と文を直し、例が必須の設定の例と一致することを確かめるテストを足した |
| `disableAllHooks` の例外は、管理設定以外の settings のときだけ | コア・敵対的 | 採用 | 例外の範囲を書いた |
| guard は「既定で」読み込まれる。組織の mod・管理者の設定では上書きされうる。長期の `CLAUDE_CODE_OAUTH_TOKEN` でも読み込まれない | コア・Security・敵対的 | 採用 | mod の項目を直した |
| `/sandbox` の "Strict sandbox mode" の出典がない | Maintainability・Security・敵対的 | 採用 | 調査記録に原文を足し、README に出典を書いた。パネルでは何も選ばないこと（モードを選ぶと `.claude/settings.local.json` に保存される）を足した |
| Plan の行番号の参照が誤り（英語は main でも 348 行目） | コア・Maintainability | 採用 | 項目の位置と、main の SHA での行番号にした |
| mod 自身のコードは sandbox の外で動く。mod が自分で行うツールの呼び出しは、権限の規則で止まるとは限らない | 敵対的・Red Team | 採用 | sandboxing の "What runs outside the sandbox" の原文で確かめ、ほかの MCP サーバーとフックの項目に足した |
| `excludedCommands` の項目に auto mode がない。例が `python3` だけで狭い | 敵対的・Red Team | 採用 | auto mode の場合と、`uv`・`node`・`docker` などの例を足した |
| `failIfUnavailable` がないと、sandbox が起動できないときに sandbox なしで動く | 敵対的 | 一部採用（人の判断 D2） | 推奨のまま、制限に 1 文足した。必須にするかは後の候補 |
| 分けて置く書き方が、`sandbox` の値がキーごとに合わさる前提に立つ | 敵対的 | 採用（記録） | 調査記録に、支える原文（"a project's other sandbox settings still apply"）と、実機では確かめていないことを書いた。`/sandbox` を見る手順で検出できる |
| Read の確かめの段落に、mod の原因がない | 敵対的 | 採用 | 一文足した |
| ユーザー設定の `false` が勝つのは v2.1.285 以降 | 敵対的 | 採用 | 版を書いた |
| 外す手順の 4 が `allowUnsandboxedCommands` に触れない | 敵対的・Red Team | 採用 | 手順 4 に足した |
| 最後の確かめの言い換え（使い方の手順 1、フォルダを変える手順 2）に `/sandbox` がない | 敵対的・Red Team | 採用 | 2 か所とも直した |
| 前の README で設定した人への移行の案内がない。版が上がらない | Red Team | 一部採用 | 必須の設定の節に案内を足した。版を上げるのはリリースの作業（runbook）で、この PR ではしない |
| runbook の確かめ直しに、引用したドキュメントの節を読み直す行がない | Red Team（確信度 4） | 不採用 | 前の作業の [D3](../20261128_dotfiles-pr161-followup/plan.md#decision-undocumented) のとおり、runbook に足すのはドキュメントにない振る舞いだけ |

QA（functional）: 直した後に、全体のテスト、2 つの新しいテストが日英それぞれでキーを抜くと落ちること（README のコピーをメモリの中で変えて確かめた。ファイルは変えていない）、アンカーとリンクを取り直し、すべて期待どおりだった。証跡は Git 管理外の `.gstack/tmp/qa-reports/` にある。

直した後の再レビューのパスは回していない。作者の規則（指摘への対応が決まったらレビューを終える）に従い、代わりに Codex のレビューを提案する。

<a name="codex"></a>

## Codex のレビュー

<a name="codex-1"></a>

### 1 回目（`codex review --base main`、2026-11-28T18:41:19Z、`96f7cf7`）

作者が通常のターミナルで実行した。結果は `~/.codex/sessions` の記録の最終メッセージから読んだ。Codex の判定は "patch is incorrect"。Codex は README のテスト（17 件）と `git diff --check` を通したが、全体のテストは読み取り専用の環境で一時フォルダを作れず、完走していない、と書いている。challenge（`codex exec`）は実行していない。

| # | 指摘 | 採否 | 理由・対応 |
| --- | --- | --- | --- |
| 1 | P1: `/sandbox` の Overrides のタブは、`allowUnsandboxedCommands` が `true` でも "Strict sandbox mode" を選択肢として出す。表示の有無では確かめにならない | 採用 | Claude Code 2.1.332 の本体で確かめた。Overrides のタブは "Allow unsandboxed fallback" と "Strict sandbox mode" の 2 つの選択肢で、開いたときにカーソルが当たるのが今の値（`defaultFocusValue` が今の値）。設定が上位の設定で固定されているときは、選べない表示と "Current setting" の行になる。sandbox が無効なら "Sandbox is not enabled"。選ぶと `setSandboxSettings` が local settings（`.claude/settings.local.json`）に書く。インストールの手順 4 を、カーソルが "Strict sandbox mode" にあること（または "Current setting" が "Strict sandbox mode" であること）を見て、Enter を押さずに閉じる、に直した |
| 2 | P2: トラブルシューティングが、mod の件を guard が読み込まれない環境に限っている。組織の mod と管理者の設定も原因になる | 採用 | 制限の項目（`/review` で直した）と合わせた |
| 3 | P3: `disableAllHooks` は、設定の優先順位を当てた後の値で決まる。プロジェクトの `false` はユーザー設定の `true` より優先される | 採用 | [hooks](https://code.claude.com/docs/en/hooks.md) の "Disable or remove hooks" の原文（[調査の 2](research-claude-code-docs.md#disable-all-hooks)）と合う。トラブルシューティングの「どの設定ファイルでも設定されているとき」は、この作業の前からの文だが、同じ段落を直しているので合わせて直した。制限の項目にも書いた |

<a name="codex-2"></a>

### 2 回目（challenge、`codex exec`、2026-11-28T19:02:00Z、`96f7cf7` で始まり `7a845c1` まで読んだ）

PR を作った後に、作者が通常のターミナルで実行した。プロンプトは `tmp/kad-44-codex-challenge.md`（Git 管理外）。Codex は実機の Claude Code も全体のテストも動かしておらず、受取用フォルダとリポジトリの外は開いていない、と書いている。1 回目で直した点（Strict の表示、`disableAllHooks` の優先順位、組織の mod）は、直ったと確かめている。

採否の方針: この PR で足した文と、後退に当たるものを直す。この PR より前からの文とコードの指摘は、後の候補にする（前の作業の challenge と同じ）。`tool.call` の件は、mod の events と admin のページの原文で確かめた（web-fetch。mod が `next` を呼ばずに答えると、実際のツールも、プラグインの PreToolUse フックも動かない。guard が読み込まれていても止まらない）。

| # | 指摘 | 採否 | 理由・対応 |
| --- | --- | --- | --- |
| 1 | 後退: 分けて置く書き方でも、ユーザー設定の `false` は、自分で sandbox を有効にしたほかのプロジェクトにも効き、そこでの外でのやり直しが止まる。README の分け方の文から読み取りにくい | 採用 | インストールの冒頭の分け方の文に書いた |
| 2 | `/sandbox` の確かめで止まる場合（managed や `--settings` が `true`、`-p`・SDK では画面がない）の診断がない。2.1.295 の画面は確かめていない | 採用 | トラブルシューティングに、今の値が Strict でないときの原因と、対話のセッションで見ることを書いた。2.1.295 の画面は確かめていない（README は 2.1.332 で確かめたと書いている） |
| 3 | 外す手順で、`allowUnsandboxedCommands` と `failIfUnavailable` を消すかどうかがはっきりしない | 採用 | 使っていなければ消す、と書き、`failIfUnavailable` も足した |
| 4 | ユーザー設定の `false` が勝つのは project と local の `true` に対してだけ。`--setting-sources` や `CLAUDE_CONFIG_DIR` で、ユーザー設定が読まれないことがある | 不採用 | README は「プロジェクトの settings の `true` より優先」とだけ書いている。ユーザー設定が読まれない起動では、必須の設定の `Read(...)` の deny も読まれないので、スキルの Read の確かめで止まる（前の作業の challenge の 7 と同じ理由） |
| 5 | 分けて置く書き方での strict と admin-required の違い、managed の値との組み合わせ、`--settings` から移るときの注意 | 後の候補 | admin-required の説明はこの PR より前からの文 |
| 6 | 最初の確かめは、フォルダの中のすべてのファイルへの拒否を示さない（`allowRead`、狭い Read の deny、`filesystem.disabled`） | 後の候補 | `doctor.sh` とスキルの確かめの作り（コード）。狭い deny は制限に書いてある |
| 7 | `allowManagedPermissionRulesOnly` の下での直し方 | 後の候補 | この PR より前からの文 |
| 8 | `failIfUnavailable` の条件が足りない（明示の `false` も同じ。起動後の初期化の失敗は別） | 一部採用 | この PR で足した制限の文を「`failIfUnavailable: true` がないと」にした。推奨の設定の項目の文は、この PR より前から |
| 9 | 別のフォルダで、`env` の上書きや移るときの取り違えで、パスがずれる | 後の候補 | この PR より前からの節 |
| 10 | 最小の 2.1.295 と、2.1.299 の symlink の修正 | 後の候補 | 最小の版を上げるかの判断。この PR より前から |
| 11 | 外す手順の「外に移す」と、同意の記録が消えるという文 | 後の候補 | この PR より前からの文 |
| 12 | やり直しが確認なしに動く条件を、ask の規則などより強く書いている | 一部採用 | 必須の設定の説明に、`Bash(dangerouslyDisableSandbox:true)` の ask の規則があれば確認が出ることを書いた。インストールの冒頭の通信の文と、「パスを名前で指すコマンドは止まる」は、この PR より前から |
| 13 | トラブルシューティングの `allowManagedHooksOnly` に、強制したプラグインの例外がない | 採用 | 例外があることを書いた（同じ段落を直しているため） |
| 14 | guard はセッションの資格情報で決まる。関係のない managed settings と、版による違いは確かめていない | 変更なし | README は「Team か Enterprise のプランの `/login` で動くとき」と書いている。確かめていないことは調査記録にある |
| 15 | 「すべてを承認する mod なら止まり、一部なら見分けられない」は不正確（guard があれば全部を承認しても通る。`xlide_doctor` だけを承認する mod は見つかる） | 採用 | 「分かるのは、メインの会話からの `xlide_doctor` の拒否を上書きする mod だけ」に直した |
| 16 | mod は `tool.call` で先に答えられ、プラグインのフックが動かないまま結果が返る。使い方の節は、確認のプロンプトを「フックが動いていない」と言い切っている | 一部採用 | 原文で確かめた。そのとき xlide も動かないので、ブックを読む経路にはならず、スキルの確かめは結果が返って止まる。トラブルシューティングの原因に「mod が呼び出しに自分で答えた」を足した。使い方の節の文は、この PR より前から |
| 17 | 「推奨設定がない環境では」の文、「メインの会話からの呼び出しはフックが止める」に、前提が要る | 後の候補 | この PR より前からの文（前者は PR の本文にも挙げた） |
| 18 | 必須の設定の例が 1 つの形だけで、分ける人のためのファイルごとの断片がない。別のフォルダの節と分け方の節で、拒否の置き場所が合わない | 後の候補 | 例の形と別のフォルダの節は、この PR より前から |
| 19 | `denyWrite` の説明の日英の違い、「受取用フォルダは書き込みの範囲の外」 | 後の候補 | この PR より前からの文 |
| 20 | テストは最初の JSON しか見ない。節の JSON がなくなると、次の節の JSON を見る | 後の候補 | 既存のテストと同じ作り。直すなら既存のテストもまとめて直す |
| 21 | 別のフォルダの例の `false` を `0` にしても、辞書の比較では通る | 採用 | 型まで比べるよう、JSON に直して比べる形にした。日英それぞれで `0` にすると落ち、元に戻すと通ることを、README のコピーをメモリの中で変えて確かめた |
| 22 | 危険な変更が、例のあいだで一致していれば通る。同じキーを 2 回書いても通る | 不採用 | テストは例のあいだの食い違いを見るもので、内容の正しさは見ない。同じキーの重複は、推奨の設定の節で利用者に注意している |
| 23 | 文の約束（分ける場所、`/sandbox` の確かめ、外す手順）をテストしない | 不採用 | 文の言い回しを固定するテストは、言い回しを直すたびに壊れる。レビューで見る |

Codex はこの PR で 2 回使った。

<a name="crit"></a>

## Crit のレビュー

ブランチの差分（`7a845c1`）を `/crit-review` で開き、コメントなしで承認された。challenge の直しは、この承認の後なので、もう一度開く。

<a name="after-pr"></a>

## PR の後の確かめ（[kado-ta/workbook-intake#8](https://github.com/kado-ta/workbook-intake/pull/8)）

| 確かめ | 結果 |
| --- | --- |
| `gh pr checks 8`（`7a845c1`） | linux・macos とも pass |
| macos のジョブのログ（Unit tests (sandbox-exec tests are required)） | `Ran 375 tests`、`OK`（スキップなし。sandbox の中でスキップした 26 件も動いた） |
| linux のジョブのログ（Unit tests (macOS-only tests are skipped)） | `Ran 375 tests`、`OK (skipped=148)` |
| `gh pr checks 8`（`9040729`、作業文書だけの変更） | linux・macos とも pass |
| `gh pr checks 8`（`6ff4fa5`、challenge の直しの後。Crit で 2 回目の承認を受けてから push した） | linux・macos とも pass。macos は `Ran 375 tests`・`OK`（スキップなし）、linux は `Ran 375 tests`・`OK (skipped=148)` |
| PR の本文 | challenge を実行していないと書いていたので、`cc-safe-pr edit` で、challenge の採否と後の候補を書いた本文に直した |
