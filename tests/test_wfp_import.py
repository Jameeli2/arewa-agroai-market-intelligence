import csv
import tempfile
import unittest
from pathlib import Path
from wfp_import import import_wfp


class WFPImportTests(unittest.TestCase):
    def test_preserves_source_fields_and_units(self):
        with tempfile.TemporaryDirectory() as tmp:
            source = Path(tmp) / 'wfp.csv'
            output = Path(tmp) / 'normal.csv'
            source.write_text('date,admin1,market,commodity,unit,currency,price\n2024-01-15,Kano,Test Market,Maize,100 KG,NGN,1500\n', encoding='utf-8')
            self.assertEqual(import_wfp(source, output), 1)
            with output.open(newline='') as stream:
                record = next(csv.DictReader(stream))
            self.assertEqual(record['state'], 'Kano')
            self.assertEqual(record['unit'], '100 KG')
            self.assertEqual(record['price'], '1500')
            self.assertEqual(record['source'], 'WFP_HDX_NIGERIA')


if __name__ == '__main__':
    unittest.main()
