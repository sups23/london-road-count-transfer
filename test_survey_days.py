import unittest

from survey_days import summarize


class SurveyDayTests(unittest.TestCase):
    def setUp(self):
        self.rows = [dict(count_point_id="12", count_date="2017-03-02",
                          direction_of_travel="N", road_category="PA",
                          easting="520000", northing="170000", hour=str(hour),
                          all_motor_vehicles=str(hour - 7)) for hour in range(7, 19)]

    def test_zero_is_a_valid_observation(self):
        totals, excluded = summarize(self.rows)
        self.assertEqual(totals[0]["vehicles_12h"], 66)
        self.assertFalse(excluded)

    def test_duplicate_cannot_replace_missing_hour(self):
        totals, excluded = summarize(self.rows[:-1] + [self.rows[0]])
        self.assertFalse(totals)
        self.assertIn("duplicate hour", excluded[0]["reason"])
        self.assertIn("missing hour", excluded[0]["reason"])

    def test_combined_direction_is_ineligible(self):
        totals, excluded = summarize([dict(r, direction_of_travel="C") for r in self.rows])
        self.assertFalse(totals)
        self.assertIn("direction", excluded[0]["reason"])
