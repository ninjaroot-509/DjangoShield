import sys
import unittest
from pathlib import Path


class SetupTest(unittest.TestCase):
    def test_prerequisites(self):
        self.assertGreaterEqual(sys.version_info[:2], (3, 12))
        readme = Path("README.md").read_text(encoding="utf-8")
        self.assertIn("DjangoShield", readme)
        self.assertIn("## Plan de travail", readme)
