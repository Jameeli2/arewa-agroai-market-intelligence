"""Validate normalized market-price CSVs and aggregate observed monthly prices.

Input schema: date,commodity,market,state,price,currency,unit,source
No market data is bundled or simulated by this module.
"""
import argparse
import csv
import json
from collections import defaultdict
from datetime import date
from decimal import Decimal, InvalidOperation
from pathlib import Path

FIELDS = ('date', 'commodity', 'market', 'state', 'price', 'currency', 'unit', 'source')


def validate_row(row, line_number):
    """Return (cleaned record, error message). Do not guess missing fields."""
    if not isinstance(row, dict):
        return None, f'line {line_number}: not a record'
    cleaned = {field: str(row.get(field) or '').strip() for field in FIELDS}
    missing = [field for field in FIELDS if not cleaned[field]]
    if missing:
        return None, f'line {line_number}: missing {", ".join(missing)}'
    try:
        parsed_date = date.fromisoformat(cleaned['date'])
        if parsed_date.isoformat() != cleaned['date']:
            raise ValueError
    except ValueError:
        return None, f'line {line_number}: invalid ISO date'
    try:
        price = Decimal(cleaned['price'])
        if not price.is_finite() or price <= 0:
            raise InvalidOperation
    except (InvalidOperation, ValueError):
        return None, f'line {line_number}: price must be positive and finite'
    cleaned['price'] = str(price)
    cleaned['currency'] = cleaned['currency'].upper()
    return cleaned, None


def load_prices(path):
    """Read a normalized CSV, returning accepted rows and a transparent quality report."""
    accepted = []
    rejected = []
    with Path(path).open('r', encoding='utf-8-sig', newline='') as stream:
        reader = csv.DictReader(stream)
        if not reader.fieldnames or not set(FIELDS).issubset(reader.fieldnames):
            raise ValueError('CSV must contain: ' + ', '.join(FIELDS))
        for line_number, row in enumerate(reader, start=2):
            record, error = validate_row(row, line_number)
            if error:
                rejected.append(error)
            else:
                accepted.append(record)
    report = {'accepted_rows': len(accepted), 'rejected_rows': len(rejected), 'rejection_reasons': rejected}
    return accepted, report


def monthly_prices(rows):
    """Aggregate only matching commodity, state, market, unit, currency and source."""
    groups = defaultdict(list)
    for row in rows:
        key = (row['date'][:7], row['commodity'], row['state'], row['market'], row['unit'], row['currency'], row['source'])
        groups[key].append(Decimal(row['price']))
    result = []
    for key in sorted(groups):
        values = groups[key]
        result.append(dict(zip(('month', 'commodity', 'state', 'market', 'unit', 'currency', 'source'), key),
                           observations=len(values), mean_price=str(sum(values) / len(values))))
    return result


def write_csv(path, fields, rows):
    with Path(path).open('w', encoding='utf-8', newline='') as stream:
        writer = csv.DictWriter(stream, fieldnames=fields)
        writer.writeheader()
        writer.writerows(rows)


def run(input_path, output_dir):
    rows, report = load_prices(input_path)
    output = Path(output_dir)
    output.mkdir(parents=True, exist_ok=True)
    write_csv(output / 'cleaned_prices.csv', FIELDS, rows)
    monthly = monthly_prices(rows)
    write_csv(output / 'monthly_prices.csv',
              ('month', 'commodity', 'state', 'market', 'unit', 'currency', 'source', 'observations', 'mean_price'), monthly)
    report['monthly_groups'] = len(monthly)
    (output / 'quality_report.json').write_text(json.dumps(report, indent=2), encoding='utf-8')
    return report


def main():
    parser = argparse.ArgumentParser(description='Validate and aggregate actual market-price observations.')
    parser.add_argument('input', help='Normalized market-price CSV')
    parser.add_argument('--output', default='data/processed', help='Output directory')
    args = parser.parse_args()
    print(json.dumps(run(args.input, args.output), indent=2))


if __name__ == '__main__':
    main()
