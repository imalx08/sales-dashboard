import unittest

import pandas as pd

from data import clean, make_sample

ROW = {"order_date": "2025-01-05", "customer": "C1", "region": "South",
       "product": "Pen", "category": "Stationery", "quantity": 1, "revenue": 20}


class TestData(unittest.TestCase):
    def test_sample_has_requested_rows(self):
        self.assertEqual(len(make_sample(n=100)), 100)

    def test_duplicates_are_removed(self):
        self.assertEqual(len(clean(pd.DataFrame([ROW, ROW]))), 1)

    def test_bad_date_is_removed(self):
        bad = {**ROW, "order_date": "not a date"}
        self.assertEqual(len(clean(pd.DataFrame([ROW, bad]))), 1)

    def test_missing_column_raises_error(self):
        df = pd.DataFrame([ROW]).drop(columns="revenue")
        with self.assertRaises(ValueError):
            clean(df)


if __name__ == "__main__":
    unittest.main()