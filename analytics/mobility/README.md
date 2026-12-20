# Helsinki in Motion
Release 4. Use only the HIM04 folder from the new archive. Do not copy it over earlier project files. Extract the entire archive to a short new folder such as C:\BI. Do not open files inside the ZIP. Each separate download includes one project. If double-click does nothing, launch the standard Windows Power BI Desktop and use File > Open > Browse to select the project, or open definition.pbir in its .Report folder. Open Mobility.pbip, Operations.pbip or Strategy.pbip with a current Power BI Desktop with PBIP and enhanced report format enabled. Refresh the model on first open. No credentials are needed. Choose a month on each page. The projects are generated source, pending Desktop rendering checks. The browser preview is a separate implementation.

## Rebuild from the repository root
In an empty working directory use Python 3.11+ to run prepare.py followed by build.py with the absolute path to public/power-bi as each script's only argument. Raw CSV and station files are cached in the working directory. Delete that cache to fetch updated source files. Rebuild before Vite deployment. The model embeds compressed aggregates. Season slicers filter measures through DAX TREATAS. There are no physical relationships. Each import is an independent embedded JSON array. Year change always compares the two years over the selected months. To verify the generated artifacts run verify.py with the output directory as argument.

## Method
May to July 2023 and 2024, by departure month. Each valid start and end contributes one event to its station. Morning 07–10, evening 16–19 local weekdays, excluding end hour. Returns can cross month boundaries. No truck or dock records. Routes include same-station trips, ranked separately by month. Missing or negative distance/duration pairs are excluded from both associated metrics only. The native scatter chart plots station coordinates by station name, using 2026 coordinates matched by ID. Station counts are distinct names. Scale bars are relative to the busiest station. Daily trends group by day number within selected months. Time windows for City pulse differ from weekday AM and PM station analysis. Forecast = trips seven days earlier within month. MAE averages absolute errors over eligible days. WAPE divides total absolute error by actual trips on these days. Scenario estimates one transfer per unit of net station deficit per month, scaled by assumed growth. This ignores capacity, truck routes and within-window changes. No measured operating cost is implied.

## Attribution
Journey data © City Bike Finland via HSL, station coordinates © HSL. Retrieved 20 December 2026. Aggregated and transformed under CC BY 4.0.
https://www.hsl.fi/en/opendata
https://creativecommons.org/licenses/by/4.0/
https://github.com/viktoriyamik/vik-portfolio/tree/main/analytics/mobility

