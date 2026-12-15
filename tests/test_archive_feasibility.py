from io import BytesIO
import hashlib
import unittest
from zipfile import ZipFile, ZIP_STORED

from examples.synthetic_archive_feasibility import make_archive, evaluate, run_demo
from examples.synthetic_linked_feasibility import run_scenario
from src.archive_inventory import ArchiveError


class ArchiveFeasibilityTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.data = make_archive()
        cls.report = run_demo()

    def test_end_to_end_parity(self):
        for name in ("balanced", "calendar_gap"):
            self.assertEqual(self.report[name], run_scenario(name))
        self.assertNotIn("invented-", repr(self.report))
        self.assertFalse(self.report["balanced"]["publication_authorized"])

    def test_ignored_values_independent(self):
        self.assertEqual(evaluate(make_archive(activity="not-a-count", clinical="unknown")),
                         self.report["balanced"])

    def test_digest_required(self):
        for digest in ("bad", "0" * 64):
            with self.assertRaises(ArchiveError):
                evaluate(self.data, digest=digest)

    def test_metadata_linkage_and_late_recording_failure(self):
        for options in ({"missing_metadata": True}, {"invalid_late": True}):
            with self.assertRaises(ValueError) as caught:
                evaluate(make_archive(**options))
            self.assertNotIn("PRIVATE_SENTINEL", str(caught.exception))

    def test_corrupt_member_crc(self):
        buffer = BytesIO()
        with ZipFile(buffer, "w", compression=ZIP_STORED) as archive:
            archive.writestr("fixture/scores.csv", "UNIQUE_CRC_MARKER")
            archive.writestr("fixture/condition/a.csv", "invented")
            archive.writestr("fixture/control/b.csv", "invented")
        corrupted = buffer.getvalue().replace(b"UNIQUE_CRC_MARKER", b"UNIQUE_CRC_MARKEZ")
        with self.assertRaisesRegex(ArchiveError, "could not be read or verified"):
            evaluate(corrupted, digest=hashlib.sha256(corrupted).hexdigest())

    def test_invalid_archive(self):
        with self.assertRaises(ArchiveError):
            evaluate(b"not a zip")
