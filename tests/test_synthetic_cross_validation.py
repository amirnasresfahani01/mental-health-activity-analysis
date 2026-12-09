import importlib.util
import unittest
from unittest.mock import patch
from src.synthetic_cross_validation import participant_folds, evaluate_cross_validation
from src.training_preprocessing import fit_preprocessor
from test_synthetic_logistic import invented_rows


class FoldTests(unittest.TestCase):
    def test_partition(self):
        rows = [(i, y) for i, y, _ in invented_rows()]
        splits = participant_folds(rows)
        seen = []
        for s in splits:
            self.assertFalse(set(s.train) & set(s.test))
            self.assertEqual(len(s.train), 32)
            self.assertEqual(len(s.test), 8)
            self.assertEqual(sum(dict(rows)[i] for i in s.test), 4)
            seen.extend(s.test)
        self.assertEqual(sorted(seen), sorted(dict(rows)))
        self.assertEqual(splits, participant_folds(reversed(rows * 2)))

    def test_unequal_class_sizes(self):
        rows = [(f"{y}-{i}", y) for y, n in ((0, 7), (1, 11)) for i in range(n)]
        splits = participant_folds(rows, folds=3)
        self.assertEqual(sum(len(s.test) for s in splits), 18)
        for s in splits:
            self.assertEqual({dict(rows)[i] for i in s.test}, {0, 1})

    def test_invalid_folds(self):
        for k in (0, 1, True, 21, 1000000):
            with self.assertRaises(ValueError):
                participant_folds([(i, y) for i, y, _ in invented_rows()], folds=k)

    def test_conflicting_labels(self):
        with self.assertRaises(ValueError):
            participant_folds([("a", 0), ("a", 1)])


@unittest.skipUnless(importlib.util.find_spec("numpy"), "requires locked NumPy")
class CrossValidationTests(unittest.TestCase):
    def test_pooled_metrics(self):
        result = evaluate_cross_validation(invented_rows())
        self.assertEqual(result.fold_sizes, (8,)*5)
        self.assertEqual(result.pooled_logistic.accuracy, 1)
        self.assertEqual(result.pooled_majority.accuracy, .5)
        self.assertEqual(result.pooled_logistic.tp, 20)
        self.assertEqual(result.pooled_logistic.tn, 20)
        self.assertEqual(result, evaluate_cross_validation(reversed(invented_rows())))

    def test_preprocessing_refit_each_fold(self):
        calls = []
        def check(rows, split):
            rows = list(rows)
            self.assertEqual({i for i, _ in rows}, set(split.train))
            self.assertFalse({i for i, _ in rows} & set(split.test))
            calls.append(split)
            return fit_preprocessor(rows, split)
        with patch("src.synthetic_cross_validation.fit_preprocessor", side_effect=check):
            evaluate_cross_validation(invented_rows())
        self.assertEqual(len(calls), 5)
        self.assertEqual(len({s.test for s in calls}), 5)

    def test_duplicate_vector(self):
        rows = invented_rows()
        with self.assertRaises(ValueError):
            evaluate_cross_validation(rows + rows[:1])
