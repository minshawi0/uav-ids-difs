import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
import preprocess
from check_splits import check


class RoundTrip(unittest.TestCase):
    def test_disk_replay_and_tamper_detection(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            csv = root / "source.csv"
            raw = pd.DataFrame(
                {
                    "field": list(range(20)) * 2,
                    "ip.ttl": ["10.0.0.1"] * 40,
                    "Label": ["DoS"] * 20 + ["Normal"] * 20,
                }
            )
            raw.to_csv(csv, index=False)
            with (
                patch.object(preprocess, "OUT", root),
                patch.dict(preprocess.SCENARIOS, {"uav": {"path": csv, "label": "Label"}}),
            ):
                preprocess.build("uav")
            for path in [root / "uav", root / "uav" / "blocks"]:
                check(path, raw)
                (path / "val.parquet").write_bytes(b"corrupt test fixture")
                with self.assertRaisesRegex(ValueError, "changed file"):
                    check(path, raw)
