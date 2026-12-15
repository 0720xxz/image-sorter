"""CLI 冒烟测试：默认行为要和界面、README 一致。"""

from __future__ import annotations

import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tests"))

import make_samples  # noqa: E402

STAMP = "2020-03-15 10:00:00"


def make_source(base: Path) -> Path:
    src = base / "photos"
    src.mkdir()
    (src / "IMG_0001.jpg").write_bytes(make_samples.wrap_jpeg(make_samples.exif_block(STAMP)))
    return src


class TestCliDefaults(unittest.TestCase):
    def run_cli(self, *args: str) -> subprocess.CompletedProcess:
        return subprocess.run(
            [sys.executable, str(ROOT / "cli.py"), *args],
            capture_output=True, text=True, cwd=ROOT,
        )

    def test_default_renames_like_the_gui(self):
        with tempfile.TemporaryDirectory() as tmp:
            src = make_source(Path(tmp))
            r = self.run_cli("--source", str(src), "--apply")
            self.assertEqual(r.returncode, 0, r.stderr)
            names = sorted(p.name for p in (src / "2020-03").iterdir())
            self.assertEqual(names, ["20200315_100000.jpg"])

    def test_no_rename_keeps_the_original_name(self):
        with tempfile.TemporaryDirectory() as tmp:
            src = make_source(Path(tmp))
            r = self.run_cli("--source", str(src), "--apply", "--no-rename")
            self.assertEqual(r.returncode, 0, r.stderr)
            names = sorted(p.name for p in (src / "2020-03").iterdir())
            self.assertEqual(names, ["IMG_0001.jpg"])

    def test_deleted_duplicates_say_deleted_not_trashed(self):
        with tempfile.TemporaryDirectory() as tmp:
            src = make_source(Path(tmp))
            jpg = (src / "IMG_0001.jpg").read_bytes()
            (src / "IMG_0002.jpg").write_bytes(jpg)
            r = self.run_cli("--source", str(src), "--apply", "--delete-duplicates")
            self.assertEqual(r.returncode, 0, r.stderr)
            self.assertIn("已直接删除", r.stdout)
            self.assertNotIn("已移入隔离区", r.stdout)


if __name__ == "__main__":
    unittest.main(verbosity=2)
