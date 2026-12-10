import unittest

from src.metadata_audit import FieldPolicy, audit_metadata


class MetadataAuditTests(unittest.TestCase):
    def setUp(self):
        self.members = {"synthetic-a": "condition", "synthetic-b": "control"}
        self.policy = {"age": FieldPolicy(frozenset({"A", "B"}), frozenset({""}),
                                          frozenset({"NA"}))}

    def audit(self, a="A", b="B"):
        return audit_metadata([{"number": "synthetic-a", "age": a},
                               {"number": "synthetic-b", "age": b}],
                              membership=self.members, policies=self.policy)

    def test_overlap_and_disjoint_categories(self):
        self.assertEqual(self.audit()["fields"]["age"]["overlap_categories"], [])
        self.assertEqual(self.audit("A", "A")["fields"]["age"]["overlap_categories"], ["A"])

    def test_missing_and_inapplicable_are_separate(self):
        result = self.audit("", "NA")["fields"]["age"]["cohorts"]
        self.assertEqual(result["condition"]["missing"], 1)
        self.assertEqual(result["control"]["not_applicable"], 1)

    def test_unknown_code_rejected(self):
        with self.assertRaisesRegex(ValueError, "Unrecognized"):
            self.audit("unexpected")

    def test_duplicate_and_incomplete_linkage(self):
        row = {"number": "synthetic-a", "age": "A"}
        for rows in ([row], [row, row]):
            with self.subTest(rows=len(rows)), self.assertRaises(ValueError):
                audit_metadata(rows, membership=self.members, policies=self.policy)

    def test_policy_categories_must_be_disjoint(self):
        with self.assertRaises(ValueError):
            FieldPolicy(frozenset({"A"}), frozenset({"A"}))

    def test_output_excludes_identifiers(self):
        self.assertNotIn("synthetic-a", str(self.audit()))
        self.assertNotIn("synthetic-b", str(self.audit()))

    def test_outcome_field_cannot_be_audited(self):
        with self.assertRaises(ValueError):
            audit_metadata([], membership=self.members,
                           policies={"activity": self.policy["age"]})

    def test_policy_requires_immutable_sets(self):
        for codes in ({"A"}, ["A"], "A"):
            with self.subTest(kind=type(codes).__name__), self.assertRaises(ValueError):
                FieldPolicy(codes, frozenset({""}))

    def test_invalid_membership_identifiers(self):
        for key in ("", " ", " padded ", 1):
            with self.subTest(key=key), self.assertRaisesRegex(ValueError, "canonical"):
                audit_metadata([], membership={key: "condition", "b": "control"},
                               policies=self.policy)

    def test_invalid_policy_type(self):
        with self.assertRaisesRegex(ValueError, "FieldPolicy"):
            audit_metadata([], membership=self.members, policies={"age": {"A"}})

    def test_outcome_blind_access(self):
        class GuardedRow(dict):
            def get(self, key, default=None):
                if key not in ("number", "age"):
                    raise AssertionError("Unexpected field access")
                return super().get(key, default)
        rows = [GuardedRow(number="synthetic-a", age=" A ", activity=object()),
                GuardedRow(number="synthetic-b", age="A", activity=object())]
        result = audit_metadata(iter(rows), membership=self.members, policies=self.policy)
        self.assertEqual(result["fields"]["age"]["overlap_categories"], ["A"])
