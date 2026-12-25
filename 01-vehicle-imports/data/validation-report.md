# Validation report: 01-vehicle-imports clean data

Checked on 2026-12-25 against the files in `data/raw/` only. Method: rendered page 14 of every WEI at 300 dpi and read the "Central Bank Purchases and Sales" box from the image, then dumped the PDF text spans to find hidden glyphs. Read table 2.04 and the Reserve Data Template cells directly with openpyxl. `data/extract.py` was not read or reused. Scratch scripts and page images are in the session scratchpad, not in the repo.

## 1. Verdict

**READY WITH CAVEATS.** Every value checked matches its source (0 errors in 400+ checks), both 2025 control totals are within 0.1, and the main-test window (Feb 2025 to Oct 2026, personal vehicles against net purchases) has no gaps. Some limits still apply: the total `vehicle_imports` series is not built, there are no value-date Central Bank figures for 2024, and three nil sales months depend on control totals whose source documents are not in `data/raw` (one also depends on the author-confirmed February 2025 value).

## 2. Summary table

| Series (monthly.csv unless noted) | Months expected | Months found | Values checked | Errors | Total matches |
|---|---|---|---|---|---|
| `vehicle_imports` (personal + commercial, plan) | 34 (2024-01 to 2026-10) | 0 (not built, as the plan says) | 0 | – | not tested (2,047 and 1,871 need a commercial series not in data/raw) |
| `vehicle_imports_personal` | 34 | 34 | 34 of 34 (table 2.04 row 20, cols GX:IE) | 0 | not tested (no control total applies; 2025 sum = 1,606.7) |
| `transport_equipment_imports` | 34 | 34 | 34 of 34 (row 55) | 0 | not tested |
| `total_imports` | 34 | 34 | 34 of 34 (row 60, to 0.1) | 0 | not tested |
| `gross_reserves` | 34 | 34 | 34 of 34 monthly; 33 template sheets + Oct 2026 file; all 17 WEI p.2 sentences; 3 of the WEI p.15 rows | 0 | not tested (no control total) |
| `cb_purchases` | 34 by plan period; value-date data exist only for 22 (2025-01 to 2026-10) | 22 | all 51 observation rows (both bases) and all 22 monthly cells | 0 | yes: Jan–Dec 2025 2,100.5 against 2,100.4; Jul–Dec 2025 1,027.1 against 1,027.0 |
| `cb_sales` | same | 22 (5 printed dashes set to nil, 1 printed 0.0) | all 51 observation rows and all 22 monthly cells | 0 | yes: Jan–Dec 108.1 against 108.0; Jul–Dec 44.8 against 44.7 |
| `cb_net_purchases` (derived) | 22 | 22 | 22 of 22 (purchases − sales) | 0 | not tested (no published total) |
| `cb_net_purchases_p2` | 11 (value-date p.2 exists from Jan 2026) | 11 (2026-01 to 2026-11) | all 17 observation rows (6 older-basis + 11 value-date) | 0 | not tested |

### Pass/fail by check

| Check | Pass | Fail | Notes |
|---|---|---|---|
| 1. Coverage | 7 series complete for their stated window; no duplicate months (35 rows, 35 unique) | – | `vehicle_imports` not built; CB series lack 2024 (listed as missing in the README) |
| 2. Traceability | 20 of 20 source files cited exist in data/raw | 0 | |
| 3a. CB purchases/sales, observations | 102 of 102 rows (file, page 14, column, number); blank rows are blank only where the printed cell is a dash or has hidden glyphs | 0 | see note on 2024-09 below |
| 3b. Page 2 net figures | 17 of 17 (sign: "net supply" entered as negative) | 0 | |
| 3c. Personal vehicles | 34 of 34 | 0 | |
| 3d. Gross reserves | 34 of 34 monthly; 17 of 17 WEI p.2 | 0 | |
| 4. Control totals | 4 of 4 within 0.1 (< 0.01%) | 0 | full-year source not in data/raw; Jul–Dec totals have no source |
| 5. Definitions / value-date only | footnote (d) "based on value date" is on p.14 of all 11 2026 issues and none of the 6 2025 issues (the 2025 issues' (d) is "Weekly average based on actual transactions" and is not attached to the box); 66 of 66 monthly CB cells trace to a value_date observation from the latest value-date issue | 0 | |
| 6. Outliers | 27 flagged jumps, all confirmed against the source | 0 | |
| 7. Conflicts | 8 of 8 stated gross-reserve conflicts confirmed; 9 older-basis against value-date CB revisions confirmed | 0 | |
| 8. Consistency | cb_net = purchases − sales in 22 of 22; no unexplained zero (8 zeros: 1 printed "0.0", 4 page2_confirms, 3 control_total) | 0 | |
| Dash decisions | 8 of 8 page2_confirms rows; 3 of 3 control_total rows | 0 | see caveats on rounding |

## 3. Errors

**No value errors found.** Not errors, but minor points for the author:

| Month | Series | In file | In source | Where to see it | Comment |
|---|---|---|---|---|---|
| 2024-09 | cb_sales (older basis, observations only) | blank | printed **12.5**, with a hidden "-" glyph behind it | WEI_20251003_e.pdf p.14, Sales row, "2024 September" column | Left blank on purpose under the hidden-glyph rule. Not in monthly.csv, so the analysis is unaffected. |
| 2026-08, 2026-09 | gross_reserves source | WEI_20261002 / WEI_20261106 | Template sheets Aug-26 and Sep-26, cell C7, give the same 6,929 and 6,867 | Reserve Data Template - Historical Data.xlsx | Same values. Only the source column differs from the other months. |
| 2026 issues | `location` text | box "(c)" | box header prints "(c)(d)" | p.14 of every 2026 WEI | Label only. `basis` is correct. |

## 4. Caveats (what the analysis must not claim)

1. **February 2025 sales = 14.0 (author-confirmed).** WEI_20260306_e.pdf p.14 has a hidden "-" glyph behind the printed 14.0. My rendered image also shows 14.0, but treat it as author-confirmed, not machine-verified. The older-basis issue (WEI_20250307 p.14) prints 8.0 for the same month.
2. **March 2025 sales = 0 depends on caveat 1.** WEI_20260402_e_r p.14 prints a dash. Full-year check: 108.0 − (29.0 + 14.0 + 9.0 + 4.0 + 7.3 + 0.0 + 0.0 + 0.0 + 9.5 + 16.5 + 18.8) = 108.0 − 108.1 = −0.1. Tolerance 0.05 × 11 = 0.55, or 0.45 if the two nil-set months are not counted. Either way it passes. Put another way, March = 108.0 − 63.3 (Jan, Feb, Apr–Jun) − 44.7 (Jul–Dec total) = 0.0. If February were 8.0, the three dash months (Mar, Aug, Sep) would have to absorb about 6.0, and March could not be set to nil.
3. **August and September 2025 sales = 0** rest on the Jul–Dec total of 44.7, which the author supplied with no source document: 44.7 − (0.0 + 9.5 + 16.5 + 18.8) = 44.7 − 44.8 = −0.1, tolerance 0.2. The full-year total alone gives the same result (Mar + Aug + Sep ≈ −0.1, so all three are nil because sales cannot be negative). That still relies on caveat 1 and on the AER total.
4. **Control-total sources are unchecked.** The CBSL Annual Economic Review 2025 is not in data/raw, so 2,100.4 and 108.0 are unverified. Value-date purchases sum to 2,100.5, which strongly suggests the AER figure is on a value-date basis. On the older basis August 2025 alone would be 142.5, not 356.0, so the sum would be far off. This is an inference, not a confirmed fact. The Jul–Dec totals (1,027.0 and 44.7) need a source document and link.
5. **page2_confirms with integer p.2 figures only bounds sales.** 2026-07: 349 against 348.6 allows sales up to about 0.1. WEI_20260807 p.14 also prints 0.0 directly, which supports it. 2026-10: 191 against 191.3 allows sales up to about 0.8. Report these as nil "within rounding".
6. **No value-date Central Bank figures for 2024.** The method's "monthly reserve accounting from January 2024" cannot use a consistent purchases/sales series for 2024. Do not splice the five older-basis 2024 values onto the value-date series. Revisions are large: Aug 2025 is 142.5 on the older basis and 356.0 on value date; Apr 2025 is 169.8 against 214.5; Nov 2025 is 90.8 against 69.0.
7. **Total vehicle imports are not in data/raw.** Prediction 1 ("imports above US$1.5bn") and the 2,047 / 1,871 figures cannot be checked here. `vehicle_imports_personal` (2025: 1,606.7) is personal vehicles only. `transport_equipment_imports` also covers rail, aircraft and ships, so it is not a commercial-vehicle series.
8. **Gross reserves include the PBOC swap** (template footnote (II): "subject to conditionalities on usability"). No net-reserves series exists in data/raw, so the analysis must not claim the IMF net-reserve targets were met or missed on this data.
9. **All values are provisional.** Table 2.04 marks 2024–2026 "(b) Provisional", and WEI reserves are "provisionally estimated". The choice between reserve sources matters little: the largest gap is Oct 2026, 7,086 against 7,104 (18, or 0.25%).
10. `cb_net_purchases` is derived, not published. `cb_net_purchases_p2` is for checking only and differs from it by up to 0.5 because p.2 rounds to whole numbers.
11. The main test has 21 months. Large jumps (all confirmed against the source) include Mar 2025 net purchases of 334.1, Aug 2025 356.0, Feb 2026 461.0, Aug 2026 579.0, and the net sale of −211.3 in May 2026.

## 5. For the author to check by hand

1. **Feb 2025 sales 14.0**: WEI_20260306_e.pdf, page 14, Sales row, "2025 February" column (hidden "-" behind it).
2. **Mar 2025 sales dash**: WEI_20260402_e_r.pdf, page 14, Sales row, "2025 March" column. Nil only through the control total.
3. **Aug 2025 purchases 356.0**: WEI_20260904_e (1).pdf, page 14, Purchases row, "2025 August" column. Compare with 142.5 in WEI_20251003_e.pdf page 14. This is the largest basis revision.
4. **May 2026 purchases 12.0 and sales 223.3**: WEI_20260703_e_r.pdf page 14 ("2026 May" column) and WEI_20260605_e.pdf page 14. This is the only large net-sale month, and the second check drops it.
5. **Gross reserves end 2024 = 6,122 and end 2025 = 6,838**: Reserve Data Template - Historical Data.xlsx, sheets "Dec-24" and "Dec-25", cell C7. Prediction 2 depends on these.
