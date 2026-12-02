import os
import tempfile
import unittest
from layer import make_layer, extract_layer


def write(path, text):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w") as f:
        f.write(text)


class TestLayer(unittest.TestCase):
    def setUp(self):
        self.src = tempfile.mkdtemp()
        write(os.path.join(self.src, "a.txt"), "hello")
        write(os.path.join(self.src, "dir", "b.txt"), "world")

    def test_same_dir_same_bytes(self):
        self.assertEqual(make_layer(self.src), make_layer(self.src))

    def test_mtime_change_does_not_matter(self):
        before = make_layer(self.src)
        os.utime(os.path.join(self.src, "a.txt"), (12345, 12345))  # change mtime
        self.assertEqual(before, make_layer(self.src))

    def test_content_change_matters(self):
        before = make_layer(self.src)
        write(os.path.join(self.src, "a.txt"), "changed")
        self.assertNotEqual(before, make_layer(self.src))

    def test_roundtrip(self):
        dest = tempfile.mkdtemp()
        extract_layer(make_layer(self.src), dest)
        with open(os.path.join(dest, "dir", "b.txt")) as f:
            self.assertEqual(f.read(), "world")


if __name__ == "__main__":
    unittest.main()