"""Analysis for 01-vehicle-imports: tests set in brief.md before analysis.

Run from anywhere:  python -I -X utf8 01-vehicle-imports/analysis/analysis.py
Input : data/clean/monthly.csv only (read, never written).
Output: analysis/results.md, analysis/test_table.csv, charts/*.png

Association only. Nothing here shows that vehicle imports caused any change
in Central Bank purchases.
"""
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.stats import hypergeom, rankdata, spearmanr

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.dates as mdates

HERE = Path(__file__).resolve().parent
ART = HERE.parent
DATA = ART / "data" / "clean" / "monthly.csv"
CHARTS = ART / "charts"
CHARTS.mkdir(exist_ok=True)

SEED = 20261225
N_PERM = 100_000

df = pd.read_csv(DATA)
df["date"] = pd.to_datetime(df["month"] + "-01")
df = df.set_index("month")
df["imports_sum"] = df["vehicle_imports_personal"] + df["transport_equipment_imports"]
NP = "cb_net_purchases"  # value-date, derived. Never cb_net_purchases_p2.

out = []  # lines of results.md


def w(s=""):
    out.append(s)


# ---------------------------------------------------------------- statistics
def median_count(x, y):
    """Brief's main measure.

    Above-median x = strictly above the median of x in the sample.
    Below-median y = strictly below the median of y in the sample.
    With an odd n, one month sits exactly at each median and is in neither group.
    Returns (count, n_above_x, n_below_y).
    """
    x = np.asarray(x, float)
    y = np.asarray(y, float)
    ax = x > np.median(x)
    by = y < np.median(y)
    return int((ax & by).sum()), int(ax.sum()), int(by.sum())


def rho(x, y):
    return spearmanr(x, y).statistic


def shuffle_test(x, y, rng):
    """One-sided permutation test: shuffle y across months.
    H1: higher x with lower y -> large count, negative rho."""
    x = np.asarray(x, float)
    y = np.asarray(y, float)
    c_obs = median_count(x, y)[0]
    r_obs = rho(x, y)
    rx = rankdata(x)
    ry = rankdata(y)
    ax = x > np.median(x)
    by = y < np.median(y)
    c_ge = 0
    r_le = 0
    n = len(x)
    # Spearman via Pearson on ranks (no ties in these data; ranks fixed under shuffle)
    rxc = rx - rx.mean()
    ryc = ry - ry.mean()
    denom = np.sqrt((rxc ** 2).sum() * (ryc ** 2).sum())
    for _ in range(N_PERM):
        p = rng.permutation(n)
        if (ax & by[p]).sum() >= c_obs:
            c_ge += 1
        if (rxc * ryc[p]).sum() / denom <= r_obs + 1e-12:
            r_le += 1
    p_c = (c_ge + 1) / (N_PERM + 1)
    p_r = (r_le + 1) / (N_PERM + 1)
    return c_obs, r_obs, p_c, p_r


def hypergeom_p(c, n, k_above, k_below):
    """Exact one-sided p for the count if months were exchangeable:
    P(count >= c) when k_below 'below-median y' months are placed at random
    among n months, of which k_above are 'above-median x'."""
    return hypergeom.sf(c - 1, n, k_above, k_below)


def shift_test(x_full, y_full, idx):
    """Circular time-shift test. x stays in place; y (net purchases over the
    same window) is rotated by s = 1..n-1 months. Keeps each series' own
    trend and autocorrelation, breaks their alignment.
    p = (1 + #non-zero shifts at least as extreme) / n   (observed included)."""
    x = np.asarray(x_full.loc[idx], float)
    y = np.asarray(y_full.loc[idx], float)
    n = len(x)
    c_obs = median_count(x, y)[0]
    r_obs = rho(x, y)
    cs, rs = [], []
    for s in range(1, n):
        ys = np.roll(y, s)
        cs.append(median_count(x, ys)[0])
        rs.append(rho(x, ys))
    cs = np.array(cs)
    rs = np.array(rs)
    p_c = (1 + (cs >= c_obs).sum()) / n
    p_r = (1 + (rs <= r_obs + 1e-12).sum()) / n
    return dict(n=n, shifts=n - 1, c_obs=c_obs, r_obs=r_obs, p_c=p_c, p_r=p_r,
                min_p=1 / n, shift_counts=cs, shift_rhos=rs)


def verdict10(c):
    if c >= 8:
        return "8 or more: reject H0 (strong)"
    if c == 7:
        return "7: suggestive only; do not reject H0"
    if c >= 5:
        return "5 or 6: no better than chance; do not reject H0"
    return "4 or fewer: do not reject H0, and counts against the prediction"


def months(a, b, drop=()):
    m = [p.strftime("%Y-%m") for p in pd.period_range(a, b, freq="M")]
    return [x for x in m if x not in drop]


def run_block(label, xcol, idx, rng, main=False):
    x = df.loc[idx, xcol].to_numpy(float)
    y = df.loc[idx, NP].to_numpy(float)
    assert not np.isnan(x).any() and not np.isnan(y).any(), label
    c, nax, nby = median_count(x, y)
    c_obs, r_obs, p_c, p_r = shuffle_test(x, y, rng)
    hp = hypergeom_p(c, len(x), nax, nby)
    # Alternative reading: a month exactly at the net-purchases median counts as "below".
    by_inc = y <= np.median(y)
    ax_ = x > np.median(x)
    c_inc = int((ax_ & by_inc).sum())
    hp_inc = hypergeom_p(c_inc, len(x), nax, int(by_inc.sum()))
    sh = shift_test(df[xcol], df[NP], idx)
    res = dict(label=label, x=xcol, n=len(x), first=idx[0], last=idx[-1],
               med_x=float(np.median(x)), med_y=float(np.median(y)),
               count=c, n_above=nax, n_below=nby, rho=r_obs,
               count_inc=c_inc, n_below_inc=int(by_inc.sum()), p_hyper_inc=hp_inc,
               p_perm_count=p_c, p_perm_rho=p_r, p_hyper=hp,
               p_shift_count=sh["p_c"], p_shift_rho=sh["p_r"],
               shifts=sh["shifts"], min_p_shift=sh["min_p"],
               shift_counts=sh["shift_counts"], shift_rhos=sh["shift_rhos"])
    return res


def fmt_block(r, apply_rule):
    w(f"- Months: {r['first']} to {r['last']} (n = {r['n']})")
    w(f"- Median imports: {r['med_x']:.1f} US$ mn; median net purchases: {r['med_y']:.1f} US$ mn "
      f"(recalculated for this sample)")
    w(f"- **Count: {r['count']} of {r['n_above']}** above-median import months have below-median "
      f"net purchases ({r['n_below']} months are below the net-purchases median in total)")
    if apply_rule:
        w(f"- Brief's decision rule: **{verdict10(r['count'])}**")
    else:
        w(f"- Brief's 8/7/5-6/4 thresholds are defined for 10 above-median months; this sample has "
          f"{r['n_above']}, so they are not applied mechanically. Chance expectation here is "
          f"{r['n_above'] * r['n_below'] / r['n']:.1f}.")
    if apply_rule:
        w(f"- Chance expectation for the count: {r['n_above'] * r['n_below'] / r['n']:.2f}")
    w(f"- Spearman rho (imports vs net purchases): **{r['rho']:+.3f}** (H1 predicts negative)")
    w(f"- Month-shuffle permutation, one-sided ({N_PERM:,} permutations, seed {SEED}): "
      f"count p = {r['p_perm_count']:.4f}; Spearman p = {r['p_perm_rho']:.4f}")
    w(f"- Exact hypergeometric p for the count (same exchangeability assumption): {r['p_hyper']:.4f}")
    w(f"- Circular time-shift test ({r['shifts']} non-zero shifts; smallest possible p = "
      f"1/{r['n']} = {r['min_p_shift']:.3f}): count p = {r['p_shift_count']:.3f}; "
      f"Spearman p = {r['p_shift_rho']:.3f}")
    w(f"  - Counts under the {r['shifts']} shifts: {', '.join(str(v) for v in r['shift_counts'])}")
    w(f"  - Spearman under the shifts: min {r['shift_rhos'].min():+.3f}, median "
      f"{np.median(r['shift_rhos']):+.3f}, max {r['shift_rhos'].max():+.3f}")


# ---------------------------------------------------------------- run tests
rng = np.random.default_rng(SEED)
MAIN = months("2025-02", "2026-10")
S2025 = months("2025-02", "2025-12")
NOMAY = months("2025-02", "2026-10", drop=("2026-05",))
assert len(MAIN) == 21 and len(S2025) == 11 and len(NOMAY) == 20

results = {}
for key, lab, col, idx in [
    ("main_p", "Main test, personal vehicles", "vehicle_imports_personal", MAIN),
    ("main_s", "Repeat, personal vehicles + transport equipment", "imports_sum", MAIN),
    ("s25_p", "Second check (a) Feb-Dec 2025, personal vehicles", "vehicle_imports_personal", S2025),
    ("s25_s", "Second check (a) Feb-Dec 2025, personal + transport equipment", "imports_sum", S2025),
    ("nomay_p", "Second check (b) without May 2026, personal vehicles", "vehicle_imports_personal", NOMAY),
    ("nomay_s", "Second check (b) without May 2026, personal + transport equipment", "imports_sum", NOMAY),
]:
    results[key] = run_block(lab, col, idx, rng)

# Exploratory lags (not pre-registered). y is net purchases shifted.
df["np_prev"] = df[NP].shift(1)   # net purchases one month earlier
df["np_next"] = df[NP].shift(-1)  # net purchases one month later
explo = {}
for key, lab, ycol in [("lag", "imports(t) vs net purchases(t-1)", "np_prev"),
                       ("lead", "imports(t) vs net purchases(t+1)", "np_next")]:
    idx = [m for m in MAIN if not np.isnan(df.loc[m, ycol])]
    x = df.loc[idx, "vehicle_imports_personal"].to_numpy(float)
    y = df.loc[idx, ycol].to_numpy(float)
    c, nax, nby = median_count(x, y)
    _, r_obs, p_c, p_r = shuffle_test(x, y, rng)
    explo[key] = dict(label=lab, n=len(idx), first=idx[0], last=idx[-1], count=c,
                      n_above=nax, n_below=nby, rho=r_obs, p_c=p_c, p_r=p_r)

# Month-by-month table for the main test
mt = df.loc[MAIN, ["vehicle_imports_personal", "transport_equipment_imports", "imports_sum",
                   NP, "cb_sales_how"]].copy()
mp = results["main_p"]
mt["imports_above_median"] = mt["vehicle_imports_personal"] > mp["med_x"]
mt["np_below_median"] = mt[NP] < mp["med_y"]
mt["counts_for_H1"] = mt["imports_above_median"] & mt["np_below_median"]
mt.round(3).to_csv(HERE / "test_table.csv")

# ---------------------------------------------------------------- predictions
y25 = months("2025-01", "2025-12")
pv25 = df.loc[y25, "vehicle_imports_personal"].sum()
te25 = df.loc[y25, "transport_equipment_imports"].sum()
gr24 = df.loc["2024-12", "gross_reserves"]
gr25 = df.loc["2025-12", "gross_reserves"]
gr_last = df["gross_reserves"].dropna()
pv_feb_dec = df.loc[months("2025-02", "2025-12"), "vehicle_imports_personal"].sum()

# ---------------------------------------------------------------- results.md
w("# Results: vehicle imports and Central Bank net dollar purchases")
w()
w("Generated by `analysis/analysis.py` from `data/clean/monthly.csv` only. "
  f"Random seed {SEED}; {N_PERM:,} permutations per shuffle test. All data are provisional (CBSL).")
w()
w("**What this shows and does not show.** Every result below describes what happened alongside "
  "the reopening of vehicle imports (association). None of it shows that vehicle imports caused "
  "the change in Central Bank purchases.")
w()
w("## Choices where the brief is not explicit (stated before the results)")
w()
w("1. **Values at the median (author's ruling).** The brief says \"above-median\" and \"below-median\", "
  "so a month exactly on a median counts as neither. With 21 months one month sits on each median; this "
  "leaves 10 above-median import months (matching the brief's \"10 months\") and 10 below-median "
  "net-purchase months. Every count below uses this strict reading.")
w("2. **Net purchases** = `cb_net_purchases` (value-date purchases minus value-date sales, derived). "
  "`cb_net_purchases_p2` is not used.")
w("3. **Permutation p-values** are one-sided in the H1 direction: P(count >= observed) and "
  "P(Spearman <= observed), with the observed arrangement counted, p = (k+1)/(N+1).")
w("4. **Time-shift test.** Imports stay fixed; net purchases over the same window are rotated "
  "circularly by 1 to n-1 months (wrapping the end to the start). This keeps each series' trend "
  "and month-to-month persistence but breaks their alignment. The wrap-around joins Oct 2026 to "
  "Feb 2025, which is a limitation of circular shifts. p = (1 + shifts at least as extreme) / n, "
  "so the smallest achievable p is 1/n (1/21 = 0.048 for the main test).")
w("5. **Second checks** recalculate both medians inside each subset.")
w("6. **Sum series.** `vehicle_imports_personal + transport_equipment_imports` is a sum computed here. "
  "Transport equipment (CBSL table 2.04, investment goods) also includes rail, aircraft, ships, "
  "engines and seats, so the sum is not \"personal plus commercial vehicles\".")
w()

w("## 1. Main test (pre-registered): personal vehicles vs net purchases, Feb 2025 to Oct 2026")
w()
fmt_block(results["main_p"], apply_rule=True)
w()
w(f"**Main result: {mp['count']} of 10.** Under the brief's decision rule: do not reject H0, and 4 or fewer "
  "counts against the prediction (it is also \"fewer than half\", the brief's falsification line for "
  "expectation 3). The Spearman correlation is negative, as H1 predicts, but small and far from significant "
  "under both the shuffle and time-shift tests. Two of the four months that count for H1 are Apr and May 2026, "
  "the months around the duty surcharge and fuel-price shock.")
w()
w(f"*Sensitivity (the only place the alternative reading is shown):* September 2025 sits exactly on the "
  f"net-purchases median (187.8) and is an above-median import month. Counting it as below would give "
  f"{mp['count_inc']} of 10, with the same conclusion: do not reject H0.")
w()
w("Month-by-month (US$ mn; also in `analysis/test_table.csv`):")
w()
w("| Month | Personal vehicles | Net purchases | Imports above median | Net purchases below median | Counts for H1 |")
w("|---|---|---|---|---|---|")
for m, r in mt.iterrows():
    w(f"| {m} | {r['vehicle_imports_personal']:.1f} | {r[NP]:.1f} | "
      f"{'yes' if r['imports_above_median'] else ''} | {'yes' if r['np_below_median'] else ''} | "
      f"{'**yes**' if r['counts_for_H1'] else ''} |")
w()

w("## 2. Repeat (pre-registered): personal vehicles + transport equipment (sum computed here)")
w()
fmt_block(results["main_s"], apply_rule=True)
w()

w("## 3. Second checks (pre-registered)")
w()
for k in ["s25_p", "nomay_p", "s25_s", "nomay_s"]:
    r = results[k]
    w(f"### {r['label']}")
    w()
    fmt_block(r, apply_rule=(r["n_above"] == 10))
    w()

nm = results["nomay_p"]; s25 = results["s25_p"]
w("### What the second checks say, applying the brief literally")
w()
w(f"The brief (second check) says: \"If the answer changes, report that the result depends on 2026.\" "
  f"Without May 2026 the count is {nm['count']} of 10 (medians recalculated), against {mp['count']} of 10 with it.")
w()
w(f"- \"Do not reject H0\" holds with or without May 2026, and in Feb-Dec 2025 alone ({s25['count']} of {s25['n_above']}).")
w(f"- The classification changes: with May 2026 the count is {mp['count']} (\"4 or fewer: my prediction is wrong\"); "
  f"without it the count is {nm['count']} (\"5 or 6: no better than chance\"). **The classification \"prediction "
  "wrong\" therefore depends on May 2026, so under the brief's rule the result depends on 2026.**")
w()
w("## 4. Predictions 1 and 2")
w()
w("### Prediction 1, imports part only")
w()
w(f"- Personal vehicles, Jan-Dec 2025 (sum of 12 monthly values, table 2.04): **US${pv25:,.1f} mn** "
  f"(Feb-Dec: {pv_feb_dec:,.1f}).")
w(f"- Transport equipment, Jan-Dec 2025: US${te25:,.1f} mn. Personal + transport equipment (sum computed here): "
  f"**US${pv25 + te25:,.1f} mn**.")
w(f"- Against the Central Bank projections: personal vehicles are {pv25 - 1200:+,.1f} vs US$1.2bn and "
  f"{pv25 - 1500:+,.1f} vs US$1.5bn ({pv25 / 1500 - 1:+.1%}). Personal + transport equipment: "
  f"{pv25 + te25 - 1500:+,.1f} vs US$1.5bn.")
w("- Caveat: the definition behind the US$1.2bn and US$1.5bn projections is not known (personal vehicles "
  "only, or all vehicles). The personal + commercial total of US$2,047 mn cited in the brief comes from a "
  "CBSL press release that is not in data/raw, and no commercial-vehicle series is in data/raw, so it "
  "cannot be checked here. The brief's falsification line is \"imports at or below US$1.5bn\"; on personal "
  "vehicles alone 2025 imports were above it.")
w("- **Revenue goal: not judged (deferred).** The 2.8% and 1.6% of GDP vehicle revenue figures are unresolved, "
  "and there is no vehicle-tax series in data/raw.")
w()
w("### Prediction 2, gross reserves")
w()
w(f"- End-2024 gross official reserves: **US${gr24:,.0f} mn**; end-2025: **US${gr25:,.0f} mn**; change "
  f"**{gr25 - gr24:+,.0f}** ({gr25 / gr24 - 1:+.1%}). Source: Reserve Data Template - Historical Data.xlsx, "
  "sheets Dec-24 and Dec-25.")
w(f"- Latest month in data: {gr_last.index[-1]}, US${gr_last.iloc[-1]:,.0f} mn.")
w("- Within 2025 reserves did not rise steadily: they fell from 6,531 (Mar) to 6,034 (Nov) before the "
  "December jump to 6,838. The end-year comparison depends heavily on December.")
w("- Caveats: gross reserves include the PBOC swap (usability subject to conditions). There is no net "
  "reserves series in data/raw, so nothing here says whether the IMF net reserves targets were met.")
w()

w("## 4b. Reserve accounting for 2025 (planned in the brief)")
w()
w("Unexplained remainder = change in gross reserves - sum of `cb_net_purchases` over the months in the period. "
  "US$ mn. Gross reserves are end-of-month stocks (`gross_reserves`, Reserve Data Template - Historical Data.xlsx); "
  "net purchases are monthly value-date flows (WEI p.14, derived).")
w()
acc_rows = []
for lab, start_m, end_m, flow_months in [
        ("Full year 2025", "2024-12", "2025-12", months("2025-01", "2025-12")),
        ("Jan-Nov 2025", "2024-12", "2025-11", months("2025-01", "2025-11")),
        ("Dec 2025", "2025-11", "2025-12", ["2025-12"])]:
    g0 = df.loc[start_m, "gross_reserves"]
    g1 = df.loc[end_m, "gross_reserves"]
    npv = df.loc[flow_months, NP]
    assert not npv.isna().any()
    acc_rows.append(dict(period=lab, reserves_start_month=start_m, reserves_start=g0,
                         reserves_end_month=end_m, reserves_end=g1, change_gross_reserves=g1 - g0,
                         net_purchase_months=f"{flow_months[0]} to {flow_months[-1]}",
                         n_months=len(flow_months), sum_cb_net_purchases=round(npv.sum(), 1),
                         remainder_not_explained_by_net_purchases=round(g1 - g0 - npv.sum(), 1),
                         arithmetic=f"({g1:,.0f} - {g0:,.0f}) - ({' + '.join(f'{v:.1f}' for v in npv)})"))
acc = pd.DataFrame(acc_rows)
acc.to_csv(HERE / "reserve_accounting_2025.csv", index=False)
w("| Period | Gross reserves, start (end of month) | Gross reserves, end | Change | Sum of net purchases | Remainder not explained by net purchases |")
w("|---|---|---|---|---|---|")
for r in acc_rows:
    w(f"| {r['period']} | {r['reserves_start']:,.0f} ({r['reserves_start_month']}) | {r['reserves_end']:,.0f} "
      f"({r['reserves_end_month']}) | {r['change_gross_reserves']:+,.0f} | {r['sum_cb_net_purchases']:+,.1f} "
      f"({r['net_purchase_months']}, {r['n_months']} month{'s' if r['n_months'] > 1 else ''}) | **{r['remainder_not_explained_by_net_purchases']:+,.1f}** |")
w()
w("Arithmetic (also in `analysis/reserve_accounting_2025.csv`):")
w()
for r in acc_rows:
    w(f"- {r['period']}: {r['arithmetic']} = {r['change_gross_reserves']:+,.0f} - {r['sum_cb_net_purchases']:,.1f} "
      f"= {r['remainder_not_explained_by_net_purchases']:+,.1f}")
w()
w("Monthly net purchases used (`cb_net_purchases`, monthly.csv rows 2025-01 to 2025-12): "
  + "; ".join(f"{m} {df.loc[m, NP]:.1f}" for m in months("2025-01", "2025-12")) + ".")
w()
w("The remainder is not explained by net purchases in this data. The other flows that move gross reserves "
  "are not in data/raw, so this analysis does not attribute it.")
w()
w("Caveats: gross reserves include the PBOC swap; Central Bank figures are value-date flows while reserves are "
  "end-of-month stocks, so timing need not match within a month; Feb 2025 sales (14.0) is author-confirmed and "
  "Mar 2025 sales = 0 rests on a control total that depends on it; Aug and Sep 2025 sales = 0 rest on control "
  "totals whose sources are not in data/raw; all figures are provisional.")
w()
w("## 5. EXPLORATORY ONLY (not pre-registered; not a test of the hypothesis)")
w()
w("Personal vehicle imports in month t against net purchases one month earlier or later. "
  "Medians recalculated for each sample. Shown for completeness; do not cite as evidence for or against H1.")
w()
w("| Comparison | Months (t) | n | Count | Spearman | Shuffle p (count) | Shuffle p (Spearman) |")
w("|---|---|---|---|---|---|---|")
for r in explo.values():
    w(f"| {r['label']} | {r['first']} to {r['last']} | {r['n']} | {r['count']} of {r['n_above']} | "
      f"{r['rho']:+.3f} | {r['p_c']:.4f} | {r['p_r']:.4f} |")
w()
w("The lead version stops at Sep 2026 because value-date net purchases for Nov 2026 are not in "
  "monthly.csv (only the p.2 figure, which may not be used).")
w()

w("## 6. Caveats")
w()
w("- Feb 2025 sales = 14.0 is author-confirmed by hand (hidden glyph in WEI_20260306_e.pdf p.14; the older-basis issue prints 8.0).")
w("- Mar 2025 sales = 0 rests on the 2025 full-year control total (108.0, AER not in data/raw), which depends on Feb = 14.0.")
w("- Aug and Sep 2025 sales = 0 rest on control totals whose source documents are not in data/raw.")
w("- Jul and Oct 2026 sales = nil rest on whole-number page-2 figures (nil within rounding: up to ~0.1 and ~0.8).")
w("- All CBSL figures are provisional and value-date Central Bank figures exist only from Jan 2025.")
w("- 21 autocorrelated monthly observations: shuffle p-values treat months as exchangeable and may be too small; "
  "the time-shift test is the more honest one but cannot go below 1/21.")
w()
w("## 7. Strongest alternative explanations for any association")
w()
w("- Central Bank purchases are set by its own reserve-building plan and IMF programme targets (end-June and "
  "end-December test dates), not by importers' dollar demand. Large purchase months (Mar 2025, Aug 2025, Dec 2025, "
  "Feb 2026, Aug 2026) may reflect target timing and liquidity, not low vehicle demand.")
w("- Remittance, tourism and export inflows vary by season and drive how many dollars the bank can buy.")
w("- Foreign debt service timing and government FX needs.")
w("- May 2026: the duty surcharge (announced for 16 May) coincided with a fuel-price shock; the bank sold dollars "
  "(net -211.3) that month, which could reflect fuel import demand or exchange-rate pressure rather than vehicles. "
  "Pre-surcharge front-loading of vehicle orders could also make May imports high for reasons tied to the surcharge.")
w("- Both series have a level shift around 2025: imports jump from near zero after Feb 2025, and purchase patterns "
  "change with programme reviews. A shared break can produce or hide a correlation.")

(HERE / "results.md").write_text("\n".join(out) + "\n", encoding="utf-8")

# ---------------------------------------------------------------- charts
SRC_FX = ("Central Bank net purchases: derived as value-date purchases minus sales, CBSL Weekly Economic "
          "Indicators p.14 (issues Feb-Dec 2026); available from Jan 2025 only.")
SRC_IMP = "Personal vehicle imports: CBSL table 2.04 (table2.04_20261130_e.xlsx), Consumer goods > Personal vehicles."
# Month-index x axis: month k occupies [k-0.5, k+0.5]; each bar is centred on k with width BW.
# Event lines are placed from the bar geometry, not the calendar:
#   1 Feb 2025  -> left edge of the Feb 2025 bar (k - BW/2)
#   16 May 2026 -> middle of the May 2026 bar (k), i.e. mid-month
d = df.loc[months("2024-01", "2026-10")].copy()
d["k"] = np.arange(len(d))
BW = 0.8
K = {m: k for m, k in zip(d.index, d["k"])}
EVENTS = [(K["2025-02"] - BW / 2, "1 Feb 2025: private vehicle\nimports reopen"),
          (K["2026-05"], "16 May 2026: duty\n30% to 45%")]
EVENT_NOTE = ("Dashed lines: 1 Feb 2025 at the start of the Feb 2025 bar; 16 May 2026 at the middle of "
              "the May 2026 bar.")


def mark(ax, labels=True):
    for xpos, lab in EVENTS:
        ax.axvline(xpos, color="grey", ls="--", lw=1)
        if labels:
            ax.text(xpos, ax.get_ylim()[1], " " + lab, va="top", ha="left", fontsize=8, color="dimgrey")


def month_axis(ax):
    ticks = [K[m] for m in d.index if m[5:] in ("01", "04", "07", "10")]
    ax.set_xticks(ticks)
    ax.set_xticklabels([pd.Timestamp(m + "-01").strftime("%b %Y") for m in d.index
                        if m[5:] in ("01", "04", "07", "10")])
    ax.set_xlim(-0.7, len(d) - 0.3)


fig, (a1, a2) = plt.subplots(2, 1, figsize=(10, 7.5), sharex=True)
a1.bar(d["k"], d["vehicle_imports_personal"], width=BW, color="#4a7ab5")
a1.set_ylabel("Personal vehicle imports\n(US$ mn per month)")
a1.set_ylim(0, d["vehicle_imports_personal"].max() * 1.25)
mark(a1)
cols = ["#2e8b57" if v >= 0 else "#c0392b" for v in d[NP].fillna(0)]
a2.bar(d["k"], d[NP].fillna(0), width=BW, color=cols)
a2.axhline(0, color="black", lw=0.8)
a2.set_ylabel("Central Bank net dollar\npurchases (US$ mn per month)")
a2.set_ylim(d[NP].min() * 1.2, d[NP].max() * 1.3)
a2.text(0.5, 50, "No value-date Central Bank\ndata for 2024", fontsize=8, color="dimgrey")
mark(a2, labels=False)
month_axis(a2)
fig.suptitle("Vehicle imports rose from near zero after February 2025; the Central Bank kept buying\n"
             "dollars in most months, with a net sale in May 2026", fontsize=12)
fig.text(0.01, 0.01, "Source: " + SRC_IMP + "\n" + SRC_FX + "\nAll figures provisional. Nominal US$. "
         "Association only; does not show cause. " + EVENT_NOTE, fontsize=7, va="bottom")
fig.tight_layout(rect=(0, 0.07, 1, 0.95))
fig.savefig(CHARTS / "vehicle_imports_vs_net_purchases.png", dpi=150)
plt.close(fig)

fig, ax = plt.subplots(figsize=(10, 5))
ax.plot(d["k"], d["gross_reserves"], marker="o", ms=3, color="#4a7ab5")
ax.set_ylabel("Gross official reserves\n(US$ mn, end of month)")
ax.set_ylim(4000, d["gross_reserves"].max() * 1.12)
mark(ax)
for m in ["2024-12", "2025-12"]:
    ax.annotate(f"{df.loc[m, 'gross_reserves']:,.0f}", (K[m], df.loc[m, "gross_reserves"]),
                textcoords="offset points", xytext=(0, -14), ha="center", fontsize=8)
month_axis(ax)
ax.set_title("Reserves ended November 2025 below where they started the year, then jumped in December")
fig.text(0.01, 0.01, "Source: CBSL Reserve Data Template - Historical Data.xlsx (Table I, official reserve assets) to Jul 2026; "
         "CBSL Weekly Economic Indicators p.2 (Oct-Dec 2026 issues) for Aug-Oct 2026.\n"
         "Includes PBOC swap (usability subject to conditions); not net reserves. Provisional. Each point is the "
         "end-of-month stock, plotted at the centre of its month.\n"
         "Dashed lines: 1 Feb 2025 at the start of February 2025 (just left of the Feb 2025 point); "
         "16 May 2026 at the middle of May 2026 (through the May 2026 point).", fontsize=7, va="bottom")
fig.tight_layout(rect=(0, 0.09, 1, 1))
fig.savefig(CHARTS / "gross_reserves.png", dpi=150)
plt.close(fig)

# Scatter for the main test: the median-split picture
x = df.loc[MAIN, "vehicle_imports_personal"]
y = df.loc[MAIN, NP]
fig, ax = plt.subplots(figsize=(8, 6))
ax.scatter(x, y, color="#4a7ab5")
for m in MAIN:
    ax.annotate(pd.Timestamp(m + "-01").strftime("%b %y"), (x[m], y[m]), fontsize=7,
                xytext=(3, 3), textcoords="offset points")
ax.axvline(mp["med_x"], color="grey", ls=":")
ax.axhline(mp["med_y"], color="grey", ls=":")
ax.set_xlabel("Personal vehicle imports (US$ mn per month)")
ax.set_ylabel("Central Bank net dollar purchases (US$ mn per month)")
ax.set_title(f"Main test: {mp['count']} of 10 high-import months had below-median net purchases\n"
             f"(Feb 2025 to Oct 2026; Spearman {mp['rho']:+.2f}). Dotted lines = medians.", fontsize=10)
fig.text(0.01, 0.01, "Source: CBSL table 2.04; CBSL Weekly Economic Indicators p.14 (value date, derived net). "
         "Provisional. Association only. Months exactly on a median count as neither above nor below.", fontsize=7)
fig.tight_layout(rect=(0, 0.05, 1, 1))
fig.savefig(CHARTS / "main_test_scatter.png", dpi=150)
plt.close(fig)

print("\n".join(out))
