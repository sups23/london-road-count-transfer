import unittest
from evaluate import distance_band, summarize_predictions


class ScoreTests(unittest.TestCase):
    def test_sites_receive_equal_weight(self):
        def row(site, change):
            return dict(site=site, block="a", eligible=1, difference=change, pool_error=10, local_error=10+change)
        result = summarize_predictions([row(1, 1), row(1, 3), row(2, 10), dict(eligible=0, block="b")])
        self.assertEqual(result["difference"], 6)
        self.assertEqual((result["scored"],result["targets"]), (3,4))

    def test_bins(self):
        self.assertEqual(distance_band(999), "0–1")
        self.assertEqual(distance_band(1000), "1–2")
        self.assertEqual(distance_band(5000), "5+")
