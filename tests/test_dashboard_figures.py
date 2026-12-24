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
