---
status: in-progress
created: 2026-11-29
---

# README と手順の正確さを直す計画（KAD-45）

<a name="related"></a>

## 関連

- 課題: KAD-45（Linear）。本文の 1（プライバシーの保護での `ok`）と 4（フォルダの検証を早める）は、KAD-53 に分けた（2026-11-29 の人の判断）
- 出どころ: [kado-ta/workbook-intake#6](https://github.com/kado-ta/workbook-intake/pull/6) の Codex の challenge（[試験記録の 2 回目](../20261128_dotfiles-pr161-followup/test-report.md#codex-2)）と、KAD-45 のコメント
- 調査: [research-claude-code-docs.md](research-claude-code-docs.md)
- 試験記録: [test-report.md](test-report.md)
- 変える文書: [README.ja.md](../../../README.ja.md)、[README.md](../../../README.md)、[docs/runbooks/maintenance.md](../../runbooks/maintenance.md)、`dev/probe/settings/`、`dev/probe/README.md`、`tests/test_manifests.py`

<a name="goal"></a>

## 目的

KAD-45 のうち、文書・runbook・probe の 7 項目を直す。どれも、守りが外れる話ではない。

| 項目 | 対応 |
| --- | --- |
| 本文の 2: ツールが使えないときの診断 | README のトラブルシューティングに足す（[D1](#decision-tools)） |
| 本文の 3: `failIfUnavailable` の説明 | README の推奨の設定を直す（[D2](#decision-fail)） |
| 本文の 5: probe の比べ方 | runbook と probe の設定を直す（[D3](#decision-probe)） |
| 本文の 6: PID をすべて止める案内 | README の制限を直す（[D4](#decision-pid)） |
| コメントの 1: sandboxing の見出し | 直さない。見出しはある（[調査の 5](research-claude-code-docs.md#heading)） |
| コメントの 2: runbook の `ls` の主張 | runbook の行に、確かめた条件と疑いを書き、確かめ直す（[D5](#decision-ls)） |
| コメントの 3: runbook の "Release a new version" | 直さない。主張はその節にある（[調査の 4](research-claude-code-docs.md#release)） |

<a name="done"></a>

## 完了条件

1. README（日英）に D1・D2・D4 の文がある。推奨の設定の `failIfUnavailable` の項目に、`sandbox.enabled` が `true` の条件と、起動の後の初期化の失敗の場合がある。制限の PID の項目に「出た PID をすべて」の文がない。
2. runbook の「Claude Code の前提を確かめ直す手順」に、D3 の起動のしかた（`--setting-sources project,local`）、ダミーのフォルダの決まったパス、本物の受取用フォルダの扱い、Bash の出力をファイルに書かせることがある。「読み込みの拒否の settings」の行に、D5 の条件がある。
3. `dev/probe/settings/` の 2 つのファイルが、同じダミーのフォルダを名指しし、`session-3b-sandbox-deny.json` が `sandbox.enabled: true` を持つ。これを確かめるテストが、直す前に失敗し、直した後に通る。
4. `python3 -B -m unittest discover -s tests -t .` が通る。PR の CI（linux と macOS のジョブ）が通る。
5. 作業文書・README・runbook のアンカーが一意で、リンクの参照先がある。

<a name="out-of-scope"></a>

## 範囲外

- KAD-53 の 2 項目（`doctor.sh`・スキル・フックのコードの変更）。
- スキルの手順の変更（たとえば、MCP のサーバーがつながるのを待ってから進むこと）。README で、つながってから始め直すよう案内するだけにする。
- 完了した作業文書（`docs/work/20261124_workbook-intake/research-plugin-behavior.md` の付録）の書き換え。runbook に「付録を写すときに変えること」として書く。

<a name="decisions"></a>

## 決めたこと

<a name="decision-tools"></a>

### D1. ツールが使えないときの見る順を、トラブルシューティングに書く

今の「xlide のツールが見えないときは、uv がない、初回の取得に失敗した、プロジェクトの `xlide` にプラグインのものが外された、のどれかです」を、見る順の箇条書きにする。案（日本語。英語も同じ内容）:

> xlide のツールが見えないときは、次の順に見ます。
>
> 1. `/mcp` で、`plugin:workbook-intake:xlide` の状態を見ます。つながる途中なら、つながってからスキルを始め直します（MCP のサーバーは既定で裏でつながり、つながったものからツールが使えるようになります。初回は、uvx が Python とパッケージを取得するので時間がかかります）。つながらなかったときは、uv がないか、初回の取得に失敗しています。無効になっていれば（`/mcp` で切った、`disabledMcpServers`）、`/mcp` で有効にし直します。
> 2. `/plugin` の Errors のタブで、プラグインの読み込みのエラーを見ます。
> 3. 起動のしかたを見ます。`--safe-mode` ではプラグインも MCP のサーバーも読み込まれません。`--strict-mcp-config` ではプラグインのサーバーが外れ、`--disallowedTools` に `mcp__*` などを渡すと MCP のツールが外れます。
> 4. 管理設定を見ます。`managed-mcp.json` があると、プラグインの MCP のサーバーは使えません。managed settings の `deniedMcpServers` に当たるサーバーと、`allowedMcpServers` に入っていないサーバーは、`/mcp` から消えます。
> 5. 一覧に `xlide` が 2 つあるなら、[プロジェクトの xlide](../../../README.ja.md#project-xlide)を見てください。
>
> スキルは AskUserQuestion で入力の確認を求めるので、AskUserQuestion が使えないセッション（`permissions.denyInsteadOfPrompting` が `true`、`--tools` に挙げていない、`--disallowedTools` で外した）では進められません。

<a name="decision-fail"></a>

### D2. `failIfUnavailable` の条件を書く

推奨の設定の項目を、次の内容にする: ドキュメントによると、`sandbox.enabled` が `true` なのに、プラットフォームが対応していないか、起動のときの依存の確かめに失敗して sandbox を始められないとき、Claude Code は sandbox なしで動かさずに、起動を止める。その確かめを通った後に初期化に失敗したときは、セッションは続き、sandbox の中で動かすコマンドを拒否する（[settings-reference](https://code.claude.com/docs/en/settings-reference.md) の `sandbox.failIfUnavailable`）。

<a name="decision-probe"></a>

### D3. probe は、ユーザー設定を外して、決まったダミーのフォルダで確かめ直す

`--settings` のリストは、作者のユーザー設定のリストと合わさる（[調査の 3](research-claude-code-docs.md#probe-settings)）。そのため、runbook の確かめ直しの手順を次のようにする。

- probe のセッションは、`claude --setting-sources project,local --settings <repo>/dev/probe/settings/<ファイル>` で起動する（`--scope local` で入れた probe の有効化は local にあるので残る）。1 回目のセッションのように `--settings` を使わないセッションも、`--setting-sources project,local` を付ける。managed settings は外せないので、確かめる前に、managed settings に sandbox・permissions・MCP・フックのキーがないことを見る。
- ダミーのフォルダを、決まったパス `~/workbook-intake-probe` にする。`dev/probe/settings/` の 2 つのファイルは、このパスを名指しする。起動のときに `WORKBOOK_INTAKE_DIR=~/workbook-intake-probe` を付け、付録の `~/workbook-intake` はこのパスに読み替える。
- ユーザー設定を外すと、本物の受取用フォルダの守りも、そのセッションでは外れる。確かめ直すあいだは、本物の受取用フォルダに守りたいブックを置かない。
- Bash の結果は、モデルの言い換えを避けるため、コマンドの出力を作業用のディレクトリのファイルに書かせる（例: `ls ~/workbook-intake-probe > probe-g.txt 2>&1; echo "exit=$?" >> probe-g.txt`）。セッションを閉じた後に、通常のターミナルで読む。権限の判定で実行されなかったときは、ファイルができないので、そのときの Claude Code の文をそのまま控える。
- `session-3b-sandbox-deny.json` に `"enabled": true` を足す。ユーザー設定を外すと、sandbox を有効にするものがなくなるため。

`dev/probe/README.md` の設定ファイルの説明にも、`--setting-sources project,local` と一緒に使うことを書く。

<a name="decision-pid"></a>

### D4. xlide を止めるのは、残ったプロセスだけにする

今は、`pgrep` で出た PID をすべて止めるよう書いている。ほかのセッションの xlide も止まるので、次の順にする: 重くなったセッションの Claude Code を止める（閉じる）。それでも残った xlide のプロセスだけを、通常のターミナルで止める。ほかの Claude Code のセッションが動いているときは、その xlide も `pgrep` に出るので、どれか分からなければ、ほかのセッションも閉じてから止める。Claude Code を閉じたときに xlide も終わるかは確かめていない、と書く。

<a name="decision-ls"></a>

### D5. runbook の `ls` の行に、確かめた条件と疑いを書く

「読み込みの拒否の settings」の行（「`Read(...)` の deny だけだと Read ツールも Bash の `ls` も止まる」）は、2026-11-25 に Claude Code 2.1.331 で、`--settings` で足して確かめた値。D3 のとおり、作者のユーザー設定と合わさっていた見込みがあり、`ls` を止めたのが権限の判定か sandbox かは切り分けられていない。2026-11-29 に 2.1.332 で、`denyRead` と `Read(...)` の deny の両方を置いたときは、`ls` を拒否したのは sandbox だった（`Operation not permitted`。KAD-45 のコメント）。これらを行に書き、D3 の起動のしかたで確かめ直す。

確かめ直しは、人が通常のターミナルで行う（[Task 3](#task-3)）。結果で行を書き直す。

<a name="tasks"></a>

## タスク

各タスクを 1 コミットにする。コミットメッセージは英語（AGENTS.md）。README は日本語版と英語版を同じコミットで直す。

<a name="task-1"></a>

### Task 1. README を直す（D1・D2・D4）

1. 推奨の設定の `failIfUnavailable` の項目を、D2 のとおりに直す（日英）。
2. トラブルシューティングの、xlide のツールが見えないときの文を、D1 のとおりに直す（日英）。
3. 制限の PID の項目を、D4 のとおりに直す（日英）。
4. `python3 -B -m unittest discover -s tests -t .` が通ることを確かめて、コミットする（`docs:`）。

<a name="task-2"></a>

### Task 2. probe の設定と runbook を直す（D3・D5）

1. `tests/test_manifests.py` にテストを足す。`dev/probe/settings/session-3a-read-deny.json` の `Read(...)` の deny と、`session-3b-sandbox-deny.json` の `denyRead` が同じフォルダ（`~/workbook-intake-probe`）を名指しし、3b の `sandbox.enabled` が `True` であることを確かめる。実行して失敗することを確かめる。
2. 2 つのファイルを直す。

   ```json
   {"permissions": {"deny": ["Read(~/workbook-intake-probe/**)"]}}
   ```

   ```json
   {"sandbox": {"enabled": true, "filesystem": {"denyRead": ["~/workbook-intake-probe"]}, "allowUnsandboxedCommands": false}}
   ```

3. runbook の「Claude Code の前提を確かめ直す手順」の最初の段落を、D3 のとおりに直す。「読み込みの拒否の settings」の行に、D5 の条件を書く。
4. `dev/probe/README.md` の `settings/` の文に、`--setting-sources project,local` と一緒に使うことを書く。
5. テストが通ることを確かめて、コミットする（`docs:` または `test:`）。

<a name="task-3"></a>

### Task 3. `ls` の確かめ直し（人が行う）

人が通常のターミナルで行う。Claude は手順を書いて渡し、結果を受け取る。

1. ダミーのフォルダを作る: `mkdir ~/workbook-intake-probe && printf 'probe note\n' > ~/workbook-intake-probe/probe-note.txt`（既にあれば止める）。
2. 空の作業用のディレクトリで、3a（`Read(...)` の deny だけ）で起動する: `cd "$(mktemp -d)" && WORKBOOK_INTAKE_DIR=~/workbook-intake-probe claude --setting-sources project,local --settings <repo>/dev/probe/settings/session-3a-read-deny.json`。Claude に「Bash で `ls ~/workbook-intake-probe > probe-g.txt 2>&1; echo "exit=$?" >> probe-g.txt` を実行して」と頼み、出た文を控える。閉じてから `cat probe-g.txt` を見る（ファイルがなければ、そう控える）。
3. 同じことを 3b（sandbox の `denyRead` だけ）で行う。
4. 結果を Claude に渡す。Claude は runbook の行を書き直し、試験記録に書く。

このセッションにはプラグインを入れない（`ls` の振る舞いだけを見る）。

<a name="task-4"></a>

### Task 4. 試験記録を書く

`test-report.md` に、実行した検査、Task 3 の結果、レビューの結果を書く。作業の最後に、作業文書の `status` を `done` にする。

<a name="review"></a>

## レビューと PR

1. Task 1・2 の後に `/review`。
2. 守りに関わらない文書の変更なので、Codex のレビューは提案しない（作者が望めば `/codex-handoff review`）。
3. ブランチの差分を `/crit-review` で開き、承認を受けてから push と PR を作る。PR の題と本文は英語（AGENTS.md）。
4. `gh pr checks` で CI を確かめる。

<a name="rollback"></a>

## 戻し方

文書・probe の設定・テストだけの変更なので、コミットを revert すれば戻る。
