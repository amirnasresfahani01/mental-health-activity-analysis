import unittest

from examples.audit_locked_dependencies import locked_packages, query_payload, summarize


class DependencyAuditTests(unittest.TestCase):
    def test_inventory(self):
        lock = {"package": [{"name": "local", "version": "0.1",
                             "source": {"virtual": "."}},
                            {"name": "example", "version": "1.2",
                             "source": {"registry": "https://pypi.org/simple"}}]}
        self.assertEqual(locked_packages(lock), [("example", "1.2")])
        self.assertEqual(query_payload(locked_packages(lock)), {"queries": [
            {"package": {"ecosystem": "PyPI", "name": "example"}, "version": "1.2"}]})

    def test_advisories(self):
        result = summarize([("a", "1"), ("b", "2")],
                           {"results": [{}, {"vulns": [{"id": "TEST-1"}]}]})
        self.assertEqual(result[0]["advisory_ids"], [])
        self.assertEqual(result[1]["advisory_ids"], ["TEST-1"])

    def test_incomplete_response(self):
        for response in ({"results": []}, {"results": [{"next_page_token": "more"}]},
                         {"results": [{"vulns": None}]}):
            with self.assertRaises(ValueError):
                summarize([("a", "1")], response)

    def test_unexpected_source(self):
        with self.assertRaises(ValueError):
            locked_packages({"package": [{"name": "a", "version": "1",
                                          "source": {"git": "example"}}]})
