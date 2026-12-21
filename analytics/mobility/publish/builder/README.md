# Helsinki in Motion — Power BI Desktop project

Extract the complete ZIP into a separate folder (e.g. C:\\BI\\Helsinki). Open HIM05/Helsinki.pbip with Microsoft Power BI Desktop, select Home > Refresh and check the eight report pages. The semantic model contains embedded aggregates; no external data connection, Python installation or credentials are required for refreshing. If you prefer a PBIX, use File > Save As and save as Helsinki.pbix (or the exact name of the existing published report). Publish to the original workspace and choose Replace when prompted. Do not delete the existing report or publish with a different name if you want to retain the existing report link.

## Data and method
- Historical analytics: April–October 2018–2025. All 56 monthly files from the eight HSL annual archives, aggregated from validated journey records. Counts by departure month include return events from the same journeys; station names use the latest observed name for each station ID, coordinates are from the available HSL station metadata. Only the leading 60 directional pairs per month are shown on Journeys; all other historical volume pages use all valid records. Morning/afternoon rebalancing estimates are net flow proxies, not observed transfers or inventory.
- Forecast: 2025 independent test with observed weather; model trained on 2018–2024. The comparison baseline uses historical month and weekday averages. Station flow allocation is estimated from historical shares.
- 2027 demand: 214 dates per scenario, using the same frozen model as the interactive Prediction Lab. Monthly weather inputs are 2018–2024 observed quantiles (Typical: median temperature and rain; Cool / wet: 25th percentile temperature and 75th percentile rain; Warm / dry: 75th percentile temperature and 25th percentile rain). These are conditional scenarios, not weather forecasts. If no single scenario is selected, Typical is shown. Empirical bounds are daily outcome estimates, not season-total intervals. The live lab allows custom weather inputs.
- 2026 excluded: HSL annual and all seven monthly URLs returned HTTP 404 on 21 December 2026. No winter data or synthetic actuals.

Journey data © City Bike Finland via HSL, station coordinates © HSL, weather observations © FMI. CC BY 4.0. https://www.hsl.fi/en/hsl/open-data ; https://en.ilmatieteenlaitos.fi/open-data ; https://creativecommons.org/licenses/by/4.0/ .

The project was checked structurally and numerically on Linux; the Windows Power BI Desktop rendering and Microsoft Service publication must be verified by the publisher.
