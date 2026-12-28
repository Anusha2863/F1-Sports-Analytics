
# Formula 1 Sports Performance Analytics Dashboard

A four-page analysis of Formula 1 World Championship data from **1950 to 2025**, covering drivers, constructors, circuits and trends.

**Author:** Chukka Anusha

## Objectives
- Compare driver and constructor performance.
- Analyse race results, qualifying, grid position and circuits.
- Present the findings as a dashboard-style PDF report.

## Dashboard preview
### 1. Championship Overview
![Championship Overview](dashboard_screenshots/page1_overview.png)

### 2. Driver Performance
![Driver Performance](dashboard_screenshots/page2_driver_analysis.png)

### 3. Constructor Performance
![Constructor Performance](dashboard_screenshots/page3_constructor_analysis.png)

### 4. Circuit, Trends and Growth
![Circuit and Trends](dashboard_screenshots/page4_trends_analysis.png)

Full report: [F1_Sports_Analytics_Report.pdf](report/F1_Sports_Analytics_Report.pdf)

## Key findings
| Measure | Result |
|---|---|
| Grands Prix held | 1,149 |
| Most driver wins | Lewis Hamilton, 105 |
| Most driver podiums | Lewis Hamilton, 202 |
| Most constructor wins | Ferrari, 248 |
| Most constructors' titles | Ferrari, 16 |
| Most fastest laps | Michael Schumacher, 77 |
| Most-used circuit | Monza, 75 races |
| Wins from pole (where grid slot is recorded) | 43.3% |
| 2025 drivers' champion | Lando Norris, 423 points |
| Top team in 2025 | McLaren, 833 points |

## Technology
Python (pandas, NumPy, Matplotlib) and SQL (SQLite). A guide is included for rebuilding the dashboard in Power BI.

## Project structure
```
data/                 raw and processed CSVs, data dictionary
python/               data_cleaning.py, data_validation.py, dashboard.py
sql/                  schema.sql, analytical_queries.sql
report/               four-page PDF
dashboard_screenshots/
dashboard/            Power BI setup guide
documentation/        methodology and notes
reports/              findings, data quality report, KPI checks
references/           design reference (EV dashboard PDF)
```

## How to run
Run these from the project folder (Python 3 required):
```bash
pip install -r requirements.txt
python python/data_cleaning.py     # processed CSVs, data dictionary, SQLite database, queries
python python/data_validation.py   # duplicate and career-total checks
python python/dashboard.py         # PDF, screenshots, findings, KPI checks
```
`data_cleaning.py` creates the database at `data/f1.db` and loads it using `sql/schema.sql`.

## Definitions
- Wins and podiums count Grands Prix only, not sprints.
- There are 1,152 driver win credits from 1,149 races because of shared drives in 1951, 1956 and 1957.
- Drivers and constructors are counted only if they started a race.
- Points come from official season standings. Scoring systems differ between eras, so career totals are not like-for-like.
- Consistency is the standard deviation of classified finishing positions (drivers with 100+ starts).
- Pit-stop time is time in the pit lane, not stationary time.

## Validation
Nine headline totals match between SQL and Python. Driver starts, wins and fastest laps, and constructor wins, match F1DB's career totals. These checks use the same source and are not an independent verification.

## Limitations
- The PDF is static; its slicers are visual labels.
- Lap-by-lap times are not included, so there is no average lap time.
- The SQL has been run only on SQLite.
- The Power BI measures have not been tested in Power BI.

## Future scope
- Interactive dashboard with working filters.
- PostgreSQL support.
- FastF1 analysis of lap times, tyres and weather.


