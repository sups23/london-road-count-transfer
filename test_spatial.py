import unittest
from spatial import estimate, local_prediction, locations


def row(site, x, volume, year="2017", category="PA"):
    return dict(count_point_id=str(site), count_date=f"{year}-01-01", easting=str(x),
                northing="100", vehicles_12h=volume, road_category=category,
                direction_of_travel="W")


class BlockedPredictionTests(unittest.TestCase):
    def test_excludes_all_same_block_ids_and_other_years(self):
        rows = [row(1, 50, 300), row(2, 1999, 700), row(3, 2000, 10),
                row(4, 4000, 100), row(5, 6000, 50,"2018")]
        pred = estimate(rows, 2000, 0)
        self.assertEqual(pred[0]["donor_ids"], "3 4")
        self.assertEqual(pred[0]["pool"], 55)
        self.assertEqual(pred[0]["local"], 10)
        self.assertIsNone(pred[-1]["local"])
        rows[0]["vehicles_12h"] = 500
        self.assertEqual(estimate(rows, 2000, 0)[0]["pool"], 55)

    def test_tie_order_and_capped_pool(self):
        rows = [row(20, 4000, 0)] + [row(i, 2000, i) for i in range(7, 0, -1)]
        pred = estimate(rows, 2000, 0)[0]
        self.assertEqual(pred["donor_ids"], "1 2 3 4 5")
        self.assertEqual(local_prediction([(0, 1, 10), (0, 2, 20), (1, 3, 100)]), 15)

    def test_site_moved_across_grid_edge(self):
        rows = [row(1, 1999, 10), row(1, 2100, 30, "2018"), row(2, 2200, 20, "2018")]
        self.assertEqual(locations(rows), ({1: (1999, 100), 2: (2200, 100)}, {1}))
        pred = estimate(rows, 2000, 0)
        self.assertEqual(pred[0]["block"], pred[1]["block"])
        self.assertEqual(pred[1]["local"], 20)
