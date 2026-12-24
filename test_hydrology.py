import unittest
from hydrology import *


class Rain(unittest.TestCase):
    years = [20, 35, 12, 48, 27, 8, 31, 55, 19, 24]

    def test_rarer_storms_are_bigger(self):
        a, b, c = (gumbel(self.years, n) for n in (10, 50, 100))
        self.assertLess(a, b)
        self.assertLess(b, c)

    def test_a_short_record_is_refused(self):
        with self.assertRaises(ValueError):
            gumbel([10, 20], 50)
        with self.assertRaises(ValueError):
            gumbel(self.years, 1)


class Runoff(unittest.TestCase):
    def test_light_rain_on_dry_ground_runs_off_nowhere(self):
        self.assertEqual(curve_number_runoff(5, 60), 0.0)

    def test_asphalt_sheds_almost_everything(self):
        # With a curve number of 98 only about a millimetre of 50 is lost.
        self.assertGreater(curve_number_runoff(50, 98), 44)

    def test_runoff_is_never_more_than_the_rain(self):
        for cn in (40, 70, 95):
            for rain in (10, 50, 200):
                self.assertLessEqual(curve_number_runoff(rain, cn), rain)

    def test_a_bad_curve_number_is_refused(self):
        with self.assertRaises(ValueError):
            curve_number_runoff(50, 120)

    def test_rational_formula_on_a_round_case(self):
        # 36 mm/h on 1 km2 with everything running off is 10 m3/s.
        self.assertAlmostEqual(rational_peak(1.0, 36, 1.0), 10.0, 6)
        self.assertAlmostEqual(rational_peak(0.5, 36, 2.0), 10.0, 6)


class Catchment(unittest.TestCase):
    def test_a_steeper_catchment_drains_faster(self):
        self.assertLess(time_of_concentration(5, 300), time_of_concentration(5, 50))

    def test_unit_hydrograph_holds_one_mm_of_water(self):
        area, tc, step = 14.0, 1.5, 0.5
        volume = sum(unit_hydrograph(area, tc, step)) * step * 3600
        self.assertAlmostEqual(volume / (area * 1e6) * 1000, 1.0, 1)

    def test_the_flood_volume_matches_the_runoff(self):
        rain = [10] * 6
        flow = flood(rain, 85, 14.0, 1.5)
        runoff_mm = curve_number_runoff(sum(rain), 85)
        volume_mm = sum(flow) * 0.5 * 3600 / (14.0 * 1e6) * 1000
        # Within 5%: the triangle is cut into half-hour steps, so a little is lost.
        self.assertAlmostEqual(volume_mm, runoff_mm, delta=runoff_mm * 0.05)

    def test_the_same_rain_in_less_time_peaks_higher(self):
        slow = max(flood([5] * 12, 85, 14.0, 1.5))
        fast = max(flood([15] * 4, 85, 14.0, 1.5))
        self.assertGreater(fast, slow)


class Works(unittest.TestCase):
    def test_a_dam_that_releases_everything_holds_nothing(self):
        flow = [10, 50, 90, 40, 5]
        self.assertEqual(dam_storage(flow, 100), 0.0)
        self.assertGreater(dam_storage(flow, 20), 0)

    def test_a_wider_channel_is_shallower(self):
        self.assertLess(channel_depth(200, 30, 0.01), channel_depth(200, 12, 0.01))

    def test_manning_refuses_impossible_numbers(self):
        with self.assertRaises(ValueError):
            channel_depth(200, 0, 0.01)


if __name__ == "__main__":
    unittest.main()
