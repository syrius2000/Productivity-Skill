import os
import sys
import unittest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))
from summary import mean


class MeanTest(unittest.TestCase):
    def test_known_value(self):
        self.assertEqual(mean([1, 2, 3, 6]), 3)

    def test_empty(self):
        with self.assertRaises(ValueError):
            mean([])


if __name__ == "__main__":
    unittest.main()
