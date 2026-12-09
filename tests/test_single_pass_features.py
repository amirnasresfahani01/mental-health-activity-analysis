import io
import importlib.util
import random
import unittest
from unittest.mock import patch

from test_activity_stability import recording
from src.activity_csv import CSVValidationError, iter_observations
from src.integrated_features import extract_features
from src.single_pass_features import extract_features_single_pass


@unittest.skipUnless(importlib.util.find_spec("numpy"), "requires locked NumPy environment")
class SinglePassTests(unittest.TestCase):
    def assert_equivalent(self, stream):
        expected = extract_features(stream)
        self.assertEqual(extract_features_single_pass(stream), expected)
        self.assertEqual(stream.read(), "")

    def test_equivalence_coverage_and_profiles(self):
        for days in (
            [(0, 100, lambda t: 8)],
            [(0, 1440, lambda t: 0)],
            [(d, 1440, lambda t: 7) for d in range(3)],
            [(d, 1440, lambda t: t.hour % 2) for d in range(3)],
            [(d, 1440, lambda t: t.hour) for d in (0, 2, 4)],
            [(0, 1440, lambda t: t.hour), (1, 100, lambda t: 99),
             (2, 1440, lambda t: 1), (3, 1440, lambda t: 2)],
            [(d, 1440, lambda t: t.hour if t.day < 3 else 5) for d in (0, 1, 3, 4)],
        ):
            with self.subTest(days=len(days)):
                self.assert_equivalent(recording(days))

    def test_seeded_random_equivalence(self):
        rng = random.Random(42)
        self.assert_equivalent(recording([(d, 1440, lambda t: rng.randrange(100)) for d in range(4)]))

    def test_one_parser_call(self):
        stream = recording([(0, 1440, lambda t: 1)])
        with patch("src.single_pass_features.iter_observations", wraps=iter_observations) as parser:
            extract_features_single_pass(stream)
            parser.assert_called_once_with(stream)

    def test_nonseekable(self):
        class NonSeekable(io.StringIO):
            def seek(self, *args):
                raise AssertionError("Unexpected seek")
            def seekable(self):
                return False
        raw = recording([(0, 1440, lambda t: 2)]).getvalue()
        self.assertEqual(extract_features_single_pass(NonSeekable(raw)), extract_features(io.StringIO(raw)))

    def test_empty_recording_rejected_by_both(self):
        for extractor in (extract_features, extract_features_single_pass):
            with self.subTest(extractor=extractor.__name__):
                with self.assertRaisesRegex(CSVValidationError, 'Recording has no observations'):
                    extractor(recording([]))

    def test_late_invalid_row(self):
        raw = recording([(0, 1440, lambda t: 1)]).getvalue()
        with self.assertRaises(CSVValidationError):
            extract_features_single_pass(io.StringIO(raw + "bad,row,0\n"))
