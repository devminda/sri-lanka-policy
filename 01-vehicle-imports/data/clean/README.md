# data/clean: extraction log

Built on 2026-12-25 by `../extract.py` (run from `01-vehicle-imports/`: `python -I -X utf8 data/extract.py`).
The only inputs are the files that were already in `data/raw/`. Nothing was downloaded, and nothing in `data/raw/` was changed.

## Outputs

| File | What it holds |
|---|---|
| `observations.csv` | One row per monthly value: `month,series,value,unit,source_file,location,status,basis,note`. `basis` is `value_date` (WEI issues whose p.14 carries footnote (d), or p.2 sentences that say "based on value date"), `not_stated` (older WEI issues), or `not_applicable` (imports and reserves). A blank `value` means the cell could not be read safely, and the `note` gives the reason. Duplicate and conflicting values from different files are kept as separate rows. |
| `annual_observations.csv` | Annual values from table 2.03 (2018, 2019, 2024, 2025), with the same columns plus `year`. |
| `monthly.csv` | One row per month and one column per series, with a `_source` column for each. Blank cells are not filled. Where sources conflict, the value from the most recently published file is used (see `conflicts.csv`). `cb_purchases` and `cb_sales` use **value-date figures only**, for Jan 2025 to Oct 2026; they are blank outside that window and wherever no value-date figure exists. `cb_sales_how` says whether the sales value is printed or nil, and if nil, by which rule. `cb_net_purchases` is **derived**: value-date purchases minus value-date sales. `cb_net_purchases_p2` is the published page 2 figure, **value-date basis only**, and is there for checking; it must not be used in the analysis. |
| `control_total_checks.csv` | The arithmetic for each official-total check: total, sum of known months, residual, tolerance and result. |
| `dash_decisions.csv` | Every dash in a value-date issue, and whether it was set to nil (and why) or left blank. |
| `conflicts.csv` | Months where files give different numbers, the value that was used, and a note. Also lists months where the published page 2 net figure differs from the derived net figure. |
| `figures_to_confirm.csv` | Each item in the brief's "Figures to confirm" table, with what `data/raw` does or does not show. |
| `raw_inventory.csv` | Every file in `data/raw`, what it contains and its date. The download URLs were not recorded. |

## Series

| Series | Source | Coverage |
|---|---|---|
| `vehicle_imports_personal` | table2.04, Consumer goods > "Personal vehicles", US$ mn | 2024-01 to 2026-10 (34 months, none missing) |
| `transport_equipment_imports` | table2.04, Investment goods > "Transport equipment", US$ mn. According to the HS mapping sheet, this also covers rail, aircraft, ships, engines and seats. | 2024-01 to 2026-10 |
| `total_imports` | table2.04, "Total imports", US$ mn | 2024-01 to 2026-10 |
| `gross_reserves` | Reserve Data Template (SDDS), Table I "Official reserve assets", US$ mn. Includes PBOC swap proceeds. WEI values are kept as extra rows. | 2024-01 to 2026-10 |
| `cb_purchases` (observations) | WEI p.14 box "Central Bank Purchases and Sales", US$ mn, both bases | 2024-02, 05, 09, 10, 11; every month from 2025-01 to 2026-11 |
| `cb_sales` (observations) | Same box | See `observations.csv`. Some cells are blank (dashes not confirmed as nil, or unreadable cells). |
| `cb_purchases` / `cb_sales` (monthly.csv, value date) | Latest value-date issue | Purchases: every month from 2025-01 to 2026-10. Sales: every month (2025-02 is author-confirmed; 2025-03 is nil via `control_total`). |
| `cb_net_purchases` (monthly.csv) | **Derived, not published**: value-date purchases minus value-date sales | Every month from 2025-01 to 2026-10 |
| `cb_net_purchases_p2` | WEI p.2 sentence, US$ mn, as published. A "net supply" is entered with a minus sign, and "net absorption" as positive. In monthly.csv, value-date figures only, for checking. The six older-basis 2025 figures (02, 05, 06, 09, 10, 11) are kept in observations.csv with `basis = not_stated` and are not in monthly.csv. | monthly.csv: 2026-01 to 2026-11 (value_date) |
| `cb_net_purchases_derived` (observations) | **Derived, not published**: purchases minus sales from the same box in the same file | All files where both cells are present |

Not present in `data/raw`: vehicle import **units**, **net reserves** (in any definition), IMF disbursements, debt payments, vehicle tax revenue, and CBSL purchases and sales for most months.

**Basis.** Every WEI from 6 Feb 2026 onward (all 2026 issues in `data/raw`) carries p.14 footnote (d): "The Central Bank foreign exchange intervention data are based on value date." Earlier issues have no such note, and the 2026 issues revise 2025 months (for example, May 2025 purchases are 260.8 in the 2025 issues and 285.0 in the June 2026 issue). The older-basis values are kept in `observations.csv` as `basis = not_stated` and are excluded from the Central Bank FX columns in `monthly.csv`.

**Dash rule (value-date issues only).** A "-" in the p.14 box is entered as 0 for one of two reasons, which the note records:
- `page2_confirms`: a value-date page 2 net figure for the month equals the other cell with this one nil, within the rounding of the printed page 2 figure.
- `control_total`: an official total minus the value-date figures for the other months in the period is 0 within ±0.05 × the number of summed cells. Sales cannot be negative, so the remaining dash months are nil. The July–December 2025 check runs first, then the full year (which then counts any months set to nil).

Dashes that meet neither reason, and all dashes in older-basis issues, stay blank. Cells where the PDF holds hidden glyphs stay blank even when the printed page shows a number, unless the author has checked the printed page by hand. The script keeps these cases in `AUTHOR_CONFIRMED`. The only one so far is Feb 2025 sales = 14.0 (WEI_20260306 p.14), confirmed on 2026-12-25 and shown in monthly.csv as `printed (author-confirmed)`.

**Control totals.** The full-year 2025 totals (purchases 2,100.4, sales 108.0) come from data-plan.md, which cites the CBSL Annual Economic Review 2025. That file is not in `data/raw`, so its basis is unchecked. The July–December 2025 totals (1,027.0 and 44.7) were supplied by the author; a source document and link are needed. See `control_total_checks.csv`.

**Gross reserves, Oct 2026.** The WEI of 4 Dec 2026 gives 7,104, matching the reserve template, and `monthly.csv` uses it. The WEI of 6 Nov 2026 gave 7,086.

`status`: `provisional` means the source marks the value as provisional. `not_stated` means the source gives no status. `derived` means the value is calculated, not published. The script does not assume such values are final.

## Arithmetic checks (sums of published values; these are not published figures)

- The table 2.04 monthly sums for 2025 equal the table 2.03 annual figures to one decimal place: Personal vehicles 1,606.7, Transport equipment 555.5 and Total imports 21,479.9.
- **US$2,047mn (2025) and US$1,871mn (Jan–Sep 2026) are not checks on `vehicle_imports_personal`.** They cover personal plus commercial vehicles (see data-plan.md). No commercial-vehicle series is in `data/raw`, and Transport equipment is not one, because it also covers rail, aircraft and ships. These totals cannot be checked with the files here.
- For context only, personal vehicles alone sum to 1,606.7 (2025) and 1,435.5 (Jan–Sep 2026), and 1,365.8 for Jan–Nov 2025 (brief: US$1.7bn, coverage not stated).
- 2018 and 2019 (brief: US$1.9bn and US$1.4bn): Vehicles = 1,573.5 and 815.7, Transport equipments = 668.1 and 596.6.

The CBSL External Sector Performance releases that hold these totals are not in `data/raw`.

## Second batch (2026-12-25)

Seven more WEIs were added and processed: WEI_20250307, 20260206, 20260402_e_r, 20260605, 20260807, 20261002 and 20261106. The first five WEIs were not re-extracted by hand; the script reruns them, and their rows are unchanged. WEI_20260402_e_r.pdf: the file itself does not say it is a revised issue.

## Third batch (2026-12-25)

Five more WEIs were processed: WEI_20260306, 20260508, 20260703_e_r, "WEI_20260904_e (1)" and 20261204. All carry footnote (d). WEI_20260703_e_r.pdf does not say it is a revised issue. Earlier files were rerun by the script and their extracted values are unchanged, with these exceptions:
- The p.2 net series was renamed `cb_net_purchases_p2`.
- The `basis` column was added.
- Second-batch dashes were re-decided under the new rule: Feb 2026 sales (WEI_20260402_e_r) and Aug 2026 sales (WEI_20261002) are now nil via `page2_confirms`, and Sep 2025 sales (WEI_20261002) is now nil via `control_total`. Mar 2025 sales stays blank.

## Author-confirmed value (2026-12-25)

Feb 2025 sales = 14.0 (WEI_20260306 p.14), confirmed by the author by hand. With February included, the full-year 2025 sales check is 108.0 − (94.1 + 14.0) = 108.0 − 108.1 = −0.1, against a tolerance of 0.05 × 11 = 0.55. March 2025 sales (dash, WEI_20260402_e_r p.14) is therefore set to nil via `control_total`. That resolution depends on the author-confirmed February value.
