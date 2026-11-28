---
status: in-progress
created: 2026-11-29
---

# sandbox の外でのやり直し・`disableAllHooks`・mod の公式ドキュメント

<a name="related"></a>

## 関連

- 課題: KAD-44（Linear）
- 出どころ: [kado-ta/workbook-intake#6](https://github.com/kado-ta/workbook-intake/pull/6) の Codex の challenge の指摘 9 の後半と 12（[試験記録の 2 回目](../20261128_dotfiles-pr161-followup/test-report.md#codex-2)）
- 計画: [plan.md](plan.md)

<a name="method"></a>

## 読み方

2026-11-29 に、web-fetch のサブエージェントで次のページを読んだ。引用は、エージェントが返したページの原文の断片（1 つ 125 文字まで。長い文は分けてある）。「要約」と書いたものは原文ではない。

| ページ | 読めた範囲 |
| --- | --- |
| [sandboxing](https://code.claude.com/docs/en/sandboxing.md) | 先頭の約 4 万字（全体は約 11 万字）。それより後の "Enforce sandboxing with managed settings" と "Repository settings under an admin-required sandbox" は要約だけ |
| [permission-modes](https://code.claude.com/docs/en/permission-modes.md) | 先頭の約 4 万字。それより後は要約だけ |
| [settings-reference](https://code.claude.com/docs/en/settings-reference.md) | `disableAllHooks`・`allowManagedHooksOnly`・`sandbox.allowUnsandboxedCommands`・`sandbox.excludedCommands`・`sandbox.failIfUnavailable` の項目 |
| [hooks](https://code.claude.com/docs/en/hooks.md) | "Hook locations"、"PreToolUse decision control"、"Disable or remove hooks" |
| [permissions](https://code.claude.com/docs/en/permissions.md) | "Precedence among rules, hooks, and mods" の全文 |
| [mods の overview](https://code.claude.com/docs/en/plugins/mods/overview.md)・[events](https://code.claude.com/docs/en/plugins/mods/events.md)・[admin](https://code.claude.com/docs/en/plugins/mods/admin.md) | mod の入れ方、`tool.check`、組み込みの guard |

ページは更新されうる。README に書くときは、ページと節の名前を添える。

<a name="unsandboxed-retry"></a>

## 1. sandbox の外でのやり直し（`allowUnsandboxedCommands`）

sandboxing の "The unsandboxed retry escape hatch":

- "Claude analyzes the failure and may retry the command with the `dangerouslyDisableSandbox` parameter."
- "The retried command runs unsandboxed. In an interactive terminal session, who approves it depends on your permission mode:"
  - "**`bypassPermissions` mode**: the retry runs without a prompt"
  - "**Manual mode and `acceptEdits` mode**: you get a prompt titled "Bash command (unsandboxed)""
  - "**[Auto mode]**: a separate classifier model evaluates the underlying command"
  - "**`dontAsk` mode**: Claude Code denies the retry"
- "**A matching allow rule**: if an allow rule such as `Bash(curl *)` matches the command, it also approves the retry" / "so the command runs outside the sandbox with no prompt"
- "**An ask rule for the parameter**: add an ask rule for `Bash(dangerouslyDisableSandbox:true)` to be prompted on Bash retries." / "You get the prompt in auto mode and `bypassPermissions` mode too, and the rule takes precedence over a matching allow rule"

sandboxing の "Turn off the retry with strict sandbox mode":

- "You can disable the unsandboxed retry by setting `"allowUnsandboxedCommands": false` in your sandbox settings."
- "With the retry disabled, Claude Code ignores the `dangerouslyDisableSandbox` parameter."
- "While the sandbox is running, commands Claude runs are then sandboxed unless they match an `excludedCommands` entry."
- "A `false` in your user settings, `--settings`, or managed settings holds even when a project's settings set `true`."
- "A `false` in your user settings doesn't make the sandbox admin-required, so a project's other sandbox settings still apply."
- "Before v2.1.285, a project's `true` overrode a `false` in your user settings."
- "To keep Claude Code from running commands unsandboxed when the sandbox can't start, also set `failIfUnavailable`."（`/review` の後に読んだ。[読み取り](#unsandboxed-retry-reading)の最後の項目を見る）
- "The `/sandbox` **Overrides** tab shows this setting as **Strict sandbox mode**."（同じ）

sandboxing の "Get started"（`/review` の後に読んだ）:

- "* **Overrides**: choose whether commands that fail under the sandbox can fall back to running unsandboxed. This is the `allowUnsandboxedCommands` setting"
- "When you select a mode in the panel, Claude Code saves it to your project's local settings at `.claude/settings.local.json`, which apply to the current project."（Mode のタブの話。Overrides のタブで選んだ値の保存先は書かれていない）

settings-reference の `sandbox.allowUnsandboxedCommands`:

- "The `/sandbox` **Overrides** tab shows that state as **Strict sandbox mode**."

- Scope: "Any file, with a limit on project and local settings"
- Default: "`true`"
- "A `false` from managed settings or `--settings` also makes the sandbox admin-required. A `false` in your user settings holds against a project's `true` but doesn't make the sandbox admin-required. Holding against a project's value requires Claude Code v2.1.285 or later."

settings-reference の `sandbox.excludedCommands`:

- "Excluded commands still go through the regular permission flow. Exclusion is a convenience, not a security boundary"
- "Entries from the settings scopes the session loads combine into one list unless the sandbox is admin-required."

sandboxing の "Run commands outside the sandbox with `excludedCommands`":

- "[Read-only commands] and commands your allow rules cover run without a prompt"
- "In auto mode, the classifier reviews other excluded commands"
- "In `bypassPermissions` mode, an excluded command runs without a prompt unless an ask rule matches it"

permission-modes の "Available modes":

- "Deny rules block in every mode, including `bypassPermissions`."

<a name="unsandboxed-retry-reading"></a>

### 読み取り

- 既定の `true` では、やり直しは、allow の規則に当たるとき、`bypassPermissions` のモード、auto mode の分類器が通したときに、確認なしに sandbox の外で動く。手動のモードと `acceptEdits` では確認が出る。
- `false` にすると、`dangerouslyDisableSandbox` は無視される。それでも、`excludedCommands` に当たるコマンドは sandbox の外で動き、allow の規則・読み取り専用のコマンド・`bypassPermissions` では確認が出ない。
- ユーザー設定の `false` は、プロジェクトの `true` より優先される（v2.1.285 以降。README の最小版 2.1.295 で満たす）。project と local の `false` がどう扱われるか（Scope の "with a limit on project and local settings" の中身）は、読んだ範囲には書かれていない。
- `Read(...)` の deny は、パスを名前で指すコマンドだけを止める（[permissions](https://code.claude.com/docs/en/permissions.md)。README の既存の記述）。スクリプトの中で開くもの（`python3 -c ...` など）は、sandbox の外では止まらない。
- やり直しで deny の規則が確かめられるかは、読んだ範囲には書かれていない。
- 分けて置く書き方（ユーザー設定に `allowUnsandboxedCommands`、プロジェクトに `enabled` と `denyRead`）は、`sandbox` の値がキーごとに合わさることを前提にする。"a project's other sandbox settings still apply" は、ユーザー設定の `false` とプロジェクトのほかの `sandbox` の値が一緒に効くことを示す。実機では確かめていない。README は、`/sandbox` の Overrides のタブの表示を人が見る手順にした。
- `allowUnsandboxedCommands: false` だけでは、sandbox が起動できないとき、Claude Code は sandbox なしでコマンドを動かす（`failIfUnavailable` の文）。
- `/sandbox` の Overrides のタブ（Codex のレビューの後に、Claude Code 2.1.332 の本体の文字列で確かめた。ドキュメントには書かれていない）: sandbox が有効で、設定が固定されていなければ、"Allow unsandboxed fallback" と "Strict sandbox mode" の 2 つの選択肢を出し、開いたときのカーソル（`defaultFocusValue`）は今の値に当たる。"Strict sandbox mode" の文字は、今の値がどちらでも出る。上位の設定で固定されているとき（`areSandboxSettingsLockedByPolicy` など）は、"Override settings are managed by a higher-priority configuration and cannot be changed locally." と "Current setting" の行を出す。sandbox が無効なら "Sandbox is not enabled"。選ぶと `setSandboxSettings({allowUnsandboxedCommands})` が呼ばれ、書けないときの文は local settings（`.claude/settings.local.json`）を名指しする。

<a name="disable-all-hooks"></a>

## 2. `disableAllHooks` と `allowManagedHooksOnly`

settings-reference の `disableAllHooks`:

- "Turn off hooks, any custom status line, and any custom file suggestion command."
- Scope: "Any file. Only managed settings can disable managed hooks."
- "In any other settings file: Claude Code disables user, project, local, and plugin hooks; managed hooks, Agent SDK hooks, and hooks from plugins force-enabled in managed `enabledPlugins` keep running"
- "The key also stops mods, which are plugins whose code registers hooks:" / "In any other settings file: the mods you installed stop, and your organization's mods keep running"
- "Mods built into Claude Code keep running in both cases."

hooks の "Disable or remove hooks":

- "Claude Code reads the value left after settings precedence applies, so a `"disableAllHooks": false` in a project's `.claude/settings.json` overrides a `true` in your user settings."

settings-reference の "What runs under `allowManagedHooksOnly`":

- "Force-enabled plugin hooks run: hooks from plugins your managed settings force-enable through `enabledPlugins`."
- "Everything else is blocked: user, project, and local hooks, hooks and mods from other installed plugins, and hooks declared in agent frontmatter."

<a name="disable-all-hooks-reading"></a>

### 読み取り

- README の「プラグインのフックも止まる見込みです（推測で、確かめていません）」は、ドキュメントで確かめられた。管理設定以外の settings の `disableAllHooks` は、プラグインのフックを止める。
- 例外は、管理設定のフック、Agent SDK のフック、管理設定の `enabledPlugins` で強制したプラグインのフック。Codex の「managed settings で強制したプラグインなどの例外もある」と合う。
- `allowManagedHooksOnly` も、強制したプラグインを除いて、自分で入れたプラグインのフックを止める（README の既存の記述と合う）。

<a name="mods"></a>

## 3. mod とフックの拒否

permissions の "Precedence among rules, hooks, and mods"（全文を、断片に分けて順に）:

1. "PreToolUse hook decisions don't bypass permission rules."
2. "That precedence covers hooks in settings files and in a plugin's hooks/hooks.json."
3. "A mod you install that handles the tool.check event answers after the PreToolUse hooks have run."
4. "With managed settings or a managed-mcp.json file, or a Team or Enterprise /login as the session's credential," / "the built-in guard loads by default."
5. "These outcomes then hold by default when Claude's call is approved by a mod that isn't your organization's:"
   - "A call that a deny rule refuses stays refused."
   - "A call that a PreToolUse hook blocked stays blocked, whichever settings file the hook comes from."
6. "Your setup might lack managed settings, a managed-mcp.json file, and a Team or Enterprise /login as the session's credential."
7. "In that setup, the mod can approve a call that a PreToolUse hook blocked, and some calls that a deny rule refuses."
8. "A session that runs on an API key or a long-lived CLAUDE_CODE_OAUTH_TOKEN instead isn't using that login," / "even when that login is stored."
9. "In that setup, a call the mod approves can skip the prompt from an ask rule, a PreToolUse hook, or permissions.blockReadsOutsideWorkingDirectories."
10. "Auto mode: a call the mod approves can run without a classifier check."
11. "Don't rely on a permission rule to stop a tool call a mod makes itself."
12. "For a tool that requires user interaction, such as AskUserQuestion or an MCP tool marked requiresUserInteraction," / "a mod's tool.check approval doesn't skip the prompt."

sandboxing の "What runs outside the sandbox"（`/review` の後に読んだ）:

- "* **Mods**: a mod runs its own code inside Claude Code, so its file access, network requests, and programs started with `$.process` aren't sandboxed."

mods の events の "Approve or refuse a tool call before the user is asked":

- "after the `PreToolUse` hooks run, and before the permission prompt"
- "to decide the call yourself, return an object of your own, such as `{ decision: 'allow' }` or `{ decision: 'deny', reason }`."

mods の overview:

- "A mod installs as a plugin, from a marketplace."（"Install or update a mod"）
- "Mods are on by default." / "In the terminal, use Claude Code v2.1.287 or later."（"Turn mods on or off"）
- "`disableAllHooks` and your organization's `allowManagedModsOnly` stop a mod and leave the rest of its plugin in place:"

mods の admin:

- "Claude Code loads a built-in mod named sec-default@builtin ahead of every mod a user installs. Users can't turn it off."（"Know what happens by default"。guard が読み込まれる環境での話）
- "A user with an API key, or on Amazon Bedrock, Google Cloud's Agent Platform, or Microsoft Foundry, gets the guard only on a machine with managed settings or managed-mcp.json."
- guard の options（`allowModsToOverrideDenyRules`・`allowManagedModsOnly`）: "Set them in managed settings under pluginConfigs, keyed by cc-plugin-sec-default@builtin," / "Claude Code ignores the options in other settings files"

<a name="mods-reading"></a>

### 読み取り

- Codex の主張は、ドキュメントのとおり。managed settings・`managed-mcp.json`・Team か Enterprise の `/login` のどれもない環境（個人のプランのログイン、API キー、長期の `CLAUDE_CODE_OAUTH_TOKEN`）では、組み込みの guard が読み込まれない。そこでは、利用者が入れた mod の `tool.check` が `allow` を返すと、プラグインの PreToolUse フック（このプラグインの `hooks/hooks.json`）が拒否した呼び出しが通る。deny の規則が拒否する呼び出しの一部も通る。どの呼び出しかは書かれていない。
- このプラグインの利用者の多くは、個人のプランか API キーで使う見込み（推測）。その環境で、ツールの呼び出しを承認する mod を入れると、メインの会話から xlide を、入力の確認も検査もなしに呼べうる。
- 入力の確認の AskUserQuestion は "requires user interaction" の例に挙がっており、mod の承認でも確認は飛ばない。
- プラグインからは、mod を見分けることも止めることもできない。止める設定（`disableAllHooks`）は、このプラグインのフックも止める。guard の options は管理設定でしか効かない。
- スキルの最初の確かめは、メインの会話からの `xlide_doctor` が `wrong_caller` で拒否されることを求める。すべての呼び出しを承認する mod は、ここで結果が返るので、スキルが止まる。一部の呼び出しだけを承認する mod は見分けられない。

<a name="not-checked"></a>

## 確かめていないこと

- 実機の振る舞い。この記録は、ドキュメントを読んだだけ。
- sandboxing と permission-modes の、約 4 万字より後の原文（admin-required の節など）。
- 関係のないキーだけを持つ managed settings でも、guard が読み込まれるか（admin には "The machine has managed settings" とだけある）。
