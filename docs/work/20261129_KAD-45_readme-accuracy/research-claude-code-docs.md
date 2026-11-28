---
status: in-progress
created: 2026-11-29
---

# KAD-45 の公式ドキュメントの確かめ

<a name="related"></a>

## 関連

- 課題: KAD-45（Linear）。本文の 1 と 4 は KAD-53 に分けた
- 計画: [plan.md](plan.md)
- 前の作業: [KAD-44 の調査記録](../20261129_KAD-44_sandbox-retry-and-mods/research-claude-code-docs.md)

<a name="method"></a>

## 読み方

2026-11-29 に、web-fetch のサブエージェントで読んだ。引用は、ページの原文の断片（1 つ 125 文字まで。長い文は分けてある）。`failIfUnavailable` と sandboxing の見出しは、KAD-44 の作業で同じ日に読んだもの。

<a name="fail-if-unavailable"></a>

## 1. `failIfUnavailable`（本文の 3）

[settings-reference](https://code.claude.com/docs/en/settings-reference.md) の `sandbox.failIfUnavailable`（KAD-44 の作業で読んだ）:

- "Make Claude Code exit with an error at startup when `sandbox.enabled` is `true` but the sandbox can't start because the platform doesn't support it or the dependency check fails. Without this key, Claude Code runs commands unsandboxed."
- "`true`: Claude Code exits with an error at startup when `sandbox.enabled` is `true` but the sandbox can't start. If the sandbox passes that check and then fails to initialize, the session keeps running. Claude Code then refuses each sandboxed command."

読み取り: Codex の主張のとおり。止まるのは `sandbox.enabled` が `true` のときだけで、起動の後の初期化の失敗では、セッションは続き、sandbox の中のコマンドが拒否される。README の推奨の設定の「sandbox が使えないとき…起動を止めます」は、条件が足りない。

<a name="tools-unavailable"></a>

## 2. ツールが使えないとき（本文の 2）

[mcp](https://code.claude.com/docs/en/mcp.md):

- "Tools from a server that is still connecting": "If your request needs tools from a server that is still connecting in the background," / "Claude waits for that server before continuing." / "**With tool search, the default**: the wait happens inside the `ToolSearch` call."
- "Server status": "`claude mcp list` shows a health status next to each server it lists, such as `✔ Connected`, `! Needs authentication`," / "or `✘ Failed to connect`."
- "Server status": "`⊘ Disabled for this project (re-enable via /mcp)`: a server that the project's `disabledMcpServers` list names."
- "Disable a server without removing it": "`disabledMcpServers`: an opt-out list for user-configured servers, plugin servers, servers your organization" / "provides through managed settings, and the claude.ai connectors Claude Code fetches itself, and built-in servers that default to on."
- "Plugin-provided MCP servers": "You can still toggle an installed plugin server off in `/mcp`, which stops Claude Code from connecting to it without removing the plugin"
- "Scale with MCP tool search": "Only tool names and server instructions load at session start, so adding more MCP servers has minimal impact on your context window."
- "Configure tool search": "Tool search is enabled by default: MCP tools are deferred and discovered on demand."

[env-vars](https://code.claude.com/docs/en/env-vars.md):

- `MCP_TIMEOUT`: "Timeout in milliseconds for MCP server startup (default: 30000, or 30 seconds)"
- `MCP_CONNECTION_NONBLOCKING`: "MCP startup is non-blocking by default: servers connect in the background and their tools become available as they finish."

[managed-mcp](https://code.claude.com/docs/en/managed-mcp.md):

- "Exclusive control with managed-mcp.json": "Users can't add, modify, or use any other MCP servers, including plugin-provided servers and servers passed with the" / "`--mcp-config` CLI flag"
- "How a server is evaluated": "A server that matches any denylist entry, by URL, command, or name, is blocked." / "Nothing overrides a denylist match."
- "Servers that skip the allowlist check": "Claude Code also checks every server a user, a plugin, or claude.ai adds, and every server a user passes with `--mcp-config`."
- "How restrictions appear to users": "A previously configured server is now blocked by policy | The server disappears from `/mcp` and `claude mcp list`"

[cli-reference](https://code.claude.com/docs/en/cli-reference.md) の "CLI flags":

- `--safe-mode`: "Start with all customizations disabled to troubleshoot a broken configuration:" / "CLAUDE.md, skills, plugins, hooks, MCP servers, custom commands and agents, output styles, workflows, custom themes," / "custom keybindings, status line and file-suggestion commands, LSP servers, and auto memory do not load."
- `--strict-mcp-config`: "Skip the MCP servers configured in places such as `.mcp.json`, `~/.claude.json`, or a plugin, and load the ones you pass with `--mcp-config`."
- `--disallowedTools`: "Deny rules. A bare tool name removes the matching tools from Claude's context:" / "`\"Edit\"` removes Edit, `\"*\"` removes every tool, and `\"mcp__*\"` removes every MCP tool."
- `--tools`: "Restrict which built-in tools Claude can use." / "The flag doesn't affect MCP tools; to deny those too, use `--disallowedTools \"mcp__*\"`."

[settings-reference](https://code.claude.com/docs/en/settings-reference.md) の `permissions.denyInsteadOfPrompting` の "What else `denyInsteadOfPrompting` stops":

- "**Question and plan tools**: Claude Code leaves out `AskUserQuestion`, `EnterPlanMode`, and `ExitPlanMode`, so a session in plan mode can't leave it on its own."

[plugins の troubleshooting](https://code.claude.com/docs/en/plugins/troubleshooting.md):

- "The same string also appears in the `/plugin` **Errors** tab, the panel's list of load failures,"

読み取り:

- xlide のツールの名前が見えないときに見る順は、`/mcp`（接続中・失敗・無効）、`/plugin` の Errors のタブ、起動のしかた（`--safe-mode`・`--strict-mcp-config`・`--disallowedTools`）、managed の MCP の制限（`managed-mcp.json` があるとプラグインのサーバーは使えない。denylist は何にも上書きされない）。
- MCP のサーバーは既定では裏でつながり、つながったものからツールが使えるようになる。スキルを始めたときにまだつながっていなければ、ツールの名前が見えずに止まることがある（スキルは、名前が見えないと止まる）。つながってから始め直せばよい（推測。スキルの止まり方は `skills/analyze/SKILL.md` の Step 0 で確かめた）。
- tool search（既定で有効）では、MCP のツールは名前だけが先に読み込まれる。名前は見えるので、スキルの「見えない」の判定には当たらない見込み（推測）。
- AskUserQuestion は、`denyInsteadOfPrompting` で外れる。`--tools` は組み込みのツールを絞るので、AskUserQuestion を挙げなければ外れる（推測。`--tools` の文は組み込みのツール全般の話）。`--disallowedTools` で名前を挙げても外れる。`-p` や Agent SDK でどうなるかは、読んだ範囲に書かれていない。

<a name="probe-settings"></a>

## 3. probe の設定の合わさり方（本文の 5）

[cli-reference](https://code.claude.com/docs/en/cli-reference.md) の "CLI flags":

- `--settings`: "Values you set here override the same keys in your `settings.json` files for this session, but most lists merge with theirs."
- `--setting-sources`: "Comma-separated list of setting sources to load (`user`, `project`, `local`)."

[settings](https://code.claude.com/docs/en/settings.md) の "Settings precedence":

- "Settings precedence, highest first: managed settings, command line, project local, shared project, user."

[sandboxing](https://code.claude.com/docs/en/sandboxing.md) の "Configure sandboxing":

- "If you exclude a source with `--setting-sources` on the CLI or `settingSources` in the Agent SDK, Claude Code ignores its `sandbox.filesystem` entries, its `Edit` permission rules, and its `Read` deny rules when building the sandbox configuration."
- "When you define the same filesystem array in multiple settings scopes, Claude Code merges them, combining the paths rather than replacing one scope's array with another's."

読み取り:

- Codex の主張のとおり。`--settings` で足した deny や `denyRead` は、作者のユーザー設定の同じリストと合わさる。作者のユーザー設定には必須の設定（`denyRead` と `Read(...)` の deny）がある見込みなので、「`Read(...)` の deny だけ」の 3 回目は、ユーザー設定の `denyRead` と sandbox が混ざっていたかもしれない。
- `--setting-sources project,local` なら、ユーザー設定を外して起動できる。`--scope local` で入れた probe の有効化は local にあるので残る。managed settings は外せない（一覧に `managed` がない）。
- ユーザー設定を外すと、本物の受取用フォルダの守りも、そのセッションでは外れる。確かめ直すあいだは、本物の受取用フォルダに守りたいブックを置かない。
- `dev/probe/settings/` の 2 つは `~/workbook-intake` を名指ししているが、runbook はダミーのフォルダを使うよう書いている。設定ファイルの守りがダミーのフォルダに当たらない。

<a name="release"></a>

## 4. 版と更新（コメントの 3）

[host-marketplace](https://code.claude.com/docs/en/plugins/host-marketplace.md) の "Release a new version":

- "To release a new version to users, change the plugin's `version`."
- "**Bump `version` on each release**: users stay on their cached copy until the string changes. If you set `\"version\": \"1.0.0\"` and push new commits without changing it, users don't receive them."

同じページの "Run release channels":

- "Updates are detected by comparing versions, so a ref that moves without a version change leaves users on the cached copy."

読み取り: runbook の `:78`（「Claude Code は `version` で更新を判断するので、上げずにコミットを積んでも利用者には届かない」）は、"Release a new version" の節にある。直さなくてよい。README の固定を動かす手順の「同じ版のコミットに `ref` を動かしても更新されない」は "Run release channels" の節に近いが、README はページにだけリンクしているので、そのままでよい。

<a name="heading"></a>

## 5. sandboxing の見出し（コメントの 1）

KAD-44 の作業で、sandboxing の "The unsandboxed retry escape hatch" の節を原文で読んだ（[KAD-44 の調査記録の 1](../20261129_KAD-44_sandbox-retry-and-mods/research-claude-code-docs.md#unsandboxed-retry)）。見出しはあるので、README の参照は直さなくてよい。2026-11-28 に見つからなかったのは、WebFetch の要約で読んだためと見る（推測）。

<a name="not-checked"></a>

## 確かめていないこと

- 実機の振る舞い。この記録は、ドキュメントを読んだだけ。
- `-p` と Agent SDK で AskUserQuestion がどうなるか。
- Claude Code が終わるときに、xlide のプロセスも終わるか（PID の件で使う）。
