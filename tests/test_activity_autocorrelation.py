import io
import unittest

from test_activity_stability import recording
from src.activity_csv import CSVValidationError
from src.activity_autocorrelation import extract_autocorrelation


class AutocorrelationTests(unittest.TestCase):
    def test_alternating_hours(self):
        r = extract_autocorrelation(recording([(d, 1440, lambda t: t.hour % 2) for d in range(2)]))
        values = dict(r.correlations)
        self.assertAlmostEqual(values[1], -47/48)
        self.assertAlmostEqual(values[24], 24/48)

    def test_constant_and_short_recording(self):
        for days, v in ((2, 0), (2, 9), (1, 1)):
            r = extract_autocorrelation(recording([(d, 1440, lambda t: v) for d in range(days)]))
            self.assertEqual(r.correlations, ((1, None), (24, None)))

    def test_gap_not_bridged(self):
        r = extract_autocorrelation(recording([(d, 1440, lambda t: t.hour) for d in (0, 2)]))
        self.assertEqual((r.complete_days, r.contiguous_complete_days), (2, 1))
        self.assertIsNone(dict(r.correlations)[1])

    def test_earliest_tie_and_oversized_lag(self):
        r = extract_autocorrelation(recording([(0, 1440, lambda t: t.hour % 2),
                                               (1, 1440, lambda t: t.hour % 2),
                                               (3, 1440, lambda t: 9),
                                               (4, 1440, lambda t: 9)]), lags=(48, 1))
        self.assertEqual(r.correlations[0], (48, None))
        self.assertAlmostEqual(r.correlations[1][1], -47/48)

    def test_validation(self):
        for lags in ((), (0,), (True,), (1, 1), (2.5,)):
            with self.assertRaises(ValueError):
                extract_autocorrelation(io.StringIO(""), lags=lags)
        with self.assertRaises(ValueError):
            extract_autocorrelation(io.StringIO(""), minimum_days=1)
        stream = recording([(0, 1440, lambda t: 1)])
        with self.assertRaises(CSVValidationError):
            extract_autocorrelation(io.StringIO(stream.getvalue() + "bad,row,0\n"))
