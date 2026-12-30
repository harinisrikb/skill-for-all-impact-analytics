import tempfile
import unittest
from pathlib import Path
from datetime import date
from generate_data import generate, write_dataset, OBSERVATION_DATE
from analytics import load_cohort, metrics, funnel, segment, monthly, pct, recommendations

class AnalyticsTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.temp = tempfile.TemporaryDirectory()
        cls.db = Path(cls.temp.name) / "test.db"
        cls.csv = Path(cls.temp.name) / "test.csv"
        cls.rows = generate()
        write_dataset(cls.rows, cls.csv, cls.db)
        cls.df = load_cohort(db=cls.db)

    @classmethod
    def tearDownClass(cls):
        cls.temp.cleanup()

    def test_reproducibility_and_unique_ids(self):
        self.assertEqual(self.rows, generate())
        self.assertEqual(len(self.df), 3000)
        self.assertEqual(self.df.learner_id.nunique(), 3000)

    def test_stage_order_and_observation_cutoff(self):
        for row in self.rows:
            dates = [date.fromisoformat(row[key]) for key in
                     ["registered_on","enrolled_on","started_on","completed_on","issued_on"] if row[key]]
            self.assertEqual(dates, sorted(dates))
            self.assertLessEqual(dates[-1], OBSERVATION_DATE)
            self.assertEqual(row["progress_pct"] == 100, bool(row["completed_on"]))
        totals = funnel(self.df).Learners.tolist()
        self.assertEqual(totals, sorted(totals, reverse=True))
        for a,b in [("enrolled","registered"),("started","enrolled"),("completed","started"),("issued","completed")]:
            self.assertTrue((self.df[a] <= self.df[b]).all())

    def test_certificate_logic(self):
        m=metrics(self.df)
        self.assertEqual(m["web_failed"] + m["web_success"], m["web_attempt"])
        self.assertLessEqual(m["web_attempt"], m["issued"])
        self.assertLessEqual(m["rescued_by_email"], m["web_failed"])
        self.assertLessEqual(m["delivered"], m["issued"])
        self.assertTrue((self.df.web_success <= self.df.web_attempt).all())
        self.assertTrue((self.df.web_attempt <= self.df.issued).all())
        self.assertTrue((self.df.email_delivered <= self.df.issued).all())
        self.assertEqual(m["delivered"], int((self.df.web_success.astype(bool) | self.df.email_delivered.astype(bool)).sum()))

    def test_filtering_and_segments(self):
        sub=load_cohort(db=self.db,start="2026-09-01",end="2026-09-30",filters={"state":["Karnataka"],"device":["Android"]})
        self.assertGreater(len(sub), 0)
        self.assertTrue((sub.state=="Karnataka").all())
        self.assertTrue((sub.device=="Android").all())
        self.assertTrue(sub.registered_on.str.startswith("2026-09").all())
        self.assertEqual(int(segment(self.df,"source").registered.sum()),3000)
        self.assertEqual(int(monthly(self.df).completed.sum()),metrics(self.df)["completed"])
        with self.assertRaises(ValueError):
            load_cohort(db=self.db, filters={"bad_column":["x"]})

    def test_zero_denominator(self):
        empty=load_cohort(db=self.db,filters={"state":["No match"]})
        self.assertEqual(metrics(empty)["completion_rate"], 0.0)
        self.assertEqual(pct(0,0),0)
        self.assertEqual(recommendations(empty),["No learners match the selected filters."])

if __name__ == "__main__":
    unittest.main()
