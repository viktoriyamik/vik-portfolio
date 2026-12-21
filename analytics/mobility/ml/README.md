# Helsinki in Motion — reproducible prediction lab

**Scope:** independent portfolio concept; not affiliated with HSL. City-level conditional daily demand and estimated station flows, not a live operational dispatch or stockout forecast. Data: HSL / City Bike Finland (CC BY 4.0), annual journey archives 2018–2025; FMI open daily weather observations, Helsinki Kaisaniemi (FMISID 100971, CC BY 4.0). Links: https://www.hsl.fi/en/hsl/open-data and https://en.ilmatieteenlaitos.fi/open-data.

## Reproduce

From repository root, create a Python virtual environment and install `analytics/mobility/ml/requirements.txt`. Run:
```sh
python analytics/mobility/ml/train.py --data /path/to/data --output /path/to/results
python analytics/mobility/ml/build_powerbi.py --results /path/to/results --public public/power-bi
cp /path/to/results/evidence.json public/prediction-lab/
cp /path/to/results/forecast-2025.csv public/power-bi/
cp /path/to/results/station-forecast-2025.csv public/power-bi/
MOBILITY_MODEL=/path/to/results/model.joblib uvicorn api:app --app-dir analytics/mobility/ml --host 127.0.0.1 --port 3022
```

The train script retrieves official compressed annual data and FMI daily weather, caches aggregated journey counts outside the repo, and writes the model artifact, evidence, and forecast CSVs. Do not load untrusted joblib/pickle artifacts. The API accepts only bounded weather and April–October 2027 dates. Use a same-origin reverse proxy for `/api/mobility/`. React uses the same service; `npm run build` generates the homepage and lab entry points.

## Model design and evaluation

* 23,079,509 valid journeys across eight seasons. Filtering uses parseable dates, numeric IDs, same or later return date, and April–October departure records.
* Training candidate fit 2018–2023; validation 2024; refit winning histogram gradient boosting through 2024; holdout 2025. Actual weather is known for evaluation, so this is not a forecast with future weather uncertainty. Daily weather completeness 1710 of 1712 days. Rain below zero is converted to zero (trace precipitation).
* Features: month, weekday, day of year, weekend, temperature and precipitation. Baseline: training-period mean per month and weekday.
* 2025 model MAE 2080.57, RMSE 2625.30, WAPE 17.74%, bias +1769.93 trips/day. Baseline WAPE 23.115%. The interval is based on 2024 residual quantiles; coverage 76.64% in 2025. Residuals are asymmetric and both bounds can be below the uncorrected point forecast.
* Station allocation: 2023–2024 share by month/day type and flow direction. City predictions allocated to 459 historical stations; independent station daily WAPE 31.586%. Uses observed journeys, not latent unmet demand, inventory, capacity, or real-time redistribution. Network changes and extreme weather cause distribution shift. New stations may have no estimate.
* 2027 is a weather-conditioned scenario, not a validated future prediction. No claim about the actual 2027 network or weather.

## Power BI

`Helsinki-ML.zip` contains an updated seven-page PBIP, including embedded city-day and station-month 2025 forecast tables. The Forecast page uses the new model and historic baseline. Other pages intentionally retain their original May–July 2023–2024 dataset. Extract, open HIM05/Helsinki.pbip in Power BI Desktop, refresh, validate visuals, then publish to the existing public report if desired. Until that is done the original published report remains live. The build performs ZIP and model structure verification; Desktop rendering has not been tested.

## Deployed app

The systemd service runs FastAPI as an unprivileged user on loopback; nginx proxies only the API prefix. No credentials or raw journeys are committed. The source and aggregated test evidence are versioned.

The source contains rare operational/test-station records with valid identifiers; these remain in the record counts. Explicit test station 999 is hidden from the public station selector.
