# Governance checklist and access matrix

## Checklist

| Item | Evidence | Status |
|---|---|---|
| Only synthetic, de-identified data is used | `data/DATASET_INFO.txt` states the data is synthetic | Yes |
| Customer IDs are left out of the API sample | `api/restaurant_api.py` returns order fields only | Yes |
| No payment credentials or delivery addresses in the datasets | The 8 CSV files have no such columns (see `docs/data_dictionary.csv`) | Yes |
| Customer names exist in `customers.csv` | The names are synthetic; the API sample does not return them | Synthetic only |
| Passwords and secrets are not stored in the repository | `.gitignore` excludes `.env` and `profiles.yml`; the dbt `profiles.yml` stays on the local computer | Yes |
| Forecasts are reviewed by a manager before use | `docs/model_card.md` (proposed rules) | Proposed |
| Role-based access, masking and audit logs in a real warehouse | Not set up in this project | Not done |

## Access matrix (proposed design for a real deployment)

| Role | Raw data | Curated data | Dashboards | Forecasts |
|---|---|---|---|---|
| Data analyst (intern) | Read | Read and write | Build | Run and review |
| Restaurant manager | No access | Read | View | Review and approve |
| Owner | No access | No access | View | View |
