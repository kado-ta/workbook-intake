import os
import platform
import stat
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

from tests.test_sandbox_profile import needs_sandbox

ROOT = Path(__file__).resolve().parent.parent
DOCTOR = ROOT / "scripts" / "doctor.sh"
sys.path.insert(0, str(ROOT / "hooks"))

import intake_common as ic  # noqa: E402


@unittest.skipUnless(platform.system() == "Darwin", "macOS only")
class DoctorTest(unittest.TestCase):
    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self._tmp.cleanup)
        self.home = Path(os.path.realpath(self._tmp.name)) / "home"
        self.home.mkdir()
        self.bin = Path(self._tmp.name) / "bin"
        self.bin.mkdir()
        self.intake = self.home / "workbook-intake"
        self.intake.mkdir()
        self.addCleanup(self._restore)

    def _restore(self):
        if self.intake.exists():
            os.chmod(self.intake, 0o700)

    def _fake_uvx(self):
        path = self.bin / "uvx"
        path.write_text("#!/bin/sh\nexit 0\n")
        path.chmod(stat.S_IRWXU)

    def _ls_on_path(self, message):
        # An ls that PATH finds before /bin/ls (GNU coreutils from Homebrew, say). It prints
        # message, where "$last" is the path it was given, and fails.
        path = self.bin / "ls"
        path.write_text('#!/bin/sh\nfor a; do last="$a"; done\necho "%s" >&2\nexit 2\n' % message)
        path.chmod(stat.S_IRWXU)

    def run_doctor(self):
        env = {
            "HOME": str(self.home),
            "PATH": str(self.bin) + ":/usr/bin:/bin",
        }
        return subprocess.run(
            ["/bin/bash", str(DOCTOR)], env=env, capture_output=True, text=True, timeout=30)

    def test_readable_intake_dir_stops(self):
        self._fake_uvx()
        r = self.run_doctor()
        self.assertEqual(r.returncode, 1)
        self.assertIn("missing intake_dir_protected", r.stdout)
        self.assertIn("See README: Requirements", r.stdout)

    def test_uvx_missing(self):
        r = self.run_doctor()
        self.assertEqual(r.returncode, 1)
        self.assertIn("missing uvx", r.stdout)

    def test_env_override_folder(self):
        self._fake_uvx()
        other = self.home / "other"
        other.mkdir()
        env = {"HOME": str(self.home), "PATH": str(self.bin) + ":/usr/bin:/bin",
               "WORKBOOK_INTAKE_DIR": str(other)}
        r = subprocess.run(["/bin/bash", str(DOCTOR)], env=env, capture_output=True,
                           text=True, timeout=30)
        self.assertIn("folder " + str(other), r.stdout.splitlines())

    def _run_env(self, **extra):
        env = {"HOME": str(self.home), "PATH": str(self.bin) + ":/usr/bin:/bin"}
        env.update(extra)
        return subprocess.run(["/bin/bash", str(DOCTOR)], env=env, capture_output=True,
                              text=True, timeout=30)

    def _run_in_seatbelt(self, denied, extra_rules="", **extra):
        # The refusal the sandbox gives under sandbox.filesystem.denyRead.
        profile = self.home.parent / "deny.sb"
        profile.write_text(
            '(version 1)\n(allow default)\n(deny file-read-data (subpath "%s"))\n%s\n'
            % (os.path.realpath(denied), extra_rules))
        env = {"HOME": str(self.home), "PATH": str(self.bin) + ":/usr/bin:/bin"}
        env.update(extra)
        return subprocess.run(["/usr/bin/sandbox-exec", "-f", str(profile), "/bin/bash", str(DOCTOR)],
                              env=env, capture_output=True, text=True, timeout=30)

    def test_python_not_owned_by_root_is_missing(self):
        self._fake_uvx()
        dev = Path(os.path.realpath(self._tmp.name)) / "dev"
        (dev / "usr" / "bin").mkdir(parents=True)
        fake = dev / "usr" / "bin" / "python3"
        fake.write_text("#!/bin/bash\nexit 1\n")
        fake.chmod(stat.S_IRWXU)
        r = self._run_env(DEVELOPER_DIR=str(dev))
        self.assertEqual(r.returncode, 1, r.stdout)
        self.assertIn("missing python3", r.stdout)

    def test_folder_line_with_realpath(self):
        self._fake_uvx()
        r = self._run_env()
        self.assertIn("folder " + str(self.intake), r.stdout.splitlines())

    def test_no_folder_line_when_folder_missing(self):
        self._fake_uvx()
        self.intake.rmdir()
        r = self._run_env()
        self.assertNotIn("folder ", r.stdout)

    def test_home_with_spaces(self):
        self._fake_uvx()
        home = Path(os.path.realpath(self._tmp.name)) / "my home"
        (home / "workbook-intake").mkdir(parents=True)
        r = self._run_env(HOME=str(home))
        self.assertIn("folder " + str(home / "workbook-intake"), r.stdout.splitlines())

    def test_empty_env_uses_default(self):
        self._fake_uvx()
        r = self._run_env(WORKBOOK_INTAKE_DIR="")
        self.assertIn("folder " + str(self.intake), r.stdout.splitlines())

    def test_env_starting_with_tilde(self):
        self._fake_uvx()
        other = self.home / "tilde dir"
        other.mkdir()
        r = self._run_env(WORKBOOK_INTAKE_DIR="~/tilde dir")
        self.assertIn("folder " + str(other), r.stdout.splitlines())

    def test_permission_denied_is_not_protected(self):
        self._fake_uvx()
        os.chmod(self.intake, 0)
        r = self.run_doctor()
        self.assertEqual(r.returncode, 1, r.stdout)
        self.assertIn("missing intake_dir_protected", r.stdout)

    def test_path_with_the_phrase_is_not_protected(self):
        self._fake_uvx()
        tricky = self.home / "Operation not permitted"
        tricky.mkdir()
        self.addCleanup(os.chmod, tricky, 0o700)
        os.chmod(tricky, 0)
        r = self._run_env(WORKBOOK_INTAKE_DIR=str(tricky))
        self.assertEqual(r.returncode, 1, r.stdout)
        self.assertIn("missing intake_dir_protected", r.stdout)

    def test_ls_on_path_is_not_used(self):
        # The folder is readable, so only an ls on PATH could print the refusal.
        self._fake_uvx()
        self._ls_on_path("ls: $last: Operation not permitted")
        r = self.run_doctor()
        self.assertEqual(r.returncode, 1, r.stdout)
        self.assertIn("missing intake_dir_protected", r.stdout)

    def test_realpath_on_path_is_not_used(self):
        # A realpath that PATH finds first must not decide intake_dir_valid or the folder line.
        self._fake_uvx()
        fake = self.bin / "realpath"
        fake.write_text("#!/bin/sh\necho /\n")
        fake.chmod(stat.S_IRWXU)
        lines = self._run_env().stdout.splitlines()
        self.assertIn("ok intake_dir_valid", lines)
        self.assertIn("folder " + str(self.intake), lines)

    def test_missing_folder_is_not_protected(self):
        self._fake_uvx()
        self.intake.rmdir()
        r = self.run_doctor()
        self.assertEqual(r.returncode, 1, r.stdout)
        self.assertIn("missing intake_dir_protected", r.stdout)

    def _hook_rejects_folder(self, value):
        # The folder part of the hook's check: resolve_in_intake() returns
        # intake_dir_invalid before it looks at the file.
        env = {"HOME": str(self.home), "WORKBOOK_INTAKE_DIR": value}
        with mock.patch.dict(os.environ, env):
            _, reason = ic.resolve_in_intake("/nonexistent-kad53/x.xlsx")
        return reason == "intake_dir_invalid"

    def test_intake_dir_valid_matches_hook(self):
        self._fake_uvx()
        (self.home / "tilde dir").mkdir()
        (self.home / "real-parent" / "sub").mkdir(parents=True)
        (self.home / "via-link").symlink_to(self.home / "real-parent")
        (self.home / "a:b").mkdir()
        (self.home / "link").symlink_to(self.intake)
        (self.home / "file").write_text("x")
        valid = [
            "",
            str(self.intake),
            "~/workbook-intake",
            str(self.intake) + "/",
            str(self.home / "tilde dir"),
            str(self.home / "via-link" / "sub"),
        ]
        invalid = [
            "relative/dir",
            "/",
            "//",
            "/.",
            str(self.home / "a:b"),
            str(self.home / "link"),
            str(self.home / "link") + "/",
            str(self.home / "missing"),
            str(self.home / "file"),
        ]
        for value in valid + invalid:
            with self.subTest(value=value):
                self.assertEqual(self._hook_rejects_folder(value), value in invalid)
                lines = self._run_env(WORKBOOK_INTAKE_DIR=value).stdout.splitlines()
                expected = "missing" if value in invalid else "ok"
                self.assertIn(expected + " intake_dir_valid", lines)

    def test_tilde_user_is_not_valid(self):
        # The hook expands "~root"; doctor.sh does not, and stops rather than guess.
        self._fake_uvx()
        r = self._run_env(WORKBOOK_INTAKE_DIR="~root/x")
        self.assertIn("missing intake_dir_valid", r.stdout.splitlines())

    def test_invalid_folder_stops(self):
        self._fake_uvx()
        (self.home / "link").symlink_to(self.intake)
        r = self._run_env(WORKBOOK_INTAKE_DIR=str(self.home / "link"))
        self.assertEqual(r.returncode, 1, r.stdout)
        self.assertIn("missing intake_dir_valid", r.stdout.splitlines())
        self.assertIn("See README: Requirements", r.stdout)

    @needs_sandbox
    def test_outside_sandbox_bash_sandboxed_missing(self):
        # needs_sandbox: only outside Seatbelt can sandbox-exec apply a profile.
        self._fake_uvx()
        r = self.run_doctor()
        self.assertIn("missing bash_sandboxed", r.stdout.splitlines())

    @needs_sandbox
    def test_seatbelt_bash_sandboxed_ok(self):
        self._fake_uvx()
        r = self._run_in_seatbelt(self.intake)
        self.assertIn("ok bash_sandboxed", r.stdout.splitlines())

    @needs_sandbox
    def test_protected_needs_bash_sandboxed(self):
        # The sandbox refuses the listing, but sandbox-exec fails with another message, so
        # nothing shows that Bash is in a sandbox: macOS privacy protection gives the same
        # "Operation not permitted" outside one.
        self._fake_uvx()
        r = self._run_in_seatbelt(
            self.intake, extra_rules='(deny process-exec (literal "/usr/bin/sandbox-exec"))')
        self.assertEqual(r.returncode, 1, r.stdout + r.stderr)
        lines = r.stdout.splitlines()
        self.assertIn("missing bash_sandboxed", lines)
        self.assertIn("missing intake_dir_protected", lines)

    @needs_sandbox
    def test_seatbelt_unprotected_folder_is_not_protected(self):
        # Outside a sandbox, bash_sandboxed already stops intake_dir_protected, so the plain
        # tests above reach the ls checks only inside Claude's Bash sandbox. Here Bash runs in
        # Seatbelt with an unrelated path denied: only the ls checks can say missing.
        self._fake_uvx()
        unrelated = self.home / "unrelated"
        unrelated.mkdir()
        locked = self.home / "locked"
        locked.mkdir()
        self.addCleanup(os.chmod, locked, 0o700)
        os.chmod(locked, 0)
        tricky = self.home / "Operation not permitted"
        tricky.mkdir()
        self.addCleanup(os.chmod, tricky, 0o700)
        os.chmod(tricky, 0)
        cases = {
            "readable": {},
            "permission denied": {"WORKBOOK_INTAKE_DIR": str(locked)},
            "phrase in path": {"WORKBOOK_INTAKE_DIR": str(tricky)},
            "missing": {"WORKBOOK_INTAKE_DIR": str(self.home / "missing")},
        }
        for name, extra in cases.items():
            with self.subTest(name):
                r = self._run_in_seatbelt(unrelated, **extra)
                lines = r.stdout.splitlines()
                self.assertEqual(r.returncode, 1, r.stdout + r.stderr)
                self.assertIn("ok bash_sandboxed", lines)
                self.assertIn("missing intake_dir_protected", lines)
        with self.subTest("ls on PATH"):
            self._ls_on_path("ls: $last: Operation not permitted")
            r = self._run_in_seatbelt(unrelated)
            lines = r.stdout.splitlines()
            self.assertIn("ok bash_sandboxed", lines)
            self.assertIn("missing intake_dir_protected", lines)

    @needs_sandbox
    def test_seatbelt_denied_folder_is_protected(self):
        self._fake_uvx()
        r = self._run_in_seatbelt(self.intake)
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertIn("ok intake_dir_protected", r.stdout)

    @needs_sandbox
    def test_seatbelt_denied_folder_with_gnu_ls_on_path_is_protected(self):
        self._fake_uvx()
        self._ls_on_path("ls: cannot open directory '$last': Operation not permitted")
        r = self._run_in_seatbelt(self.intake)
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertIn("ok intake_dir_protected", r.stdout)

    @needs_sandbox
    def test_seatbelt_denied_folder_with_spaces_is_protected(self):
        self._fake_uvx()
        other = self.home / "tilde dir"
        other.mkdir()
        r = self._run_in_seatbelt(other, WORKBOOK_INTAKE_DIR="~/tilde dir")
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertIn("ok intake_dir_protected", r.stdout)


if __name__ == "__main__":
    unittest.main()
