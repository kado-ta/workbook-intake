---
status: in-progress
created: 2026-11-29
---

# sandbox の外でのやり直しと mod の件を README に取り込む計画

<a name="related"></a>

## 関連

- 課題: KAD-44（Linear）「sandbox の外でのやり直しと mod が、守りを外しうるかを確かめる」
- 出どころ: [kado-ta/workbook-intake#6](https://github.com/kado-ta/workbook-intake/pull/6) の Codex の challenge の指摘 9 の後半と 12（[試験記録の 2 回目](../20261128_dotfiles-pr161-followup/test-report.md#codex-2)）
- 調査: [research-claude-code-docs.md](research-claude-code-docs.md)（公式ドキュメントの引用）
- 試験記録: [test-report.md](test-report.md)
- 変える文書: [README.ja.md](../../../README.ja.md)、[README.md](../../../README.md)、`tests/test_readme.py`

<a name="goal"></a>

## 目的

公式ドキュメントで確かめた次の 2 つを、README（日英）の必須の設定・制限・トラブルシューティングに取り込む。

1. 既定の `allowUnsandboxedCommands: true` では、sandbox の中で失敗したコマンドの、sandbox の外でのやり直しが、確認なしに動きうる（[調査の 1](research-claude-code-docs.md#unsandboxed-retry)）。
2. `disableAllHooks` はプラグインのフックも止める。組み込みの guard が読み込まれない環境では、利用者が入れた mod が、このプラグインのフックの拒否を上書きできる（[調査の 2](research-claude-code-docs.md#disable-all-hooks)、[調査の 3](research-claude-code-docs.md#mods)）。

<a name="done"></a>

## 完了条件

1. `tests/test_readme.py` に足すテストが、必須の設定の JSON の `sandbox.allowUnsandboxedCommands` が `false` であることを日英で確かめる。README を直す前に失敗し、直した後に通る。既存の `test_recommended_settings_example_keeps_required_settings` も通る（完成形の例は、すでにこのキーを持つ）。
2. README（日英）に、[D1](#decision-required)〜[D3](#decision-disable-all-hooks) の文がある。推奨の設定の箇条書きに `allowUnsandboxedCommands` の項目がない。制限の `disableAllHooks` の項目に「推測」の文がない。
3. `python3 -B -m unittest discover -s tests -t .` が通る（sandbox の中では、`sandbox-exec` を使うテストはスキップされる）。PR の CI（linux と macOS のジョブ）が通る。
4. 作業文書と README のアンカーが一意で、文書内と文書間のリンクの参照先がある（README は `tests/test_readme.py` が見る。作業文書は手で確かめる）。

<a name="out-of-scope"></a>

## 範囲外

- スキル・フック・`doctor.sh` のコードの変更。
- スキルで `allowUnsandboxedCommands` を確かめること（`doctor.sh` を `dangerouslyDisableSandbox: true` 付きで呼ぶ案）。モデルが引数を付けるか、最初の呼び出しでも同じ流れになるかを、実機で確かめる必要がある。後の候補として PR の本文に挙げる。
- 組み込みの guard を読み込ませるために、自分の Mac に managed settings を置く方法。管理者の権限が要り、関係のないキーだけの managed settings で guard が読み込まれるかはドキュメントにない。後の候補。
- runbook の「前提を確かめ直す手順」。今回取り込むのはドキュメントに書かれた振る舞いで、前の作業の [D3](../20261128_dotfiles-pr161-followup/plan.md#decision-undocumented)（ドキュメントにない振る舞いを足す）に当たらない。
- 制限の「推奨設定がない環境では、スキルを通らない使い方で…読めます」の言い回し（制限の 3 つ目の項目。main の `6f2504b` では `README.ja.md:352`、`README.md:348`）。「必須の設定」の誤りに見えるが、この作業の前からの文なので、報告だけにする。

<a name="decisions"></a>

## 決めたこと

<a name="decision-required"></a>

### D1. `allowUnsandboxedCommands: false` を必須にし、文書で求める

2026-11-29 の人の判断。既定の `true` では、やり直しは、allow の規則に当たるとき、`bypassPermissions` のモード、auto mode の分類器が通したときに、確認なしに sandbox の外で動く。スクリプトの中でファイルを開くコマンド（`python3 -c ...` など）は `Read(...)` の deny では止まらないので、受取用フォルダを読める。`false` なら、`dangerouslyDisableSandbox` は無視される。

選ばなかった案:

- スキルでも確かめる: 実機の確かめが要る（[範囲外](#out-of-scope)）。
- `Bash(dangerouslyDisableSandbox:true)` の ask の規則: やり直しは残るが、人が確認で断ることに頼る。guard が読み込まれない環境では、mod の承認がこの確認を飛ばせる（[調査の 3](research-claude-code-docs.md#mods) の 9）。
- 推奨のまま、制限に書く: auto mode と広い allow の規則は珍しくないので、既定で外れる側に倒れる。

置き場所: どちらの書き方でも `~/.claude/settings.json` に置く。ユーザー設定の `false` がプロジェクトの `true` より優先されることは、ドキュメントにある（v2.1.285 以降）。project と local の `false` の扱い（Scope の "with a limit on project and local settings"）は読んだ範囲になく、頼らない。sandbox をプロジェクトで有効にする分け方でも、このキーだけでは sandbox は有効にならない（"While the sandbox is running" の条件付きで書かれている）。代わりに、ほかのプロジェクトが自分で sandbox を有効にしたとき、そこでもやり直しができなくなる。

影響: 必須の設定を `~/.claude/settings.json` に書いた人は、すべてのプロジェクトで、sandbox の外でのやり直しができなくなる。sandbox の中で動かないツールは `excludedCommands` に足すことになるが、そこに足したコマンドは sandbox の外で動く。ファイルを開けるコマンド（`python3` など）を足さないよう、制限に書く。

スキルの最初の確かめでは、この設定を確かめられない。ドキュメントによると、`/sandbox` の Overrides のタブに Strict sandbox mode と出るので（[settings-reference](https://code.claude.com/docs/en/settings-reference.md) の `sandbox.allowUnsandboxedCommands`）、インストールの最後の確かめで、人がそれを見る。

> [!NOTE]
> Codex のレビューで、Overrides のタブは "Strict sandbox mode" を選択肢として必ず出すので、表示の有無では確かめにならないことが分かった（Claude Code 2.1.332 の本体で確かめた。[試験記録](test-report.md#codex-1)）。手順は、開いたときにカーソルが当たっている今の値を見る、に変えた。

<a name="decision-mods"></a>

### D2. mod の件は、制限とトラブルシューティングに書く

2026-11-29 の人の判断。プラグインからは、mod を見分けることも止めることもできない。止める設定（`disableAllHooks`）は、このプラグインのフックも止める。guard の options は管理設定でしか効かない。

書くこと:

- 組み込みの guard が読み込まれない環境（managed settings・`managed-mcp.json`・Team か Enterprise の `/login` のどれもない。個人のプランのログインや API キー）では、ツールの呼び出しを承認する mod（`tool.check` で `allow` を返すもの）が、このプラグインのフックの拒否と、deny の規則が拒否する呼び出しの一部を上書きできる。
- ツールの呼び出しを承認する mod を入れないこと。
- すべての呼び出しを承認する mod は、スキルの最初の確かめ（`xlide_doctor` の `wrong_caller`）で止まる。一部の呼び出しだけを承認する mod は見分けられない。
- トラブルシューティングの「`xlide_doctor` の結果が返った」原因に、mod の承認を足す。

スキルの手順は変えない。`xlide_doctor` の結果が返れば止まる、という今の振る舞いで足りる。

<a name="decision-disable-all-hooks"></a>

### D3. `disableAllHooks` の文をドキュメントに合わせる

「プラグインのフックも止まる見込みです（推測で、確かめていません）」を、ドキュメントの記述にする。管理設定以外の settings の `disableAllHooks` は、プラグインのフックを止める。止まらないのは、管理設定のフック、Agent SDK のフック、管理設定の `enabledPlugins` で強制したプラグインのフック。`allowManagedHooksOnly` の文にも、強制したプラグインの例外を足す。

<a name="tasks"></a>

## タスク

各タスクを 1 コミットにする。コミットメッセージは英語（AGENTS.md）。README は日本語版と英語版を同じコミットで直す。

<a name="task-1"></a>

### Task 1. `allowUnsandboxedCommands: false` を必須にする（D1）

1. `tests/test_readme.py` に `test_required_settings_turn_off_unsandboxed_retry` を足す。日英の README で、`<a name="required-settings"></a>` の後の最初の JSON の `sandbox.allowUnsandboxedCommands` が `False` であることを確かめる。実行して、日英とも失敗することを確かめる。
2. 必須の設定の JSON を次にする（日英）。

   ```json
   {
     "sandbox": {
       "enabled": true,
       "allowUnsandboxedCommands": false,
       "filesystem": {
         "denyRead": ["~/workbook-intake"]
       }
     },
     "permissions": {
       "deny": ["Read(~/workbook-intake/**)"]
     }
   }
   ```

3. 必須の設定の説明に、次を足す（日本語の案。英語も同じ内容）。
   - `allowUnsandboxedCommands: false` は、sandbox の中で失敗したコマンドを、Claude が sandbox の外でやり直せないようにする。既定の `true` のままだと、やり直しは、Bash の allow の規則（例: `Bash(python3 *)`）に当たるとき、`bypassPermissions` のモード、auto mode の分類器が通したときに、確認なしに sandbox の外で動く（[sandboxing](https://code.claude.com/docs/en/sandboxing.md) の "The unsandboxed retry escape hatch"）。スクリプトの中でファイルを開くコマンドは、`Read(...)` の deny では止まらない。
   - ユーザー設定の `false` は、プロジェクトの settings の `true` より優先される（[settings-reference](https://code.claude.com/docs/en/settings-reference.md) の `sandbox.allowUnsandboxedCommands`）。この設定があっても、`excludedCommands` に当たるコマンドは sandbox の外で動く（[制限](../../../README.ja.md#limitations)）。
   - スキルの最初の確かめは、この設定を確かめられない。
   - `~/.claude/settings.json` に書くと、すべてのプロジェクトで、sandbox の外でのやり直しができなくなる。
4. 推奨の設定の箇条書きから、`allowUnsandboxedCommands` の項目を消す。完成形の JSON の例と、最後の「これらのキーは…にあります」の文は、そのまま残す。
5. インストールの、分けて置く書き方の 3 か所（日本語の 57 行・62 行の表・104 行、英語の 53 行・58 行・100 行）を、ユーザー設定に置くのは「`Read(...)` の deny と `sandbox.allowUnsandboxedCommands`」、プロジェクトに置くのは「`sandbox` の 2 つ（`enabled` と `denyRead`）」にする。理由は D1 の置き場所のとおり（ユーザー設定の `false` はプロジェクトの `true` より優先される）。
6. インストールの最後の確かめ（すべてのプロジェクトで使うの手順 4）に、`/sandbox` の Overrides のタブに Strict sandbox mode と出ることを見る、を足す。ドキュメントによる、と書く。
7. 制限の、プロジェクトの settings の `excludedCommands` の項目に、自分の settings の `excludedCommands` にも、ファイルを開けるコマンド（`python3` など）を足さないこと、足したコマンドは sandbox の外で動き、allow の規則に当たれば確認なしに動くことを足す（[sandboxing](https://code.claude.com/docs/en/sandboxing.md) の "Run commands outside the sandbox with `excludedCommands`"）。
8. テストが通ることを確かめて、コミットする（`docs: require allowUnsandboxedCommands false in the required settings`）。

<a name="task-2"></a>

### Task 2. `disableAllHooks` と mod の件を、制限とトラブルシューティングに書く（D2・D3）

1. 制限の `disableAllHooks` の項目を、D3 のとおりに直す（日英）。リンクは [settings-reference](https://code.claude.com/docs/en/settings-reference.md) の `disableAllHooks`。
2. 制限に、mod の項目を足す（D2）。リンクは [permissions](https://code.claude.com/docs/en/permissions.md) の "Precedence among rules, hooks, and mods"。日本語の案:

   > 利用者が入れた mod（コードでフックを登録するプラグイン）のうち、ツールの呼び出しを承認するもの（`tool.check` で `allow` を返すもの）は、組み込みの guard が読み込まれない環境では、このプラグインのフックの拒否を上書きできます。deny の規則が拒否する呼び出しの一部も通せます（どれかはドキュメントに書かれていません）。guard が読み込まれるのは、managed settings か `managed-mcp.json` があるとき、または Team か Enterprise のプランの `/login` で動くときです。個人のプランのログインや API キーでは読み込まれません。ツールの呼び出しを承認する mod を入れないでください。すべての呼び出しを承認する mod なら、スキルの最初の確かめで止まりますが、一部の呼び出しだけを承認する mod は見分けられません。

3. トラブルシューティングの、`xlide_doctor` の結果が返ったときの段落を直す。原因は「フックが動いていない」か「mod がフックの拒否を上書きした」のどちらかにする。mod のときは、その mod を外すか止めるまで使わない、と書く。
4. テストが通ることを確かめて、コミットする（`docs: state what disableAllHooks stops and that mods can override the hooks`）。

<a name="task-3"></a>

### Task 3. 試験記録を書く

1. `test-report.md` に、実行した検査とレビューの結果を書く。
2. 作業の最後に、作業文書の `status` を `done` にする。

<a name="review"></a>

## レビューと PR

1. Task 1・2 の後に `/review`。
2. Codex のレビューを提案する（通常のターミナルで `codex review --base main`。設定の必須の項目を変えるため）。指摘の採否を test-report に書く。
3. ブランチの差分を `/crit-review` で開き、承認を受けてから push と PR を作る。PR の題と本文は英語（AGENTS.md）。範囲外の後の候補を本文に挙げる。
4. `gh pr checks` で CI を確かめる。

<a name="rollback"></a>

## 戻し方

文書とテストだけの変更なので、コミットを revert すれば戻る。必須の設定を足した利用者は、`allowUnsandboxedCommands` を消せば前の振る舞いに戻る。
