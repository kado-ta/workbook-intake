# workbook-intake probe

> [!CAUTION]
> This plugin exists only to check how Claude Code behaves with plugin hooks, subagents and MCP servers.
> Its hooks let xlide calls through without any checks or consent.
> Do not install it for normal analysis.

The probe has the same plugin name (`workbook-intake`) as the real plugin, so that tool names and the subagent's `agent_type` look the same as in real use.
Install it from its own marketplace (`workbook-intake-probe`), run the checks, and uninstall it afterwards.

The hook writes each hook input to `probe.log` in the plugin data directory (`${CLAUDE_PLUGIN_DATA}`).
The log contains file paths, so do not commit it.

The steps and the list of checks are in the first verification record (`docs/work/20261124_workbook-intake/research-plugin-behavior.md`). For later re-checks, the maintenance runbook (`docs/runbooks/maintenance.md`) says how to copy those steps and what to change in them, and lists the values to compare.

`settings/` holds the extra settings that later sessions pass with `claude --settings`, so that the local settings file written by the install stays untouched.
Start the sessions that compare denies (3a and 3b) with `--setting-sources project,local` as well: lists passed with `--settings` merge with the lists in your user settings, so your own denies and sandbox settings would otherwise mix in.
Those two files therefore turn the sandbox on and keep the real intake folder `~/workbook-intake` denied themselves, and differ only in the rule they put on the dummy intake folder `~/workbook-intake-probe`.
Start every probe session with `WORKBOOK_INTAKE_DIR='~/workbook-intake-probe'`; the probe's MCP definition also falls back to that folder. See the re-check steps in the runbook.
