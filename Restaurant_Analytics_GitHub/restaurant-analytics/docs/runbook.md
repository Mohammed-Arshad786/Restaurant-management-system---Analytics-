# Runbook

## Setup (Windows 11, VS Code terminal)
1. Install Python 3.9 or newer and Git.
2. `git clone <repository-url>` then `cd restaurant-analytics`
3. `python -m venv .venv`
4. `.venv\Scripts\activate`
5. `pip install -r requirements.txt`

## Run the forecast
`python forecast.py --data-dir data/raw`

Expected: a JSON summary is printed and files appear in `results/`.

## Run the data scripts (optional)
`python scripts/clean_data.py` then `python scripts/data_inspection.py` and `python scripts/inspect_all_datasets.py`

## Run the tests
`python -m unittest discover -s tests -t . -v`

Expected: `Ran 3 tests ... OK`. A saved run is in `docs/test_evidence.txt`.

## Common problems
| Problem | Fix |
|---|---|
| `python` is not recognized | Reinstall Python and tick "Add Python to PATH" |
| `ModuleNotFoundError: matplotlib` | Activate the virtual environment, then run `pip install -r requirements.txt` |
| Script cannot activate (PowerShell) | Run `Set-ExecutionPolicy -Scope Process RemoteSigned`, then activate again |
| `Some dates have no orders` error | The data has a missing day. Check data coverage before treating it as zero demand |
