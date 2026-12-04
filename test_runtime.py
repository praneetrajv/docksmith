import os
import tempfile
import unittest
from layer import make_layer
from runtime import prepare_rootfs
from store import put_blob


def write(path, text):
    with open(path, "w") as f:
        f.write(text)


class TestPrepareRootfs(unittest.TestCase):
    def test_later_layer_overrides(self):
        root = tempfile.mkdtemp()

        l1 = tempfile.mkdtemp()
        write(os.path.join(l1, "a.txt"), "one")
        write(os.path.join(l1, "b.txt"), "base")

        l2 = tempfile.mkdtemp()
        write(os.path.join(l2, "a.txt"), "two")

        image = {"layers": [put_blob(make_layer(l1), root),
                            put_blob(make_layer(l2), root)]}
        dest = tempfile.mkdtemp()
        prepare_rootfs(image, dest, root)

        with open(os.path.join(dest, "a.txt")) as f:
            self.assertEqual(f.read(), "two")       # layer 2 won
        self.assertTrue(os.path.exists(os.path.join(dest, "b.txt")))  # layer 1 kept


if __name__ == "__main__":
    unittest.main()