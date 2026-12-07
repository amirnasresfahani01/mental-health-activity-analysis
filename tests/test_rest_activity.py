import unittest

from src.rest_activity import summarize_amplitude


class RestActivityTests(unittest.TestCase):
    def test_known_daytime_window(self):
        r = summarize_amplitude([0]*7 + [20]*10 + [0]*7)
        self.assertEqual((r.m10, r.l5, r.m10_start_hour, r.l5_start_hour), (20, 0, 7, 0))
        self.assertEqual(r.relative_amplitude, 1)

    def test_midnight_crossing(self):
        r = summarize_amplitude([30]*5 + [2]*14 + [30]*5)
        self.assertEqual((r.m10, r.m10_start_hour), (30, 19))
        self.assertEqual((r.l5, r.l5_start_hour), (2, 5))
        self.assertAlmostEqual(r.relative_amplitude, 28/32)

    def test_low_window_crosses_midnight(self):
        r = summarize_amplitude([0]*2 + [10]*19 + [0]*3)
        self.assertEqual((r.l5, r.l5_start_hour), (0, 21))

    def test_constant_positive_and_ties(self):
        r = summarize_amplitude([7]*24)
        self.assertEqual((r.m10, r.l5, r.m10_start_hour, r.l5_start_hour), (7, 7, 0, 0))
        self.assertEqual(r.relative_amplitude, 0)

    def test_all_zero_is_undefined(self):
        r = summarize_amplitude([0]*24)
        self.assertIsNone(r.relative_amplitude)

    def test_large_finite_values(self):
        r = summarize_amplitude([1e308]*24)
        self.assertEqual(r.relative_amplitude, 0)

    def test_invalid_profiles(self):
        for values in ([1]*23, [1]*25, [1]*23+[float("nan")],
                       [1]*23+[float("inf")], [1]*23+[-1], [1]*23+[True],
                       [1]*23+["1"]):
            with self.subTest(values=values), self.assertRaises(ValueError):
                summarize_amplitude(values)
