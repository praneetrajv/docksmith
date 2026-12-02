import hashlib
import tempfile
import unittest
from store import put_blob, get_blob


class TestStore(unittest.TestCase):
    def setUp(self):
        # runs before every test: a fresh empty folder
        self.root = tempfile.mkdtemp()

    def test_digest_is_sha256(self):
        digest = put_blob(b"hello", self.root)
        self.assertEqual(digest, hashlib.sha256(b"hello").hexdigest())

    def test_roundtrip(self):
        digest = put_blob(b"some layer data", self.root)
        self.assertEqual(get_blob(digest, self.root), b"some layer data")

    def test_same_content_same_digest(self):
        self.assertEqual(put_blob(b"x", self.root), put_blob(b"x", self.root))

    def test_different_content_different_digest(self):
        self.assertNotEqual(put_blob(b"x", self.root), put_blob(b"y", self.root))

    def test_missing_blob_raises(self):
        with self.assertRaises(FileNotFoundError):
            get_blob("0" * 64, self.root)


if __name__ == "__main__":
    unittest.main()