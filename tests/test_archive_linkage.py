from io import BytesIO
import stat
import unittest
import warnings
from zipfile import ZipFile, ZipInfo

from src.archive_inventory import ArchiveError
from src.archive_linkage import link_archive


class ArchiveLinkageTests(unittest.TestCase):
    def link(self, names, root=""):
        buffer = BytesIO()
        with warnings.catch_warnings():
            warnings.simplefilter("ignore", UserWarning)
            with ZipFile(buffer, "w") as archive:
                for name in names:
                    # Windows ZIP writers normalize backslashes.
                    archive.writestr(name.replace("\\", "~") if isinstance(name, str) else name,
                                     "" if isinstance(name, str) and name.endswith("/") else "invented")
        # Preserve the malformed name in both serialized ZIP headers.
        buffer = BytesIO(buffer.getvalue().replace(b"condition~c.csv", b"condition\\c.csv"))
        with ZipFile(buffer) as archive:
            return link_archive(archive, root=root)

    def test_exact_root_and_deterministic_order(self):
        names = ["fixture/", "fixture/control/", "fixture/condition/",
                 "fixture/control/fake-b.csv", "fixture/scores.csv",
                 "fixture/condition/fake-a.csv"]
        result = self.link(names, root="fixture")
        self.assertEqual([(key, group) for key, group, _ in result.recordings],
                         [("fake-a", "condition"), ("fake-b", "control")])
        self.assertEqual(result.metadata.filename, "fixture/scores.csv")
        self.assertEqual([(k, g, i.filename) for k, g, i in
                          self.link(list(reversed(names)), root="fixture").recordings],
                         [(k, g, i.filename) for k, g, i in result.recordings])

    def test_duplicate_and_conflicting_identifiers(self):
        for other in ("control/a.csv", "control/A.csv", "condition/a.csv",
                      "condition/A.csv"):
            with self.assertRaises(ArchiveError):
                self.link(["scores.csv", "condition/a.csv", "control/b.csv", other])

    def test_missing_members_and_wrong_root(self):
        for names in (["condition/a.csv", "control/b.csv"],
                      ["scores.csv", "condition/a.csv"],
                      ["fixture/scores.csv", "fixture/condition/a.csv",
                       "fixture/control/b.csv"]):
            with self.assertRaises(ArchiveError):
                self.link(names)

    def test_unsafe_and_unexpected_paths(self):
        valid = ["scores.csv", "condition/a.csv", "control/b.csv"]
        for name in ("../hidden.csv", "/secret.csv", "condition/nested/c.csv",
                     "condition/c.CSV", "control/CON.csv", "other.txt",
                     "condition\\c.csv", "condition/c..csv", "scores.csv/"):
            with self.subTest(path=name):
                with self.assertRaises(ArchiveError) as caught:
                    self.link(valid + [name])
                self.assertNotIn(name, str(caught.exception))

    def test_special_member_rejected(self):
        info = ZipInfo("condition/link.csv")
        info.create_system = 3
        info.external_attr = (stat.S_IFLNK | 0o777) << 16
        with self.assertRaises(ArchiveError):
            self.link(["scores.csv", "condition/a.csv", "control/b.csv", info])
