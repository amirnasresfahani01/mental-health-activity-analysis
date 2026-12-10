import contextlib
import io
import json
import unittest
from dataclasses import dataclass
from unittest.mock import patch, Mock

from examples import audit_synthetic_reproduction as module


@dataclass
class FixtureResult:
    value: int = 1


class ConsolidatedAuditTests(unittest.TestCase):
    def test_single_execution_and_evidence_emission(self):
        names = ("evaluate_cross_validation", "evaluate_seed_sensitivity",
                 "evaluate_label_permutation", "evaluate_participant_bootstrap",
                 "evaluate_missingness", "evaluate_feature_noise",
                 "evaluate_refit_bootstrap")
        with contextlib.ExitStack() as stack:
            mocks = []
            for name in names:
                result = [FixtureResult()] if name in (
                    "evaluate_missingness", "evaluate_feature_noise") else FixtureResult()
                mocks.append(stack.enter_context(patch.object(
                    module, name, return_value=result)))
            stack.enter_context(patch.object(module, "load", return_value={
                "measurements": [{"result": {}}], "missingness": {"ubuntu": {}},
                "noise": {"ubuntu": {}}}))
            stack.enter_context(patch.object(module, "compare", return_value=0.))
            out = io.StringIO()
            with contextlib.redirect_stdout(out):
                summary = module.audit(emit_evidence=True)
            for mock in mocks:
                mock.assert_called_once()
            self.assertTrue(mocks[0].call_args.kwargs["include_synthetic_curves"])
            self.assertTrue(mocks[0].call_args.kwargs["include_synthetic_coefficients"])
            self.assertTrue(mocks[0].call_args.kwargs["include_synthetic_permutations"])
            payloads = [json.loads(line) for line in out.getvalue().splitlines()]
            self.assertEqual(len(payloads), 7)
            self.assertIn("refit_bootstrap", payloads[-1])
            self.assertEqual(len(summary["synthetic_reproduction_audit"]), 7)
