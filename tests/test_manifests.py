import json
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent

XLIDE_ARGS = [
    "--no-config",
    "--python", "3.15",
    "--from", "xlide-mcp==1.2.4",
    "--with", "pyopenvba==6.6.0",
    "--with", "pyofficeeditor==0.4.1",
    "--with", "pyvbaanalysis==3.0.3",
    "--with", "mcp==2.3.0",
    "xlide-mcp", "--root", "${WORKBOOK_INTAKE_DIR:-~/workbook-intake}", "--read-only",
]
XLIDE_ENV = {"XLIDE_MCP_ALLOW_OUTSIDE_ROOTS": "0"}
# Not .mcp.json: Claude Code would also load that as a project server in sessions started
# in this repository (see tests/test_repository.py).
MCP_FILE = "mcp/xlide.json"
PROBE = "dev/probe/workbook-intake"
# The dummy intake folder of the re-check steps in docs/runbooks/maintenance.md, and the
# default intake folder those steps keep denied.
PROBE_FOLDER = "~/workbook-intake-probe"
REAL_FOLDER = "~/workbook-intake"


def load_json(relative_path):
    with open(ROOT / relative_path, encoding="utf-8") as f:
        return json.load(f)


def without_root_value(args):
    i = args.index("--root")
    return args[: i + 1] + args[i + 2:]


class ManifestTest(unittest.TestCase):
    def test_plugin_json(self):
        p = load_json(".claude-plugin/plugin.json")
        self.assertEqual(p["name"], "workbook-intake")
        self.assertEqual(p["license"], "MIT")
        self.assertEqual(p["engines"], {"claude-code": ">=2.1.295"})
        self.assertEqual(p["mcpServers"], "./" + MCP_FILE)

    def test_probe_plugin_json_names_its_mcp_file(self):
        p = load_json(PROBE + "/.claude-plugin/plugin.json")
        self.assertEqual(p["mcpServers"], "./" + MCP_FILE)

    def test_marketplace_json(self):
        m = load_json(".claude-plugin/marketplace.json")
        self.assertEqual(m["name"], "workbook-intake")
        self.assertEqual([(x["name"], x["source"]) for x in m["plugins"]], [("workbook-intake", "./")])

    def test_mcp_file_pins_versions_and_read_only(self):
        s = load_json(MCP_FILE)["mcpServers"]
        self.assertEqual(list(s), ["xlide"])
        self.assertEqual(s["xlide"]["command"], "uvx")
        self.assertEqual(s["xlide"]["args"], XLIDE_ARGS)
        self.assertEqual(s["xlide"]["env"], XLIDE_ENV)

    def test_dependabot_mirror_matches_mcp_file(self):
        pins = {XLIDE_ARGS[i + 1] for i, a in enumerate(XLIDE_ARGS) if a in ("--from", "--with")}
        lines = (ROOT / "deps/requirements.txt").read_text(encoding="utf-8").splitlines()
        mirror = {l.strip() for l in lines if l.strip() and not l.lstrip().startswith("#")}
        self.assertEqual(mirror, pins)

    def test_probe_pins_match_plugin(self):
        probe = load_json(PROBE + "/" + MCP_FILE)["mcpServers"]["xlide"]
        # The probe is a separate plugin and stays unpinned for Python (the pins that matter are versions).
        plugin_args = without_root_value(XLIDE_ARGS)
        i = plugin_args.index("--python")
        del plugin_args[i:i + 2]
        self.assertEqual(without_root_value(probe["args"]), plugin_args)
        self.assertEqual(probe["env"], XLIDE_ENV)

    def test_probe_settings_guard_the_dummy_folder(self):
        # Sessions 3a and 3b start with --setting-sources project,local, so these files are
        # all the settings those sessions have. Each turns the sandbox on and keeps the real
        # intake folder denied, and differs from the other only in the rule under test on the
        # dummy folder: the Read deny (3a) or the sandbox denyRead (3b). Compare whole files,
        # so that an extra rule on the dummy folder cannot mix the two cases.
        sandbox = {"enabled": True, "failIfUnavailable": True, "allowUnsandboxedCommands": False}
        expected = {
            "session-3a-read-deny.json": {
                "sandbox": dict(sandbox, filesystem={"denyRead": [REAL_FOLDER]}),
                "permissions": {"deny": ["Read(%s/**)" % PROBE_FOLDER, "Read(%s/**)" % REAL_FOLDER]},
            },
            "session-3b-sandbox-deny.json": {
                "sandbox": dict(sandbox, filesystem={"denyRead": [PROBE_FOLDER, REAL_FOLDER]}),
                "permissions": {"deny": ["Read(%s/**)" % REAL_FOLDER]},
            },
        }
        for name, want in expected.items():
            got = load_json("dev/probe/settings/" + name)
            # assertEqual alone would take 1 for true.
            self.assertEqual(json.dumps(got, sort_keys=True), json.dumps(want, sort_keys=True), name)

    def test_probe_default_root_is_the_dummy_folder(self):
        # Forgetting WORKBOOK_INTAKE_DIR must not point the probe, whose hooks let reads
        # through unchecked, at the real intake folder.
        args = load_json(PROBE + "/" + MCP_FILE)["mcpServers"]["xlide"]["args"]
        self.assertEqual(args[args.index("--root") + 1], "${WORKBOOK_INTAKE_DIR:-%s}" % PROBE_FOLDER)

    def test_probe_docs_name_the_dummy_folder(self):
        for path in ("docs/runbooks/maintenance.md", "dev/probe/README.md"):
            text = (ROOT / path).read_text(encoding="utf-8")
            self.assertIn("WORKBOOK_INTAKE_DIR='%s'" % PROBE_FOLDER, text, path)
