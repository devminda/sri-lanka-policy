# Data plan: vehicle imports

**Period:** January 2024 to the latest month available.

## Needed for the main test

| Series name | Unit | Definition | Where to look first |
|---|---|---|---|
| `vehicle_imports` | US$ mn | Personal and commercial vehicles together. This is not the same as the clean series `vehicle_imports_personal`, which is personal vehicles alone (CBSL table 2.04, "Personal vehicles"). No commercial-vehicle series is in data/raw yet, so `vehicle_imports` has not been built. | CBSL Economic Data Library, external sector tables, then the monthly "External Sector Performance" press releases |
| `gross_reserves` | US$ mn, end of month | Gross official reserves, including the China swap | CBSL National Summary Data Page (SDDS), then press releases |
| `cb_purchases` | US$ mn | Central Bank dollar purchases in the domestic market, value date basis | CBSL "Weekly Economic Indicators", first issue of the following month |
| `cb_sales` | US$ mn | Central Bank dollar sales, same basis | Same as above |
| `cb_net_purchases` | US$ mn | Value-date purchases minus value-date sales (derived, not published). The analysis must use this series. | Derived from `cb_purchases` and `cb_sales` |
| `cb_net_purchases_p2` | US$ mn | Net figure published on WEI p.2, value-date basis only. For checking only; must not be used in the analysis. | CBSL "Weekly Economic Indicators", p.2 |

## Useful, but not needed to start

| Series name | Unit | Frequency | Where to look first |
|---|---|---|---|
| `net_reserves` | US$ mn | Quarterly or yearly | CBSL Annual Economic Review, IMF country reports |
| `imf_disbursements` | US$ mn | By date | IMF Sri Lanka page |
| `debt_payments` | US$ mn | Monthly if available | CBSL press releases, Ministry of Finance debt bulletins |
| `vehicle_taxes` | Rs bn | Quarterly or yearly | Ministry of Finance fiscal reports |

## Control totals

| Series | Period | Official total | Source |
|---|---|---|---|
| `vehicle_imports` (personal plus commercial; not a control total for `vehicle_imports_personal`, and cannot be checked until a commercial-vehicle series is in data/raw) | January to December 2025 | US$2,047 mn | https://www.cbsl.gov.lk/sites/default/files/cbslweb_documents/press/pr/press_20260130_external_sector_performance_december_2025_e.pdf |
| `vehicle_imports` (personal plus commercial; not a control total for `vehicle_imports_personal`, and cannot be checked until a commercial-vehicle series is in data/raw) | January to September 2026 | US$1,871 mn | https://www.cbsl.gov.lk/sites/default/files/cbslweb_documents/press/pr/press_20261030_external_sector_performance_september_2026_e.pdf |
| `cb_purchases` | January to December 2025 | US$2,100.4 mn | https://www.cbsl.gov.lk/sites/default/files/cbslweb_documents/publications/aer/2025/en/09_Chapter_02.pdf |
| `cb_sales` | January to December 2025 | US$108.0 mn | Same as above |
| `cb_purchases` | July to December 2025 | US$1,027.0 mn | Supplied by the author; source document and link needed |
| `cb_sales` | July to December 2025 | US$44.7 mn | Supplied by the author; source document and link needed |

These totals came from search excerpts. Open the source files and confirm them first.

## Known traps

- "Personal vehicles" is smaller than total vehicle imports.
- Press releases give both monthly and cumulative figures.
- Early figures are provisional and may be revised later.
- Vehicle imports were very low, not zero, during the ban.