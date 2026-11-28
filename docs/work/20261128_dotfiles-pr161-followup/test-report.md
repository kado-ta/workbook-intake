---
status: done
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
| `.claude/settings.json` が実際のセッションで効くことを確かめていない | Red Team・敵対的 | 採用（D8） | PR の後に、起動し直して確かめた（[PR の後の確かめ](#after-pr)の 3）。2026-11-29 の Crit のレビューの後、作者のルートの `.claude/settings.local.json`（Git の管理外）を、`enabledMcpjsonServers: ["xlide"]` から `disabledMcpjsonServers: ["xlide"]` に置き換えた（作者が通常のターミナルで行い、Claude が中身を読んで確かめた）。main や古いコミットに切り替えるとルートの `.mcp.json` が戻り、main には `.claude/settings.json` もないため。このファイルは、サブフォルダで起動したセッションからも、リポジトリのルートのものが読まれる |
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

<a name="codex-2"></a>

### 2 回目（challenge、`codex exec`、2026-11-28T15:38:51Z、`f9acc1d`）

Codex は 25 件を挙げた。後退として挙げたのは 1 件（下の 1）。MCP の定義を移したことによる、ツール名・サーバーの識別・フックの対象の変化は見つからなかった、とある（移した後に起動して読み込むことは、まだ確かめていない、とも）。Codex は実機の Claude Code も全体のテストも動かしておらず、受取用フォルダとリポジトリの外は開いていない、と書いている。

採否の方針: この PR で足した文と、後退に当たるものを直す。この PR より前からの文とコードの指摘は、「後の候補」として残す（計画の範囲外の、フック・スキル・検査のコードの変更を含むため）。ドキュメントで確かめたのは 8・9・13・14・19（web-fetch で該当の節を読んだ。一部は取得したページの要約で、原文ではない）。

| # | 指摘 | 採否 | 理由・対応 |
| --- | --- | --- | --- |
| 1 | 後退: 前の README のとおり `.claude/settings.local.json` に必須の設定を書いていた人が、ユーザー設定に移すと、そのプロジェクトの `.claude/settings.json` の `sandbox.enabled: false` が勝つ | 採用 | 優先順位（local > project > user）どおり。1 つのプロジェクトの手順 3 に、local に書いた `sandbox.enabled: true` は残してよいこと（local は project に勝つ）を書いた |
| 2 | 推奨の完成形が 1 つのファイルの形だけで、分けて置いた人の置き場所がない | 採用 | 分けたときの置き場所を書いた。分けたときは、ほかのプロジェクトの Bash が sandbox の外で動くので、uv の場所の `denyWrite` が効かないことも書いた |
| 3 | 旧 `.mcp.json` のパスを直接使う起動方法やラッパーが動かなくなる | 一部採用 | リポジトリの中の手順は、runbook に移したことを書いた（`f9acc1d`）。dotfiles が旧パスを使っていないかを確かめることを、[dotfiles への引き継ぎ](plan.md#handoff)に足した |
| 4 | 版を上げないと、移したことが利用者に届かない | 採用（計画どおり） | 次の版で入る。runbook の確かめ直しの行に、次の版では旧版からの更新でも xlide が出ることを確かめる、と足した |
| 5 | 移した後の読み込み・識別・フックを、起動して確かめていない。最小版 2.1.295 も | 計画どおり | PR の後に人が確かめる（[Task 9](plan.md#task-9) の手順 5）。2.1.295 では確かめない。読めないときはプラグインの xlide が出ず、スキルは最初の確かめで止まる。出自が違えばフックは `not_plugin_server` で拒否する（Codex も同じ見立て） |
| 6 | 旧 checkout・worktree・未追跡のコピー・別の登録の xlide は残る | 不採用 | この PR の外の環境。追跡しているファイルからは消えた。ほかのプロジェクトの xlide は、[プロジェクトの xlide](../../../README.ja.md#project-xlide) の節が扱う |
| 7 | `/cd`・`--setting-sources`・`CLAUDE_CONFIG_DIR`・worktree で、確かめた場所と使う場所の設定が変わる | 不採用 | スキルは始まるたびに最初の確かめを行う。インストールの確かめは、設定が効くことの一度きりの確かめ |
| 8 | managed の `allowManagedPermissionRulesOnly: true` は、ほかの範囲の deny を使わない | 採用 | [settings-reference](https://code.claude.com/docs/en/settings-reference.md) で確かめた（要約）。この PR で足した「`Read(...)` の deny はどの範囲でも合算される」に、例外として書いた |
| 9 | `doctor.sh` は 1 回の一覧しか試さない。`allowUnsandboxedCommands` が既定の `true` だと、Bash の allow の規則に当たる再試行は、確認なしに sandbox の外で動く | 一部採用 | 後半は [sandboxing](https://code.claude.com/docs/en/sandboxing.md) の "A matching allow rule ... also approves the retry, so the command runs outside the sandbox with no prompt" で確かめ、推奨の設定の項目に書いた。必須にすることと `doctor.sh` の確かめを増やすことは、後の候補 |
| 10 | `doctor.sh` は PATH の `ls` と stderr の一致で判定する。sandbox 以外の拒否（macOS のプライバシーの保護など）でも `ok` になりうる | 不採用（後の候補） | 検査のコードの変更は範囲外。別の `ls` では `missing` になり、止まる側に倒れる。後半は確かめていない |
| 11 | ツールが使えないとき（MCP の接続待ち、`--safe-mode`、`disabledMcpServers` など）の診断が足りない | 不採用（後の候補） | この PR より前からのトラブルシューティング |
| 12 | `disableAllHooks` の説明（「推測」）が公式と合わない。mod がフックの拒否を上書きできる条件がある | 不採用（後の候補） | 該当の行はこの PR より前から。ドキュメントで確かめてから、別の作業で直す |
| 13 | settings の一部の値だけが捨てられる場合（Settings Warning） | 採用 | [settings](https://code.claude.com/docs/en/settings.md) の "Settings Warning: only individual entries fail ... Claude Code skips those values" で確かめた。インストールの確かめで、エラーに加えて警告でも直してから確かめ直す、とした |
| 14 | 通信は許可したドメインに固定されない。`failIfUnavailable` の説明が広い | 一部採用 | 通信の文（この PR で足した）を、権限のモードで変わること（`bypassPermissions` では確認なしに通る）に直した。`failIfUnavailable` の文はこの PR より前から（後の候補） |
| 15 | 別のフォルダの例が、拒否を足す前に起動する。推奨の拒否の移し方がない。ほかの場所が使う間に古い拒否を外す | 採用 | 例を、拒否を足してから起動する順にした。フォルダを変えるときは、推奨の設定の拒否も足すこと、古いフォルダの拒否は、ほかの場所が使わなくなってから外すことを書いた |
| 16 | `pgrep` の結果が、ほかのセッションの xlide と混ざる | 一部採用 | ほかの Claude Code のセッションを閉じてから確かめる、と書いた。フックと同じ検証を先に行うことは、後の候補 |
| 17 | 更新のための空のフォルダは、MCP やフックの隔離にならない | 不採用 | そのフォルダは取り直しのためのセッションで、隔離のためではない（解析もしない、と書いてある）。「読めない側に倒れる」はプラグインの xlide の話で、Bash と Read ツールは必須の設定が止める |
| 18 | 更新の途中で 1 か所だけ失敗したときの再開がない。`marketplace list` の SHA は複製やロードした版の証明ではない | 一部採用 | 失敗した場所で手順 4 をやり直すことを書いた。手順 5 で、各記録の `gitCommitSha` と `version` を見るので、`marketplace list` だけには頼っていない |
| 19 | `^{}` は注釈付きタグにしか効かない。`marketplace add` は宣言と違う取得元を拒否する | 一部採用 | add の説明を、[troubleshooting](https://code.claude.com/docs/en/plugins/troubleshooting.md) の "`claude plugin marketplace add` refuses the same mismatch" に合わせて直した。タグは runbook が注釈付きと決めているので、そのまま |
| 20 | 1 か所だけ外すと、user スコープのプラグインや既定のフォルダに切り替わる | 不採用 | 1 か所だけ外すときは、拒否と `disabledMcpjsonServers` を残すので、読めるようにはならない。フォルダが既定に戻るのは使い方の問題で、守りは変わらない |
| 21 | 最後に外すとき、残すブックの移し先が守られない。セッションを閉じる指示がない。残る設定がある | 採用 | 先にセッションを閉じること、Claude の作業ディレクトリの外に移すこと、ほかに残る設定（uv の場所の拒否、`sandbox`、マーケットプレイスの宣言）を書いた |
| 22 | probe の確かめ直しが、本物の受取用フォルダを使う。probe は検査なしで一部の読み取りを許す | 採用 | runbook に、確かめ直すあいだは `WORKBOOK_INTAKE_DIR` を、ダミーのブックだけの新しいフォルダにすることを書いた |
| 23 | probe の比べ方が、`Read(...)` の deny・`denyRead`・sandbox の寄与を切り分けられない | 不採用（記録済み・後の候補） | runbook の行に、作者のユーザー設定と合わせて試したこと、README の構成だけで同じかは確かめていないことを書いてある |
| 24 | 更新の試験の再実行で、別の名前を使うと後の手順が合わない。外すのが失敗しても消す | 採用 | 既にあるときは、別の名前にせず止める、とした。外すのが成功したときだけ消すように、`&&` でつないだ |
| 25 | `pgrep` で出た PID をすべて止める案内は、ほかのプロジェクトの xlide も止める | 不採用（後の候補） | この PR より前からの文 |

後の候補（この PR では直さない）: 9 の後半、10、11、12、14 の後半、16 の後半、23、25。PR の本文に挙げ、Issue にするかは人が決める。

<a name="after-pr"></a>

## PR の後の確かめ（[kado-ta/workbook-intake#6](https://github.com/kado-ta/workbook-intake/pull/6)）

[Task 9](plan.md#task-9) の手順 5 と D8。2026-11-29、Claude Code 2.1.332、ブランチの `7be7ac2`。作者が通常のターミナルで行い、出力を貼ってもらった。

| 確かめ | 結果 |
| --- | --- |
| 1. `mktemp -d` の空のフォルダで `claude --plugin-dir <リポジトリ>` を起動し、`/mcp` を見る | Plugin MCPs に `plugin:workbook-intake:xlide`（65 tools）がつながった。名前が `xlide` だけのサーバーはなかった |
| 1. 同じセッションで `xlide_doctor` を 1 回呼ぶ | PreToolUse のフックが `workbook-intake: wrong_caller` で拒否した。サーバーの診断の結果は返らなかった |
| 1. 通常のターミナルで `pgrep -fl 'xlide-mcp.*--read-only'` | 2 組（uvx と python）が出た。1 組の `--root` は、作者のユーザー設定の `env` の `WORKBOOK_INTAKE_DIR`（存在しないダミーのパス）だった。空のフォルダにはプロジェクトの `env` がないので、このセッションのものと見る。`mcp/xlide.json` の `${WORKBOOK_INTAKE_DIR:-~/workbook-intake}` は、ユーザー設定の値に展開された。もう 1 組は実際の受取用フォルダを root にしていて、閉じていなかったほかのセッションのものと見る（推測。どのセッションのものかは見分けていない） |

| 2. リポジトリの `hooks/` で `claude` を起動し、`/mcp` を見る | `xlide` は出なかった。プロジェクトの MCP サーバーの欄もなかった（出たのは、ユーザーの MCP、claude.ai、ほかのプラグインのものだけ） |
| 3. リポジトリのルートで `claude` を起動し、`/mcp` を見る（D8） | 2 と同じ。`xlide` は出なかった |

読み取り:

- プラグインの MCP の定義は、`plugin.json` の `mcpServers` が指す `mcp/xlide.json` から読まれる。サーバーの名前とツールの数は前と同じで（[research-plugin-behavior.md の項目 2](../20261124_workbook-intake/research-plugin-behavior.md) の 65 ツール）、フックの対象に入っている。
- このリポジトリでは、ルートでもサブフォルダでも、守りのないプロジェクトの xlide が見つからなくなった（Codex の 1 回目の指摘 1 の直しの確かめ）。2 と 3 では、ルートの `.claude/settings.json` と、作者の `.claude/settings.local.json` の `disabledMcpjsonServers` も効いているので、`.mcp.json` がないことだけの効果とは切り分けていない。追跡するファイルに `.mcp.json` がないことは、`tests/test_repository.py` が守る。
