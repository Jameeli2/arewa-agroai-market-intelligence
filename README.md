# 🌾 Arewa AgroAI | Nigerian Agricultural Market Intelligence

**Status: Phase 1 — real-data ingestion, validation and descriptive analysis.**

A reproducible Python project for studying agricultural market prices in Nigeria, with an emphasis on northern markets. The goal is to build a trustworthy data foundation before attempting machine-learning forecasts.

## What works now

- Import an actual market-price CSV file with a documented schema.
- Validate dates, commodity names, market locations, prices and units.
- Reject invalid records and record data-quality issues.
- Calculate monthly mean prices for each commodity, market, unit and currency.
- Export cleaned observations, monthly summaries and a data-quality report.
- Run automated tests without any downloaded data or third-party packages.

**No real dataset has been downloaded or committed yet. No machine-learning model is trained. No forecasts or accuracy claims are made.**

## Candidate real-world sources

- Nigeria National Bureau of Statistics Selected Food Price Watch: https://<scrubbed-url-domain>/index.php/catalog/162/related-materials
- World Food Programme Nigeria food prices via HDX: https://<scrubbed-url-domain>/dataset/wfp-food-prices-for-nigeria
- World Bank Nigeria monthly food price estimates: https://<scrubbed-url-domain>/catalog/4503

These datasets have different formats, measurement units and definitions. **Do not combine them without documenting mappings and checking source licences.** The World Bank dataset includes estimated values, which must not be presented as direct observations.

## Run Phase 1

Requires Python 3.9+. No dependencies for the initial data pipeline.

1. Download a permitted dataset from an official source and inspect its columns.
2. Prepare a normalized CSV with this header:

```text
date,commodity,market,state,price,currency,unit,source
```

3. Save it locally as `data/raw/market_prices.csv` (the raw data folder is gitignored).
4. Run:

```bash
python -m agroai.pipeline data/raw/market_prices.csv --output data/processed
```

5. Review `data/processed/cleaned_prices.csv`, `monthly_prices.csv` and `quality_report.json`.

6. Run tests:

```bash
python -m unittest discover -s tests -v
```

### Example schema (not market observations)

`date` must be `YYYY-MM-DD`; `price` is a strictly positive numeric value. `unit` must specify the traded quantity, such as `kg` or `100kg_bag`; `currency` is typically `NGN`. Do not mix units or currencies in comparisons. Market and state names should be standardized after checking source metadata. `source` must identify the original dataset.

## Architecture

```text
agroai/
  __init__.py
  pipeline.py       CSV validation, quality reporting and monthly aggregation
tests/
  test_pipeline.py  Unit tests using in-memory fictional test fixtures
.github/workflows/
  tests.yml         Automated unit tests
.gitignore          Ignore raw data and generated outputs
README.md
LICENSE
```

## Research safeguards

- No invented agricultural prices in published results.
- No random train/test split for time-series forecasts.
- Document dataset provenance, units, sampling and missing data.
- Evaluate any future model against a naive baseline using chronological splits.
- Report MAE/RMSE and limitations; do not frame predictions as financial guarantees.

## Next milestones

- [x] Repository and project structure
- [x] Import, validate and aggregate standardized CSV data
- [x] Data-quality report and automated tests
- [ ] Select and download an actual licensed Nigerian dataset
- [ ] Implement source-specific mapping with provenance checks
- [ ] Historical charts and exploratory analysis
- [ ] Naive forecast baseline and time-aware evaluation
- [ ] Trained forecasting models with held-out evaluation
- [ ] Streamlit dashboard with uncertainty and data freshness labels

## Licence
MIT for project code; third-party datasets retain their own terms.
