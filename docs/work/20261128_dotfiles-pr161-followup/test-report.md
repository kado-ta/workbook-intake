---
status: in-progress
created: 2026-11-28
---

# 試験記録

<a name="related"></a>

## 関連

- 計画: [plan.md](plan.md)（レビューで変えたことは[その節](plan.md#review-changes)）
- 調査: [research-path-escape.md](research-path-escape.md)、[research-plugin-update.md](research-plugin-update.md)

<a name="checks"></a>

## 手元の検査

2026-11-28、ブランチ `docs/dotfiles-161-followup`、Claude の sandbox の中で実行した。

| コマンド | 結果 |
| --- | --- |
| `python3 -B -m unittest discover -s tests -t .` | 各コミットの後に OK（`sandbox-exec` を使う 24 件はスキップ）。Task 9 の後は 372 件。Task 9 で足したテストは、移す前に失敗した（1 件の FAIL と 5 件の ERROR） |
| `claude plugin validate . --strict`、`claude plugin validate dev/probe/workbook-intake --strict` | Task 9 の後に、どちらも `Validation passed`（警告はアイコンがないことだけ） |
| 変えた文書のリンクとアンカーの検査（文書内と文書間の参照先・アンカーの一意） | 問題 0 件 |
| `tests/test_repository.py` の、ホームのパスを含まないことの検査 | OK（パスの試験のフォルダ名を `top` にしてから） |

`sandbox-exec` を使うテストは、sandbox の中では入れ子で動かないのでスキップされる。macOS の CI のジョブで動く。

<a name="review-1"></a>

## `/review` の 1 回目

専門レビュー（Testing・Maintainability・Security・Performance・Simplification）、Red Team、敵対的レビュー（Claude）を出した。Codex の外部のパスは、作者の規則（Codex は人が通常のターミナルで動かす）により、`/review` の中では動かしていない。QA の確かめ（全体のテスト、リンクの検査）は通った。

| 指摘 | 出どころ | 採否 | 対応 |
| --- | --- | --- | --- |
| インストールの最後の確かめ（`ls` が `Operation not permitted`）が誤り。`Read(...)` の deny があると直接の `ls` は権限の判定で先に拒否され、`denyRead` だけでも同じ文言になる | Security・Red Team・敵対的 | 採用（人の判断 D1） | スキル自身の最初の確かめに替えた（`d54ce88`） |
| 外す手順で、フックとプロジェクトの xlide の無効化を外してからフォルダを空にしている | Security・敵対的 | 採用（D2） | 空にすることを最初にした（`c64ae84`） |
| 1 つのプロジェクトで使うとき、拒否がそのプロジェクトにしか効かない（この PR より前から） | core・Red Team・敵対的 | 採用（D3） | ユーザー設定を勧める形にした（`4ee58d6`）。2 回目で説明を直した |
| 推奨の設定の例が必須のキーを含まず、貼ると必須の設定を上書きしうる | Red Team・敵対的 | 採用（D4） | 完成形にし、テストを足した（`6b531dd`） |
| 固定を動かす手順に、失敗したときの戻し方などがない | Red Team・敵対的 | 採用（D5） | 手順を足した（`15c8d68`） |
| ファイル 1 つを外へ移す経路を試していない | Red Team・敵対的 | 採用（D6） | 2 回目の試験で、拒否されることを確かめた（`faf0f16`、`be041d8`） |
| 英語版 README のアンカーと文書間のリンクのテストがない | Testing | 採用（D7） | テストを足した（`a1a81d0`） |
| `.claude/settings.json` が実際のセッションで効くことを確かめていない | Red Team・敵対的 | 採用（D8） | PR の後に、起動し直して確かめる（未完了） |
| 「どのツールにも書き換えさせない」の言い過ぎ、uv の環境変数、試したのが local スコープだけ、フォルダを移るときの書き方、runbook の表の限定、`env` の行の確かめ方、Plan のロールバックの説明 | core・各専門・Red Team・敵対的 | 採用（自動で直した） | `82176be` |
| ほかの MCP サーバーがファイルを読める、キャッシュの版を共有する | Security・Red Team | 付録（確信度 4 以下） | 2 回目で、ほかの MCP サーバーの件は制限に書いた |

<a name="review-2"></a>

## `/review` の 2 回目

1 回目と同じ構成で出した。QA の確かめ（全体のテスト、リンクの検査、スキルの確かめの順序）は通った。

| 指摘 | 出どころ | 採否 | 対応 |
| --- | --- | --- | --- |
| 「ユーザー設定に置けば、ほかのプロジェクトから読めず、ほかの作業も妨げない」は言い過ぎ。ユーザー設定の `sandbox.enabled: true` はすべてのプロジェクトの Bash に効き、プロジェクトの settings は sandbox を切れる（公式ドキュメントで確かめた） | Security・敵対的 | 採用（D9） | 影響を書き、`Read(...)` の deny だけをユーザー設定に置く分け方を示した（`9867eac`）。上書きは制限に書いた（`8c77f33`） |
| スキルの Step 0 の順序と、完成形の例をテストで守る | Testing | 採用（D10） | テストを足した（`d8791ef`） |
| 外す手順が、複数の場所に入れた場合を考えていない | Maintainability・Security・敵対的 | 採用（自動で直した） | `8c77f33` |
| インストールの確かめを新しいセッションで行い、3 つの結果を目で見る。sandbox の外で動かす許可を出さない。壊れた settings のまま続けない | Security・敵対的 | 採用（自動で直した） | `8c77f33` |
| Release の本文は書き換えられるので、SHA をタグから引く | Security・敵対的 | 採用（自動で直した） | `git ls-remote ... 'refs/tags/v<版>^{}'` で引けることを確かめてから書いた（`8c77f33`） |
| 固定を動かす手順の、user スコープの場合と行き止まり、セッションを閉じてから変えること | Red Team・敵対的 | 採用（自動で直した） | `8c77f33` |
| `sandbox.excludedCommands` に入れたコマンドは sandbox の外で動く | Red Team | 採用（自動で直した） | 制限に書いた（`8c77f33`） |
| パスの試験は `--settings`（admin-required）の条件で、出力はモデルが書き写したもの | Red Team・敵対的 | 採用（自動で直した） | runbook と調査の記録に書いた（`8c77f33`） |
| 英語版の言い切り、Plan の古い本文 | Maintainability・敵対的 | 採用 | `9867eac`、`8c77f33` |
| runbook の 95 行目の `--jq .object.sha` はタグのオブジェクトの SHA を返す | 敵対的 | 不採用 | 比べる相手の `git rev-parse v<版>` も、注釈付きタグではタグのオブジェクトの SHA を返す。同じものどうしを比べているので誤りではない |
| 記録の SHA は合っていても、キャッシュの中身が違う場合がありうる | Red Team | 付録（確信度 4） | 手順 1 で版を上げたリリースのタグを選ぶので、起きにくい |

gstack の規則では、直しを入れた回の後は、直しのない回が出るまで重ねる（ここまでの 2 回はどちらも直しを入れたので、収束していない）。作者の規則（レビューは指摘への対応が決まったら終える）に従って、3 回目は回さず、次の Codex のレビューを別のモデルによる確かめとする。

<a name="codex"></a>

## Codex のレビュー

作者が通常のターミナルで実行し、結果は `~/.codex/sessions` の記録の最終メッセージから読んだ（貼り付けには頼っていない）。

<a name="codex-1"></a>

### 1 回目（`codex review --base main`、2026-11-28T13:21:06Z、`033f125`）

Codex の判定は "patch is incorrect"（確信度 0.98）。変えたテスト 30 件は通り、全体のテストは読み取り専用の環境で一時フォルダを作れずに確かめられなかった、とある。

| # | 指摘（Codex の優先度） | 場所 | 採否 | 理由・対応 |
| --- | --- | --- | --- | --- |
| 1 | サブフォルダで起動すると、ルートの `.claude/settings.json` は読まれず、ルートの `.mcp.json` の xlide だけが見つかる。`.mcp.json` を自動で見つからない名前に移し、`plugin.json` の `mcpServers` から指す（P1） | `.claude/settings.json:2` | 採用（人の判断 D11） | 下の「指摘 1 の確かめ」で事実を確かめた。本物と probe の MCP の定義を `mcp/xlide.json` に移し、`plugin.json` の `mcpServers` から指した（[Task 9](plan.md#task-9)）。`.claude/settings.json` は二重の守りとして残した。README の固定を動かす手順 3 の「`.mcp.json` のない空のフォルダ」も、親のフォルダの `.mcp.json` も読まれることに合わせて直した。起動しての確かめは PR の後 |
| 2 | 1 か所だけ外すときに `disabledMcpjsonServers` を消すと、そのプロジェクトの xlide がフックなしで受取用フォルダを読める（P1） | `README.ja.md:274` | 採用 | 1 か所だけ外すときは `disabledMcpjsonServers` を残す、と直した。ユーザー設定の拒否が MCP サーバーに効かないことは、README の制限と同じ |
| 3 | フォルダを変えるとき、必須の設定を 2 つのファイルに分けた人が、どちらの拒否をどこで変えるかが書かれていない（P2） | `README.ja.md:228` | 採用 | 分けたときは、それぞれを置いたファイルで変えること、新しいフォルダの拒否は古いものと同じファイルに足すことを書いた |
| 4 | 更新の再試験の `mkdir -p` は既にあるフォルダも受け入れ、手順 E で中身ごと消す（P2） | `research-plugin-update.md:189` | 採用 | 確かめ直すときは `-p` なしの `mkdir` で始め、失敗したら別の名前で行う、と書いた。2 回目で使ったのは 1 回目に作ったフォルダ |
| 5 | 試験を途中でやめて手順 E に進むと、複製が古い SHA のまま残り、E が案内する `marketplace update` は `not found` で失敗する（P2） | `research-plugin-update.md:190` | 採用 | 2 回目の手順 A の結果と合う。E で、外して消す前に複製と `known_marketplaces.json` を確かめ、違えば対話のセッションで取り直させる順にした。直す前の E を 2 回目で使ったことも書いた |
| 6 | admin-required にしても sandbox は有効にならない。リポジトリの `enabled: false` を無視させるには、ユーザー設定の `enabled: true` も要る（P2） | `README.ja.md:346` | 採用 | [sandboxing](https://code.claude.com/docs/en/sandboxing.md) の "These settings don't turn the sandbox on, so set `enabled` as well." と、表の "`enabled`, `failIfUnavailable`: `false`, when the developer's `~/.claude/settings.json` sets `true`" で確かめた。リポジトリの settings に `.claude/settings.local.json` も入ることも書いた |

<a name="codex-1-finding-1"></a>

#### 指摘 1 の確かめ

- [settings](https://code.claude.com/docs/en/settings.md) の "Where Claude Code keeps the local file in a git repository": 共有の `.claude/settings.json` は、セッションの最初の作業ディレクトリから読む（"to use a file committed at the repository root, start Claude Code there"）。`.claude/settings.local.json` は、git のリポジトリのサブフォルダで起動しても、リポジトリのルートのものを読み書きする（v2.1.211 以降）。
- Claude Code 2.1.332 の本体: プロジェクトの範囲の MCP サーバーを読む処理（`case"project"`）は、作業ディレクトリからファイルシステムのルートの手前まで親のフォルダをたどり、それぞれの `.mcp.json` を読む（条件によって外すフォルダがあるが、その条件は読み切っていない）。ドキュメントの [mcp](https://code.claude.com/docs/en/mcp.md) には、親のフォルダを探すことは書かれていない。
- そのため、このリポジトリのサブフォルダ（`hooks/` など）で起動すると、ルートの `.mcp.json` の xlide はプロジェクトのサーバーとして見つかり、ルートの `disabledMcpjsonServers` は効かない。作者のルートの `.claude/settings.local.json` は `enabledMcpjsonServers` に `xlide` を持つので（D8 で消す予定）、今はサブフォルダのセッションでも承認なしに有効になる見込み（推測。起動しては確かめていない）。
- 同じことが `dev/probe/workbook-intake/.mcp.json`（同じ `--root` の xlide）にもある。そのフォルダで起動すると、そこの `.mcp.json` とルートの `.mcp.json` の両方が見つかる。
- Codex の直し方の前提: [manifest-reference](https://code.claude.com/docs/en/plugins/manifest-reference.md) の `mcpServers` は `.json` のファイルのパスを取り、プラグインのルートの `.mcp.json` と合わせて読む。本体でも、2 つは同じ読み込みの処理を通る。
