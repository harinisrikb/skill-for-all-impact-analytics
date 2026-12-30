import unittest
from pathlib import Path
from streamlit.testing.v1 import AppTest

class DashboardTests(unittest.TestCase):
    def test_app_and_filter(self):
        app = Path(__file__).resolve().parent.parent / "app.py"
        at = AppTest.from_file(str(app), default_timeout=30).run()
        self.assertFalse(list(at.exception))
        self.assertEqual(at.metric[0].value, "3,000")
        self.assertEqual(len(at.tabs), 5)
        at.multiselect[0].set_value(["Karnataka"]).run()
        self.assertFalse(list(at.exception))
        self.assertEqual(at.metric[0].value, "614")

if __name__ == "__main__":
    unittest.main()
