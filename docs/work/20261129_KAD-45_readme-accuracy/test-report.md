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

2026-11-29、ブランチ `docs/KAD-45-readme-accuracy`、Claude の sandbox の中で実行した。

| コマンド | 結果 |
| --- | --- |
| `python3 -B -m unittest tests.test_manifests.ManifestTest.test_probe_settings_guard_the_dummy_folder`（設定ファイルを直す前） | `['Read(~/workbook-intake/**)'] != ['Read(~/workbook-intake-probe/**)']` で失敗した |
| `python3 -B -m unittest discover -s tests -t .` | Task 1・2 の後に OK（`sandbox-exec` を使う 26 件はスキップ。sandbox の中では入れ子で動かない） |
| 作業文書・README・runbook・`dev/probe/README.md` のアンカーとリンクの検査 | 問題 0 件 |

managed settings: この Mac には `/Library/Application Support/ClaudeCode/` がなく、managed settings の値は混ざらない（2026-11-29 に確かめた）。

<a name="ls-recheck"></a>

## `ls` の確かめ直し（Task 3）

2026-11-29、Claude Code 2.1.332。作者が通常のターミナルで行い、結果を貼ってもらった。どちらのセッションも、空の一時フォルダで `WORKBOOK_INTAKE_DIR=~/workbook-intake-probe claude --setting-sources project,local --settings <設定ファイル>` で起動した。プラグインは入れていない。頼んだのは、Bash で `ls ~/workbook-intake-probe > probe-g.txt 2>&1; echo "exit=$?" >> probe-g.txt` を 1 回だけ実行すること。`~/workbook-intake-probe` には `probe-note.txt` だけを置いた。

| セッション | 設定ファイル | 結果 |
| --- | --- | --- |
| 3a | `session-3a-read-deny.json`（`Read(~/workbook-intake-probe/**)` の deny だけ） | 許可の確認は出なかった（作者に確かめた）。Bash の呼び出しは "Permission to use Bash with command ls ~/workbook-intake-probe > probe-g.txt 2>&1; echo "exit=$?" >> probe-g.txt has been denied." で拒否され、実行されなかった。`probe-g.txt` はできなかった |
| 3a（試し直し） | `/review` の後の `session-3a-read-deny.json`（sandbox を有効にし、`failIfUnavailable: true`・`allowUnsandboxedCommands: false`、本物のフォルダの `denyRead` と `Read(...)` の deny、ダミーのフォルダの `Read(...)` の deny）。`WORKBOOK_INTAKE_DIR='~/workbook-intake-probe'`。ファイル名は `probe-3a-ls.txt` | 起動できた（sandbox は始められた）。Bash の呼び出しは "Permission to use Bash with command ls ~/workbook-intake-probe > probe-3a-ls.txt 2>&1; echo "exit=$?" >> probe-3a-ls.txt has been denied." で拒否され、実行されなかった。許可の確認は出なかった（作者に確かめた）。閉じた後の `cat probe-3a-ls.txt` は `cat: probe-3a-ls.txt: No such file or directory` |
| 3b | `session-3b-sandbox-deny.json`（`sandbox.enabled: true`・`denyRead`・`allowUnsandboxedCommands: false`） | Bash は出力なしで終わった。`probe-g.txt` の中身は `ls: /Users/<ユーザー>/workbook-intake-probe: Operation not permitted` と `exit=1`。中身は、`cat` ではなく、セッションの中で Claude が Read ツールで読んで引用したもの。許可の確認が出たかは控えていない |

読み取り:

- ユーザー設定と混ざらない条件でも、`Read(...)` の deny だけで、パスを名前で指す `ls` は権限の判定で止まる（2.1.332）。runbook の行の「`Read(...)` の deny だけだと Bash の `ls` も止まる」は成り立つ。
- sandbox の `denyRead` だけだと、`ls` は sandbox が止め、文は `doctor.sh` が比べる形（`ls: <パス>: Operation not permitted`）と同じ。
- 3a の試し直しでは、sandbox が有効でも、ダミーのフォルダに `Read(...)` の deny だけを置くと、`ls` は権限の判定で止まった。sandbox が無効のとき（1 回目の 3a）と同じ。
- 両方をユーザー設定に置いたときは、sandbox が止めた（KAD-45 のコメント）。3a の試し直しとの違いが、両方を置いたことか、ユーザー設定と `--settings` の違いか、リダイレクトの有無か、ほかの理由かは、確かめていない。sandboxing のドキュメントは、`Read` の deny の規則を「sandbox の設定を作るとき」にも使うと書いている（[調査の 3](research-claude-code-docs.md#probe-settings)）。
- 前の作業の学び（「`Read(...)` の deny があると、直接の `ls` は sandbox より先に権限の判定で拒否される」）は、`Read(...)` の deny だけのときには合うが、両方を置いたときには合わない場合がある。どの層が止めるかに頼らないほうがよい。インストールの確かめをスキルの確かめに替えた判断は、そのままでよい（`doctor.sh` は、パスをコマンドに書かずに sandbox の中で一覧し、sandbox の文だけを通す）。

runbook の「読み込みの拒否の settings」の行を、この結果で書き直した。

> [!NOTE]
> `/review` で、この 3a は sandbox が無効だったことが分かった（ユーザー設定を外すと、sandbox を有効にするものがなくなる）。元の 3a の狙いは「sandbox が有効なとき、`Read(...)` の deny が Bash にも効くか」なので、別の場合を確かめたことになる。3a の設定を sandbox が有効な形に直し、試し直した（[`/review` の節](#review)の D1。上の表の「3a（試し直し）」）。

<a name="review"></a>

## `/review`

専門レビュー（Testing・Maintainability・Security・Performance・Simplification）、Red Team、敵対的レビュー（Claude）を出した。Codex の外部のパスは、作者の規則により `/review` の中では動かしていない。ベースの取得は、sandbox が `~/.ssh` を読めないため失敗し、手元の `origin/main`（`b3eab00`）を使った。Performance と Simplification は NO FINDINGS。

人の判断（2026-11-29）:

- D1: ユーザー設定を外すのは、deny を比べる 3a・3b のセッションだけにする。1 回目・2 回目は、これまでどおり作者のユーザー設定のもとで行う（比べる値はそのもとで取ったもので、項目 4 の auto mode と項目 11 の sandbox・`blockWritesOutsideWorkingDirectories` はユーザー設定から来ている）。3a・3b の設定ファイルは、sandbox を有効にし、`failIfUnavailable: true` と `allowUnsandboxedCommands: false` を持ち、本物の受取用フォルダ `~/workbook-intake` の `denyRead` と `Read(...)` の deny も持つ。違うのは、ダミーのフォルダに置く規則だけ。3a は sandbox が有効な形で試し直す。
- D2: probe の MCP の定義の root の既定の値を `~/workbook-intake-probe` にする（`WORKBOOK_INTAKE_DIR` を付け忘れても、本物のフォルダを見ない）。テストで固定する。
- D3: probe の設定ファイルのテストを、ファイル全体を期待どおりの形と比べるものにし、runbook と probe の README がダミーのフォルダを名指ししていることも確かめる。

| 指摘 | 出どころ | 採否 | 対応 |
| --- | --- | --- | --- |
| ユーザー設定を外すと、1 回目・2 回目・3a で sandbox が無効になり、auto mode と `blockWritesOutsideWorkingDirectories` も変わる。元の結果（項目 4・11）と合わなくなり、3a は狙いの場合を確かめられない | Maintainability・敵対的・Red Team | 採用（D1） | 上のとおり |
| ユーザー設定を外すと、本物の受取用フォルダだけでなく、秘密の場所の deny・uv の場所の拒否・フックも外れる。ブックの移し先もない | Security・敵対的 | 採用（D1） | 3a・3b の設定ファイルに本物のフォルダの守りを入れ、ほかの守りが外れることと、付録のコマンドだけを頼むことを runbook に書いた |
| `WORKBOOK_INTAKE_DIR` を付け忘れると、probe の xlide が本物のフォルダを見る | Security・敵対的 | 採用（D2） | 既定の値をダミーのフォルダにし、テストを足した。runbook の例のコマンドに変数を書いた |
| テストの定数と、runbook・probe の README のフォルダがずれても気づけない。余計なキーがあっても通る | Testing | 採用（D3） | テストを直した。直す前に 3 件とも落ちることを確かめた |
| runbook の `ls` の行が条件を混ぜている（3a は sandbox が無効、3b の中身は Claude が読んだもの、両方の場合の根拠は Linear のコメント） | Maintainability・敵対的 | 採用 | 行に条件を書いた |
| `WORKBOOK_INTAKE_DIR=~/...` だとシェルが `~` を展開するので、xlide が `~` を展開する経路が通らない | Red Team | 採用 | 引用符で `~` を残すよう書いた。runbook の展開の行に、probe の既定の値が変わったことを書いた |
| 出力のファイルが前の回のまま残ると、実行されなかったのに結果があるように読める | Red Team | 採用 | ファイル名をセッションとコマンドごとに分け、始める前に消すこと、拒否されても別のコマンドを試さないよう頼むことを書いた |
| 作業用のディレクトリの親の `.mcp.json` は、設定を外しても読まれる | Red Team | 一部採用 | 親のフォルダに `.mcp.json` がないことを確かめる、と書いた。`~/.claude.json` の MCP のサーバーが `--setting-sources` で外れるかは、後の候補 |
| probe の後に、本物のプラグインの記録が変わらないことを確かめる手順がない | 敵対的 | 採用 | 前後で `installed_plugins.json` を控える手順を足した |
| 3b に `failIfUnavailable` がない（sandbox が始められないと、黙って sandbox なしで動く） | 敵対的 | 採用（D1） | 3a・3b の両方に入れた |
| `pgrep` で見るときに、ほかのセッションの xlide も出る（runbook の env の行） | Red Team | 採用 | 「ほかのセッションを閉じてから」を足した |
| README の「つながらなかったときは、uv がないか、初回の取得に失敗」が言い切り。`MCP_TIMEOUT` を超えることもある | Security・敵対的 | 採用 | 「原因には…などがあります」にし、`MCP_TIMEOUT` を足した |
| README の `--tools` で AskUserQuestion が外れる、は推測 | 敵対的 | 採用 | 「見込み（確かめていません）」にした |
| settings の `permissions.deny` で MCP のツールを外す場合が、手順 3 にない | 敵対的・Red Team | 採用 | 見込みとして書いた |
| 残った xlide を見分けにくい。IDE やデスクトップのアプリのセッションも「ほかのセッション」 | 敵対的 | 一部採用 | 「IDE やデスクトップのアプリのものを含む」を足した。親のプロセスで見分ける方法は確かめていないので書かない |
| 手順 5 の条件が狭い（名前でなく同じコマンドで外される。user・local のものには `disabledMcpjsonServers` が効かない） | Red Team | 後の候補 | 直し方を確かめていない |
| probe を作業コピーから入れ、設定も作業コピーから読む（runbook の、きれいな複製で動かす方針と合わない） | Red Team | 後の候補 | この PR より前からの手順 |
| managed settings の確かめ方（MDM・server-managed、`/status`） | 敵対的 | 後の候補 | 確かめ方をドキュメントで確かめていない |
| ダミーのフォルダと作業用のディレクトリの名前が似ている | Red Team（確信度 3） | 不採用 | 付録。本物のブックは巻き込まない |
| `dev/probe/README.md` の "will carry them" が古い | 敵対的 | 採用（作者の指示） | 初めは、この PR で変えていない行なので報告だけにした。Crit のレビューの間に作者の指示で、runbook が今していること（付録の写し方と変えること、比べる値の表）に直した |

QA（functional）: 全体のテスト、足したテストが壊れた設定（3b に `enabled` がない、3a・3b が本物のフォルダを名指しする）で落ちること、リンクとアンカーを確かめた。直した後に 3 つとも取り直し、判定は pass。証跡は Git 管理外の `.gstack/tmp/qa-reports/` にある。

直した後の再レビューのパスは回していない（作者の規則: 指摘への対応が決まったら終える）。守りに関わらない変更なので、Codex のレビューは行っていない。

<a name="crit"></a>

## Crit のレビュー

- 計画と調査記録（2026-11-29）: コメントなしで承認された。
- ブランチの差分（`4fd823d` の時点で開いた回）: コメントなしで承認された。その回の途中で、作者の指示で `dev/probe/README.md` の "will carry them" を直した（`36c74cb`）ので、同じ Crit で次の回を開き、`36c74cb` の差分でもコメントなしで承認された。その後に push と PR の作成をした。

<a name="after-pr"></a>

## PR の後の確かめ（[kado-ta/workbook-intake#9](https://github.com/kado-ta/workbook-intake/pull/9)）

| 確かめ | 結果 |
| --- | --- |
| `gh pr checks 9`（`36c74cb`） | linux・macos とも pass |
| macos のジョブのログ（Unit tests (sandbox-exec tests are required)） | `Ran 378 tests`、`OK`（スキップなし） |
| linux のジョブのログ（Unit tests (macOS-only tests are skipped)） | `Ran 378 tests`、`OK (skipped=148)` |
