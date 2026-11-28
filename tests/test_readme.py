import importlib.util
import json
import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
EN = (ROOT / "README.md").read_text(encoding="utf-8") if (ROOT / "README.md").exists() else ""
JA_PATH = ROOT / "README.ja.md"
JA = JA_PATH.read_text(encoding="utf-8") if JA_PATH.exists() else ""
RUNBOOK = "docs/runbooks/maintenance.md"
SECTIONS = ("Requirements", "Install", "Usage", "Checks",
            "Limitations", "Troubleshooting", "Maintenance", "License")


def h2(text):
    return re.findall(r"^## (.+)$", text, flags=re.M)


class ReadmeTest(unittest.TestCase):
    def test_states_no_affiliation(self):
        self.assertIn("not affiliated with xlide-mcp or NVIDIA SkillSpector", EN)
        self.assertIn("xlide-mcp とも NVIDIA SkillSpector とも関係のない", JA)

    def test_states_own_risk(self):
        self.assertIn("at your own risk", EN)
        self.assertIn("自己責任", JA)

    def test_has_required_sections(self):
        titles = h2(EN)
        for name in SECTIONS:
            self.assertIn(name, titles)

    def test_links_between_languages(self):
        self.assertIn("README.ja.md", EN)
        self.assertIn("README.md", JA)

    def test_japanese_has_same_sections(self):
        self.assertEqual(len(h2(EN)), len(h2(JA)))

    def test_japanese_sections_match_in_order(self):
        ja_anchors = re.findall(r'<a name="([^"]+)"></a>\n\n## ', JA)
        required = [name.lower() for name in SECTIONS]
        self.assertEqual([a for a in ja_anchors if a in required], required)
        en_order = [t for t in h2(EN) if t in SECTIONS]
        self.assertEqual(en_order, list(SECTIONS))

    def test_vocabulary_is_documented_in_both(self):
        spec = importlib.util.spec_from_file_location(
            "check_workbook", ROOT / "scripts" / "check_workbook.py")
        module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)
        doctor = (ROOT / "scripts" / "doctor.sh").read_text(encoding="utf-8")
        items = re.findall(r"^\s*if .*; then report (\w+) 0;", doctor, flags=re.M)
        items += re.findall(r"report (intake_dir_protected) [01]", doctor)
        self.assertIn("uvx", items)
        codes = list(module.FAILURE_CODES) + list(module.WARNING_CODES) + items
        for name, text in (("README.md", EN), ("README.ja.md", JA)):
            for code in codes:
                self.assertIn("`%s`" % code, text, "%s: %s" % (name, code))

    def test_readme_describes_consent_records(self):
        for name, text in (("README.md", EN), ("README.ja.md", JA)):
            self.assertIn("${CLAUDE_PLUGIN_DATA}/consents/", text, name)
            self.assertIn("~/.claude/plugins/data/", text, name)
            self.assertIn("SHA-256", text, name)
            self.assertIn("--keep-data", text, name)

    def test_required_settings_enable_sandbox(self):
        for name, text in (("README.md", EN), ("README.ja.md", JA)):
            start = text.index('<a name="required-settings"></a>')
            blocks = re.findall(r"```json\n(.*?)\n```", text[start:], flags=re.S)
            settings = json.loads(blocks[0])
            self.assertIs(settings["sandbox"]["enabled"], True, name)
            self.assertTrue(settings["sandbox"]["filesystem"]["denyRead"], name)
            self.assertTrue(settings["permissions"]["deny"], name)

    def test_required_settings_turn_off_unsandboxed_retry(self):
        # With the default true, Claude can retry a command outside the sandbox, and an allow
        # rule, bypassPermissions or the auto mode classifier approves the retry with no prompt.
        # A script that opens the folder does not name it, so the Read deny does not stop it.
        for name, text in (("README.md", EN), ("README.ja.md", JA)):
            start = text.index('<a name="required-settings"></a>')
            blocks = re.findall(r"```json\n(.*?)\n```", text[start:], flags=re.S)
            settings = json.loads(blocks[0])
            self.assertIs(settings["sandbox"].get("allowUnsandboxedCommands"), False, name)

    def test_recommended_settings_example_guards_folder_and_uv(self):
        # The Read deny of the required settings already stops Edit and Write on the folder;
        # the Edit deny adds NotebookEdit. The uv locations hold code that xlide runs outside
        # the sandbox, so neither sandboxed commands nor the edit tools may write there.
        for name, text in (("README.md", EN), ("README.ja.md", JA)):
            start = text.index('<a name="recommended-settings"></a>')
            blocks = re.findall(r"```json\n(.*?)\n```", text[start:], flags=re.S)
            settings = json.loads(blocks[0])
            deny = settings["permissions"]["deny"]
            deny_write = settings["sandbox"]["filesystem"]["denyWrite"]
            for path in ("~/workbook-intake", "~/.cache/uv", "~/.local/share/uv"):
                self.assertIn(path, deny_write, name)
                self.assertIn("Edit(%s/**)" % path, deny, name)

    def test_recommended_settings_example_keeps_required_settings(self):
        # The example shares the top-level keys of the required settings. Pasted as a second
        # "sandbox" or "permissions" key, the later one wins silently, so the example must be
        # the complete form that still turns the sandbox on and denies reading the folder.
        # Compare with the required-settings block itself, so a value added there later is
        # caught when the example is not updated.
        def first_json(text, anchor):
            start = text.index('<a name="%s"></a>' % anchor)
            return json.loads(re.findall(r"```json\n(.*?)\n```", text[start:], flags=re.S)[0])

        def missing(required, example, path=""):
            out = []
            for key, value in required.items():
                where = "%s.%s" % (path, key)
                if key not in example:
                    out.append(where)
                elif isinstance(value, dict):
                    out += missing(value, example[key], where)
                elif isinstance(value, list):
                    out += ["%s[%r]" % (where, item) for item in value if item not in example[key]]
                elif example[key] != value:
                    out.append(where)
            return out

        for name, text in (("README.md", EN), ("README.ja.md", JA)):
            required = first_json(text, "required-settings")
            example = first_json(text, "recommended-settings")
            self.assertEqual(missing(required, example), [], name)

    def test_another_folder_example_matches_required_settings(self):
        # The example shows the required settings after the folder change. Compare it with the
        # required-settings block with the paths changed, so a key added there later is caught
        # when the example is not updated. The example sits in a list item, so its fences are
        # indented. Compare the serialized forms: as dicts, a 0 in the example would equal false.
        def first_json(text, anchor):
            start = text.index('<a name="%s"></a>' % anchor)
            return re.findall(r"```json\n(.*?)\n\s*```", text[start:], flags=re.S)[0]

        for name, text in (("README.md", EN), ("README.ja.md", JA)):
            required = first_json(text, "required-settings").replace("~/workbook-intake", "~/received")
            example = first_json(text, "another-folder")
            self.assertEqual(json.dumps(json.loads(example), sort_keys=True),
                             json.dumps(json.loads(required), sort_keys=True), name)

    def test_install_names_both_scopes_and_files(self):
        for name, text in (("README.md", EN), ("README.ja.md", JA)):
            start = text.index('<a name="install"></a>')
            section = text[start:text.index('<a name="usage"></a>')]
            for anchor in ("install-every-project", "install-one-project", "required-settings"):
                self.assertIn('<a name="%s"></a>' % anchor, section, name)
            self.assertIn("--scope local", section, name)
            self.assertIn("`~/.claude/settings.json`", section, name)
            self.assertIn("`.claude/settings.local.json`", section, name)

    def test_maintenance_links_runbook(self):
        self.assertIn(RUNBOOK, EN)
        self.assertIn(RUNBOOK, JA)
        self.assertTrue((ROOT / RUNBOOK).is_file())

    def test_relative_doc_links_resolve(self):
        # Links between documents (the runbook to README.ja.md#pin-update, the READMEs to
        # the work records) break silently when a file or an anchor is renamed.
        link = re.compile(r"\]\(([^)#:\s]+\.md)(?:#([^)\s]+))?\)")
        for name in ("README.md", "README.ja.md", RUNBOOK):
            source = ROOT / name
            for rel, anchor in link.findall(source.read_text(encoding="utf-8")):
                target = source.parent / rel
                self.assertTrue(target.is_file(), "%s -> %s" % (name, rel))
                if anchor:
                    self.assertIn('<a name="%s"></a>' % anchor, target.read_text(encoding="utf-8"),
                                  "%s -> %s#%s" % (name, rel, anchor))

    def test_internal_anchors_exist_and_are_unique(self):
        for name in ("README.md", "README.ja.md", RUNBOOK):
            text = (ROOT / name).read_text(encoding="utf-8") if (ROOT / name).exists() else ""
            anchors = re.findall(r'<a name="([^"]+)"></a>', text)
            self.assertEqual(len(anchors), len(set(anchors)), name)
            for target in re.findall(r"\]\(#([^)]+)\)", text):
                self.assertIn(target, anchors, name)


if __name__ == "__main__":
    unittest.main()
