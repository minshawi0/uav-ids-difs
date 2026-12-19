import sys
import unittest
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from preproc_lib import Preprocessor, parse_all, to_numeric
from preprocess import LABEL_MAP, build, canonical_label, hashes, overlap, partition


class PipelineTests(unittest.TestCase):
    def test_spellings(self):
        expected = {
            "Brute-Force": ["Bruteforce", "Brute-Force"],
            "DDoS": ["DDoS"],
            "DoS": ["DoS"],
            "GPS Jamming": ["Jamming"],
            "Evil Twin": ["Evil", "Ewil Twin", "Evil Twin"],
            "Reconnaissance": ["Reco", "Reconnaissance", "Reconnassiance"],
            "Replay": ["reply", "Replay"],
            "Fake Landing": ["FakeLanding", "Fake Landing"],
            "Normal": ["Normal"],
            "MITM": ["MITM"],
            "Scanning": ["Scanning"],
            "ICMP Flooding": ["ICMP Flooding"],
            "UDP Flooding": ["UDP Flooding"],
            "De-authentication": ["De-authentication"],
        }
        self.assertEqual({v.lower(): c for c, vs in expected.items() for v in vs}, LABEL_MAP)
        for name, variants in expected.items():
            for value in variants:
                self.assertEqual(canonical_label(" " + value + " "), name)
        with self.assertRaises(ValueError):
            canonical_label("unknown")

    def test_parser(self):
        a = to_numeric(
            pd.Series(
                [
                    "0x00",
                    " 0Xff ",
                    "4 bytes",
                    "-18 dBm",
                    "10.0.0.1",
                    "ab:cd:ef:01:23:45",
                    "inf",
                    "foo",
                    "0xjunk",
                    None,
                ]
            )
        )
        np.testing.assert_array_equal(a[:4], [0, 255, 4, -18])
        self.assertTrue(a[4:].isna().all())

    def test_policy_and_dedup(self):
        raw = pd.DataFrame(
            {
                "f": ["0", "0x00", "-0.0"],
                "ip.proto": [0, 1, 2],
                "ip.ttl": [1, 2, 3],
                "wlan.seq": [1, 2, 3],
                "ip.dst": ["a", "b", "c"],
            }
        )
        x, _, cats = parse_all(raw)
        self.assertEqual(list(x), ["f"])
        self.assertFalse(cats)
        self.assertEqual(hashes(x.assign(label=[0, 0, 1])).nunique(), 2)
        self.assertIn("ip.dst", parse_all(raw, True)[2])

    def test_train_fit(self):
        raw = pd.DataFrame({"n": [0, 4, None, 500], "cat": ["b", "a", "a", "new"]})
        obj = Preprocessor.fit(raw.iloc[:3], ["cat"])
        self.assertEqual(obj.state["medians"]["n"], 2)
        self.assertEqual(obj.encode(raw).iloc[-1, 1], -1)
        np.testing.assert_allclose(
            obj.inverse_numeric(obj.transform(raw)).n, [0, 4, 2, 500], atol=1e-5
        )

    def test_blocks_and_support(self):
        y = pd.Series([0, 1] * 6)
        a, b, c = partition(y, True, 42)
        self.assertEqual([len(a), len(b), len(c)], [8, 2, 2])
        self.assertLess(a.max(), b.min())
        self.assertLess(b.max(), c.min())
        self.assertEqual(sorted(np.concatenate(partition(y, False, 42))), list(range(12)))

    def test_conflicts(self):
        train = pd.DataFrame({"x": [1, 2], "label": [1, 0]})
        test = pd.DataFrame({"x": [1, 3, 3, 2], "label": [0, 1, 0, 0]})
        m = overlap(train, test)
        self.assertEqual(m["same_xy"], 1)
        self.assertEqual(m["different_label_share"], 0.25)
        self.assertEqual(m["test_ceiling"], 0.75)

    def test_quarantine(self):
        with self.assertRaisesRegex(ValueError, "quarantined"):
            build("gcs")
