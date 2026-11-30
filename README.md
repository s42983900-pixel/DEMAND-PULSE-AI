# DEMAND PULSE AI

A beginner-friendly two-sector academic prototype with separate Real Estate and Automobile demand models.

## Important data note
The CSV files included in `data/` are **synthetic demonstration data**, not actual market observations. Do not present their outputs as real market forecasts. Replace them with verified, documented datasets before SIH evaluation.

## Requirements
- Windows 10/11
- Python 3.10–3.12 recommended
- VS Code (optional)

## Windows setup

Open PowerShell in this project folder:

```powershell
py -3.11 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -r requirements.txt
python app.py
```

If PowerShell blocks activation, use Command Prompt instead:

```cmd
.venv\Scripts\activate.bat
pip install -r requirements.txt
python app.py
```

Open `http://127.0.0.1:5000` in your browser.

## CSV schema
Both CSV files use:
- region
- year
- population_index
- income_index
- supply_index
- price_index
- demand_index

Indices are illustrative and should be consistently defined when replacing the demo data.

## Two-week MVP plan
1. Run this prototype and understand each page.
2. Find reliable real estate and vehicle datasets.
3. Document source, date, geography, units and limitations.
4. Clean each dataset separately.
5. Re-train and evaluate each model using chronological splits.
6. Add maps and downloadable reports only after data quality is verified.

## Limitations to fix before a real-world claim
- Add proper time-series validation and compare with a naive baseline.
- Avoid interpreting vehicle registrations as total consumer demand.
- Distinguish property listings, transactions, housing stock and new supply.
- Add confidence intervals and monitoring for changing data.
- Add secure authentication before public deployment.
