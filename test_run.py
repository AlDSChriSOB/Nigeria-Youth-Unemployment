import csv,json
from pathlib import Path
from unittest import TestCase
from run import dashboard
class Check(TestCase):
 def test_published_values(self):
  root=Path(__file__).parent
  report=json.loads((root/"report.json").read_text())
  rows=report["rows"]
  self.assertEqual(len(rows),6)
  self.assertNotIn("2023-Q4",[r["period"] for r in rows])
  self.assertEqual((rows[-1]["youth_unemployment_pct"],rows[-1]["overall_unemployment_pct"],rows[-1]["youth_neet_pct"]),(6.5,4.3,12.5))
  self.assertEqual(report["youth_neet_by_sex_2024_q2"]["gap_pp"],3.4)
  with (root/"observations.csv").open() as f: self.assertEqual(len(list(csv.DictReader(f))),6)
  self.assertEqual((root/"index.html").read_text(),dashboard(report))
