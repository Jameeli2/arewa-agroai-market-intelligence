"""Fetch actual WFP Nigeria prices and adapt to the Arewa AgroAI pipeline.

Run: python wfp_import.py
Requires a network that permits downloads from HDX or Hugging Face.
No fictional observations are generated.
"""
import csv
import json
import urllib.request
from pathlib import Path
from agroai.pipeline import run

WFP_URL = 'https://<scrubbed-url-domain>/dataset/42db041f-7aaf-4ab4-961f-2a12096861e7/resource/12b51155-0cd3-4806-9924-61ede4077591/download/wfp_food_prices_nga.csv'
FIELDS = ['date', 'commodity', 'market', 'state', 'price', 'currency', 'unit', 'source']


def import_wfp(source, destination):
    """Convert WFP HDX CSV into normalised CSV while preserving prices and units."""
    destination = Path(destination)
    destination.parent.mkdir(parents=True, exist_ok=True)
    count = 0
    with Path(source).open(encoding='utf-8-sig', newline='') as stream, destination.open('w', encoding='utf-8', newline='') as out:
        reader = csv.DictReader(stream)
        required = {'date', 'admin1', 'market', 'commodity', 'unit', 'currency', 'price'}
        if not reader.fieldnames or not required.issubset(reader.fieldnames):
            raise ValueError('WFP source CSV does not contain expected columns')
        writer = csv.DictWriter(out, fieldnames=FIELDS)
        writer.writeheader()
        for row in reader:
            if (row.get('date') or '').startswith('#'):
                continue
            writer.writerow({'date': row.get('date', ''), 'commodity': row.get('commodity', ''), 'market': row.get('market', ''), 'state': row.get('admin1', ''), 'price': row.get('price', ''), 'currency': row.get('currency', ''), 'unit': row.get('unit', ''), 'source': 'WFP_HDX_NIGERIA'})
            count += 1
    return count


def main():
    raw = Path('data/raw/wfp_food_prices_nga.csv')
    raw.parent.mkdir(parents=True, exist_ok=True)
    if not raw.exists():
        request = urllib.request.Request(WFP_URL, headers={'User-Agent': 'Mozilla/5.0'})
        try:
            with urllib.request.urlopen(request, timeout=60) as response:
                content = response.read(30_000_001)
        except Exception as exc:
            raise SystemExit(f'Download blocked: {exc}. Obtain the WFP CSV through the source website and save it as {raw}.')
        if len(content) > 30_000_000 or b'admin1' not in content[:1000]:
            raise SystemExit('Downloaded content was not the expected WFP CSV')
        raw.write_bytes(content)
    converted = Path('data/raw/wfp_normalised.csv')
    total = import_wfp(raw, converted)
    report = run(converted, 'data/processed')
    print(json.dumps({'source_rows': total, **report}, indent=2))


if __name__ == '__main__':
    main()
