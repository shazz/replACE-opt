"""Tests of the patch tool. The real files are only made when REPLACE_BIN names your REPLACE.BIN: it is not part of this repository."""
import json
import os
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
import replopt  # noqa: E402  (needs the path above)

OLD, NEW = b"0123456789abcdef", b"456789XYZ0123"


def patch(**change: object) -> dict:
    """A small patch from OLD to NEW, with fields changed."""
    p = {"from_name": "OLD", "from_size": len(OLD), "from_sha256": replopt.sha256(OLD), "to_size": len(NEW),
         "to_sha256": replopt.sha256(NEW), "steps": [[4, 6], b"XYZ".hex(), [0, 4]]}
    return {**p, **change}


class Make(unittest.TestCase):
    def test_right_input(self) -> None:
        self.assertEqual(replopt.make(OLD, patch()), NEW)

    def test_wrong_version_is_refused(self) -> None:
        with self.assertRaisesRegex(replopt.PatchError, "this is not OLD"):
            replopt.make(OLD + b"!", patch())

    def test_damaged_patch_is_refused(self) -> None:
        with self.assertRaisesRegex(replopt.PatchError, "damaged"):
            replopt.make(OLD, patch(steps=[[4, 6], b"XYz".hex(), [0, 4]]))

    def test_copy_outside_the_file_is_refused(self) -> None:
        for step in ([-1, 4], [12, 5], [0, 0]):
            with self.assertRaisesRegex(replopt.PatchError, "outside"):
                replopt.make(OLD, patch(steps=[step]))


class CommandLine(unittest.TestCase):
    def test_wrong_file_writes_nothing(self) -> None:
        with tempfile.TemporaryDirectory() as d:
            f = Path(d) / "REPLACE.BIN"
            f.write_bytes(OLD)
            self.assertEqual(replopt.main([str(f)]), 1)
            self.assertEqual([p.name for p in Path(d).iterdir()], ["REPLACE.BIN"])

    def test_missing_file(self) -> None:
        self.assertEqual(replopt.main(["/nowhere/REPLACE.BIN"]), 1)

    def test_original_is_never_overwritten(self) -> None:
        with tempfile.TemporaryDirectory() as d:
            f = Path(d) / "REPLACE.BIN"
            f.write_bytes(OLD)
            self.assertEqual(replopt.main([str(f), "-o", str(f)]), 1)
            self.assertEqual(f.read_bytes(), OLD)


class RealFiles(unittest.TestCase):
    @unittest.skipUnless(os.environ.get("REPLACE_BIN"), "REPLACE_BIN is not set")
    def test_all_patches(self) -> None:
        source = Path(os.environ["REPLACE_BIN"]).read_bytes()
        for name, size in ((replopt.NORMAL, 34251), (replopt.HOST_PORT, 34251), (replopt.FILTER_FIX, 34241)):
            self.assertEqual(len(replopt.make(source, json.loads((replopt.PATCHES / name).read_text()))), size)

    @unittest.skipUnless(os.environ.get("REPLACE_BIN"), "REPLACE_BIN is not set")
    def test_options_choose_the_patch(self) -> None:
        with tempfile.TemporaryDirectory() as d:
            for option, name in (([], replopt.NORMAL), (["--host-port"], replopt.HOST_PORT), (["--filter-fix"], replopt.FILTER_FIX)):
                out = Path(d) / "OUT.BIN"
                self.assertEqual(replopt.main([os.environ["REPLACE_BIN"], "-o", str(out), *option]), 0)
                want = json.loads((replopt.PATCHES / name).read_text())["to_sha256"]
                self.assertEqual(replopt.sha256(out.read_bytes()), want)


if __name__ == "__main__":
    unittest.main()
