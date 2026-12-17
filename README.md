# workbook-intake

[日本語](README.ja.md)

A Claude Code plugin that runs a structural check on Excel workbooks received from outside before Claude analyzes them with xlide-mcp.

This is a personal project, not affiliated with xlide-mcp or NVIDIA SkillSpector.
Use it at your own risk. It does not guarantee safety.

> [!WARNING]
> The checks reduce some risks. They do not make a workbook safe to open or send anywhere. Read [Limitations](#limitations) before use.

## What it does

- xlide is limited to one intake folder (`~/workbook-intake` by default; to change it, see [Another intake folder](#another-folder)).
- Before xlide reads a file, you are asked to confirm that it contains no personal or confidential information. A hook records your answer; the model does not choose it.
- A hook then runs a structural check of the file inside a macOS Seatbelt sandbox (no network, no writes) and tells you the result in a fixed vocabulary.
- Only a read-only subagent can call xlide, and only its read-only tools. A hook blocks every other call.

The plugin contains no xlide code. xlide-mcp is fetched from PyPI at run time with pinned versions.

## Notes on use

Files you let Claude read are sent to Anthropic as model input, and may also stay on your machine.

1. Everything inside a file can be read: comments, defined names, VBA, Power Query, external link paths. Hidden sheets and protection do not hide anything. A file with personal data (names, addresses, dates of birth, income, loans) sends that data as it is.
2. Conversation logs are kept in plain text on your machine (`~/.claude/projects/<project>/*.jsonl`, 30 days by default; see `cleanupPeriodDays`).
3. A file from a customer or partner can contain text that tries to steer Claude (prompt injection). xlide runs read-only and the analyzing subagent has no Bash or Web tools. The main conversation, which receives the summary, still has its own tools and can be steered.
4. Cell values are the results Excel saved last. Recalculation, formula evaluation, cell error checks, static analysis of VBA and regular-expression search are not available (the hook blocks them). Claude can also misread. Check figures you pass on against Excel.
5. Whether you may send a file to Anthropic depends on your organization's rules and contracts. The plugin only asks you and records the answer. It cannot judge the content.
6. Your confirmations are recorded in `${CLAUDE_PLUGIN_DATA}/consents/` (`~/.claude/plugins/data/<id>/consents/`, where `<id>` is the plugin identifier with every character other than a letter, digit, `_` or `-` replaced by `-`), one `<SHA-256 of the session ID>.jsonl` file per session, in plain text. Each line holds the real path of the file you were asked about (the path can contain a business partner's name) and its SHA-256. A line for an input confirmation also holds the check status and the failure and warning codes; a line for a warning confirmation also holds the warning codes. Nothing in the plugin deletes these files. Claude Code deletes the folder when you uninstall the plugin from the last place it is installed, unless you use `--keep-data` (it also stays in a few other cases; see [plugin uninstall](https://code.claude.com/docs/en/plugins/cli-reference.md#plugin-uninstall)). To delete them earlier, remove the `consents` folder while no Claude Code session is using the plugin. A missing folder is created again on the next confirmation, and the next analysis asks you to confirm the file again.
7. Only the file in the intake folder is protected. A copy outside the folder (a download location, an email attachment) and a hard link to the file are not protected: Claude can read them through other paths. Move the file into the folder instead of copying it.

<a name="requirements"></a>

## Requirements

- macOS (the check uses Seatbelt, `sandbox-exec`).
- Command Line Tools (`xcode-select --install`), for `python3`.
- [uv](https://docs.astral.sh/uv/) (`uvx`).
- Claude Code 2.1.295 or later, because the hooks use `onFailure`. `plugin.json` declares this in `engines`, but Claude Code reads `engines` only from 2.1.323, so older versions do not enforce it. Pinning a marketplace by commit SHA (see Install) needs 2.1.324 or later.
- xlide runs on Python 3.15. If it is not on the machine, uv fetches it on the first start (where it cannot be fetched, the xlide tools are not visible). Only the minor version (3.15) is pinned: uv uses a 3.15 that it manages itself, or else the `python3.15` on your PATH.
- First run: `uvx` downloads a Python and the pinned packages, so it needs a network and takes a while.

`scripts/doctor.sh` checks the requirements when the skill starts. It prints `ok <item>` or `missing <item>` for `macos`, `uvx`, `python3`, `sandbox_exec`, `intake_dir_valid`, `bash_sandboxed` and `intake_dir_protected`, and then `folder <path>`.

<a name="install"></a>

## Install

Install from GitHub, not from a local working copy. A local directory used as a marketplace makes the plugin run in place from that folder, and a sandboxed session there could modify it.

A plugin cannot ship settings, so you add the [required settings](#required-settings) yourself. Whichever scope you install the plugin at, we recommend putting the required settings in `~/.claude/settings.json`. Project settings apply only to sessions in that project, so sessions in other projects could still read the intake folder with Bash or the Read tool, with no confirmation and no check. Note, though, that `sandbox.enabled: true` in your user settings runs Bash in every project inside the sandbox: commands can write only to the working directory, the temp directory and a few others, and network traffic goes through a proxy. A connection to a domain you have not allowed is either prompted for or refused, depending on the permission mode (in `bypassPermissions` mode it goes through without a prompt; see [sandboxing](https://code.claude.com/docs/en/sandboxing.md)). If you do not want the sandbox in every project, put at least the `Read(...)` deny and `sandbox.allowUnsandboxedCommands` in your user settings, and the other two `sandbox` keys (`enabled` and `denyRead`) in the settings of the project that uses the plugin. `allowUnsandboxedCommands` alone does not turn the sandbox on. It does, however, stop such retries in other projects that turn the sandbox on themselves. Without the sandbox, the `Read(...)` deny still stops the Read tool and file commands that name the path (`cat` and the like), but not commands that read files without naming them ([permissions](https://code.claude.com/docs/en/permissions.md)). Either way, a project's settings can turn the sandbox off (see [Limitations](#limitations)). Install the plugin in one of the two ways:

| | Every project | One project |
| --- | --- | --- |
| Plugin scope | `user` (the default of `claude plugin install`) | `local` |
| File for the required settings | `~/.claude/settings.json` | `~/.claude/settings.json` (recommended). If you do not want the sandbox in every project: the `Read(...)` deny and `sandbox.allowUnsandboxedCommands` in `~/.claude/settings.json`, and the other two `sandbox` keys in `.claude/settings.local.json` (or `.claude/settings.json`) in the project folder |

Project settings apply only to sessions started in that project. In a project where the plugin is enabled but the required settings are missing, the skill stops at its first checks, but Claude can still read the intake folder when asked directly, without the skill (see [Limitations](#limitations)).

<a name="install-every-project"></a>

### Every project

1. Create the intake folder:

   ```sh
   mkdir -p ~/workbook-intake
   ```

2. Add the marketplace and install the plugin:

   ```sh
   claude plugin marketplace add kado-ta/workbook-intake
   claude plugin install workbook-intake@workbook-intake
   ```

3. Add the [required settings](#required-settings) to `~/.claude/settings.json`.
4. Start Claude Code again in a new session (do not continue an earlier conversation with `--continue` or `--resume`). Before you put any file in the intake folder, start `/workbook-intake:analyze` and check that the skill gets as far as asking for the file name. Reaching that point means the skill's first checks passed: the sandbox refuses Bash's read of the intake folder, the `Read(...)` deny is in place, and the hook is running. Also open the tool output and see three results for yourself: `doctor.sh` prints `ok intake_dir_protected`, Read is refused with "denied by your permission settings", and `xlide_doctor` is refused with `workbook-intake: wrong_caller`. Do not give a name; stop there. If the intake folder is under a place that macOS privacy protection guards (the Documents folder and the like), getting this far does not show that the `denyRead` of the [required settings](#required-settings) covers it (see the `doctor.sh` items in [Troubleshooting](#troubleshooting)): check it in your settings. If a prompt asks whether to give your terminal app access to that folder, do not allow it until you have checked. Then open `/sandbox` and check that the current value on its Overrides tab is "Strict sandbox mode": the skill's checks cannot find the `allowUnsandboxedCommands: false` of the [required settings](#required-settings). The current value is the option the cursor is on when the tab opens (when a higher-priority configuration locks the setting, it shows on a "Current setting" row instead). The "Strict sandbox mode" option is listed even when `allowUnsandboxedCommands` is `true`, so seeing it listed proves nothing (checked in the Claude Code 2.1.332 binary). Only look, and close the panel without pressing Enter (choosing an option there saves it to the project's `.claude/settings.local.json`). If a permission prompt for `xlide_doctor` appears on the way, choose No, and if you are asked to allow a command to run outside the sandbox, do not allow it (see [Usage](#usage)). If the skill stops, see [Troubleshooting](#troubleshooting). Whenever you change the settings (adding the [recommended settings](#recommended-settings) included), start Claude Code again and repeat this check. If Claude Code reports a settings error or warning at start, do not go on: fix it and repeat the check (a file with an error does not load, so none of its denies is in effect; with a warning, only the bad values, such as a mistyped deny rule, are dropped; see [settings](https://code.claude.com/docs/en/settings.md)).

<a name="install-one-project"></a>

### One project

1. Create the intake folder:

   ```sh
   mkdir -p ~/workbook-intake
   ```

2. In the project folder, add the marketplace and install the plugin with `--scope local`:

   ```sh
   cd <your project>
   claude plugin marketplace add kado-ta/workbook-intake
   claude plugin install workbook-intake@workbook-intake --scope local
   ```

3. Add the [required settings](#required-settings) to `~/.claude/settings.json` (recommended: sessions in other projects then have a harder time reading the intake folder too, while Bash in every project runs inside the sandbox). If you do not want the sandbox in every project, add only the `Read(...)` deny and `sandbox.allowUnsandboxedCommands` to `~/.claude/settings.json`, and the other two `sandbox` keys (`enabled` and `denyRead`) to `.claude/settings.local.json` (or `.claude/settings.json`) in that project folder (see the start of [Install](#install)). The difference between the two project files is who gets them: `.claude/settings.local.json` is for you only (if you create it by hand, add it to `.gitignore`), while `.claude/settings.json`, once committed, applies to everyone who works in the project. If that project's `.claude/settings.json` sets `sandbox.enabled: false`, it takes precedence over `true` in your user settings; in that case also put `"sandbox": {"enabled": true}` in `.claude/settings.local.json` (local settings take precedence over project settings). If you followed the earlier README and put the required settings in `.claude/settings.local.json`, keep its `enabled` there after you move the settings to your user settings.
4. Start Claude Code again in that project, and run the same check as step 4 of [Every project](#install-every-project) there.

<a name="pin"></a>

### Pin to a reviewed commit (recommended)

Instead of `claude plugin marketplace add` in step 2, pin the marketplace to a commit you reviewed and keep auto-update off. In `~/.claude/settings.json`, set `ref` to the full 40-character commit SHA (marketplace sources accept a SHA in `ref`; Claude Code 2.1.324 or later):

```json
{
  "extraKnownMarketplaces": {
    "workbook-intake": {
      "source": {
        "source": "github",
        "repo": "kado-ta/workbook-intake",
        "ref": "<full commit SHA you reviewed>"
      },
      "autoUpdate": false
    }
  }
}
```

Then run the `claude plugin install` command of the way you chose. See [plugin marketplace sources](https://code.claude.com/docs/en/plugins/marketplace-reference.md#marketplace-sources).

<a name="pin-update"></a>

### Move the pin to a new commit

These steps were checked with Claude Code 2.1.332 ([record](docs/work/20261128_dotfiles-pr161-followup/research-plugin-update.md), in Japanese). The check updated one project installed with `--scope local`; user scope, and the same version installed in several projects, were not tried. After you change `ref` in the settings, and until Claude Code fetches the marketplace again, the marketplace is missing from `claude plugin marketplace list`, and both `claude plugin marketplace update` and `claude plugin update` fail with `not found`.

1. Choose a release that raised the version (`version` in `.claude-plugin/plugin.json`), and get the SHA of the commit its tag (`v<version>`) points to with the command below. Check that it matches the `Commit:` line in the release notes on GitHub [Releases](https://github.com/kado-ta/workbook-intake/releases) (the notes can be edited after publication; the tag cannot). Read the diff from the current SHA to it. Moving `ref` to a commit with the same version does not update the plugin ([documentation](https://code.claude.com/docs/en/plugins/host-marketplace.md)).

   ```sh
   git ls-remote https://github.com/kado-ta/workbook-intake 'refs/tags/v<version>^{}'
   ```

2. Close every running Claude Code session, then set `ref` in `~/.claude/settings.json` to that commit's full 40-character SHA.
3. In an empty folder with no `.mcp.json` in it or in any parent folder (Claude Code also reads the `.mcp.json` of parent folders), start Claude Code interactively, send one message, and keep the session open. With a user-scope install, the plugin loads in that folder too; that is fine. Do not uninstall the plugin for this step (uninstalling from the last place deletes the confirmation records). After the session starts, Claude Code fetches the marketplace again at the declared `ref` in the background. Run `claude plugin marketplace list` in a normal terminal and wait until it shows `workbook-intake` at the new SHA (in the check, it did after the session stayed open for over a minute after a message; it did not when the session was closed right away). Meanwhile, the plugins installed from this marketplace, and their hooks, may not load in any project (the documented "added but ignored" state in [troubleshooting](https://code.claude.com/docs/en/plugins/troubleshooting.md); not verified). Do not start other sessions or analyze anything until step 5 is done. If the new SHA never shows, set `ref` back to the previous SHA, start a session the same way, and check that the previous SHA shows again. If the previous SHA does not show either, the plugin stays unloaded (it fails closed); leave it so and do not analyze anything. Do not use `claude plugin marketplace remove`: it uninstalls the plugins installed from the marketplace and deletes the confirmation records. `claude plugin marketplace add` is not needed either: an add whose source differs from the declaration in your user settings (a different `ref` included) is refused (see "Cannot add marketplace" in [troubleshooting](https://code.claude.com/docs/en/plugins/troubleshooting.md)).
4. Update every place you installed the plugin. For `local` scope, run it in each project folder you installed it in. The new version takes effect in sessions started afterwards. If a place fails (step 5 shows it), repeat this step there.

   ```sh
   claude plugin update workbook-intake@workbook-intake --scope <scope you installed it at>
   ```

5. In every record you installed, check that `gitCommitSha` equals the SHA you set in step 2 and `version` is the new version:

   ```sh
   jq '.plugins["workbook-intake@workbook-intake"]' ~/.claude/plugins/installed_plugins.json
   ```

   A record installed with `--scope local` in a git worktree (another working folder of the same repository, made with `git worktree add` or `claude -w`) may not be updated by step 4 and stay at the old version. When the author tried it on 2026-12-18 with Claude Code 2.1.351, one worktree's record stayed at 0.1.1 after the pin was moved to 0.1.2. When the step 4 command was run in that worktree folder, Claude Code said the plugin was already at the latest version, 0.1.2, and left the record unchanged. At that time, the record for the repository's main folder (the folder on the first line of `git worktree list`) had 0.1.2. When a new session was started in that worktree, one marker was added to the `.in_use` folder of the plugin's 0.1.2 cache, and the `.in_use` folder of the 0.1.1 cache stayed empty. The author inferred from its start time that the process that left the marker was that session; the working folder of that process was not checked. So it is an inference that the session used 0.1.2. Which record's version a session started in a worktree uses was not checked either. If the record for the main folder has the new version, you can leave records whose `projectPath` (the folder of the project you installed it in) is a worktree folder out of the step 5 check. What happens when the main folder has no record was not checked. Do not edit `installed_plugins.json` by hand. Do not run `claude plugin uninstall` in a worktree folder. The step 4 command run there showed 0.1.2, the version of the main folder's record, not that of the worktree's record, so `claude plugin uninstall` run there may also act on the main folder's record. Which record it acts on was not checked.

<a name="required-settings"></a>

### Required settings

Add both to a settings file (`~/.claude/settings.json` is recommended; see [Install](#install)). Add them to your existing settings; do not replace what is there. The sandbox is off by default, so `"enabled": true` is part of the requirement. They stop Claude's Bash and Read tool from reading the intake folder. xlide and the hooks run outside the sandbox and can still read it. In a probe, `denyRead` alone still let the Read tool read, so both are needed. The skill stops unless the sandbox refuses Bash's read of the folder.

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

`allowUnsandboxedCommands: false` keeps Claude from retrying outside the sandbox a command that failed inside it. With the default `true`, the retry runs outside the sandbox with no prompt when a Bash allow rule matches the command (for example `Bash(python3 *)`), in `bypassPermissions` mode, or when the auto mode classifier approves it. An ask rule for `Bash(dangerouslyDisableSandbox:true)` makes it prompt even then, over a matching allow rule and in auto mode and `bypassPermissions` mode (see "The unsandboxed retry escape hatch" in [sandboxing](https://code.claude.com/docs/en/sandboxing.md)). A command that opens files from inside a script is not stopped by the `Read(...)` deny. A `false` in your user settings takes precedence over a project's `true` (Claude Code 2.1.285 or later; see `sandbox.allowUnsandboxedCommands` in the [settings reference](https://code.claude.com/docs/en/settings-reference.md)). In `~/.claude/settings.json`, it stops such retries in every project. Commands that match `excludedCommands` still run outside the sandbox (see [Limitations](#limitations)). The skill's first checks cannot see this setting. If you followed the earlier README (where this key was a recommended setting), add `allowUnsandboxedCommands: false`, start Claude Code again, and repeat the [last check of the install](#install-every-project).

<a name="recommended-settings"></a>

### Recommended settings

- `"sandbox": {"failIfUnavailable": true}`: according to the documentation, when `sandbox.enabled` is `true` but the sandbox cannot start (the platform does not support it, or the dependency check at startup fails), Claude Code exits at startup instead of running unsandboxed. If the sandbox passes that check and then fails to initialize, the session keeps running and Claude Code refuses each sandboxed command (see `sandbox.failIfUnavailable` in the [settings reference](https://code.claude.com/docs/en/settings-reference.md)).
- `"sandbox": {"filesystem": {"denyWrite": ["~/workbook-intake"]}}`: keeps sandboxed commands from writing to the folder, which matters for sessions started from `~`.
- `"permissions": {"deny": ["Edit(~/workbook-intake/**)"]}`: keeps Claude's built-in file-editing tools (Edit, Write and NotebookEdit) from changing the folder. Bash is stopped by `denyWrite`, and MCP servers are subject to neither rule. According to the documentation, the `Read(...)` deny of the required settings also stops the Edit and Write tools on the same path, but not NotebookEdit.
- `denyWrite` and `Edit(...)` denies for uv's locations (`~/.cache/uv` and `~/.local/share/uv`): xlide runs code from uv's cache (`~/.cache/uv`) and the Python and tools that uv installs (under `~/.local/share/uv`) outside the sandbox, with your privileges. In a session started from `~`, sandboxed commands and the Edit and Write tools can write there, so deny both. Check the locations with `uv cache dir`, `uv python dir` and `uv tool dir`; if they differ (`UV_CACHE_DIR` and similar can move them), use those paths instead. Do not point `UV_CACHE_DIR`, `UV_PYTHON_INSTALL_DIR` or `UV_TOOL_DIR` at a place the sandbox can write to (the working directory or `$TMPDIR`); set in the `env` of a settings file, they also reach the plugin's xlide.

Together with the required settings, they read as follows. When you add them to your existing settings, do not repeat a key: if `sandbox` or `permissions` appears twice, only the later one takes effect, with no error. After adding them, start Claude Code again and repeat the [last check of the install](#install-every-project).

```json
{
  "sandbox": {
    "enabled": true,
    "allowUnsandboxedCommands": false,
    "failIfUnavailable": true,
    "filesystem": {
      "denyRead": ["~/workbook-intake"],
      "denyWrite": ["~/workbook-intake", "~/.cache/uv", "~/.local/share/uv"]
    }
  },
  "permissions": {
    "deny": [
      "Read(~/workbook-intake/**)",
      "Edit(~/workbook-intake/**)",
      "Edit(~/.cache/uv/**)",
      "Edit(~/.local/share/uv/**)"
    ]
  }
}
```

If you split the settings, with only the `Read(...)` deny and `allowUnsandboxedCommands` in your user settings (see the start of [Install](#install)), add the other keys inside `sandbox` to `sandbox` in the settings of the project that uses the plugin, and the `permissions.deny` rules to `~/.claude/settings.json`. Bash in other projects then runs outside the sandbox, so the `denyWrite` for uv's locations has no effect there (Bash commands there go only through the usual permission checks).

I wrote the `failIfUnavailable` form from the documented key name, not from a tested example. The `denyWrite` and `Edit(...)` forms were also used in the settings of a check on 2026-11-28 ([record](docs/work/20261128_dotfiles-pr161-followup/research-path-escape.md), in Japanese; their own effect was not isolated). These sandbox keys are listed in the [settings reference](https://code.claude.com/docs/en/settings-reference.md) (`sandbox.filesystem.denyRead`, `sandbox.filesystem.denyWrite`, `sandbox.failIfUnavailable`, `sandbox.allowUnsandboxedCommands`) and in [sandboxing](https://code.claude.com/docs/en/sandboxing.md).

<a name="another-folder"></a>

### Another intake folder

To use another intake folder, set `WORKBOOK_INTAKE_DIR` in the environment that starts Claude Code, and change the two deny settings in the [required settings](#required-settings) (`sandbox.filesystem.denyRead` and the `Read(...)` rule in `permissions.deny`) to the same folder. The two write absolute paths differently: `sandbox.filesystem.denyRead` takes `/abs/path`, while a `Read(...)` permission rule needs two leading slashes, `Read(//abs/path/**)` (a single leading slash is relative to the settings file). A path under your home folder can be written `~/...` in both. The folder path cannot contain a colon (`:`), because xlide splits it into several folders; the hooks refuse it as `intake_dir_invalid`.

For example, to use `~/received`, change the denies first, then start Claude Code:

1. Create a new, empty folder (without `-p`, so it fails if the folder exists; to use an existing folder, check what is in it first):

   ```sh
   mkdir ~/received
   ```

2. In the file that holds your required settings (`~/.claude/settings.json` is recommended), point the two deny settings at that folder. If you split them, with the `Read(...)` deny and `allowUnsandboxedCommands` in your user settings and the rest of `sandbox` in the project's settings (see the start of [Install](#install)), change each in the file that holds it. If you change both in the project's settings, the Read tool in other projects' sessions gets no deny for the new folder. If you use the intake folder's `denyWrite` and `Edit(...)` deny from the [recommended settings](#recommended-settings), point them at the same folder too. Keep your other keys. The required settings then read:

   ```json
   {
     "sandbox": {
       "enabled": true,
       "allowUnsandboxedCommands": false,
       "filesystem": {
         "denyRead": ["~/received"]
       }
     },
     "permissions": {
       "deny": ["Read(~/received/**)"]
     }
   }
   ```

3. Set the variable in the shell that starts Claude Code, and start it (put the `export` line in `~/.zshrc` or similar to use it every time). The hooks, xlide and `doctor.sh` all read the variable as it was when Claude Code started. Once it has started, run the [last check of the install](#install-every-project) before you put files in the folder.

   ```sh
   export WORKBOOK_INTAKE_DIR=~/received
   claude
   ```

When you move from a folder already in use, do not replace the denies; follow the order for changing the folder below.

For one project, instead of the shell `export` in step 3, you can set the variable in `env` of that project's `.claude/settings.local.json` (add it inside `env` if the file already has one). A shell `export` applies to every session started from that shell, and also reaches `${WORKBOOK_INTAKE_DIR}` in the MCP definitions of other projects. If the plugin is installed at user scope, doing this means that project uses `~/received` while other projects use the default `~/workbook-intake`; keep the denies for both folders in `~/.claude/settings.json`.

```json
{
  "env": {
    "WORKBOOK_INTAKE_DIR": "~/received"
  }
}
```

The author checked with Claude Code 2.1.332 that a project's `env` takes precedence over the user settings and reaches Bash, the hooks, the project's `.mcp.json`, and the plugin's MCP definition. This is not documented and may change between versions. Close your other Claude Code sessions (their xlide shows up too), start Claude Code, run `pgrep -fl 'xlide-mcp.*--read-only'` in a normal terminal, and check that `--root` is that folder. If the variable does not reach xlide, xlide and the hooks look at different folders, so reads are expected to fail (it fails closed). Claude Code does not expand `~`, but the hooks and `doctor.sh` expand it themselves, and xlide receives it in the same form as the default.

To change the folder, follow this order, so that the folder that holds the files stays protected throughout:

1. Add the denies for the new folder in the same files as the old folder's. If you use the denies of the recommended settings (`denyWrite` and the `Edit(...)` deny), add those too. Keep the old folder's denies.
2. Set `WORKBOOK_INTAKE_DIR` to the new folder, start Claude Code again, and move the files only after the [last check of the install](#install-every-project) (the skill gets as far as asking for the file name, and the current value in `/sandbox` is Strict sandbox mode) passes for the new folder. Files moved before the denies take effect are unprotected meanwhile.
3. Remove the old folder's denies only after that folder is empty and no other project uses it. Removing them earlier leaves the remaining files unprotected.

<a name="project-xlide"></a>

### A project's own xlide

If another server that runs xlide-mcp with the same `uvx` command is defined, Claude Code uses one of them only, and the plugin's is dropped as a duplicate (`/mcp` shows no `plugin:workbook-intake:xlide`). Duplicates are matched by command, not by server name (see "Scope hierarchy and precedence" in [mcp](https://code.claude.com/docs/en/mcp.md)). The fix depends on that server's scope (checked on 2026-11-30 with Claude Code 2.1.332, using servers with other names):

- Project (a project's `.mcp.json`; the ones in parent folders are read too): put the server's name in `disabledMcpjsonServers` in a settings file (for example `"disabledMcpjsonServers": ["xlide"]`). The rejected server no longer shows in `/mcp`, and the plugin's comes back.
- Local and user (`~/.claude.json`, added with `claude mcp add` and the like): `disabledMcpjsonServers` has no effect on them. Turning the server off in `/mcp` (Disable in this project) leaves the plugin's dropped. Remove it with `claude mcp remove <name> --scope <local or user>` (for local, run it in that project's folder). Before you remove it, check that its `command` and `args` match the plugin's [`mcp/xlide.json`](mcp/xlide.json), down to the pinned versions, after replacing every `${...}` as in step 5 of [Troubleshooting](#troubleshooting) (if they differ, it is probably not a duplicate, and removing it does not help). Keep a copy of its definition first: if the plugin's server does not come back, you can add it back with `claude mcp add-json <name> '<JSON>' --scope <scope>`. Removing a user-scope server removes it from every project. User scope was not checked; that it behaves like local is what the documentation suggests.

While the plugin is enabled, the hook denies every call to xlide that does not come from the analyst subagent, whatever the server's name, including calls to other xlide servers.

<a name="uninstall"></a>

### Uninstall

To remove the plugin from one place while it stays installed elsewhere (another project, or user scope), do only step 2, and remove only the `WORKBOOK_INTAKE_DIR` you added to that project's `env`. Keep the `disabledMcpjsonServers` entry: if that project has [its own xlide](#project-xlide), removing the entry lets that server, which no hook guards, read the intake folder the other places still use (the denies in your user settings do not apply to MCP servers). For the same reason, do not add back a server you removed with `claude mcp remove` while other places still use the intake folder. The other places also still use the intake folder and the denies in your user settings. When you remove the last install, do all of these steps.

1. Close every Claude Code session, then empty the intake folder (every intake folder you used). Move the workbooks you keep to a place that is not a folder you start Claude Code in, nor under one (files outside the intake folder are not protected, and a session started there can read them without any confirmation; item 7 of Notes on use). Then no protected file is left when the next steps remove the hook and the denies. [A project's own xlide](#project-xlide) runs outside the sandbox, so once the setting that disables it is removed, it can read the folder whatever denies remain.
2. Uninstall at the scope you installed it at. Without `--scope`, the target is `user` ([plugin uninstall](https://code.claude.com/docs/en/plugins/cli-reference.md#plugin-uninstall)). For `local` scope, run it in that project's folder. Uninstalling from the last place it was installed also deletes the confirmation records (item 6 of Notes on use); add `--keep-data` to keep them.

   ```sh
   claude plugin uninstall workbook-intake@workbook-intake --scope <scope you installed it at>
   ```

3. Remove the settings you added yourself for the plugin: `WORKBOOK_INTAKE_DIR` (in the shell or in `env`) and the `disabledMcpjsonServers` entry added for [a project's own xlide](#project-xlide).
4. Remove the denies of the [required settings](#required-settings) and the [recommended settings](#recommended-settings) for every intake folder you used. Keep the denies for uv's locations, the sandbox setting, `allowUnsandboxedCommands` and `failIfUnavailable` if you use them for other reasons too; otherwise remove them. The marketplace declaration (`workbook-intake` in `extraKnownMarketplaces`) also stays; remove it if you no longer need it.

<a name="usage"></a>

## Usage

1. After the [last check of the install](#install-every-project) (the skill gets as far as asking for the file name, and the current value in `/sandbox` is Strict sandbox mode) passes, put the file in the intake folder (`.xlsx`, `.xlsm`, `.xlam`, `.xlsb`; up to 100 MiB). Templates (`.xltx`, `.xltm`) are not accepted because xlide cannot read them: save them as `.xlsx` or `.xlsm` in Excel first, then put the saved file in the folder.
2. Ask Claude to analyze it by file name, for example "Analyze `sales.xlsx` with /workbook-intake:analyze". Claude cannot list the folder, so name the file.
3. The skill shows two fixed questions: the input confirmation, and, only if the check reported warnings, a warning confirmation. Answering "Confirmed" or "Continue" is recorded by a hook. The record is valid for this session and this file content only.
4. The read-only subagent `workbook-intake:excel-analyst` reads the workbook with xlide and returns a summary.

When the skill starts (in step 2, before it asks you anything), it first calls Read once on a file name that does not exist inside the intake folder (`workbook-intake-read-check.xlsx`) and continues only if Claude Code refuses it because of your permission settings, which shows that the `Read(...)` deny rule is set. It then calls `xlide_doctor` once from the main conversation to check that the hook is running. The hook refuses that call with `workbook-intake: wrong_caller`, and that refusal is expected. If a permission prompt for `xlide_doctor` appears, the hook is not running: choose No, not an option that allows the call or stops asking. The skill stops on any outcome other than that refusal: a result, a declined call, or another refusal reason (see [Troubleshooting](#troubleshooting)). At the same point, the skill also stops if its Agent tool has a `name` or `team_name` parameter, which means agent teams are on.

Google Sheets: not read directly. Download as `.xlsx` and put it in the intake folder (Apps Script is not included; Google-specific functions may not behave as in Excel). The claude.ai Google Sheets connector is outside this plugin's protection.

<a name="checks"></a>

## Checks

The check is a Python script run under Seatbelt. It prints only fixed codes, never text from the file.

Failure codes (the file is not read):

| Code | Meaning |
| --- | --- |
| `unsupported_extension` | Extension is not one of the supported ones |
| `file_too_large` | Over 100 MiB |
| `encrypted` | Password-protected package |
| `not_zip` | Cannot be opened as a zip, or the ZIP layout could be read differently by different readers (an archive comment, prefix data, gaps or overlaps between entries, ZIP64 records, local headers that disagree with the central directory, a Unicode Path extra, flag bits 5 or 6, part data whose length or CRC differs from the central directory), or the zip inside a Power Query part is broken (the Base64 text has a character outside the Base64 alphabet, padding in the wrong place, or a length that cannot be decoded; or section or part lengths do not add up) |
| `too_many_parts` | More than 10,000 parts in the outer package. The zip inside a Power Query part has no part-count limit; its size is limited by the total size limit and the compression ratio limit |
| `unsafe_part_name` | A part name has `..` or an absolute path, `\`, a drive letter (such as `C:`), NUL, an empty segment, a `.` segment, a directory name with content, or a name that disagrees with the UTF-8 flag, or two names differ only in letter case |
| `uncompressed_too_large` | Expands to more than 256 MiB in total (including the zip inside a Power Query part), or a part named `customXml/item*.xml` (such as `item1.xml` or `itemProps1.xml`) is over 32 MiB |
| `compression_ratio_too_high` | One part (including a part of the zip inside a Power Query part) compresses by more than 100 times. A part of 100 KiB or less is not subject to this limit |
| `xml_dtd` | A part has `<!DOCTYPE` or `<!ENTITY`. Every part is searched, not only XML, and so is the content of a Power Query part (the parts of the zip inside it and its metadata), so an SVG image or a macro that writes HTML can cause it |

Warning codes (you must confirm before the analysis continues):

| Code | Meaning |
| --- | --- |
| `vba_project` | Contains a VBA project |
| `external_link` | Links to external workbooks |
| `data_connection` | Contains data connections |
| `external_relationship` | A relationship points outside the file |
| `power_query` | A part contains the `DataMashup` marker, which means Power Query. Strings inside the queries (M code, query names, descriptions) are not checked |
| `embedded_object` | Contains embedded objects |
| `activex` | Contains ActiveX controls |
| `hidden_sheet` | A hidden sheet exists |
| `very_hidden_sheet` | A very hidden sheet exists |
| `invisible_characters` | Zero-width, direction-control or tag characters in strings |
| `instruction_like_text` | Wording that looks like instructions to an AI |
| `very_long_string` | A string over 10,000 characters (Power Query workbooks can show it, because the query is stored as one long encoded string) |
| `strings_not_checked` | Some parts could not be fully checked; strings, sheet states and relationships in them are unknown: `.xlsb` (binary), oversized XML parts, XML parts the checker cannot read, two attributes with the same local name on one element, nesting deeper than 256 levels, a part whose first two bytes contain NUL without a byte-order mark, nested text runs inside a paragraph, parts whose XML syntax is read differently by xlide's reader (such as a comment starting with `<!-->`) |

Check statuses: `pass`, `fail`, `error` (output outside the vocabulary or unexpected result), `timeout` (over 20 seconds), `sandbox_missing` (`sandbox-exec` not found).

<a name="limitations"></a>

## Limitations

- The string checks can miss things, and false positives happen. This is not antivirus. Leave virus scanning to your own endpoint protection.
- The file can change between the check and the read. The intake folder is outside the sandbox's write range, but processes outside the sandbox (you, other apps) can still replace files. Use `denyWrite`.
- Without the recommended settings, use outside the skill (other skills, or asking Claude directly to read the file with Bash) can still read the intake folder. `doctor.sh` runs only inside the skill.
- Project settings (a cloned repository's committed `.claude/settings.json` included) take precedence over your user settings. If they turn the sandbox off with `sandbox.enabled: false`, or run some commands outside it with `sandbox.excludedCommands`, those commands can read the intake folder in that project. `Read(...)` denies from every scope are combined, so the Read tool and file commands that name the path (`cat` and the like) stay blocked (except that with `allowManagedPermissionRulesOnly: true` in managed settings, the denies of the other scopes are not used; the skill's Read check then stops it; see the [settings reference](https://code.claude.com/docs/en/settings-reference.md)). The skill's first check (`doctor.sh`) catches a sandbox that is off, but not `excludedCommands`. To make Claude Code ignore these values in a repository's settings (`.claude/settings.json` and `.claude/settings.local.json`), the sandbox must be admin-required (`allowUnsandboxedCommands: false` in managed settings or with `--settings`; see [sandboxing](https://code.claude.com/docs/en/sandboxing.md)). `allowUnsandboxedCommands: false` in your user settings does not make it admin-required. The settings that make it admin-required do not turn the sandbox on, and even then Claude Code ignores a repository's `sandbox.enabled: false` only while your `~/.claude/settings.json` sets `sandbox.enabled: true`.
- Commands that match `sandbox.excludedCommands` run outside the sandbox even with `allowUnsandboxedCommands: false`. Read-only commands and commands an allow rule covers run with no prompt; in auto mode, so does any excluded command the classifier approves, and in `bypassPermissions` mode every excluded command does unless an ask rule matches it (see "Run commands outside the sandbox with `excludedCommands`" in [sandboxing](https://code.claude.com/docs/en/sandboxing.md)). Do not add commands that run other programs or can open files (`python3`, `uv`, `node`, `docker` and the like) to `excludedCommands` in your own settings either. Run such commands that do not work in the sandbox in a normal terminal.
- When the sandbox cannot start, Claude Code runs commands unsandboxed unless `failIfUnavailable` is `true` (see "Turn off the retry with strict sandbox mode" in [sandboxing](https://code.claude.com/docs/en/sandboxing.md)). The skill stops at its first check, but Bash outside the skill can read the intake folder. Use `failIfUnavailable` from the [recommended settings](#recommended-settings).
- Other MCP servers and hooks (including those of other plugins) run outside the sandbox and are subject to neither deny. Do not point one that can read files at the intake folder. A mod's own code also runs outside the sandbox (see "What runs outside the sandbox" in [sandboxing](https://code.claude.com/docs/en/sandboxing.md)), and a tool call a mod makes itself is not certain to be stopped by permission rules (see "Precedence among rules, hooks, and mods" in [permissions](https://code.claude.com/docs/en/permissions.md)). Do not install mods you have not checked.
- `disableAllHooks` can be set in a settings file at any scope, including the repository's `.claude/settings.json`, and then turns off this plugin's hooks. What counts is the value left after settings precedence applies (a project's `false` overrides a `true` in your user settings; see "Disable or remove hooks" in [hooks](https://code.claude.com/docs/en/hooks.md)). When the key is in a settings file other than managed settings, hooks from managed settings, Agent SDK hooks, and the hooks of plugins force-enabled in the managed `enabledPlugins` keep running (see `disableAllHooks` in the [settings reference](https://code.claude.com/docs/en/settings-reference.md)). The managed setting `allowManagedHooksOnly` also drops the hooks of plugins you installed yourself, unless they are force-enabled, while the plugin's xlide server still loads. When they are off, the main conversation can call xlide, and neither the input confirmation nor the check runs. Do not use the plugin in such an environment.
- A mod you install (a plugin whose code registers hooks) that approves tool calls (its `tool.check` returns `allow`) can override this plugin's hook denials where the built-in guard does not load. It can also let through some calls that a deny rule refuses (the documentation does not say which). The guard loads by default when the machine has managed settings or a `managed-mcp.json` file, or when the session runs on a Team or Enterprise `/login`; with none of these (a personal plan's login, an API key or a long-lived `CLAUDE_CODE_OAUTH_TOKEN`, for example), it does not (see "Precedence among rules, hooks, and mods" in [permissions](https://code.claude.com/docs/en/permissions.md)). Even where the guard loads, your organization's mods can override the hooks, and an administrator can remove the guard or let users' mods override it in managed settings (see [managing mods](https://code.claude.com/docs/en/plugins/mods/admin.md)). Do not install mods that approve tool calls. The skill's first check catches only a mod that overrides the denial of `xlide_doctor` from the main conversation; one that approves only other calls cannot be told apart.
- The check runs on the Command Line Tools Python 3.9.6, with its expat 2.2.8. Seatbelt stops a hijacked check from writing, using the network, or running programs, but it does not protect the verdict itself. Strict decoding of the character encoding, rejection of DTDs, and a 32 MiB limit per part narrow what can reach the parser.
- xlide expands VBA source with no size limit. A workbook with macros (the `vba_project` warning) can use a lot of memory.
- A crafted file can still make xlide use a lot of time or memory through the tools that stay allowed. Examples (measured values are in the [test report](docs/work/20261124_workbook-intake/test-report.md#review-5)): reading a long shared formula, a row with a huge number of cells, thousands of queries, many VBA line continuations. xlide runs outside the sandbox and has no memory limit. If things get heavy, stop and close that Claude Code session. If an xlide process is still left, stop only what is left, from a normal terminal (commands inside the sandbox cannot see it). List the processes with `pgrep -fl 'xlide-mcp.*--read-only'` (uvx and the Python it starts both match). The xlide of any other running Claude Code session (one in an IDE or the desktop app included) shows up too; if you cannot tell which ones are left over, close the other sessions as well, list again, and stop the listed PIDs with `kill`. I have not checked whether xlide ends when Claude Code closes. The heaviest shapes (calculation, static analysis of VBA, regular-expression search) are blocked by the hook.
- Claude Code's experimental agent teams (`CLAUDE_CODE_EXPERIMENTAL_AGENT_TEAMS`) must be off. When they are on, the agent that reads the workbook can message other teammates directly, so the hook blocks every xlide call while the variable has a non-empty value, `0` included (`agent_teams_enabled`). This check sees only the environment passed to the hook process. The start flag `--agent-teams` also enables agent teams, and the hook cannot see it. The skill stops instead when its Agent tool has a `name` or `team_name` parameter, which Claude Code adds only while agent teams are on (found by reading the Claude Code 2.1.332 binary). Do not start Claude Code with that flag.
- The plugin's MCP definition (`mcp/xlide.json`) pins only xlide-mcp and four dependencies. The other dependencies are resolved by uv when it builds the environment, which can happen again on a later start, so a newer version of them can arrive on any start (on purpose, to receive security fixes of the dependencies below).
- The input confirmation relies on a person answering the AskUserQuestion screen. In an environment where another plugin's hook or an SDK host fills in the answer, an approval can be recorded without a person confirming it.
- PreToolUse hooks run in parallel, and another plugin's or your own hook can rewrite the input with `updatedInput`. If one rewrites it after the guard allows the call, xlide can run on input that did not pass the confirmation or the check (xlide itself still refuses paths outside the intake folder). Do not install hooks that rewrite tool input.
- Tool names carry the prefix `mcp__plugin_workbook-intake_xlide__` (for example `mcp__plugin_workbook-intake_xlide__xlide_doctor`). A matcher that names only the server (`mcp__xlide__.*`) does not match them.
- xlide is visible to the main conversation too, because plugin subagents cannot declare their own MCP servers. Calls from the main conversation are blocked by the hook.
- A hook's allow only skips a prompt. Deny and ask rules in your settings still apply.
- Display tricks in a file name (look-alike characters, special spaces, combining marks) cannot be fully prevented. They need a real file of that name in the intake folder.
- `.xls` is not supported. xlide reads `.xlsb` sheets only on Windows (on macOS its sheet tool rejects `.xlsb`).
- The approval record lives in the plugin data directory. In an environment where a sandboxed command can write there, an approval can be forged.
- If the plugin cache is writable from a sandboxed session, the hooks could be modified. If your GitHub account is taken over, a bad update could be published; pinning by SHA with auto-update off helps you use only versions you have reviewed, but it does not prevent this.
- The environment can change where uv fetches from (for example `UV_DEFAULT_INDEX`).
- xlide finds `uvx` through PATH. Do not put a directory that a sandboxed command can write to at the front of PATH.
- xlide runs from uv's cache (`~/.cache/uv`, or `UV_CACHE_DIR`) outside the sandbox. Do not let sandboxed commands write to it: keep it out of the sandbox's write allowances, and for sessions started from `~` add the uv items of the [recommended settings](#recommended-settings). Code changed there would run with your privileges the next time xlide starts. The same goes for the Python that uv picks for `--python 3.15` (see `uv python find 3.15`), which may live outside the cache. A Python that uv does not manage (one installed with mise, for example) and the location of `uvx` itself are not covered by the recommended settings.
- macOS only. Windows live tools of xlide are not used.
- The skill checks the Read deny with one file name, `workbook-intake-read-check.xlsx`, so it cannot tell a deny that is narrower than the folder (for example `Read(~/workbook-intake/**/*.xlsx)`) from the right one. Write the rule for the whole folder, as in [Required settings](#required-settings).
- Not covered: people who use xlide without this plugin, and the Google Sheets connector.

<a name="troubleshooting"></a>

## Troubleshooting

Consent hook lines (`workbook-intake: consent=...`, `warnings_ack=...`). The line on success is `consent=recorded; check=<status>; failures=...; warnings=...` or `warnings_ack=recorded`. When not recorded, `reason=` is one of:

| Reason | Meaning |
| --- | --- |
| `bad_input` | The hook input or session ID could not be read |
| `question_mismatch` | The question was not the fixed one |
| `not_confirmed` | The answer was not "Confirmed" or "Continue" |
| `path_not_absolute` | The path was not absolute |
| `intake_dir_invalid` | The intake folder is not an absolute path, is missing or not a directory, is a symlink, is `/` or has `/` as its real path, or its path contains a colon |
| `outside_intake` | The file is outside the intake folder |
| `not_regular_file` | Not a regular file |
| `unsupported_extension` | Extension not supported |
| `file_too_large` | Over 100 MiB |
| `path_not_canonical` | The path is not its own real path, or has surrounding whitespace or control characters |
| `file_changed` | The file changed while it was being checked |
| `consent_store_unavailable` | The record cannot be written (plugin data directory missing, or the record could not be written in full) |
| `no_consent` | No input confirmation was recorded for this file content |
| `internal_error` | Unexpected hook error |

Guard hook denials (`workbook-intake: <reason>`, with failure or warning codes in parentheses when relevant):

| Reason | Meaning |
| --- | --- |
| `not_plugin_server` | The tool is not from this plugin's xlide (for example the project's own xlide), or Claude Code did not pass the server origin (an older version) |
| `tool_not_allowed` | The tool is not on the allowlist (`hooks/allowed-tools.txt`) |
| `wrong_caller` | The caller is not `workbook-intake:excel-analyst`. The skill's first check expects this refusal once, from the main conversation |
| `unexpected_path_argument` | A path-like argument other than `file_path` |
| `calculation_not_allowed` | A call that asks for calculation (such as `calculate=true`). xlide's calculation engine can use unbounded memory |
| `regex_not_allowed` | A call that asks for regular-expression search (`is_regex=true`). xlide runs the given regular expression with no time limit |
| `query_too_long` | A search `query` longer than 256 characters. The cost of a case-insensitive search grows with the body length times the query length |
| `agent_teams_enabled` | Agent teams are on (`CLAUDE_CODE_EXPERIMENTAL_AGENT_TEAMS` has a non-empty value). Turn them off and start Claude Code again |
| `missing_file_path` | The tool needs `file_path` |
| `bad_input` | The hook input could not be read |
| `outside_intake`, `path_not_absolute`, `intake_dir_invalid`, `not_regular_file`, `unsupported_extension`, `file_too_large` | Same as above |
| `path_not_canonical` | Same as above (the guard and xlide could resolve such a path to different files) |
| `consent_store_unavailable`, `no_consent` | Same as above |
| `check_failed` | The check failed (failure codes follow) |
| `check_timeout` | The check took over 20 seconds. This tends to happen with a workbook whose XML totals about 200 MB or more (for example a 50 MB `.xlsx` with many large sheets). The check runs on every read |
| `sandbox_missing` | `sandbox-exec` not found |
| `check_error` | The check result was unusable, or the file changed after the check |
| `warnings_not_acknowledged` | Warnings exist and no warning confirmation was recorded |
| `python_missing` | The Command Line Tools `python3` was not found (every xlide call is denied) |
| `internal_error` | Unexpected hook error |

If a hook denies a call, the skill stops and tells you why. It does not try to read the file another way.

If the skill stops at its first check because `xlide_doctor` returned a result or a permission prompt appeared, either the guard hook is not running in this session, or a mod overrode its denial or answered the call itself. Hooks are off when `disableAllHooks` is `true` after settings precedence applies (any settings file can set it), or when the managed setting `allowManagedHooksOnly` is on (with exceptions, such as the hooks of plugins force-enabled in the managed `enabledPlugins`); the mod case happens where the built-in guard does not load, and also with your organization's mods or an administrator's settings (see [Limitations](#limitations) for both). Do not use the plugin until the hook runs and no mod approves tool calls. If the check was refused with another reason, see the table above. If the skill stops at its Read check, the `Read(...)` deny rule for the intake folder is missing or does not match it: add it as described in [Required settings](#required-settings) (for another folder, `Read(//abs/path/**)`). A mod that approves tool calls can also make the skill stop here (see [Limitations](#limitations)). If a permission prompt appeared for that Read, decline it. The skill also stops when Read is turned off for the whole session (for example `--disallowedTools Read`), because the Read check then does not return the refusal of a deny rule. Start Claude Code without turning Read off, and add the deny from [Required settings](#required-settings). If the skill stops at its first check because its Agent tool has a `name` or `team_name` parameter, agent teams are on: unset `CLAUDE_CODE_EXPERIMENTAL_AGENT_TEAMS` or leave it empty, do not pass `--agent-teams`, and start Claude Code again. The skill also stops if it cannot see its Agent tool's definition; the subagent cannot be started in that session anyway.

If, at the last check of the install, the current value on the `/sandbox` Overrides tab is not "Strict sandbox mode", either `allowUnsandboxedCommands: false` is not loaded, or a higher-priority setting (managed settings, `--settings` and the like) sets it to `true`. A locked tab whose "Current setting" row reads "Allow unsandboxed fallback" means a higher-priority setting decides it. The skill's checks can pass in either case. If you cannot change it, do not use the plugin. `/sandbox` opens only in an interactive session, so when you use `-p` or the Agent SDK, check it in an interactive session started with the same settings.

`doctor.sh` items: `macos` (not macOS), `uvx` (uv not on PATH), `python3` (Command Line Tools missing, or its installation is not owned by root), `sandbox_exec` (`/usr/bin/sandbox-exec` missing), `intake_dir_valid` (the hook cannot use the intake folder setting: not an absolute path, `/` itself, contains `:`, a symlink, not a directory, or its real path is `/`; the `~user` form is not supported), `bash_sandboxed` (Bash does not run in a sandbox: the sandbox is off, or the required settings are missing; also when `sandbox-exec` fails with a message other than the one checked for, which was confirmed on macOS 26.7.1), `intake_dir_protected` (the sandbox did not refuse Bash's listing of the intake folder with `Operation not permitted`: the required settings are missing, the sandbox is off, or the folder does not exist). `bash_sandboxed` is `ok` inside any Seatbelt sandbox; it does not tell Claude Code's sandbox from another one. `intake_dir_protected` is probably also `ok` when the sandbox is on, the intake folder has no `denyRead`, and macOS privacy protection (for the Documents folder and the like) stops the listing (outside the sandbox, the protection was seen to stop the listing with the same line; inside it, this was not checked). In that state, the Command Line Tools `python3` (the one the hooks use), started from the same terminal app, could not open the files in the folder either (2026-11-30, macOS 26.7.1, after declining the prompt for access to the Documents folder), so workbooks probably cannot be analyzed. If you allow that prompt, though, Bash in the sandbox can probably read the folder for the rest of the session (not checked). If you keep the intake folder in such a protected place, check in your settings that the `denyRead` of the [required settings](#required-settings) covers it, and do not allow that prompt until you have checked.

If the xlide tools are not visible, check in this order:

1. In `/mcp`, look at the state of `plugin:workbook-intake:xlide`. If it is still connecting, start the skill again once it has connected (MCP servers connect in the background by default, and their tools become available as they finish; the first run takes a while, because uvx downloads Python and the packages). If it failed to connect, causes include a missing uv, a failed first-run download, and a first-run download that took longer than the startup timeout (`MCP_TIMEOUT`, 30 seconds by default); for the last, raise `MCP_TIMEOUT` and start Claude Code again (see [environment variables](https://code.claude.com/docs/en/env-vars.md)). If it is disabled (turned off in `/mcp`, or listed in `disabledMcpServers`), turn it on again in `/mcp` (see [mcp](https://code.claude.com/docs/en/mcp.md)).
2. In `/plugin`, look at the Errors tab for errors loading the plugin.
3. Check how Claude Code was started. With `--safe-mode`, no plugins and no MCP servers load. `--strict-mcp-config` skips the plugin's server, and `mcp__*` and the like in `--disallowedTools` remove MCP tools (see the [CLI reference](https://code.claude.com/docs/en/cli-reference.md)). A bare-name rule for MCP tools or this server in `permissions.deny` in a settings file probably removes them too (not checked).
4. Check the managed settings. With a `managed-mcp.json` file, plugin MCP servers cannot be used. A server that matches `deniedMcpServers` in managed settings, or one missing from `allowedMcpServers` when that list is set, disappears from `/mcp` (see [managed MCP](https://code.claude.com/docs/en/managed-mcp.md)).
5. If `/mcp` shows no `plugin:workbook-intake:xlide` but a server, whatever its name, that runs xlide-mcp with the same `uvx` command, see [A project's own xlide](#project-xlide). A server whose `Command` row, shown when you select it, has `uvx` and `xlide-mcp` is a candidate, including one turned off in `/mcp` (`◯`). Compare the `command` and `args` in the candidate's definition (the file on its `Config location` row) with the plugin's [`mcp/xlide.json`](mcp/xlide.json), down to the pinned versions. Compare them after replacing every `${...}` in both with the value of that environment variable in the session: the plugin's `--root` becomes `~/workbook-intake` when `WORKBOOK_INTAKE_DIR` is not set (the `/mcp` display leaves out this default). Claude Code probably compares the replaced values (not checked). If they differ, it is probably not a duplicate: do not remove it, and see the other steps.

The skill asks for the input confirmation with AskUserQuestion, so it cannot go on in a session without AskUserQuestion (`permissions.denyInsteadOfPrompting` set to `true`, AskUserQuestion removed with `--disallowedTools`, and the like). `--tools` restricts the built-in tools, so leaving AskUserQuestion out of it probably removes it as well (not checked).

<a name="maintenance"></a>

## Maintenance

The author maintains this in private time, as time allows. Regular updates are not promised, and replies to issues and pull requests are not promised either.

- Versions are pinned (xlide-mcp 1.2.4 and four dependencies). Security fixes to them do not arrive until the author bumps the pins. The other dependencies are not pinned: uv resolves them when it builds the environment, which can happen again on a later start, so their security fixes (and any other new version) can arrive without a bump.
- Pin the marketplace by commit SHA and keep auto-update off. Read the diff before you move the SHA. How to move it is in [Move the pin to a new commit](#pin-update).
- If you need fixes sooner, fork the repository and bump the pins yourself (MIT).
- The author's steps are in [docs/runbooks/maintenance.md](docs/runbooks/maintenance.md) (Japanese).

<a name="license"></a>

## License

MIT. See [LICENSE](LICENSE).

Thanks to the author of [xlide-mcp](https://github.com/WilliamSmithEdward/xlide_mcp) and to the authors of the libraries it is built on. They are MIT-licensed. They are not included in this repository; `uvx` fetches them from PyPI when the server starts.
