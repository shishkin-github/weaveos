import contextlib
import io
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch

import install


class RtcTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)
        self.adjtime = self.root / "adjtime"

    def test_reads_third_line_without_timedatectl(self):
        for mode in ("UTC", "LOCAL"):
            with self.subTest(mode=mode), patch("install.subprocess.run") as run:
                # Only field three specifies the mode, even if a later line says LOCAL.
                data = f"0.0 0 0.0\n0\n{mode}\nLOCAL\n".encode()
                self.adjtime.write_bytes(data)
                self.assertEqual(install.rtc_mode(self.adjtime), mode)
                self.assertEqual(self.adjtime.read_bytes(), data)
                run.assert_not_called()

    def test_falls_back_to_read_only_timedatectl(self):
        for contents in (None, b"", b"LOCAL\n0\n", b"0\n0\n???\n"):
            for value, expected in ((b"yes\n", "LOCAL"), (b"no\n", "UTC"), (b"?", None)):
                with self.subTest(contents=contents, value=value), patch("install.subprocess.run") as run:
                    if contents is not None:
                        self.adjtime.write_bytes(contents)
                    run.return_value.stdout = value
                    self.assertEqual(install.rtc_mode(self.adjtime), expected)
                    self.assertEqual(run.call_args.args[0],
                                     ["timedatectl", "show", "--property=LocalRTC", "--value"])
                    self.assertTrue(run.call_args.kwargs["check"])
                    self.assertLessEqual(run.call_args.kwargs["timeout"], 2)

    def test_best_effort_without_permissions_or_service(self):
        for error in (FileNotFoundError(), PermissionError(),
                      subprocess.CalledProcessError(1, "timedatectl"),
                      subprocess.TimeoutExpired("timedatectl", 2)):
            with self.subTest(error=type(error)), patch.object(Path, "open", side_effect=PermissionError()), \
                    patch("install.subprocess.run", side_effect=error):
                self.assertIsNone(install.rtc_mode(self.adjtime))

    def test_installer_only_warns_for_local(self):
        for mode in ("LOCAL", "UTC", None):
            with self.subTest(mode=mode), patch("install.rtc_mode", return_value=mode), \
                    contextlib.redirect_stderr(io.StringIO()) as err, \
                    contextlib.redirect_stdout(io.StringIO()) as out:
                install.report_rtc()
                self.assertEqual(out.getvalue(), "")
                if mode == "LOCAL":
                    self.assertIn("LOCAL", err.getvalue())
                    self.assertIn("docs/INSTALL.md", err.getvalue())
                else:
                    self.assertEqual(err.getvalue(), "")

    def test_check_only_entrypoint_does_not_install(self):
        # No KDE, helpers or existing installer state; run as the invoking user.
        result = subprocess.run([sys.executable, str(install.ROOT / "install.py"), "--check-rtc"],
                                cwd=self.root, env={**os.environ, "HOME": str(self.root),
                                                   "PATH": "", "XDG_CURRENT_DESKTOP": ""},
                                capture_output=True, check=True, text=True, timeout=5)
        self.assertTrue(result.stdout.strip() or result.stderr.strip())
        self.assertEqual(list(self.root.iterdir()), [])
