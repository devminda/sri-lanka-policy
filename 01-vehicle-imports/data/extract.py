"""Extract vehicle-import, reserve and CBSL FX series from files in data/raw/.

Rerun with:  python -I -X utf8 data/extract.py   (from the 01-vehicle-imports folder,
or pass the article folder as the first argument).

Reads only data/raw/. Never writes there. Writes to data/clean/:
  observations.csv        one row per monthly value (blank value = could not be read; see note)
  annual_observations.csv one row per annual value
  monthly.csv             one row per month, one column per series
  figures_to_confirm.csv  brief's "Figures to confirm" items found (or not) in data/raw
  raw_inventory.csv       every file in data/raw and what it holds

Rules followed: numbers copied as stored/printed; no zero-filling, interpolation or
estimation; conflicting values kept as separate rows; dashes and unreadable cells left blank.
"""
import csv
import datetime as dt
import os
import re
import sys
import unicodedata

import fitz  # PyMuPDF
import openpyxl
import xlrd

ART = os.path.abspath(sys.argv[1]) if len(sys.argv) > 1 else os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RAW = os.path.join(ART, "data", "raw")
CLEAN = os.path.join(ART, "data", "clean")
START = "2024-01"

F_RDT_HIST = "Reserve Data Template - Historical Data.xlsx"
F_RDT_OCT26 = "Reserve Data Template - Oct 2026.xlsx"
F_T203 = "table2.03_20260211_e.xls"
F_T204 = "table2.04_20261130_e.xlsx"
OLD_WEI = ["WEI_20250606_e.pdf", "WEI_20250704_e.pdf", "WEI_20251003_e.pdf",
           "WEI_20251107_e.pdf", "WEI_20251205_e.pdf"]
# Added 2026-12-25 (second batch). The dash-as-nil rule applies only to these files.
NEW_WEI = ["WEI_20250307_e.pdf", "WEI_20260206_e.pdf", "WEI_20260402_e_r.pdf", "WEI_20260605_e.pdf",
           "WEI_20260807_e.pdf", "WEI_20261002_e.pdf", "WEI_20261106_e.pdf"]
WEI_FILES = OLD_WEI + NEW_WEI

# Publication order used to pick a value for monthly.csv when sources conflict.
# WEI: date in file name. table2.04: date in file name. RDT historical: no date in file;
# it contains end-Sep 2026 data, so it was published no earlier than Oct 2026 (inferred).
# RDT Oct 2026: contains end-Oct 2026 data, so no earlier than Nov 2026 (inferred).
PUB_DATE = {
    "WEI_20250606_e.pdf": "2025-06-06", "WEI_20250704_e.pdf": "2025-07-04",
    "WEI_20251003_e.pdf": "2025-10-03", "WEI_20251107_e.pdf": "2025-11-07",
    "WEI_20251205_e.pdf": "2025-12-05",
    "WEI_20250307_e.pdf": "2025-03-07", "WEI_20260206_e.pdf": "2026-02-06",
    "WEI_20260402_e_r.pdf": "2026-04-02", "WEI_20260605_e.pdf": "2026-06-05",
    "WEI_20260807_e.pdf": "2026-08-07", "WEI_20261002_e.pdf": "2026-10-02",
    "WEI_20261106_e.pdf": "2026-11-06",
    F_T203: "2026-02-11", F_T204: "2026-11-30",
    F_RDT_HIST: "2026-10 (inferred, not stated)", F_RDT_OCT26: "2026-11 (inferred, not stated)",
}
PUB_RANK = {k: v[:10] for k, v in PUB_DATE.items()}
# Inferred dates are ranked as the first day of the inferred month (so they lose a tie within that month).
PUB_RANK[F_RDT_HIST] = "2026-10-01"
PUB_RANK[F_RDT_OCT26] = "2026-11-01"
INFERRED = {F_RDT_HIST, F_RDT_OCT26}

MONTHS = {m: i for i, m in enumerate(
    ["january", "february", "march", "april", "may", "june", "july", "august",
     "september", "october", "november", "december"], start=1)}

OBS_COLS = ["month", "series", "value", "unit", "source_file", "location", "status", "note"]
obs = []
annual = []


def add(rows, period, series, value, unit, src, loc, status, note=""):
    rows.append({"month" if rows is obs else "year": period, "series": series,
                 "value": "" if value is None else value, "unit": unit, "source_file": src,
                 "location": loc, "status": status, "note": note})


def ym(d):
    return d.strftime("%Y-%m")


def colletter(i):  # 1-based
    s = ""
    while i:
        i, r = divmod(i - 1, 26)
        s = chr(65 + r) + s
    return s


# ---------------------------------------------------------------- table 2.04 (monthly imports, US$)
def extract_t204():
    wb = openpyxl.load_workbook(os.path.join(RAW, F_T204), data_only=True, read_only=True)
    sh = "2.04 In USD 2007-2026"
    rows = list(wb[sh].iter_rows(values_only=True))
    hdr_i = next(i for i, r in enumerate(rows) if r[0] == "Category")
    hdr = rows[hdr_i]
    cols = {}
    for j, h in enumerate(hdr):
        if isinstance(h, dt.datetime):
            cols[j] = (ym(h), "")
        elif isinstance(h, str):
            m = re.match(r"([A-Za-z]{3})-(\d{2})\s*(\(b\))?", h.strip())
            if m:
                d = dt.datetime.strptime(m.group(1) + "-" + m.group(2), "%b-%y")
                cols[j] = (ym(d), m.group(3) or "")
    want = {"Personal vehicles": "vehicle_imports_personal",
            "Transport equipment": "transport_equipment_imports",
            "Total imports": "total_imports"}
    for i, r in enumerate(rows):
        lab = (r[0] or "").strip() if isinstance(r[0], str) else ""
        if lab in want:
            for j, (mon, flag) in cols.items():
                if mon < START:
                    continue
                v = r[j]
                loc = f"sheet '{sh}', cell {colletter(j + 1)}{i + 1} (row '{lab}', column '{hdr[j]}')"
                status = "provisional" if flag else "not_stated"
                note = "Table 2.04.1, US$ million; stored cell value copied unrounded."
                if flag:
                    note += " Column header marked (b) = 'Provisional'."
                if want[lab] == "vehicle_imports_personal":
                    note += (" Consumer goods > Other consumer goods > 'Personal vehicles'. "
                             "Does not include buses, lorries and other vehicles classed under Transport equipment.")
                if want[lab] == "transport_equipment_imports":
                    note += (" Investment goods > 'Transport equipment'. Per the file's HS mapping sheet "
                             "(2007-Jan 2023 classification) this also covers rail, aircraft, ships, engines, "
                             "trailers and HS 9401, not only road vehicles.")
                if v is None or v == "":
                    add(obs, mon, want[lab], None, "US$ mn", F_T204, loc, status,
                        note + " BLANK: cell empty in source.")
                elif isinstance(v, (int, float)):
                    add(obs, mon, want[lab], v, "US$ mn", F_T204, loc, status, note)
                else:
                    add(obs, mon, want[lab], None, "US$ mn", F_T204, loc, status,
                        note + f" BLANK: non-numeric cell content {v!r}.")


# ---------------------------------------------------------------- table 2.03 (annual imports, US$)
def extract_t203():
    b = xlrd.open_workbook(os.path.join(RAW, F_T203))
    sh = "2.03 In USD 2007-2025"
    s = b.sheet_by_name(sh)
    hdr_r = next(i for i in range(s.nrows) if s.cell_value(i, 0) == "Category")
    years = {}
    for j in range(1, s.ncols):
        h = s.cell_value(hdr_r, j)
        if isinstance(h, float):
            years[j] = (str(int(h)), "")
        elif isinstance(h, str) and re.match(r"\d{4}", h):
            years[j] = (h[:4], "(b)" if "(b)" in h else "")
    want = {"Vehicles": "vehicle_imports_personal",
            "Transport equipments": "transport_equipment_imports",
            "Total imports": "total_imports"}
    for i in range(s.nrows):
        lab = str(s.cell_value(i, 0)).strip()
        if lab in want:
            for j, (yr, flag) in years.items():
                if yr not in ("2018", "2019", "2024", "2025"):
                    continue
                v = s.cell_value(i, j)
                loc = f"sheet '{sh}', cell {colletter(j + 1)}{i + 1} (row '{lab}', column '{s.cell_value(hdr_r, j)}')"
                note = "Table 2.03.1, US$ million, calendar year; stored cell value copied unrounded."
                if lab == "Vehicles":
                    note += " Row is labelled 'Vehicles' here; the same consumer-goods line is labelled 'Personal vehicles' in table 2.04."
                status = "provisional" if flag else "not_stated"
                if flag:
                    note += " Column marked (b) = 'Provisional'."
                add(annual, yr, want[lab], v if isinstance(v, float) else None, "US$ mn", F_T203, loc, status,
                    note if isinstance(v, float) else note + " BLANK: non-numeric cell.")


# ---------------------------------------------------------------- Reserve Data Template (SDDS), gross official reserves
def parse_rdt_sheet(cells, src, sheet):
    label = cells.get("C5", "")
    m = re.match(r"End\s+([A-Za-z]+)\s+(\d{4})", str(label).strip())
    if not m:
        return
    mon = f"{m.group(2)}-{MONTHS[m.group(1).lower()]:02d}"
    if mon < START:
        return
    raw = cells.get("C7")
    a7 = str(cells.get("A7", ""))
    notes = {k: v for k, v in cells.items() if k.startswith("A") and isinstance(v, str) and re.match(r"\(I+\)|\(IV\)|\(V", v.strip())}
    prov = any("Provisional" in v for v in notes.values())
    swap = [v.strip() for v in notes.values() if "PBOC" in v]
    loc = f"sheet '{sheet}', cell C7 (Table I, A. Official reserve assets; header C5 '{label}', unit C6 '{cells.get('C6')}')"
    note = ("SDDS Reserve Data Template. Gross official reserves = 'Official reserve assets'. "
            f"Cell text as published: {raw!r}; footnote markers stripped. ")
    if swap:
        note += f"Country note (II): \"{swap[0]}\" "
    status = "provisional" if prov else "not_stated"
    if prov:
        note += "Country note (I) on Table I: 'Provisional'."
    val = None
    if isinstance(raw, (int, float)):
        val = raw
    elif isinstance(raw, str):
        mm = re.match(r"\s*([\d,]+(?:\.\d+)?)", raw)
        if mm:
            val = int(mm.group(1).replace(",", "")) if "." not in mm.group(1) else float(mm.group(1).replace(",", ""))
    if not a7.startswith("A.") or val is None:
        add(obs, mon, "gross_reserves", None, "US$ mn", src, loc, status,
            note + " BLANK: headline cell could not be parsed.")
        return
    add(obs, mon, "gross_reserves", val, "US$ mn", src, loc, status, note)


def extract_rdt():
    # read_only mode: the historical workbook has a drawing that openpyxl's full loader rejects.
    for f in (F_RDT_HIST, F_RDT_OCT26):
        wb = openpyxl.load_workbook(os.path.join(RAW, f), data_only=True, read_only=True)
        for ws in wb.worksheets:
            cells = {}
            for row in ws.iter_rows(min_row=1, max_row=160):
                for c in row:
                    if c.value is not None and hasattr(c, "coordinate"):
                        cells[c.coordinate] = c.value
            parse_rdt_sheet(cells, f, ws.title)


# ---------------------------------------------------------------- Weekly Economic Indicators (PDF)
NUM = re.compile(r"^-?[\d,]+(?:\.\d+)?$")


def norm(t):
    return unicodedata.normalize("NFKC", t)


def month_from_words(name, year):
    return f"{year}-{MONTHS[name.lower()]:02d}"


def wei_highlights(f, doc):
    for pno, page in enumerate(doc):
        text = re.sub(r"\s+", " ", norm(page.get_text()))
        m = re.search(r"net (purchases(?: based on value date)? by the (?:Central Bank of Sri Lanka \(CBSL\)|CBSL) from "
                      r"the domestic foreign exchange market|absorption based on value date by the CBSL from the domestic "
                      r"foreign exchange market|foreign currency supply by the CBSL to the domestic foreign exchange market "
                      r"based on value date) amounted to US dollars ([\d,]+(?:\.\d+)?) (?:mn|million) in ([A-Za-z]+) (\d{4})", text)
        if m:
            mon = month_from_words(m.group(3), m.group(4))
            if mon >= START:
                printed = m.group(2)
                val = float(printed.replace(",", ""))
                note = f"Sentence: '{m.group(0)}'. Status not stated in the sentence. "
                if "value date" in m.group(0):
                    note += "Sentence states value-date basis."
                else:
                    note += "Basis (value/trade date) not stated."
                if m.group(1).startswith("foreign currency supply"):
                    val = -val
                    note += (f" Published as a net SUPPLY (net sale) of US$ {printed} mn; entered as -{printed} so the "
                             "series keeps one sign (purchases positive). Number otherwise as printed.")
                elif m.group(1).startswith("absorption"):
                    note += " 'Net absorption' (CBSL buying from the market) entered as a positive net purchase."
                add(obs, mon, "cb_net_purchases", val, "US$ mn", f,
                    f"PDF page {pno + 1}, 'Highlights of the Week', External Sector paragraph", "not_stated", note)
                obs[-1]["_printed"] = printed
        m = re.search(r"gross official reserves were provisionally estimated at US dollars ([\d,]+) mn as at end "
                      r"([A-Za-z]+) (\d{4})", text)
        if m:
            mon = month_from_words(m.group(2), m.group(3))
            if mon >= START:
                add(obs, mon, "gross_reserves", int(m.group(1).replace(",", "")), "US$ mn", f,
                    f"PDF page {pno + 1}, 'Highlights of the Week', External Sector paragraph", "provisional",
                    f"Sentence: '{m.group(0)}'. Text says it includes PBOC swap proceeds.")


def words_on_line(page, y0, y1, xmin=0, xmax=1e9):
    out = []
    for w in page.get_text("words"):
        yc = (w[1] + w[3]) / 2
        if y0 <= yc <= y1 and xmin <= w[0] <= xmax:
            out.append(w)
    return sorted(out, key=lambda w: w[0])


def wei_reserve_tables(f, doc):
    for pno, page in enumerate(doc):
        text = norm(page.get_text())
        for m in re.finditer(r"(4\.[34]) (Official Reserve Assets|International Reserves & Foreign Currency Liquidity) "
                             r"as at end ([A-Za-z]+) (\d{4})", text):
            mon = month_from_words(m.group(3), m.group(4))
            if mon < START:
                continue
            # 'Official' is set with an 'ffi' ligature, so search on text without it.
            hrects = page.search_for(f"as at end {m.group(3)} {m.group(4)}")
            lab = [r for r in page.search_for("Reserve Assets") if r.x0 < 120]
            loc = f"PDF page {pno + 1}, table {m.group(1)} '{m.group(2)} as at end {m.group(3)} {m.group(4)}', row 'Official Reserve Assets'"
            val = None
            for hr in hrects:
                cands = [r for r in lab if hr.y1 < r.y0 < hr.y1 + 40]
                if not cands:
                    continue
                lr = min(cands, key=lambda r: r.y0)
                ws = words_on_line(page, lr.y0 - 1, lr.y1 + 1, xmin=lr.x1 + 30, xmax=lr.x1 + 500)
                nums = [w[4] for w in ws if NUM.match(w[4])]
                if len(nums) == 1:
                    val = int(nums[0].replace(",", ""))
                break
            if val is None:
                add(obs, mon, "gross_reserves", None, "US$ mn", f, loc, "provisional",
                    "BLANK: headline number could not be matched to its row in the PDF text layer.")
            else:
                add(obs, mon, "gross_reserves", val, "US$ mn", f, loc, "provisional",
                    "WEI reserve table, US$ million. Table footnote (a) not parsed; WEI highlights describe "
                    "end-month reserves as provisional and including PBOC swap proceeds.")


def wei_fx_table(f, doc):
    """'Central Bank Purchases and Sales (USD mn)(c)' box, 3 columns: same month last year, previous month, month.

    Visible cells are read from the text layer by x-position. Some cells print '-' (and the text layer also
    holds hidden '0.0' / '-' glyphs not shown on the rendered page). '-' cells are left BLANK.
    """
    for pno, page in enumerate(doc):
        hits = page.search_for("Purchases and Sales")
        if not hits:
            continue
        r = hits[0]
        # header years / months
        hdr_years = words_on_line(page, r.y0 - 2, r.y1 + 2, xmin=r.x1 - 5, xmax=r.x1 + 160)
        years = [w for w in hdr_years if re.match(r"^\d{4}$", w[4])]
        mrow = None
        for dy in range(8, 30):
            ws = [w for w in words_on_line(page, r.y1 + dy - 2, r.y1 + dy + 2, xmin=r.x1 - 5, xmax=r.x1 + 160)
                  if w[4].lower() in MONTHS]
            if len(ws) == 3:
                mrow = ws
                break
        lp = page.search_for("Purchases")
        lp = [x for x in lp if x.y0 > r.y1 + 5 and x.x0 < r.x0 + 5]
        ls = [x for x in page.search_for("Sales") if x.y0 > r.y1 + 5 and x.x0 < r.x0 + 5]
        if len(years) != 3 or not mrow or not lp or not ls:
            add(obs, "", "cb_purchases", None, "US$ mn", f, f"PDF page {pno + 1}, box 'Central Bank Purchases and Sales'",
                "not_stated", "BLANK: table layout not recognised; check by hand.")
            continue
        colmid = [((y[0] + y[2]) / 2) for y in years]
        periods = [month_from_words(mw[4], yw[4]) for mw, yw in zip(mrow, years)]
        value_date = "data are based on value date" in norm(page.get_text())
        for lab_rect, series in ((min(lp, key=lambda x: x.y0), "cb_purchases"), (min(ls, key=lambda x: x.y0), "cb_sales")):
            ws = words_on_line(page, lab_rect.y0 - 1, lab_rect.y1 + 1, xmin=lab_rect.x1 + 5, xmax=r.x1 + 170)
            for k, (mid, mon) in enumerate(zip(colmid, periods)):
                # right-aligned numbers: assign each word to the nearest column by its right edge
                cell = [w[4] for w in ws if min(range(3), key=lambda c: abs(w[2] - (years[c][2] + 2))) == k]
                loc = (f"PDF page {pno + 1}, box 'Central Bank Purchases and Sales (USD mn)(c)', row "
                       f"'{'Purchases' if series == 'cb_purchases' else 'Sales'}', column '{years[k][4]} {mrow[k][4]}'")
                base = ("Footnote (c): 'Total monthly purchases and sales of foreign exchange by the Central Bank "
                        "from commercial banks at market rates.' ")
                if value_date:
                    base += ("Footnote (d) on this page: 'The Central Bank foreign exchange intervention data are based "
                             "on value date.'")
                else:
                    base += "Value-date vs trade-date basis not stated."
                nums = [c for c in cell if NUM.match(c) and c != "-"]
                dashes = [c for c in cell if c == "-"]
                if len(nums) == 1 and not dashes:
                    add(obs, mon, series, float(nums[0].replace(",", "")), "US$ mn", f, loc, "not_stated", base)
                elif not nums and dashes:
                    add(obs, mon, series, None, "US$ mn", f, loc, "not_stated",
                        base + " BLANK: cell printed as '-' (dash). The WEI has no legend saying whether '-' means nil "
                               "or not available, so no value entered.")
                    if f in NEW_WEI:
                        obs[-1]["_dash"] = (pno + 1, base, loc)
                else:
                    add(obs, mon, series, None, "US$ mn", f, loc, "not_stated",
                        base + f" BLANK: text layer for this cell holds {cell!r}, which does not match a single printed "
                               "value: the PDF holds overlapping or hidden glyphs here, so the text layer and the printed page may "
                               "differ. No value entered. Check the printed page by hand.")


def extract_wei():
    for f in WEI_FILES:
        doc = fitz.open(os.path.join(RAW, f))
        wei_highlights(f, doc)
        wei_fx_table(f, doc)
        wei_reserve_tables(f, doc)
    apply_dash_rule()
    add_derived_net()


def _tol(printed):
    dp = len(printed.split(".")[1]) if "." in printed else 0
    return 0.5 * 10 ** (-dp) + 1e-9


DASH_LOG = []


def apply_dash_rule():
    """New WEI files only: a '-' becomes 0 only if a page 2 net purchases figure for that month confirms it."""
    for r in obs:
        if "_dash" not in r:
            continue
        page, base, loc = r["_dash"]
        other = "cb_purchases" if r["series"] == "cb_sales" else "cb_sales"
        ov = [o for o in obs if o["series"] == other and o["month"] == r["month"]
              and o["source_file"] == r["source_file"] and o["value"] != ""]
        nets = [o for o in obs if o["series"] == "cb_net_purchases" and o["month"] == r["month"] and o["value"] != ""]
        hit = None
        if ov:
            x = float(ov[0]["value"])
            implied = x if r["series"] == "cb_sales" else -x
            for n in nets:
                if abs(float(n["value"]) - implied) <= _tol(n["_printed"]):
                    hit = n
                    break
        if hit:
            r["value"] = 0.0
            r["note"] = (base + f" Value set to 0: a dash was printed ({r['source_file']}, PDF page {page}) and the page 2 "
                         f"net figure confirms it: {hit['source_file']}, {hit['location'].split(',')[0]}, net "
                         f"{hit['value']} vs {other.replace('cb_', '')} {ov[0]['value']} in the same box "
                         f"(within rounding of the printed {hit['_printed']}).")
            DASH_LOG.append((r["month"], r["series"], r["source_file"], page, hit["source_file"], hit["value"], ov[0]["value"]))
        else:
            why = ("no page 2 net purchases figure for this month in data/raw" if not nets else
                   f"page 2 net figure(s) {[n['value'] for n in nets]} do not equal {other.replace('cb_', '')} "
                   f"{ov[0]['value'] if ov else 'n/a'} with this cell nil")
            r["note"] = (base + f" BLANK: cell printed as '-' (dash) and not confirmed as nil: {why}. No value entered.")
            DASH_LOG.append((r["month"], r["series"], r["source_file"], page, None, why, None))


def add_derived_net():
    pairs = {}
    for r in obs:
        if r["series"] in ("cb_purchases", "cb_sales") and r["value"] != "":
            pairs.setdefault((r["source_file"], r["month"]), {})[r["series"]] = r
    for (f, mon), d in sorted(pairs.items()):
        if "cb_purchases" in d and "cb_sales" in d:
            p, s_ = float(d["cb_purchases"]["value"]), float(d["cb_sales"]["value"])
            loc = d["cb_purchases"]["location"].split(", row")[0] + ", rows 'Purchases' minus 'Sales'"
            add(obs, mon, "cb_net_purchases_derived", round(p - s_, 1), "US$ mn", f, loc, "derived",
                f"DERIVED (calculated, not published): purchases {p} minus sales {s_} from the same box in this file."
                + (" Sales value is a dash set to 0 under the dash rule (see the cb_sales row)." if s_ == 0 and "dash" in d["cb_sales"]["note"] else "")
                + (" Purchases value is a dash set to 0 under the dash rule (see the cb_purchases row)." if p == 0 and "dash" in d["cb_purchases"]["note"] else ""))


# ---------------------------------------------------------------- outputs
def write_csv(path, cols, rows):
    with open(path, "w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=cols, extrasaction="ignore")
        w.writeheader()
        for r in rows:
            w.writerow(r)


def build_monthly():
    series_order = ["vehicle_imports_personal", "transport_equipment_imports", "total_imports",
                    "gross_reserves", "cb_purchases", "cb_sales", "cb_net_purchases", "cb_net_purchases_derived"]
    vals = {}
    for r in obs:
        if r["value"] == "" or not r["month"]:
            continue
        vals.setdefault((r["month"], r["series"]), []).append(r)
    months = sorted({m for m, _ in vals})
    out, conflicts = [], []
    for m in months:
        row = {"month": m}
        for s in series_order:
            rs = vals.get((m, s), [])
            if not rs:
                row[s] = ""
                row[s + "_source"] = ""
                continue
            distinct = sorted({float(r["value"]) for r in rs})
            best = max(rs, key=lambda r: PUB_RANK[r["source_file"]])
            row[s] = best["value"]
            row[s + "_source"] = best["source_file"]
            if len(distinct) > 1:
                inferred = sorted({r["source_file"] for r in rs} & INFERRED)
                conflicts.append({"month": m, "series": s,
                                  "values": "; ".join(f"{r['value']} ({r['source_file']}, published {PUB_DATE[r['source_file']]})" for r in rs),
                                  "used": f"{best['value']} from {best['source_file']} (most recently published)",
                                  "note": (f"Publication date of {', '.join(inferred)} is inferred from its contents, so the "
                                           "order may be wrong. " if inferred else "")
                                          + ("WEIs from Feb 2026 state value-date basis (footnote d); earlier WEIs do not, "
                                             "so differences may reflect a change of basis." if s.startswith("cb_") else "")})
        for pr in vals.get((m, "cb_net_purchases"), []):
            same = [d for d in vals.get((m, "cb_net_purchases_derived"), []) if d["source_file"] == pr["source_file"]]
            if same:
                d, where = same[0], "same file"
            elif row.get("cb_net_purchases_derived") not in ("", None):
                d = max(vals[(m, "cb_net_purchases_derived")], key=lambda r: PUB_RANK[r["source_file"]])
                where = "different file"
            else:
                continue
            diff = abs(float(pr["value"]) - float(d["value"]))
            if diff <= 1e-9:
                continue
            within = diff <= _tol(pr["_printed"])
            conflicts.append({"month": m, "series": "cb_net_purchases vs cb_net_purchases_derived",
                              "values": f"published {pr['value']} ({pr['source_file']}, page 2); derived {d['value']} "
                                        f"({d['source_file']}, page 14, {where})",
                              "used": "both kept, each in its own monthly.csv column",
                              "note": ("Difference is within rounding of the printed page 2 figure." if within else
                                       "Difference is larger than rounding. The derived value comes from a later WEI whose "
                                       "page 14 figures are revised (value-date basis from Feb 2026 issues), so the two "
                                       "are not on the same basis." if where == "different file" else
                                       "Difference is larger than rounding of the printed page 2 figure.")})
        out.append(row)
    cols = ["month"] + [c for s in series_order for c in (s, s + "_source")]
    write_csv(os.path.join(CLEAN, "monthly.csv"), cols, out)
    write_csv(os.path.join(CLEAN, "conflicts.csv"), ["month", "series", "values", "used", "note"], conflicts)
    return conflicts


def lookup(rows, key, series, src=None):
    k = "month" if rows is obs else "year"
    return [r for r in rows if r[k] == key and r["series"] == series and (src is None or r["source_file"] == src)]


def figures_to_confirm():
    def v(rows, key, s, src=None):
        r = lookup(rows, key, s, src)
        return r[0] if r else None

    out = []
    pv25 = v(annual, "2025", "vehicle_imports_personal")
    te25 = v(annual, "2025", "transport_equipment_imports")
    out.append({"figure": "Vehicle imports, full year 2025 (brief: US$2,047mn; personal plus commercial vehicles)",
                "found_in_raw": "no",
                "value_found": f"Vehicles {pv25['value']:.1f}; Transport equipments {te25['value']:.1f} (US$ mn, 2025 provisional)",
                "source_file": F_T203, "location": f"{pv25['location']}; {te25['location']}",
                "note": "Not a check on vehicle_imports_personal: 2,047 covers personal plus commercial vehicles "
                        "(data-plan.md). No commercial-vehicle series is in data/raw (Transport equipment is broader, "
                        "including rail, aircraft and ships), so 2,047 cannot be checked. The release with the 2,047 "
                        "figure is not in data/raw. The lines shown are context only and are not summed."})
    out.append({"figure": "Vehicle tax target 2025 (about 1% of GDP)", "found_in_raw": "no", "value_found": "",
                "source_file": "", "location": "", "note": "No fiscal document in data/raw."})
    out.append({"figure": "Vehicle taxes Jan-Sep 2025 (Rs 349bn)", "found_in_raw": "no", "value_found": "",
                "source_file": "", "location": "", "note": "No MoF Fiscal Review in data/raw."})
    nov = [r for r in obs if r["series"] == "vehicle_imports_personal" and "2025-01" <= r["month"] <= "2025-11"]
    out.append({"figure": "Vehicle imports Jan-Nov 2025 (US$1.7bn)", "found_in_raw": "monthly values only",
                "value_found": f"{len(nov)} monthly 'Personal vehicles' values present (Jan-Nov 2025)",
                "source_file": F_T204, "location": "sheet '2.04 In USD 2007-2026', row 'Personal vehicles', columns HJ:HT",
                "note": "No Jan-Nov total is published in the file. See README for the arithmetic sum, labelled as such."})
    for yr in ("2018", "2019"):
        a = v(annual, yr, "vehicle_imports_personal")
        b = v(annual, yr, "transport_equipment_imports")
        out.append({"figure": f"Vehicle imports {yr} (brief: US${'1.9' if yr == '2018' else '1.4'}bn)",
                    "found_in_raw": "partly",
                    "value_found": f"Vehicles {a['value']:.1f}; Transport equipments {b['value']:.1f} (US$ mn)",
                    "source_file": F_T203, "location": f"{a['location']}; {b['location']}",
                    "note": "Neither line alone matches the brief's figure; no 'vehicles' total line exists in the file."})
    out.append({"figure": "Vehicle imports Jan-Sep 2026 (data-plan control total: US$1,871mn; personal plus commercial vehicles)",
                "found_in_raw": "no", "value_found": "", "source_file": "", "location": "",
                "note": "Not a check on vehicle_imports_personal. No commercial-vehicle series is in data/raw, so it "
                        "cannot be checked. The source release is not in data/raw."})
    g24 = v(obs, "2024-12", "gross_reserves", F_RDT_HIST)
    g25 = v(obs, "2025-12", "gross_reserves", F_RDT_HIST)
    out.append({"figure": "Gross reserves end-2024 and end-2025 (US$6.1bn, US$6.8bn)", "found_in_raw": "yes",
                "value_found": f"{g24['value']} and {g25['value']} (US$ mn, provisional)", "source_file": F_RDT_HIST,
                "location": f"{g24['location']}; {g25['location']}", "note": "Includes PBOC swap proceeds (country note II)."})
    j24 = v(obs, "2024-01", "gross_reserves", F_RDT_HIST)
    out.append({"figure": "China (PBOC) swap included in gross reserves (US$1.4bn)", "found_in_raw": "yes (as text)",
                "value_found": "'around US dollars 1.4 billion' (country note II, Jan 2024 sheet). Later sheets say "
                               "only 'includes proceeds from the PBOC swap arrangement' without an amount.",
                "source_file": F_RDT_HIST, "location": "sheet 'Jan-24', country note (II) (cell A148)",
                "note": "No numeric swap amount is given as a cell value."})
    cov = lambda ser: ", ".join(sorted({r["month"][5:] for r in obs if r["series"] == ser and r["month"].startswith("2025") and r["value"] != ""}))
    out.append({"figure": "CBSL net purchases 2025 (about US$2.0bn)", "found_in_raw": "no annual total; monthly values partly",
                "value_found": "", "source_file": "WEI_*.pdf", "location": "",
                "note": f"2025 months with a value: purchases {cov('cb_purchases')}; sales {cov('cb_sales')}; "
                        f"page 2 net {cov('cb_net_purchases')}; derived net {cov('cb_net_purchases_derived')}. "
                        "WEIs from Feb 2026 give value-date figures that revise some 2025 months, so the months are not on "
                        "one basis. No annual total in data/raw, and none is calculated here."})
    for fig in ("End-2025 NIR targets met", "June 2026 NIR target missed"):
        out.append({"figure": fig, "found_in_raw": "no", "value_found": "", "source_file": "", "location": "",
                    "note": "No IMF report or net-reserve series in data/raw. The Reserve Data Template gives gross "
                            "reserves and short-term drains, not program NIR."})
    for fig in ("May 2026 duty increase 30% to 45%", "January 2025 excise 200-300%", "1 Feb 2025 reopening (Gazette 2421/44)",
                "December 2024 restart (buses, special-purpose vehicles)"):
        out.append({"figure": fig, "found_in_raw": "no", "value_found": "", "source_file": "", "location": "",
                    "note": "No gazette or policy document in data/raw."})
    write_csv(os.path.join(CLEAN, "figures_to_confirm.csv"),
              ["figure", "found_in_raw", "value_found", "source_file", "location", "note"], out)


def inventory():
    desc = {
        F_RDT_HIST: ("CBSL", "SDDS Data Template on International Reserves/Foreign Currency Liquidity, one sheet per "
                     "month Nov-2013 to Sep-26. Used: Table I headline 'Official reserve assets' (C7), Jan-24 to Sep-26."),
        F_RDT_OCT26: ("CBSL", "Same template, single sheet, end October 2026. Used: C7."),
        F_T203: ("CBSL", "Table 2.03 Imports - Annual 2007-2025, by end-use (US$ and Rs), plus HS mapping and SITC sheets. "
                 "Used: 'Vehicles', 'Transport equipments', 'Total imports' for 2018, 2019, 2024, 2025 (US$)."),
        F_T204: ("CBSL", "Table 2.04 Imports - Monthly 2007-Oct 2026, by end-use (US$ and Rs), plus HS mapping and SITC "
                 "sheets. Used: 'Personal vehicles', 'Transport equipment', 'Total imports', Jan-24 to Oct-26 (US$)."),
    }
    for f in WEI_FILES:
        desc[f] = ("CBSL", "Weekly Economic Indicators, 16 pages. Used: page 2 highlights (CBSL net purchases, gross "
                   "reserves), page 14 'Central Bank Purchases and Sales' box, page 15 reserve tables 4.3/4.4. "
                   "No vehicle-import US$ values (only y-o-y % in highlights).")
        if f in NEW_WEI:
            desc[f] = (desc[f][0], desc[f][1] + " Second batch (added 2026-12-25).")
        if f in NEW_WEI and f >= "WEI_20260206":
            desc[f] = (desc[f][0], desc[f][1] + " Page 14 footnote (d): intervention data are based on value date.")
    desc["WEI_20260402_e_r.pdf"] = (desc["WEI_20260402_e_r.pdf"][0], desc["WEI_20260402_e_r.pdf"][1] +
        " File name ends '_r', but the file itself does not say it is a revised issue: page 1 shows only "
        "'02 April 2026', and 'Revised' appears only as ordinary table footnotes (pp.5 and 10). Not confirmed as a revision.")
    rows = []
    for f in sorted(os.listdir(RAW)):
        if f == ".gitkeep":
            continue
        p = os.path.join(RAW, f)
        rows.append({"file": f, "publisher": desc.get(f, ("", ""))[0],
                     "published_date": PUB_DATE.get(f, "unknown"),
                     "file_modified_date": dt.datetime.fromtimestamp(os.path.getmtime(p)).strftime("%Y-%m-%d"),
                     "url": "not recorded (file placed by author)", "bytes": os.path.getsize(p),
                     "contents": desc.get(f, ("", "not inspected"))[1]})
    write_csv(os.path.join(CLEAN, "raw_inventory.csv"),
              ["file", "publisher", "published_date", "file_modified_date", "url", "bytes", "contents"], rows)


def main():
    os.makedirs(CLEAN, exist_ok=True)
    extract_t204()
    extract_rdt()
    extract_wei()
    extract_t203()
    obs.sort(key=lambda r: (r["series"], r["month"], r["source_file"]))
    write_csv(os.path.join(CLEAN, "observations.csv"), OBS_COLS, obs)
    write_csv(os.path.join(CLEAN, "annual_observations.csv"), ["year"] + OBS_COLS[1:], annual)
    conflicts = build_monthly()
    figures_to_confirm()
    inventory()
    blanks = [r for r in obs + annual if r["value"] == ""]
    print(f"observations: {len(obs)} rows; annual: {len(annual)}; blanks: {len(blanks)}; conflicts: {len(conflicts)}")


if __name__ == "__main__":
    main()
