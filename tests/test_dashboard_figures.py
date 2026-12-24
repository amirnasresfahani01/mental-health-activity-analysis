import importlib.util
import unittest
from src.dashboard_data import build_demo

@unittest.skipUnless(importlib.util.find_spec('plotly'), 'Optional dashboard dependency unavailable')
class DashboardFigureTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.view = build_demo()[0]

    def test_gaps_preserved(self):
        from src.dashboard_figures import activity_figure
        trace = activity_figure(self.view).data[0]
        self.assertFalse(trace.connectgaps)
        self.assertIsNone(trace.y[72])
        self.assertEqual(trace.customdata[72], 0)

    def test_coverage_bars(self):
        from src.dashboard_figures import coverage_figure
        fig = coverage_figure(self.view)
        self.assertEqual([a+b for a,b in zip(fig.data[0].y, fig.data[1].y)], [1440]*7)

    def test_daily_profile_weights_participants_equally(self):
        from src.dashboard_figures import daily_profile
        from types import SimpleNamespace
        # One participant has two days at 0, the other a single observed day at 10.
        first = SimpleNamespace(cohort="Pattern A", hourly=[(None, 0, 60)] * 48)
        second = SimpleNamespace(cohort="Pattern A", hourly=[(None, 10, 60)] * 24 + [(None, None, 0)] * 24)
        self.assertEqual(daily_profile([first, second]), {"Pattern A": (5,) * 24})

    def test_undefined_features_are_not_plotted(self):
        from src.dashboard_figures import feature_figure
        fig = feature_figure([("SYN-1", "Pattern A", None), ("SYN-2", "Pattern B", 0)], "Example")
        self.assertEqual([tuple(t.x) for t in fig.data], [(0,)])
