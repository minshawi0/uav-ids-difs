import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

import torch

from part1 import baseline as b


class PartOneTests(unittest.TestCase):
    def test_schedule_and_output_protection(self):
        self.assertEqual(b.PRESETS["table8"], (20, 2048, 5))
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            out = root / "run"
            sample = (torch.zeros((6, 1, 8)), torch.tensor([0, 1] * 3))
            fake = ({"rows_saved": {}, "seed": 42}, list("abcdefgh"), ["a", "b"], [sample] * 3)
            with (
                patch.object(b, "verify", return_value=fake),
                patch.object(b, "sha", return_value="fixture"),
                patch.object(b, "predict", return_value=torch.zeros((6, 2))),
            ):
                b.run(root, out)
                checks = b.read(out / "checks.json")
                self.assertEqual((checks["completed_epochs"], checks["best_epoch"]), (6, 1))
                with self.assertRaises(FileExistsError):
                    b.run(root, out)

    def test_reject_wrong_archive_and_gcs(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "bad.zip").write_bytes(b"bad")
            with self.assertRaises(ValueError):
                b.extract(root / "bad.zip", root)
            with self.assertRaises(ValueError):
                b.run(root, root / "new", "gcs")
