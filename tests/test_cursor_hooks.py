"""Contratos dos guardrails locais do Cursor (VTX-139)."""
from __future__ import annotations

import json
import tempfile
import unittest
from pathlib import Path

from scripts.hooks.guardrails import _sensitive_path, inspect_shell


class CursorHooksTests(unittest.TestCase):
    def test_hooks_json_declares_three_supported_events(self):
        config = json.loads(Path(".cursor/hooks.json").read_text(encoding="utf-8"))
        self.assertEqual(config["version"], 1)
        self.assertEqual(set(config["hooks"]), {"beforeShellExecution", "beforeReadFile", "afterFileEdit"})
        for event in config["hooks"]:
            self.assertTrue(config["hooks"][event][0]["command"].startswith("python "))

    def test_blocks_no_verify(self):
        self.assertIn("--no-verify", inspect_shell("git commit -m teste --no-verify", None))

    def test_blocks_force_push_variants(self):
        for command in ("git push --force origin main", "git push -f origin main",
                        "git push --force-with-lease origin main", "git push origin +main",
                        "git -C /tmp/repo push --force origin main"):
            with self.subTest(command=command):
                self.assertIsNotNone(inspect_shell(command, None))

    def test_blocks_secret_literal(self):
        self.assertIsNotNone(inspect_shell("export API_KEY=abcdefghijklmnop", None))
        self.assertIsNotNone(inspect_shell("curl -H 'Authorization: Bearer abcdefghijklmnop'", None))

    def test_allows_normal_shell_command(self):
        self.assertIsNone(inspect_shell("git status --short", None))

    def test_blocks_rm_rf_without_repository(self):
        self.assertIsNotNone(inspect_shell("rm -rf /tmp/build", None))

    def test_blocks_rm_rf_outside_repository(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp) / "repo"
            outside = Path(temp) / "outside"
            root.mkdir()
            outside.mkdir()
            (root / ".git").mkdir()
            self.assertIsNotNone(inspect_shell("rm -rf ../outside", str(root)))

    def test_allows_rm_rf_inside_repository(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp) / "repo"
            root.mkdir()
            (root / ".git").mkdir()
            self.assertIsNone(inspect_shell("rm -rf build", str(root)))

    def test_blocks_env_and_private_key_files(self):
        for path in ("/repo/.env", "/repo/.env.production", "/home/user/id_rsa",
                     "/repo/cert.pem", "/repo/credentials.json"):
            with self.subTest(path=path):
                self.assertTrue(_sensitive_path(path))

    def test_allows_env_examples(self):
        for path in ("/repo/.env.example", "/repo/.env.sample", "/repo/.env.template", "/repo/.env.test.example"):
            with self.subTest(path=path):
                self.assertFalse(_sensitive_path(path))


if __name__ == "__main__":
    unittest.main()
