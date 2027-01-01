# Review of draft.md, round 3: the fact-checker's fixes

31 December 2026. As before, Claude doesn't edit `draft.md`. Each fix quotes your line and gives replacement text. Paste what you agree with and reword anything. Line numbers refer to the draft as it stands now.

**The fact-checker found no wrong numbers.** It checked 62 claims: 44 are right as written, and the rest need a citation, wording or attribution fix. Several of the errors came from Claude's notes and earlier review text, not your writing. Those are marked *(Claude's error)*.

**Claude has now checked the two figures the fact-checker couldn't read:**
- **Net reserves (p.96).** Claude rendered the table as an image and read it. The figures are all correct: end-December 2025 floor 448, adjusted to 182, outturn 297, met; end-March 2026 target 593, adjusted to 485, outturn 426, not met.
- **Reserves excluding the China swap.** 2025: US$5,395m (IMF Country Report 26/111, p.3, Selected Economic Indicators; also p.55). 2024: US$4,716m. That figure is not in 26/111 at all; it comes from the earlier [IMF Country Report 25/339](https://www.imf.org/-/media/files/publications/cr/2025/english/1lkaea2025003-source-pdf.pdf), p.3. Your "$4.7bn to $5.4bn" is right, but it needs both reports.

Round 2 (the skeptic's fixes) is applied or decided, and has moved to `review-round2.md`.

---

## Must fix

### 1. Line 80: the Newswire quote and the valuation rule

**Problems:**
- Newswire doesn't put "artificially inflated vehicle valuations to provide larger loans" in quotation marks. It's the paper's paraphrase of the Governor, not his words. *(Claude's error.)*
- The customs value is for reconditioned vehicles, not new ones. *(Claude's error.)*
- "Worth less than the books show" is your inference, not something the source says.

**Replace line 80 with:**

> From 10 November 2026, lenders must value new vehicles at the price on the tax invoice, reconditioned vehicles at the dealer's invoice or the customs value, and registered vehicles through a professional valuer ([Newswire](https://www.newswire.lk/2026/11/20/new-vehicle-leasing-rules-central-bank-introduces-stricter-requirements/); I couldn't open the Central Bank's direction itself). According to Newswire, the Governor said the Central Bank had received complaints about some lenders inflating vehicle values to give larger loans. My reading is that, for lenders' shareholders, the cars behind some existing loans could be worth less than the books show.

### 2. Line 98: the China swap

**Problem:** p.34 has neither swap figure. *(Claude's error.)* Claude has now found both (see the top of this file). The same IMF footnote also says what "certain conditions" means.

**Replace line 98 with:**

> - The reserves figures include a currency swap with China of about $1.4bn. The IMF counts it as usable only once reserves without it cover three months of imports ([IMF Country Report 25/339](https://www.imf.org/-/media/files/publications/cr/2025/english/1lkaea2025003-source-pdf.pdf), p.3, note 4). Leaving the swap out, reserves still rose in 2025, from $4.7bn (same report, p.3) to $5.4bn ([IMF Country Report 26/111](https://www.imf.org/-/media/files/publications/cr/2026/english/1lkaea2026001.pdf), p.3). The two figures come from different IMF reports, so the 2024 figure may since have been revised.

### 3. Line 88: the loan limits

**Problems:**
- The figures are in Figure 5.5, on p.86. *(Claude's error: it said p.85.)*
- The 50% and 60% are limits for **new** cars. Used cars stayed at 70% until May 2026.

**In line 88, change:**
- "Buyers could borrow 60% of a car's value, up from 50%." → "Buyers could borrow 60% of a new car's value, up from 50%."
- "([CBSL Financial Stability Review 2026](…), p.85)" → "(… pp.85–86, Figure 5.5)"

### 4. Line 19: the surcharge breach

**Problem:** IMF Press Release 26/172 doesn't mention the surcharge or a waiver. *(Claude's error.)* The breach and the waiver request are in the report's Supplement.

**Replace line 19 with:**

> The government also wasn't fully free to bring the ban back. Sri Lanka's IMF programme has a standing rule against import restrictions. The IMF says the 2026 surcharge broke it, and the government asked for a waiver ([IMF Country Report 26/111](https://www.imf.org/-/media/files/publications/cr/2026/english/1lkaea2026001.pdf), Supplement, ¶4). News reports say the waiver was granted ([EconomyNext](https://economynext.com/sri-lanka-to-scrap-extra-vehicle-import-duty-by-end-2026-delays-permit-cancellation-291907/)).

### 5. Line 17: page number and the age limit

**Problems:**
- "p.135" is the PDF page. The page itself is numbered 2 of the Supplement. Every other page you cite from that report is the printed number. *(Claude's error.)*
- The Ada Derana article doesn't mention the three-year age limit. The gazette is the source for it.

**In line 17:**
- Change "p.135" to "Supplement, p.2".
- After "Cars could be no more than three years old", add a citation to the gazette scan you link on line 15: "([Gazette 2421/44](https://cdn.newsfirst.lk/sinhala-uploads/2025/01/Gazette_No_2421-44.pdf))".

**[YOU: check that the gazette scan shows the three-year limit. Claude hasn't read the scan.]**

### 6. Line 37: link the IMF approval

**Problem:** "The IMF approved $206m on 19 December" has no link.

**Change** "The IMF approved $206m on 19 December" **to** "The IMF approved $206m on 19 December ([IMF Country Report 25/339](https://www.imf.org/-/media/files/publications/cr/2025/english/1lkaea2025003-source-pdf.pdf), Press Release 25/436)".

### 7. Line 55: page numbers and your own reading

**Problems:**
- The quoted words "help contain associated foreign exchange demand" are on p.27 only. The trade-deficit point is on p.14. *(Claude's error.)*
- The last sentence states the Central Bank's view as fact, but it's your summary of two sources.

**In line 55:**
- After "…widened the trade deficit", add "(p.14)".
- Change "(…, pp.14 and 27)" after the quote to "(…, p.27)".
- **Replace the last sentence** ("So the Central Bank's view is…") **with:**

> My reading of these sources is that the Central Bank sees car imports as adding to the pressure on dollars, and its own buying as what helped reserves end the year higher.

### 8. Line 45: net reserves (checked; small wording point)

The numbers are right. The end-March 2026 figure was an indicative target, which is softer than the end-December performance criterion, and it started at $593m before adjustment. To be exact:

**Change** "It missed the next one, at the end of March 2026: $426m against $485m" **to** "It missed the next one, an indicative target for the end of March 2026: $426m against a floor of $485m, adjusted down from $593m".

### 9. Lines 3 and 15: two claims without a source

**Line 3:** "the 2022 crisis, when the country ran short of dollars for fuel and medicine" has no source. Either add one, or use this, which Claude has checked:

> and during the 2020–22 crisis, restrictions spread to many other goods. By the end of 2024, only the restrictions on vehicles were left ([IMF Country Report 26/111](https://www.imf.org/-/media/files/publications/cr/2026/english/1lkaea2026001.pdf), p.54).

**Line 15:** add when buses came back, and the link. **Change** "buses and special-purpose vehicles were allowed in before this" **to:**

> buses and other public-transport vehicles were allowed in from August 2023 ([Daily FT](https://www.ft.lk/Front-Page/Govt-lifts-import-restrictions-on-public-vehicles/44-751881)).

### 10. The footer (lines 106–110)

**Problems:**
- The Central Bank figures on lines 25, 31, 35, 37, 49 and 82 name tables but give no links or access dates. Your rules need both.
- The disclosure and the data link are still placeholders.

**Add to the end of line 108:**

> Every figure's link and the date it was accessed are listed in `sources.md` in the data folder.

**[YOU: fill in the disclosure (line 106) and the data link (line 110). The data link is what makes the sentence above work.]**

---

## Optional wording

- **Line 43:** "cut its own foreign liabilities by about $1.1bn, net" → "repaid about $1.1bn of its foreign liabilities, including about $215m to the IMF". Only the $900m part is a net figure.
- **Line 82:** "excise duty on vehicles rises by 10%" → "excise duty on some petrol, diesel and hybrid vehicles rises by 10%, under a new gazette". The Ada Derana report names those categories. Claude hasn't opened the gazette.
- **Line 68:** "Imports are also counted when the cars arrive" has no source. → "As I understand it, imports are counted when the cars arrive…"
- **Line 78:** "the end of pent-up demand" → "easing pent-up demand", which is closer to the FSR.
- **Line 61:** after the p.27 citation, add "and p.29". P.29 also says the Central Bank sold dollars in April and May 2026, partly for energy imports.
