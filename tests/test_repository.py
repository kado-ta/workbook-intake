import json
import re
import subprocess
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
HOME_PATH = re.compile(r"/(?:Users|home)/[A-Za-z0-9._-]+/")


class RepositoryTest(unittest.TestCase):
    def test_no_user_home_paths_in_tracked_files(self):
        out = subprocess.run(
            ["git", "ls-files", "-z"], cwd=ROOT, check=True, stdout=subprocess.PIPE
        ).stdout.decode("utf-8")
        offenders = []
        for name in filter(None, out.split("\0")):
            path = ROOT / name
            if not path.is_file():
                continue
            text = path.read_bytes().decode("utf-8", errors="replace")
            if HOME_PATH.search(text):
                offenders.append(name)
        self.assertEqual(offenders, [])

    def test_no_tracked_mcp_json(self):
        # Claude Code loads .mcp.json as a project server from the starting folder and from
        # every parent folder, but reads .claude/settings.json from the starting folder only.
        # A .mcp.json here would give a session started in a subfolder an xlide that no hook
        # guards, with its root defaulting to the intake folder. The plugins name their MCP
        # definitions in plugin.json instead.
        out = subprocess.run(
            ["git", "ls-files", "-z"], cwd=ROOT, check=True, stdout=subprocess.PIPE
        ).stdout.decode("utf-8")
        names = [n for n in filter(None, out.split("\0")) if Path(n).name == ".mcp.json"]
        self.assertEqual(names, [])

    def test_project_settings_reject_the_project_xlide(self):
        # A second guard for a .mcp.json added by mistake. It covers only sessions started at
        # the repository root, because Claude Code reads this file from the starting folder.
        settings = json.loads((ROOT / ".claude" / "settings.json").read_text(encoding="utf-8"))
        self.assertIn("xlide", settings.get("disabledMcpjsonServers", []))
