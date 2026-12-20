"""Unit tests use fictional values only to test code, not as research data."""
import csv
import tempfile
import unittest
from pathlib import Path
from agroai.pipeline import load_prices, monthly_prices, run, validate_row


def fixture(day='2024-01-10', price='100', unit='kg'):
    return {'date': day, 'commodity': 'Maize', 'market': 'Test Market', 'state': 'Test State',
            'price': price, 'currency': 'NGN', 'unit': unit, 'source': 'FICTIONAL_UNIT_TEST'}


class PipelineTests(unittest.TestCase):
    def test_valid_row(self):
        row, error = validate_row(fixture(), 2)
        self.assertIsNone(error)
        self.assertEqual(row['price'], '100')

    def test_reject_bad_date_and_price(self):
        self.assertIsNotNone(validate_row(fixture(day='2024-02-30'), 2)[1])
        self.assertIsNotNone(validate_row(fixture(price='-5'), 2)[1])
        self.assertIsNotNone(validate_row(fixture(price='NaN'), 2)[1])

    def test_monthly_mean_keeps_units_separate(self):
        rows = [validate_row(fixture(price=p), i)[0] for i, p in enumerate(('100', '200'), 2)]
        rows.append(validate_row(fixture(price='10000', unit='bag'), 4)[0])
        result = monthly_prices(rows)
        self.assertEqual(len(result), 2)
        kg = next(item for item in result if item['unit'] == 'kg')
        self.assertEqual(kg['mean_price'], '150')
        self.assertEqual(kg['observations'], 2)

    def test_csv_pipeline_reports_rejections(self):
        with tempfile.TemporaryDirectory() as temp:
            input_path = Path(temp) / 'input.csv'
            with input_path.open('w', newline='', encoding='utf-8') as f:
                writer = csv.DictWriter(f, fieldnames=list(fixture()))
                writer.writeheader()
                writer.writerow(fixture())
                writer.writerow(fixture(price='0'))
            report = run(input_path, Path(temp) / 'processed')
            self.assertEqual(report['accepted_rows'], 1)
            self.assertEqual(report['rejected_rows'], 1)
            self.assertTrue((Path(temp) / 'processed' / 'monthly_prices.csv').exists())


if __name__ == '__main__':
    unittest.main()
