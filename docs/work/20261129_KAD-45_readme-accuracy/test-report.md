---
status: in-progress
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
| 3b | `session-3b-sandbox-deny.json`（`sandbox.enabled: true`・`denyRead`・`allowUnsandboxedCommands: false`） | Bash は出力なしで終わった。`probe-g.txt` の中身は `ls: /Users/<ユーザー>/workbook-intake-probe: Operation not permitted` と `exit=1`。中身は、`cat` ではなく、セッションの中で Claude が Read ツールで読んで引用したもの。許可の確認が出たかは控えていない |

読み取り:

- ユーザー設定と混ざらない条件でも、`Read(...)` の deny だけで、パスを名前で指す `ls` は権限の判定で止まる（2.1.332）。runbook の行の「`Read(...)` の deny だけだと Bash の `ls` も止まる」は成り立つ。
- sandbox の `denyRead` だけだと、`ls` は sandbox が止め、文は `doctor.sh` が比べる形（`ls: <パス>: Operation not permitted`）と同じ。
- 両方を置いたときに sandbox が止めた（KAD-45 のコメント）ことと合わせると、sandbox が有効なときは、`Read(...)` の deny も sandbox の側で効き、権限の判定が先に止めるとは限らない見込み（推測）。sandboxing のドキュメントは、`Read` の deny の規則を「sandbox の設定を作るとき」に使うと書いている（[調査の 3](research-claude-code-docs.md#probe-settings)）。
- 前の作業の学び（「`Read(...)` の deny があると、直接の `ls` は sandbox より先に権限の判定で拒否される」）は、sandbox が無効のときには合うが、sandbox が有効で両方を置いたときには合わない見込み。インストールの確かめをスキルの確かめに替えた判断は、そのままでよい（`doctor.sh` は sandbox の文だけを通す）。

runbook の「読み込みの拒否の settings」の行を、この結果で書き直した。
