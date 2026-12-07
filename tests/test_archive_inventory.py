"""Synthetic ZIP fixtures only."""
import hashlib
from pathlib import Path
import stat
import tempfile
import unittest
from unittest.mock import patch
import zipfile
from src.archive_inventory import ArchiveError, inspect_archive

class ArchiveInventoryTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.path = Path(self.temp.name) / "fixture.zip"

    def make(self, entries):
        with zipfile.ZipFile(self.path, "w") as archive:
            for name, value in entries:
                archive.writestr(name, value)

    def test_inventory(self):
        self.make([("root/condition/synthetic.csv","x"),("root/control/synthetic.csv","y"),
                   ("root/scores.csv","z"),("root/README.txt","notes")])
        r=inspect_archive(self.path)
        self.assertEqual((r.files,r.condition_csv,r.control_csv,r.scores_csv,r.other_files),(4,1,1,1,1))
        self.assertEqual(r.expanded_bytes,8)
        self.assertIsNone(r.publisher_checksum_matched)
        self.assertEqual(len(list(Path(self.temp.name).iterdir())),1)

    def test_checksum(self):
        self.make([("scores.csv","x")])
        sha=hashlib.sha256(self.path.read_bytes()).hexdigest()
        self.assertTrue(inspect_archive(self.path,expected_sha256=sha.upper()).publisher_checksum_matched)
        with self.assertRaises(ArchiveError):
            inspect_archive(self.path,expected_sha256="0"*64)

    def test_bad_expected_hash(self):
        with self.assertRaises(ArchiveError):
            inspect_archive(self.path,expected_sha256="bad")

    def test_nonportable_paths(self):
        for name in ("../escape.csv","/abs.csv","C:/drive.csv","a/../b","a//b","NUL.csv","a."):
            with self.subTest(name=name):
                self.make([(name,"x")])
                with self.assertRaises(ArchiveError):
                    inspect_archive(self.path)

    def test_backslash(self):
        self.make([("a/b.csv","x")])
        self.path.write_bytes(self.path.read_bytes().replace(b"a/b.csv",b"a\\b.csv"))
        with self.assertRaises(ArchiveError):
            inspect_archive(self.path)

    def test_case_collision(self):
        self.make([("A.csv","x"),("a.csv","y")])
        with self.assertRaises(ArchiveError):
            inspect_archive(self.path)

    def test_file_directory_conflict(self):
        self.make([("a","x"),("a/b.csv","y")])
        with self.assertRaises(ArchiveError):
            inspect_archive(self.path)

    def test_symlink(self):
        member=zipfile.ZipInfo("link")
        member.create_system=3
        member.external_attr=(stat.S_IFLNK|0o777)<<16
        self.make([(member,"target")])
        with self.assertRaises(ArchiveError):
            inspect_archive(self.path)

    def test_size_limits(self):
        self.make([("a","xxxx")])
        for setting,value in (("MAX_ARCHIVE_BYTES",10),("MAX_EXPANDED_BYTES",3),("MAX_MEMBERS",0)):
            with self.subTest(setting=setting),patch("src.archive_inventory."+setting,value):
                with self.assertRaises(ArchiveError):
                    inspect_archive(self.path)

    def test_bad_zip(self):
        self.path.write_bytes(b"not zip")
        with self.assertRaises(ArchiveError):
            inspect_archive(self.path)

    def test_crc_failure(self):
        self.make([("a","unique_payload")])
        self.path.write_bytes(self.path.read_bytes().replace(b"unique_payload",b"unique_payloae"))
        with self.assertRaises(ArchiveError):
            inspect_archive(self.path)

    def test_empty(self):
        self.make([])
        with self.assertRaises(ArchiveError):
            inspect_archive(self.path)

    def test_directory_only(self):
        self.make([("root/","")])
        with self.assertRaises(ArchiveError):
            inspect_archive(self.path)
