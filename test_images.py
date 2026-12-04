import tempfile
import unittest
from images import save_image, load_image, list_images, remove_image


class TestImages(unittest.TestCase):
    def setUp(self):
        self.root = tempfile.mkdtemp()
        self.config = {"cmd": ["sh"], "env": {}, "workdir": "/"}

    def test_save_and_load(self):
        save_image("hello", ["abc"], self.config, self.root)
        img = load_image("hello", self.root)
        self.assertEqual(img["layers"], ["abc"])
        self.assertEqual(img["config"]["cmd"], ["sh"])

    def test_same_manifest_same_id(self):
        a = save_image("hello", ["abc"], self.config, self.root)
        b = save_image("hello", ["abc"], self.config, self.root)
        self.assertEqual(a, b)

    def test_list_sorted(self):
        save_image("zeta", [], self.config, self.root)
        save_image("alpha", [], self.config, self.root)
        tags = [img["tag"] for img in list_images(self.root)]
        self.assertEqual(tags, ["alpha", "zeta"])

    def test_list_empty_store(self):
        self.assertEqual(list_images(self.root), [])

    def test_remove(self):
        save_image("hello", [], self.config, self.root)
        remove_image("hello", self.root)
        self.assertEqual(list_images(self.root), [])

    def test_bad_tag_rejected(self):
        with self.assertRaises(ValueError):
            save_image("../evil", [], self.config, self.root)


if __name__ == "__main__":
    unittest.main()