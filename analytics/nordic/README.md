# Nordic Current

Download Nordic-Current.twbx from https://vik.ooo/tableau/ and open in Tableau Desktop. The package includes Data/Nordic.csv. If your client requests a connection path, select the downloadable Nordic.csv from the same page. This is a generated workbook. Desktop rendering and publication to Tableau Public have not been verified. The interactive web edition is a separate implementation.

## Data

Ember Yearly Electricity Data, via Our World in Data, retrieved 20 December 2026. CC BY 4.0. Filtered to Denmark, Finland, Iceland, Norway and Sweden from 2010 through 2024. The 2025 release lacks an Iceland row. Generation is in TWh. Intensity is lifecycle gCO₂e per kWh. Regional shares divide summed generation by source by total generation. All national totals reconcile within 0.001 TWh.

https://github.com/owid/energy-data
https://ember-energy.org/data/yearly-electricity-data/
https://creativecommons.org/licenses/by/4.0/

## Build and validation

Use Python 3 and lxml in a temporary working directory. Copy the versioned public/tableau/Nordic.csv and the scripts here, then run python generate.py and python cover.py. For a new release run python prepare.py owid-energy-data.csv > Nordic.csv with a reviewed OWID snapshot first. Check the year coverage and editorial annotations before replacing the snapshot.

To run python check.py, obtain twb.xsd from https://raw.githubusercontent.com/tableau/tableau-document-schemas/main/schemas/2026_1/twb_2026.1.0.xsd. The published XSD omits locations for two namespace imports. The checker supplies minimal local declarations for those unused attributes and rejects documents using them. It checks structure, sheet references and packaged data. It cannot evaluate Tableau calculations or reproduce native rendering.
