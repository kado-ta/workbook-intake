---
status: in-progress
created: 2026-11-29
---

# KAD-53 の公式ドキュメントの確かめ

<a name="related"></a>

## 関連

- 課題: KAD-53（Linear）
- 設計: [design.md](design.md)（D4・D6・D7）
- 計画: [plan.md](plan.md)（Task 3）
- 前の作業: [KAD-45 の調査記録](../20261129_KAD-45_readme-accuracy/research-claude-code-docs.md)

<a name="method"></a>

## 読み方

2026-11-29 に、web-fetch のサブエージェントで読んだ。1 回目に要約から引いた文は、2 回目にページを取り直して、原文と一致することを確かめた。引用はページの原文。「書かれていない」は、読んだ節に該当する文がなかったという意味で、ページ全体にないことまでは確かめていない。

<a name="duplicates"></a>

## 1. MCP のサーバーの重複（D4）

[mcp](https://code.claude.com/docs/en/mcp.md) の "Scope hierarchy and precedence":

- "When the same server is defined in more than one place, Claude Code connects to it once, using the definition from the highest-precedence source. The entire server entry from that source is used; fields are not merged across scopes."
- 優先順: "1. Local scope 2. Project scope 3. User scope 4. Plugin-provided servers 5. claude.ai connectors. In `claude -p`, Agent SDK, and VS Code sessions, connectors rank above plugin-provided servers."
- "Claude Code matches duplicates across the three scopes by name. It matches plugins and connectors by endpoint, so one that points at the same URL or command as an enabled server above counts as a duplicate."

読み取り: プラグインの xlide は、名前ではなく、同じコマンドのサーバーが local・project・user のどれかにあると外れる。README の手順 5 の「名前が `xlide` だけのサーバー」は狭い。

書かれていないこと: `/mcp` で切ったサーバー（`disabledMcpServers`）が、"enabled server" に当たらず重複に数えられないか。T2 で確かめる。

<a name="disable"></a>

## 2. サーバーの切り方（D4）

同じページの "Disable a server without removing it":

- "When you toggle a server, Claude Code records your choice per project in `~/.claude.json`, in one of two lists that cover disjoint sets of servers:"
- "`disabledMcpServers`: an opt-out list for user-configured servers, plugin servers, servers your organization provides through managed settings, the claude.ai connectors Claude Code fetches itself, and built-in servers that default to on."
- "`disabledMcpServers` and `enabledMcpServers` are unrelated to `enabledMcpjsonServers` and `disabledMcpjsonServers`, which control approval of servers defined in a project's `.mcp.json` file."

同じページの "Server status":

- "`⊘ Disabled for this project (re-enable via /mcp)`: a server that the project's `disabledMcpServers` list names."
- "`✘ Rejected (see disabledMcpjsonServers in settings)`: a `.mcp.json` server that a `disabledMcpjsonServers` entry rejects."

読み取り: `disabledMcpjsonServers` は `.mcp.json` のサーバーだけに効く。local と user のサーバーは `/mcp` で切ると、`~/.claude.json` のプロジェクトごとの `disabledMcpServers` に入る見込み（"user-configured servers" が local スコープを含むかは書かれていない）。

<a name="add-json"></a>

## 3. `claude mcp add-json`（T2）

同じページの "Add MCP servers from JSON configuration":

- "claude mcp add-json <name> '<json>'"
- "You can use `--scope user` to add the server to your user configuration instead of the project-specific one"

同じページの scope の説明: "Use the `-s` or `--scope` flag to specify where the configuration is stored:"、"`local` (default): available only to you in the current project"。

読み取り: 計画の T2 の `claude mcp add-json --scope local <name> <json>` は使える見込み。local は既定なので、`--scope local` は省いても同じ。

<a name="setting-sources"></a>

## 4. `--setting-sources` と MCP のサーバー（D7）

[cli-reference](https://code.claude.com/docs/en/cli-reference.md) の "CLI flags":

- "`--setting-sources` | Comma-separated list of setting sources to load (`user`, `project`, `local`)."
- "`--strict-mcp-config` | Skip the MCP servers configured in places such as `.mcp.json`, `~/.claude.json`, or a plugin, and load the ones you pass with `--mcp-config`."

読み取り: `--setting-sources` が `~/.claude.json` の MCP のサーバーに効くかは、書かれていない。`--strict-mcp-config` はプラグインのサーバーも外すので、probe には使えない。T3 で確かめる。

<a name="managed"></a>

## 5. managed settings の確かめ方（D6）

[settings](https://code.claude.com/docs/en/settings.md) の "Confirm what loaded":

- "Run `/status` inside Claude Code to see which settings sources are active. The **Status** tab includes a `Setting sources` line that lists each settings file Claude Code loaded for the current session, such as `User settings` or `Project local settings`. When managed settings are in effect, the managed settings entry shows in parentheses how they reached your machine."
- "The line confirms which files Claude Code read; it doesn't show which file supplied each key. To list entries Claude Code rejected, run `claude doctor`"

[managed-settings](https://code.claude.com/docs/en/managed-settings.md) の "Read the source in /status":

- "When a managed source is in effect, the line lists `Enterprise managed settings` with the source Claude Code selected in parentheses:"
- "`(remote)`: server-managed settings from claude.ai or a gateway"、"`(plist)` or `(HKLM)`: an MDM or OS policy"、"`(file)`, `(drop-ins)`, or `(file + drop-ins)`: `managed-settings.json`, the drop-in directory, or both"、"`(helper)`: a `policyHelper` configured by the selected MDM or file source" など
- "When Claude Code found a managed source on the machine and didn't select it, a second line, `Skipped sources`, names each such source."
- "**The line is missing**: Claude Code found no managed source that delivers a policy key."

同じページの "Where each mechanism stores the policy":

- "**macOS configuration profile**: the `com.anthropic.claudecode` managed preferences domain."
- "**File-based**: `managed-settings.json`, an optional `managed-settings.d/` directory, and `managed-mcp.json` in the system directory: `/Library/Application Support/ClaudeCode/` on macOS"

同じページの "Check that a policy is in force": "`/status` shows which managed source Claude Code selected, and `claude doctor` lists what it dropped."

[server-managed-settings](https://code.claude.com/docs/en/server-managed-settings.md): "A startup that runs on the cache at `~/.claude/remote-settings.json`"

読み取り: managed settings が効いているかは、`/status` の `Setting sources` の行の `Enterprise managed settings` で分かる。なければ、policy のキーを届ける managed の源はない。あれば、括弧の中が届き方。file と drop-ins は `/Library/Application Support/ClaudeCode/` のファイルで中身を読める。remote は `~/.claude/remote-settings.json` が手元の写し。

書かれていないこと: plist（`com.anthropic.claudecode`）の中身を手元で読む方法と、remote の中身を表示するコマンド。runbook には、これらのときは中身を管理者に確かめる、と書く。
