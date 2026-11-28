---
status: in-progress
created: 2026-11-28
---

# kado-ta/dotfiles#161 の知見を取り込む計画

<a name="related"></a>

## 関連

- きっかけ: [kado-ta/dotfiles#161](https://github.com/kado-ta/dotfiles/pull/161)（作者の dotfiles に、このプラグインを local スコープで入れる PR）
- 調査: [research-path-escape.md](research-path-escape.md)（パスの規則から外れる経路）、[research-plugin-update.md](research-plugin-update.md)（SHA の固定を動かしたときの更新）
- 前の作業: [docs/work/20261124_workbook-intake/](../20261124_workbook-intake/)
- 変える文書: [README.ja.md](../../../README.ja.md)、[README.md](../../../README.md)、[docs/runbooks/maintenance.md](../../runbooks/maintenance.md)

<a name="goal"></a>

## 目的

dotfiles の PR で分かったことのうち、このプラグインの利用者と保守者に当てはまるものを、README（日英）と runbook に取り込む。あわせて、このリポジトリを開いたときに、ルートの `.mcp.json` の xlide が守りのない MCP サーバーとして動かないようにする。

<a name="done"></a>

## 完了条件

1. `.claude/settings.json` が `disabledMcpjsonServers` に `xlide` を持つ。これを確かめるテストが、ファイルを置く前に失敗し、置いた後に通る。Codex のレビューの後に足した条件（[Task 9](#task-9)）: リポジトリが `.mcp.json` を追跡せず、本物と probe のプラグインの `plugin.json` が `mcpServers` で MCP の定義のファイルを指す。これを確かめるテストが、移す前に失敗し、移した後に通る。PR の後に、`--plugin-dir` で読み込んだプラグインの xlide が `/mcp` に出ることを、人が確かめる。
2. README の推奨の設定に JSON の例があり、受取用フォルダの `Edit` の deny と、uv の場所の `denyWrite`・`Edit` の deny を含む。これを確かめるテストが、直す前に失敗し、直した後に通る（日英の両方）。
3. README（日英）に Task 3〜6 の内容がある。英語版と日本語版で節の数と順序がそろう（`tests/test_readme.py`）。`README.ja.md` と runbook のアンカーが一意で、文書内リンクの参照先がある。
4. runbook の「版を上げる手順」の最後の項目が、固定を動かす手順になっている。「前提を確かめ直す手順」の表に、Task 4・6・7 の行がある。
5. `python3 -B -m unittest discover -s tests -t .` が通る（sandbox の中では、`sandbox-exec` を使うテストはスキップされる）。PR の CI（linux と macOS のジョブ）が通る。

<a name="out-of-scope"></a>

## 範囲外

- フック・スキル・検査のコードの変更。パスの規則から外れる経路は見つからなかった（[research-path-escape.md のまとめ](research-path-escape.md#conclusion)）。
- 確かめきれていないことの追加の試験: 裏の取り直しが起動から何秒で動くか。食い違いのあいだ、ほかのプロジェクトでプラグインの読み込みが止まるか。README と runbook には「確かめていない」と書く。
- dotfiles の直し。別のリポジトリで、別の作業にする（[dotfiles への引き継ぎ](#handoff)）。

<a name="decisions"></a>

## 決めたこと

<a name="decision-project-xlide"></a>

### D1. ルートの `.mcp.json` の xlide を、リポジトリの設定で止める

ルートの `.mcp.json` は、プラグインの MCP の定義である。しかし、このリポジトリで Claude Code を起動すると、プロジェクトの MCP サーバーとしても読み込まれる。root は `${WORKBOOK_INTAKE_DIR:-~/workbook-intake}` なので、この変数がなければ既定の受取用フォルダを指す。このプロジェクトでプラグインが有効でなければ、フックは動かない。そのため、承認すると守りのない xlide になる。

文章の注意ではなく設定で止める（2026-11-28 の人の判断）。[mcp](https://code.claude.com/docs/en/mcp.md) に "A `disabledMcpjsonServers` entry in any settings file still rejects the server." とあり、信頼していないフォルダでも効く。このキーが対象にするのは `.mcp.json` のサーバーで、プラグインのサーバーは別のキー（`disabledMcpServers`）の対象。`disabledMcpjsonServers: ["xlide"]` でもプラグインの xlide が残ることは、前の調査で確かめた（[research-plugin-behavior.md の項目 2](../20261124_workbook-intake/research-plugin-behavior.md)）。

影響: このリポジトリのセッションでは、プロジェクトの xlide（`mcp__xlide__*`）が使えなくなる。テストは xlide を使わない。

> [!NOTE]
> Codex のレビューで、この設定はリポジトリのルートで起動したセッションにしか効かないことが分かった。Claude Code は `.claude/settings.json` を起動したフォルダからだけ読み、`.mcp.json` は起動したフォルダとすべての親のフォルダから読む。そのため、MCP の定義を `.mcp.json` から移す（[Task 9](#task-9)、2026-11-29 の人の判断）。この設定は、`.mcp.json` を誤って足したときの二重の守りとして残す。

<a name="decision-edit-deny"></a>

### D2. 受取用フォルダの `Edit` の deny は、NotebookEdit のために勧める

[permissions](https://code.claude.com/docs/en/permissions.md) によると、`Read` の deny は、同じパスへの Edit・Write ツールの書き込み（新しいファイルの作成を含む）も止める。止めないのは NotebookEdit だけで、ドキュメントは "add an `Edit` deny rule for paths no tool may change" と勧める。必須の設定の `Read(~/workbook-intake/**)` で、Edit・Write はすでに止まっている。そのため、`Edit` の deny は推奨にとどめ、理由は NotebookEdit と書く。

uv の場所には `Read` の deny がない。そのため、`~` で起動したセッションから Edit・Write ツールで書かせないには、`Edit` の deny が要る。

<a name="decision-undocumented"></a>

### D3. ドキュメントにない振る舞いは、runbook の確かめ直しに足す

README に書く次の振る舞いは、公式ドキュメントに書かれていない。runbook の「前提を確かめ直す手順」の表に足して、Claude Code を更新したときに確かめ直す。

- プロジェクトの `.claude/settings.local.json` の `env` が、プラグインの `.mcp.json` の `${WORKBOOK_INTAKE_DIR}` に届く（Task 4）
- 固定の `ref` を変えた後の振る舞い（Task 6）
- sandbox が、`denyRead` のフォルダとその親の名前の変更と、中のファイルのハードリンクを拒否する（Task 7）

<a name="tasks"></a>

## タスク

各タスクを 1 コミットにする。コミットメッセージは英語（AGENTS.md）。README は日本語版と英語版を同じコミットで直す。

<a name="task-1"></a>

### Task 1. ルートの `.mcp.json` の xlide を止める（D1）

1. `tests/test_repository.py` に、`.claude/settings.json` を読み、`disabledMcpjsonServers` に `xlide` があることを確かめるテストを足す。実行して、ファイルがないために失敗することを確かめる。
2. `.claude/settings.json` を置く。sandbox は Claude がこのファイルに書くことを止めるので、人が通常のターミナルで作る。

   ```json
   {
     "disabledMcpjsonServers": ["xlide"]
   }
   ```

3. テストが通ることを確かめて、コミットする（`chore:`）。

<a name="task-2"></a>

### Task 2. 推奨の設定に `Edit` の deny と uv の守りを足す（2・3 の項目、D2）

> [!NOTE]
> `/review` の後、例は必須の設定と合わせた完成形に直した。[レビューで変えたこと](#review-changes)を見る。

1. `tests/test_readme.py` にテストを足す。日英の README のそれぞれで、`<a name="recommended-settings"></a>` の後の最初の JSON の例が JSON として読め、次を含むことを確かめる。実行して失敗することを確かめる。
   - `permissions.deny` の `Edit(~/workbook-intake/**)`、`Edit(~/.cache/uv/**)`、`Edit(~/.local/share/uv/**)`
   - `sandbox.filesystem.denyWrite` の `~/workbook-intake`、`~/.cache/uv`、`~/.local/share/uv`
2. 推奨の設定の見出しの前に `<a name="recommended-settings"></a>` を置く（日英）。
3. 今の箇条書き（`allowUnsandboxedCommands`・`failIfUnavailable`・`denyWrite`）を残し、まとめて足せる JSON の例を置く。

   ```json
   {
     "sandbox": {
       "allowUnsandboxedCommands": false,
       "failIfUnavailable": true,
       "filesystem": {
         "denyWrite": ["~/workbook-intake", "~/.cache/uv", "~/.local/share/uv"]
       }
     },
     "permissions": {
       "deny": ["Edit(~/workbook-intake/**)", "Edit(~/.cache/uv/**)", "Edit(~/.local/share/uv/**)"]
     }
   }
   ```

4. 箇条書きに、次の 2 つを足す。
   - 受取用フォルダの `Edit` の deny: 理由は D2 のとおり（Edit・Write は `Read` の deny で止まる。NotebookEdit のため）。
   - uv の場所: `~/.cache/uv` は uv のキャッシュで、xlide のコードがここにある。`~/.local/share/uv` には、uv が入れる Python（`uv python dir`）とツール（`uv tool dir`）がある。xlide は、ここのコードを sandbox の外で、利用者の権限で動かす。`~` で起動したセッションでは sandbox からここに書けるので、`denyWrite` と `Edit` の deny で止める。場所が違う環境に備えて、`uv cache dir; uv python dir; uv tool dir` で確かめるよう書く。
5. 「制限」の uv の項目（xlide は uv のキャッシュから動く、の項目）を、推奨の設定を指すように直す。`uvx` 自身と、uv 以外で入れた Python（mise など）の場所は、この設定では守れないことを足す。
6. 「書き方は、動かして確かめた例ではなく」の注記を、実際に確かめたものに合わせて直す。2026-11-28 の試験で、`denyWrite` と `Edit(...)` を `--settings` で渡して使った（[research-path-escape.md](research-path-escape.md)）。`failIfUnavailable` は確かめていない。
7. テストが通ることを確かめて、コミットする（`docs:`）。

<a name="task-3"></a>

### Task 3. ブックを置く前に、拒否を確かめる手順を足す（4 の項目）

> [!NOTE]
> `/review` の後、確かめは `ls` からスキル自身の最初の確かめに替えた。[レビューで変えたこと](#review-changes)を見る。

1. 「すべてのプロジェクトで使う」と「1 つのプロジェクトで使う」の最後に、次の手順を足す（日英）。
   - 必須の設定を足したら、Claude Code を起動し直す。
   - ファイルを受取用フォルダに置く前に、Claude に `ls ~/workbook-intake` を実行させ、`Operation not permitted` で失敗することを確かめる。sandbox の外で動かす許可を求められたら、許可しない。
2. 「使い方」の手順 1 に、インストールの最後の確かめが通ってから置く、と書く。
3. コミットする（`docs:`）。

<a name="task-4"></a>

### Task 4. 1 つのプロジェクトで使うときの、フォルダの指し方を足す（5 の項目、D3）

1. 「別の受取用フォルダを使う」に、2 つ目の方法を足す（日英）。1 つのプロジェクトで使うときは、シェルの `export` の代わりに、そのプロジェクトの `.claude/settings.local.json` の `env` に `WORKBOOK_INTAKE_DIR` を書ける。
   - 理由: シェルの `export` は、そのシェルから起動したすべてのセッションに効き、ほかのプロジェクトの MCP の定義の `${WORKBOOK_INTAKE_DIR}` にも届く。
   - 確かめたこと: プロジェクトの `env` はユーザー設定より優先され、Bash・フック・プロジェクトとプラグインの `.mcp.json` に届いた（Claude Code 2.1.332、kado-ta/dotfiles#161）。ドキュメントには書かれていない。
   - 確かめ方: 起動した後、通常のターミナルで `pgrep -fl 'xlide-mcp.*--read-only'` を実行し、`--root` が指したフォルダになっていることを確かめる。
   - 届かないとき: xlide の root が既定のフォルダになり、フックが見るフォルダとずれるので、読み取りは失敗する（読めない側に倒れる。推測）。
   - `~` の扱い: Claude Code は `env` の `~` を展開しない。フックと `doctor.sh` は自分で展開し（`hooks/intake_common.py:202`、`scripts/doctor.sh:21-24`）、xlide には既定値と同じ形で渡る。
2. runbook の「前提を確かめ直す手順」の表に、この振る舞いの行を足す。
3. コミットする（`docs:`）。

<a name="task-5"></a>

### Task 5. 受取用フォルダを変える順序と、外す手順を足す（6 の項目）

> [!NOTE]
> `/review` の後、外す手順はフォルダを空にすることから始め、1 か所だけ外す場合を分けた。[レビューで変えたこと](#review-changes)を見る。

1. 「別の受取用フォルダを使う」に、フォルダを変えるときの順序を足す（日英）。
   1. 新しいフォルダの拒否を足す。古いフォルダの拒否は残す。
   2. Claude Code を起動し直し、新しいフォルダで Task 3 の `ls` の確かめが通ってから、ファイルを移す。
   3. 古いフォルダが空になってから、古いフォルダの拒否を外す。
   - 理由: 拒否が効く前に移すと、そのあいだ守られない。古いフォルダが空になる前に拒否を外すと、残ったファイルが守られなくなる。
2. インストールの節の終わり（「使い方」の前）に、「プラグインを外す」の節を足す（日英。アンカーは `uninstall`）。
   - `claude plugin uninstall workbook-intake@workbook-intake --scope <入れたスコープ>`。`--scope` を省くと `user` が対象になる（[plugins/cli-reference](https://code.claude.com/docs/en/plugins/cli-reference.md)）。
   - 最後に入れていた場所から外すと、確認の記録も消える。残すときは `--keep-data` を付ける（利用上の注意の 6 を指す）。
   - 自分で足した設定（`env`、`disabledMcpjsonServers`）を消す。
   - 必須と推奨の拒否は、受取用フォルダを空にしてから消す。
3. コミットする（`docs:`）。

<a name="task-6"></a>

### Task 6. 固定を新しいコミットに動かす手順を足す（8 の項目、D3）

1. 「確かめたコミットに固定する」の後に、「固定を新しいコミットに動かす」の節を足す（日英。アンカーは `pin-update`）。内容は [research-plugin-update.md のまとめ](research-plugin-update.md#conclusion)のとおり（Claude Code 2.1.332 で確かめた）。
   1. 今の SHA から新しいコミットまでの差分を読む。
   2. settings の `ref` を新しい SHA にする。
   3. Claude Code を対話で起動し、メッセージを 1 つ送ってから開いたままにする。`claude plugin marketplace list` が `workbook-intake` を新しい SHA で示すまで待つ。示すまでは、`claude plugin marketplace update` も `claude plugin update` も `not found` で失敗する。そのあいだ、このマーケットプレイスから入れたプラグインが読み込まれないことがある（ドキュメントの "added but ignored"。確かめていない）。
   4. 入れたプロジェクト（または user スコープ）ごとに `claude plugin update workbook-intake@workbook-intake --scope <入れたスコープ>` を実行し、セッションを起動し直す。
   5. `~/.claude/plugins/installed_plugins.json` の記録の `version` と `gitCommitSha` で確かめる。
2. 「メンテナンス」の「SHA を動かす前に、差分を読んでください」から、この節を指す（日英）。
3. runbook の「版を上げる手順」の最後の項目（自分の settings の SHA の固定を更新する）を、この節の手順に従う形に直す。入れたすべてのプロジェクトで更新することと、`jq` で記録を確かめることを書く。
4. runbook の「前提を確かめ直す手順」の表に、固定を動かしたときの振る舞いの行を足す。確かめ方は research-plugin-update.md の手順を指す。
5. コミットする（`docs:`）。

<a name="task-7"></a>

### Task 7. パスの規則から外れないことを、確かめ直しの対象にする（7 の結果、D3）

1. runbook の「前提を確かめ直す手順」の表に、sandbox が `denyRead` のフォルダとその親の名前の変更と、中のファイルのハードリンクを拒否し、symlink 越しに書いた規則が実体に効く、という行を足す。確かめ方は research-path-escape.md の手順を指す。
2. 表の前の「比べる値（2026-11-25、Claude Code 2.1.331 で確かめた値）」を、行ごとに確かめた日と版が分かる形に直す。
3. コミットする（`docs:`）。

<a name="task-8"></a>

### Task 8. 確かめと、PR の前のレビュー

1. `python3 -B -m unittest discover -s tests -t . -v` を実行する。
2. `README.ja.md` と runbook の文書内リンクとアンカーを確かめる（`tests/test_readme.py` の `test_internal_anchors_exist_and_are_unique`）。英語版の文書内リンクも同じように確かめる。
3. `/review` でブランチの差分をレビューし、指摘の採否を決めて直す。
4. セキュリティの守りの説明を変えるので、Codex のレビューを提案する（コマンドは人に渡す）。
5. `/crit-review` でブランチの差分を開き、承認を得てから、`cc-safe-push` と `cc-safe-pr` で PR を作る。PR の本文は英語（AGENTS.md）。
6. `gh pr checks` で CI を確かめる。

<a name="task-9"></a>

### Task 9. プラグインの MCP の定義を `.mcp.json` から移す（Codex のレビューの指摘 1）

このリポジトリのサブフォルダで起動したセッションでは、ルートの `.claude/settings.json` が読まれず、ルートの `.mcp.json` の xlide だけがプロジェクトのサーバーとして見つかる。`dev/probe/workbook-intake/.mcp.json` も同じ。確かめたことは[試験記録](test-report.md#codex-1-finding-1)にある。

1. テストを足して、失敗することを確かめる。
   - `tests/test_repository.py`: 追跡しているファイルに、名前が `.mcp.json` のものがない。
   - `tests/test_manifests.py`: 本物と probe の `plugin.json` の `mcpServers` が `./mcp/xlide.json` で、そのファイルが今の固定の値を持つ。今の `.mcp.json` を読むテスト（`test_manifests.py` と `tests/test_guard_xlide.py` の許可リストの版のテスト）は、新しい場所を読む。
2. `git mv .mcp.json mcp/xlide.json`、`git mv dev/probe/workbook-intake/.mcp.json dev/probe/workbook-intake/mcp/xlide.json` で移し、両方の `plugin.json` に `"mcpServers": "./mcp/xlide.json"` を足す。中身の形（`{"mcpServers": {...}}`）は変えない。Claude Code 2.1.332 は、プラグインのルートの `.mcp.json` と `mcpServers` が指すファイルを同じ処理で読み、`mcpServers` の鍵があればその中を使う。
3. `.mcp.json` に触れている文を直す: README（日英）の固定の制限と、`env` が届くことの説明、runbook の版を上げる手順・Python の版の確かめ・確かめ直しの手順と表、`deps/requirements.txt` と `.github/dependabot.yml` のコメント、`.claude/settings.json` のテストのコメント。終わった作業文書は直さない（runbook に、移したことを書く）。
4. `claude plugin validate . --strict` と `claude plugin validate dev/probe/workbook-intake --strict` が通ることを確かめる。
5. PR の後（D8 と一緒に）、人が通常のターミナルで確かめる: 空のフォルダで `claude --plugin-dir <リポジトリ>` を起動し、`/mcp` に `plugin:workbook-intake:xlide` が出ること。`pgrep -fl 'xlide-mcp.*--read-only'` の `--root` が受取用フォルダになっていること。リポジトリの `hooks/` で `claude` を起動し、`/mcp` にプロジェクトの `xlide` が出ないこと。
6. コミットする（`fix:`）。プラグインの版は上げない（利用者の環境での振る舞いは変わらない見込みで、次の版を出すときに入る）。

<a name="review-changes"></a>

## レビューで変えたこと

`/review`（2026-11-28、2 回）の指摘で、計画から次のとおり変えた。

- インストールの最後の確かめ（Task 3）: `ls` が `Operation not permitted` で失敗すること、をやめ、スキル自身の最初の確かめ（`doctor.sh`、Read の確かめ、フックの確かめ）がファイルの名前を尋ねるところまで進むこと、にした。`Read(...)` の deny があると、直接の `ls` は権限の判定で先に拒否され、`denyRead` だけでも `Operation not permitted` になるので、合否が逆になるため（[research-plugin-behavior.md の項目 12](../20261124_workbook-intake/research-plugin-behavior.md)）。2 回目の後、新しいセッションで行うことと、3 つの結果を目で確かめることを足した。
- 必須の設定の置き場所: プラグインの範囲にかかわらず、ユーザー設定を勧める形にした。1 つのプロジェクトの設定にだけ書くと、ほかのプロジェクトのセッションから受取用フォルダを読めるため。2 回目の後、ユーザー設定の `sandbox.enabled: true` がすべてのプロジェクトの Bash に効くことを書き、それを望まないときは `Read(...)` の deny だけをユーザー設定に置き、`sandbox` の 2 つを使うプロジェクトに置く分け方を示した（2026-11-28 の人の判断）。プロジェクトの settings が sandbox を切れることは制限に書いた。
- 推奨の設定の例（Task 2）: 必須の設定と合わせた完成形にした。同じキーを 2 回書くと、後のものだけが効くため。
- 外す手順（Task 5）: フォルダを空にすることから始め、ほかの場所に入れたまま 1 か所だけ外す場合を分けた。
- 固定を動かす手順（Task 6）: タグから SHA を引くこと、セッションを閉じてから `ref` を変えること、`.mcp.json` のない空のフォルダで取り直すこと、うまくいかないときに `marketplace remove`・`add` を使わないこと、`gitCommitSha` が設定した SHA と一致することを確かめること、を足した。
- テスト: 英語版 README のアンカーと文書間のリンク、推奨の設定の例が必須の値を含むこと、を足した。
- パスの試験の 2 回目: ファイル 1 つを外へ移す経路と、`denyRead` だけのフォルダの親の名前の変更を試し、どちらも拒否された（[research-path-escape.md の 2 回目](research-path-escape.md#run-2)）。

Codex のレビュー（1 回目、2026-11-28）の指摘で、次を変えた（[試験記録](test-report.md#codex-1)）。

- プラグインの MCP の定義を `.mcp.json` から移す（[Task 9](#task-9)。2026-11-29 の人の判断）。
- 1 か所だけ外すときは `disabledMcpjsonServers` を残す。フォルダを変えるときは、分けて置いた拒否をそれぞれのファイルで変える。admin-required は sandbox を有効にしないことを、制限に書いた。
- 更新の試験の手順: 確かめ直すときは `-p` なしの `mkdir` で始める。手順 E は、外して消す前に、複製と登録の記録が新しい SHA であることを確かめる。

Codex の challenge（2 回目、2026-11-28）の指摘で、この PR で足した文と後退に当たるものを直した（[試験記録](test-report.md#codex-2)）。この PR より前からの文とコードの指摘は、後の候補として試験記録に残した。

<a name="rollback"></a>

## ロールバック

文書とテストと `.claude/settings.json` を変え、Task 9 でプラグインの MCP の定義の場所を変える。戻すときは、PR の merge commit を revert する。Task 9 で移した先を Claude Code が読めないと、プラグインの xlide が出ず、スキルは最初の確かめ（フックの確かめ）で止まる（読めない側に倒れる）。Task 9 だけを戻すと、サブフォルダで起動したセッションで、ルートの `.mcp.json` の xlide がまた見つかる。Task 1 だけを戻すと、このリポジトリのセッションで、プロジェクトの xlide がまた読み込まれうる。local の settings（`.claude/settings.local.json` の `enabledMcpjsonServers`）で承認していれば、承認を求めずに読み込まれる（`/review` の Red Team と敵対的レビューの指摘）。

<a name="handoff"></a>

## dotfiles への引き継ぎ（別の作業）

dotfiles のリポジトリで起動したセッションで行う。このリポジトリからは書けない。

- `claude/README.md` の「守りの外に残るもの」: 「受取用フォルダの親を動かして、規則のパスから外せる見込み（試していない）」は、Claude Code 2.1.332 では起きなかった（[research-path-escape.md](research-path-escape.md)）。symlink の Mac で使わない、という項目も、規則が実体に効くことに合わせて見直せる。
- `claude/README.md` の「プラグインの版を上げる」の手順 3: 起動し直すだけでは足りない。メッセージを 1 つ送ってセッションを開いたままにし、`claude plugin marketplace list` が新しい SHA を示してから `claude plugin update` を実行する。示すまでは `marketplace update` も `plugin update` も `not found` で失敗する（[research-plugin-update.md](research-plugin-update.md)）。「SHA を変えた後に、この手順で入れ替わることは、まだ試していない」は、試した結果に直す。
- `update-skills.sh` が、`ref` を変えた直後（食い違いのあいだ）にどう動くかは確かめていない。
- このリポジトリの MCP の定義は、`.mcp.json` から `mcp/xlide.json` に移した（[Task 9](#task-9)）。dotfiles の README・スクリプト・settings が、このリポジトリの `.mcp.json` のパスを直接使っていないかを確かめる（Codex の 2 回目の指摘 3）。
