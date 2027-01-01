# Notes for the article: lifting the vehicle import ban

Stage 1 notes, 25 December 2026. Each fact gives its source and page or file. "Unverified" means the primary document was not opened. All CBSL monthly figures are provisional. Corrected on 31 December 2026 after the fact-check: the Newswire wording, the valuation rule, and the page numbers for the swap, the loan limits and the IMF Supplement.

**FSR** means the CBSL Financial Stability Review 2026 (`data/raw/fsr_2026e.pdf`). It covers data to end June 2026, with some later updates. Page numbers are the printed numbers.

---

## 1. What I expected, and what happened

- **Version 1 of the brief predicted that reserves would fall.** It expected a surge, then a decline, with "the reserves decreasing". Version 3 (25 Dec 2026) expects reserves to rise, and says its benchmarks were corrected after the 2025 results were known. Source: `git show f2324f8:01-vehicle-imports/brief.md`; brief.md line 3.
- **Gross reserves rose in 2025, from US$6,122m at end-2024 to US$6,838m at end-2025 (+716).** That is what version 3 expected (prediction 2). Source: `data/clean/monthly.csv` (Reserve Data Template, sheets Dec-24 and Dec-25); `analysis/results.md` §4.
- **Personal vehicle imports in 2025 were US$1,606.7m**, above both the US$1.2bn and US$1.5bn projections. That is the imports half of prediction 1. Source: CBSL table 2.03 and 2.04 (`data/raw/`); `results.md` §4.
- **The main test went against prediction 3: 4 of 10.** Only 4 of the 10 high-import months had below-median Central Bank net purchases. Under the brief's rule this counts against the prediction. Source: `results.md` §1.

**Don't claim:** that the revenue goal was met. It is not judged, because the 2.8% and 1.6% of GDP figures are unresolved.

## 2. What changed, and what officials projected

- **Private and goods vehicles reopened on 1 February 2025** under Gazette 2421/44, dated 31 January 2025. Buses and special-purpose vehicles restarted earlier, under Gazette 2415/35 of 18 December 2024. That text is **unverified**: the document did not open. Source: sources.md. The 2421/44 scan is hosted by Newsfirst; the official documents.gov.lk copy did not load.
- **The Treasury's 2025 goal was "approximately 1% of GDP"** from vehicle import taxes: "including excise, VAT, Customs Duty, and luxury tax". Source: Treasury Secretary's speech, 18 Feb 2025, p.4 (sources.md row 18).
- **The import projections were:**
  - US$1.0bn in the IMF Fourth Review. By December 2025 the IMF expected US$1.8bn (IMF Country Report 25/339, ¶8, pp.6–7).
  - The Governor's forecast, raised from US$1.2bn to US$1.5bn. This comes from Daily FT, 29 Oct 2025, and is **news only**.
  - No document setting a formal "limit" was found (sources.md gap 10).
- **From 16 May 2026, customs duty on selected vehicles rose from 30% to 45%.** The total tax on an imported car went from about 161% to about 189%. Source: IMF Country Report 26/111 Supplement ¶4, Supplement p.2 (PDF p.135). The extension to end-December 2026 is **news only** (EconomyNext, 3 Dec 2026).

**Don't claim:** that there was an official import "limit" of US$1.2bn. Call it a projection, and say which one.

## 3. How big the import surge was

- **Personal vehicle imports rose from US$66.2m in 2024 to US$1,606.7m in 2025.** The monthly peak was US$240.9m in December 2025. Source: CBSL table 2.03 (`table2.03_20260211_e.xls`) and table 2.04 (`table2.04_20261130_e.xlsx`).
- **The 2025 total was larger than either pre-ban year on this measure:** US$1,573.5m in 2018 and US$815.7m in 2019. Source: table 2.03. The brief's "US$1.9bn and 1.4bn" come from a news report and use a different definition. On table 2.03, only 2019 matches, and only if transport equipment is added.
- **Vehicle numbers rose 361% to 126,829 in January–June 2025.** Source: Ministry of Finance Mid-Year Fiscal Position Report 2025, p.13 (sources.md row 56).
- **In 2026 imports stayed high but lower than late 2025:** US$119.7m–207.8m a month from January to October 2026, with US$119.7m in October. Source: `data/clean/monthly.csv`.

**Don't claim:** that the CBSL total of US$2,047m (personal plus commercial vehicles) is checked. It isn't built from `data/raw/`, and the brief's US$2,047m is a different measure from the US$1,606.7m above.

## 4. Whether the Central Bank bought fewer dollars in high-import months

- **Main result: 4 of 10.** Of the 10 months with above-median personal vehicle imports (Feb 2025–Oct 2026), 4 had below-median net purchases: Oct and Nov 2025, and Apr and May 2026. Chance would give about 4.8. Source: `results.md` §1.
- **The statistics are weak.** The correlation is −0.14, in the predicted direction but small. The permutation p-values are 0.87 for the count and 0.28 for the correlation. With the time-shift test, which keeps trends, they are 0.95 and 0.24. Source: `results.md` §1.
- **The result depends on 2026.** Without May 2026 the count is 5 of 10, "no better than chance" rather than "prediction wrong". Counting September 2025, which sits exactly on the median, as below also gives 5 of 10. Either way, H0 is not rejected. Source: `results.md` §1 and §3.
- **The Central Bank gives its own reasons for buying and selling dollars.** In the first eight months of 2026 it says it intervened "to rebuild foreign reserves in line with the IMF-supported EFF programme, to strengthen external buffers, to mitigate excessive exchange rate volatility, and to facilitate the financing of essential energy related imports". Source: FSR p.27. That is the strongest alternative explanation for May 2026, when it was a net seller (−211.3).

**Don't claim:** that vehicle imports had no effect on dollar purchases. The test can't show that with 21 months, and it can't show an effect either.

## 5. What else was happening to reserves

- **Net purchases did not explain the change in reserves:**

  | Period | Change in reserves | Net purchases | Remainder not explained |
  |---|---|---|---|
  | 2025 | +716 | +1,992.4 | −1,276.4 |
  | Jan–Nov 2025 | −88 | +1,738.7 | −1,826.7 |
  | December 2025 | +804 | +253.7 | +550.3 |

  US$m. Source: `analysis/reserve_accounting_2025.csv`.
- **Foreign debt payments in 2025:**
  - The central government paid LKR 767.0bn in foreign debt service: principal 424.48, interest 342.52. Source: Annual Debt Management Report FY2025, p.16, Table 3.3.
  - The IMF records central bank amortisation of US$1,115m. That is IMF repayments of US$215m plus "other central bank liabilities, net" of US$900m. Source: IMF Country Report 26/111, Table 6, p.38 (preliminary).
  - No monthly figures were found.
- **Foreign loans received in 2025: US$1,780.3m in total.** IMF 887.7, ADB 517.3, World Bank 201.6. No dates are given. Source: Annual Debt Management Report FY2025, p.13 and Table 3.2, p.15.
  - In December, the IMF approved US$206m on 19 Dec 2025 (Press Release 25/436). That is an approval, not a payment date.
  - "US$428 million" of ADB money "released in December alone" is **unverified** (Daily Mirror, 10 Feb 2026, no source named).
- **The Central Bank's view, in its own publication:**
  - Higher vehicle imports, along with oil prices, widened the trade deficit (FSR p.14).
  - The surcharge and the loan-to-value limits "is expected to moderate demand for vehicle imports and thereby help contain associated foreign exchange demand and pressures in the domestic foreign exchange market" (FSR p.27).
  - "Foreign exchange reserve accumulation moderated with gross official reserves stabilizing at around USD 6.6 bn by end July 2026" (FSR p.14).
  - So the Central Bank itself treats vehicle imports as a source of pressure on dollars, while crediting reserve growth to its purchases.
  - In the press, the Governor said the rise to US$6.8bn was "largely driven by net foreign exchange purchases of around $ 2 billion ... along with inflows from multilateral agencies". He said reserves stayed between US$6bn and 6.3bn while the country serviced government debt "without matching inflows", alongside a "sharp increase in foreign exchange demand following the resumption of vehicle imports". Source: Daily FT, 9 Jan 2026. This is a **news report, and its quotes came through a model-extracted copy, so check them against the original page**. The Governor also said the US$7.2bn year-end figure "is not a target but just an estimate", and that "We are already ahead of the target based on the NIR standard" (Daily Mirror, 26 Sep 2025, **unverified**).

**Don't claim:** what caused the remainder. The debt and loan figures are on different bases (rupees versus dollars, government versus Central Bank, annual versus monthly) and can't be subtracted from it.

## 6. What a bank or leasing analyst should watch next

- **Loan-to-value limits on vehicle loans have changed four times since mid-2025** (FSR pp.85–86, Figure 5.5):

  | Change | New commercial vehicles | Other new vehicles | Used vehicles |
  |---|---|---|---|
  | July 2025 (simplified) | 80% (was 90%) | Cars, SUVs and vans 60% (was 50%) | 70% |
  | November 2025 | 70% | 50% | 70% |
  | May 2026 | 60% | 40% | 60% (was 70%) |

  - In July 2025, during the surge, the limit for cars was loosened.
  - From 10 November 2026, a new direction (No. 03 of 2026) values new vehicles at the tax-invoice price, reconditioned vehicles at the dealer's invoice or the customs value, and registered vehicles by a professional valuer. Newswire reports, as a paraphrase and **not a direct quote**, that the Governor said the Central Bank had received complaints about lenders using inflated valuations to give larger loans (Newswire, 20 Nov 2026; the direction itself was not opened).
- **Vehicle lending grew fast:**
  - Finance companies' vehicle-backed loans grew 46.3% in the year to June 2026, and made up 65.0% of their credit growth (FSR p.57).
  - Vehicle credit rose from 9.8% of all bank and finance company lending at end-2024 to 12.9% at end June 2026 (FSR p.85). Bank leasing is used as a proxy, so this includes some non-vehicle leases (FSR p.84, note 1).
- **The Central Bank expects vehicle lending to slow further.** It cites the May 2026 limits, the end of pent-up demand, higher vehicle prices (tax change, weaker rupee, surcharge) and higher interest rates (FSR pp.56–57). The government promised the IMF to end the surcharge "at end-December 2026" (EconomyNext, 3 Dec 2026, quoting the letter). Whether it has ended is not yet known.
- **Imports and revenue are falling from the 2025 peak:**
  - Monthly imports were US$119.7m in October 2026, against a December 2025 peak of US$240.9m (`monthly.csv`).
  - The IMF expects car-import taxes to subtract 1.14 points of GDP from revenue in 2026 (IMF Country Report 26/111, p.14).

**Don't claim:** that import controls will return. No official has said so.

## 7. What I am unsure about

- **How much vehicle revenue there was.** The IMF and the Ministry of Finance say 2.8% of GDP in 2025 (IMF Country Report 26/111, ¶7, p.8). News citing an unpublished IMF report says 1.6% (EconomyNext, 3 Dec 2026). Neither says which taxes it includes.
- **Which projection is the fair benchmark.** The candidates are US$1.0bn, 1.2bn, 1.5bn or 1.8bn, and it isn't known whether any of them covers personal vehicles only or all vehicles. Sources: sources.md rows 32 and 60.
- **Some of the Central Bank figures depend on assumptions:**
  - February 2025 sales were confirmed by hand.
  - March, August and September 2025 sales were set to zero using official totals; the July–December total has no source document yet.
  - There are no value-date figures for 2024.
  - Source: `data/validation-report.md` §4.
- **The June 2026 net reserves target.** It was missed, according to news (The Morning, 4 Dec 2026), but the IMF report hasn't been found. Gross reserves also include the China swap of about US$1.4bn (IMF Country Report 26/111, Table 5, p.37; ADB ADO April 2026, pp.201–202). Excluding it, reserves were US$4,716m at end-2024 (IMF Country Report 25/339, p.3) and US$5,395m at end-2025 (IMF Country Report 26/111, p.3 and pp.54–55). The swap counts as usable once reserves without it cover three months of imports (25/339, p.3, note 4).

**Don't claim:** that 21 months of data prove anything either way. The brief itself calls the result "suggestive, not proof".
