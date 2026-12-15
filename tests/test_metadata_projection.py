from io import StringIO
import unittest

from src.metadata_projection import project_metadata
from src.metadata_audit import FieldPolicy


class MetadataProjectionTests(unittest.TestCase):
    def setUp(self):
        self.header = ("number", "age", "gender", "madrs1", "afftype")
        self.options = {
            "expected_header": self.header,
            "membership": {"fake-a": "condition", "fake-b": "control"},
            "policies": {
                "age": FieldPolicy(frozenset({"A", "B"}), frozenset({""})),
                "gender": FieldPolicy(frozenset({"X", "Y"}), frozenset({"?"})),
            },
        }

    def project(self, body, **overrides):
        options = dict(self.options, **overrides)
        return project_metadata(StringIO(",".join(self.header) + "\n" + body),
                                **options)

    def test_clinical_value_independence(self):
        a = self.project("fake-a,A,X,15,2\nfake-b,B,Y,0,\n")
        b = self.project('fake-a,A,X,"irrelevant, text",other\nfake-b,B,Y,,99\n')
        self.assertEqual(a, b)
        self.assertEqual(a, [{"number": "fake-a", "age": "A", "gender": "X"},
                             {"number": "fake-b", "age": "B", "gender": "Y"}])

    def test_explicit_missing_codes_preserved(self):
        rows = self.project("fake-a,,?,15,2\nfake-b,B,Y,0,\n")
        self.assertEqual(rows[0]["age"], "")
        self.assertEqual(rows[0]["gender"], "?")

    def test_invalid_headers_and_policies(self):
        for header in (("number", "age", "age", "gender"),
                       ("number", "age", "gender", "outcome"),
                       ("number", "age"), tuple(reversed(self.header))):
            with self.assertRaises(ValueError):
                self.project("", expected_header=header)
        with self.assertRaises(ValueError):
            self.project("", policies={"madrs1": self.options["policies"]["age"]})

    def test_invalid_linkage_and_codes(self):
        for body in ("fake-a,A,X,1,2\n",
                     "fake-a,A,X,1,2\nfake-a,B,Y,0,\n",
                     "fake-a,A,X,1,2\nunknown,B,Y,0,\n",
                     "fake-a,Z,X,1,2\nfake-b,B,Y,0,\n",
                     "fake-a, A,X,1,2\nfake-b,B,Y,0,\n"):
            with self.assertRaises(ValueError):
                self.project(body)

    def test_malformed_and_late_errors_are_private(self):
        for tail in ('fake-b,B,Y,"SECRET_SENTINEL', "fake-b,B,Y,SECRET_SENTINEL\n"):
            with self.assertRaises(ValueError) as caught:
                self.project("fake-a,A,X,1,2\n" + tail)
            self.assertNotIn("SECRET_SENTINEL", str(caught.exception))
