import pathlib
import tempfile
import unittest

ROOT = pathlib.Path(__file__).resolve().parent.parent
COPIES = (
    ROOT / "skills" / "cr-request" / "scripts" / "owner_adapter.py",
    ROOT / "skills" / "cr-received" / "scripts" / "owner_adapter.py",
)


def differing(paths):
    """Return the paths whose bytes differ from the first one."""
    reference = paths[0].read_bytes()
    return [p for p in paths[1:] if p.read_bytes() != reference]


class AdapterCopies(unittest.TestCase):
    def test_copies_are_identical(self):
        for path in COPIES:
            self.assertTrue(path.is_file(), f"{path} is missing")
        self.assertEqual(differing(COPIES), [], "adapter copies differ")

    def test_helper_reports_a_changed_copy(self):
        with tempfile.TemporaryDirectory() as temp:
            changed = pathlib.Path(temp) / "owner_adapter.py"
            changed.write_bytes(COPIES[0].read_bytes() + b"\n# drift\n")
            self.assertEqual(differing([COPIES[0], changed]), [changed])

    def test_copies_name_no_skill(self):
        for path in COPIES:
            text = path.read_text("utf-8")
            for word in ("cr-request", "cr-received", "cross-agent"):
                self.assertNotIn(word, text, f"{path} names {word}")


if __name__ == "__main__":
    unittest.main()
