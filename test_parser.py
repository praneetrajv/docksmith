import unittest
from parser import parse


class TestParse(unittest.TestCase):
    def test_valid_file(self):
        text = "# comment\nFROM alpine\n\nRUN echo hi there\nCMD sh\n"
        self.assertEqual(parse(text), [
            ("FROM", "alpine"),
            ("RUN", "echo hi there"),
            ("CMD", "sh"),
        ])

    def test_lowercase_instruction(self):
        self.assertEqual(parse("from alpine"), [("FROM", "alpine")])

    def test_unknown_instruction(self):
        with self.assertRaises(ValueError):
            parse("FROM alpine\nFORM x")

    def test_missing_argument(self):
        with self.assertRaises(ValueError):
            parse("FROM alpine\nRUN")

    def test_must_start_with_from(self):
        with self.assertRaises(ValueError):
            parse("RUN echo hi")


if __name__ == "__main__":
    unittest.main()