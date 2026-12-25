# data/clean: extraction log

Built on 2026-12-25 by `../extract.py` (run from `01-vehicle-imports/`: `python -I -X utf8 data/extract.py`).
The only inputs are the files that were already in `data/raw/`. Nothing was downloaded, and nothing in `data/raw/` was changed.

## Outputs

| File | What it holds |
|---|---|
| `observations.csv` | One row per monthly value: `month,series,value,unit,source_file,location,status,note`. A blank `value` means the cell could not be read safely, and the `note` gives the reason. Duplicate and conflicting values from different files are kept as separate rows. |
| `annual_observations.csv` | Annual values from table 2.03 (2018, 2019, 2024, 2025), with the same columns plus `year`. |
| `monthly.csv` | One row per month and one column per series, with a `_source` column for each. Blank cells are not filled. Where sources conflict, the value from the most recently published file is used (see `conflicts.csv`). |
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
| `cb_purchases` | WEI p.14 box "Central Bank Purchases and Sales", US$ mn | 2024-02, 05, 09, 10, 11; every month from 2025-01 to 2026-10. 2024-06 is blank. |
| `cb_sales` | Same box | 2024-02, 05, 06; 2025-01, 02, 04–07, 10–12; 2026-01, 03–07, 09, 10. Other covered months are blank (dashes or unreadable cells). |
| `cb_net_purchases` | WEI p.2 highlights sentence, US$ mn, as published. A 2026 "net supply" is entered with a minus sign, and "net absorption" as positive (see the notes). | 2025-02, 05, 06, 09, 10, 11; 2026-01, 03, 05, 07, 09, 10 |
| `cb_net_purchases_derived` | **Derived, not published**: purchases minus sales from the same box in the same file, wherever both are present | 2024-02, 05; 2025-01, 02, 04–07, 10–12; 2026-01, 03–07, 09, 10 |

Not present in `data/raw`: vehicle import **units**, **net reserves** (in any definition), IMF disbursements, debt payments, vehicle tax revenue, and CBSL purchases and sales for most months.

**Basis change for Central Bank FX figures.** WEIs from 6 Feb 2026 onward carry footnote (d): "The Central Bank foreign exchange intervention data are based on value date." Earlier issues have no such note, and the 2026 issues revise several 2025 months (for example, May 2025 purchases are 260.8 in the 2025 issues and 285.0 in the June 2026 issue). `monthly.csv` takes the latest issue, so the 2025 months in it mix bases. See `conflicts.csv`.

**Dash rule (second-batch WEIs only).** A "-" in the p.14 box is entered as 0 only when a page 2 net figure for the same month equals the other cell with this one nil, within the rounding of the printed page 2 figure. The note records the confirming file and page. Otherwise the cell is left blank. Dashes in the first five WEIs are left blank as before.

**Gross reserves, Oct 2026.** The WEI of 6 Nov 2026 gives 7,086, and the reserve template for Oct 2026 gives 7,104. The template has no publication date; it is ranked as 2026-11-01, so `monthly.csv` uses the WEI figure. That order is not certain.

`status`: `provisional` means the source marks the value as provisional. `not_stated` means the source gives no status. `derived` means the value is calculated, not published. The script does not assume such values are final.

## Arithmetic checks (sums of published values; these are not published figures)

- The table 2.04 monthly sums for 2025 equal the table 2.03 annual figures to one decimal place: Personal vehicles 1,606.7, Transport equipment 555.5 and Total imports 21,479.9.
- **US$2,047mn (2025) and US$1,871mn (Jan–Sep 2026) are not checks on `vehicle_imports_personal`.** They cover personal plus commercial vehicles (see data-plan.md). No commercial-vehicle series is in `data/raw`, and Transport equipment is not one, because it also covers rail, aircraft and ships. These totals cannot be checked with the files here.
- For context only, personal vehicles alone sum to 1,606.7 (2025) and 1,435.5 (Jan–Sep 2026), and 1,365.8 for Jan–Nov 2025 (brief: US$1.7bn, coverage not stated).
- 2018 and 2019 (brief: US$1.9bn and US$1.4bn): Vehicles = 1,573.5 and 815.7, Transport equipments = 668.1 and 596.6.

The CBSL External Sector Performance releases that hold these totals are not in `data/raw`.

## Second batch (2026-12-25)

Seven more WEIs were added and processed: WEI_20250307, 20260206, 20260402_e_r, 20260605, 20260807, 20261002 and 20261106. The first five WEIs were not re-extracted by hand; the script reruns them, and their rows are unchanged. WEI_20260402_e_r.pdf: the file itself does not say it is a revised issue.
