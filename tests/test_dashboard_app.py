"""Run the real Streamlit script headlessly with the locked dashboard group."""
import importlib.util
import unittest

HAS_DASHBOARD = all(importlib.util.find_spec(name) for name in ("streamlit", "sklearn", "plotly"))


@unittest.skipUnless(HAS_DASHBOARD, "requires the locked dashboard dependency group")
class DashboardAppTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        from streamlit.testing.v1 import AppTest
        cls.app = AppTest.from_file("../src/dashboard_app.py", default_timeout=120).run()

    def setUp(self):
        self.app.sidebar.selectbox[0].set_value("All")
        self.app.sidebar.slider[0].set_value(0).run()
        self.assertFalse(self.app.exception)

    def metrics(self):
        return {m.label: m.value for m in self.app.metric}

    def test_initial_state(self):
        self.assertIn("Synthetic data only", self.app.warning[0].value)
        self.assertEqual(self.metrics()["Participants"], "12")
        self.assertEqual(self.metrics()["With a complete day"], "11")
        self.assertEqual(self.metrics()["Observed / scheduled"], "95.3%")
        self.assertEqual(len(self.app.tabs), 6)

    def test_cohort_filter(self):
        self.app.sidebar.selectbox[0].set_value("Pattern A").run()
        self.assertFalse(self.app.exception)
        self.assertEqual(self.metrics()["Participants"], "6")
        self.assertEqual(self.metrics()["Difference, B minus A"], "N/A")

    def test_empty_filter(self):
        # The fixed cohort always has complete participants, so force an empty selection.
        from unittest.mock import patch
        with patch("src.dashboard_data.select_views", return_value=()):
            self.app.run()
        self.assertFalse(self.app.exception)
        self.assertEqual(sum("No synthetic participants" in i.value for i in self.app.info), 3)

    def test_complete_coverage_filter(self):
        self.app.sidebar.slider[0].set_value(100).run()
        self.assertFalse(self.app.exception)
        self.assertEqual(self.metrics()["Participants"], "5")

    def test_every_participant_and_feature(self):
        from src.dashboard_data import build_demo
        from src.dashboard_features import FEATURES
        picker = next(s for s in self.app.selectbox if s.label == "Synthetic participant")
        for view in build_demo():
            picker.set_value(view.identifier).run()
            self.assertFalse(self.app.exception, view.identifier)
            picker = next(s for s in self.app.selectbox if s.label == "Synthetic participant")
        for field, _, _ in FEATURES:
            for key in ("contrast_feature", "robust_feature"):
                self.app.selectbox(key=key).set_value(field)
            self.app.run()
            self.assertFalse(self.app.exception, field)


if __name__ == "__main__":
    unittest.main()
