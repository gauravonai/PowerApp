"""Turn the existing EDS workbook into the v3 import workbook: one sheet + one Excel table per SharePoint list.

    python3 tools/v3/make_import.py
      -> excel/Lab-Inventory-Lists-Import.xlsx   (import each table with Microsoft Lists > New list > From Excel)
      -> tools/out/data3.json                    (same rows, typed, for the verification engine)

What moves across from EDS-Lab-Data-PowerApps.xlsx
  Parts + Movements -> LabItems (OnHand = signed sum of the movements, Reserved 0) and LabMoves
  Users             -> LabMembers (email = username@jcb.com, Engineer -> Member)
  Procurement       -> LabPurchasing, Licenses -> LabItems (E&C, Kind Licence), Settings -> LabSettings
A list with no real rows yet gets one row with Lab = SAMPLE so Lists can see every column's type;
the app never shows SAMPLE rows (every screen filters by lab).
"""
import datetime as dt
import json
import os
import sys

import openpyxl
from openpyxl.styles import Alignment, Font, PatternFill
from openpyxl.utils import get_column_letter
from openpyxl.worksheet.table import Table, TableStyleInfo

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, HERE)
from lists import LABS, LISTS, ORDER, cols, types  # noqa: E402

SRC = os.path.join(ROOT, "excel", "EDS-Lab-Data-PowerApps.xlsx")
OUT = os.path.join(ROOT, "excel", "Lab-Inventory-Lists-Import.xlsx")
DATA = os.path.join(ROOT, "tools", "out", "data3.json")
NOON = dt.time(12, 0)


def clean(v):
    if v is None:
        return None
    if isinstance(v, str):
        v = v.replace(" ", " ").replace("​", "").replace("\t", " ").strip()
        return v or None
    return v


def pn(v):
    v = clean(v)
    return None if v is None else str(v).strip()


def rows_of(wb, sheet):
    ws = wb[sheet]
    it = ws.iter_rows(values_only=True)
    hdr = [str(h).strip() if h else None for h in next(it)]
    out = []
    for r in it:
        d = {h: clean(v) for h, v in zip(hdr, r) if h}
        if any(v is not None for v in d.values()):
            out.append(d)
    return out


def is_sample(d):
    return any(isinstance(v, str) and "SAMPLE" in v.upper() for v in d.values())


def at_noon(v):
    if isinstance(v, dt.datetime):
        return dt.datetime.combine(v.date(), NOON) if v.time() == dt.time(0, 0) else v
    if isinstance(v, dt.date):
        return dt.datetime.combine(v, NOON)
    return v


def sample_row(name):
    """One row with every column filled with a value of the right type (Lab = SAMPLE)."""
    r = {}
    for c, t, _ in LISTS[name][1]:
        r[c] = {"n": 0, "d": dt.datetime(2026, 1, 1, 12, 0)}.get(t, "SAMPLE")
    r["Title"] = "SAMPLE-" + name.upper()
    if "Lab" in r:
        r["Lab"] = "SAMPLE"
    return r


def build():
    wb = openpyxl.load_workbook(SRC, data_only=True)
    data = {n: [] for n in ORDER}

    # ---------------------------------------------------------------- Labs
    for code, short, full, blurb, ic, mods, order in LABS:
        data["Labs"].append({"Title": code, "LabName": short, "FullName": full, "Blurb": blurb, "IconKey": ic,
                             "Modules": mods, "SortOrder": order, "Active": "Yes"})

    # ---------------------------------------------------------------- Members
    seen = set()
    for u in rows_of(wb, "Users"):
        if is_sample(u) or not u.get("Username"):
            continue
        email = (u.get("Email") or (str(u["Username"]).strip() + "@jcb.com")).lower()
        if email in seen:
            continue
        seen.add(email)
        role = {"Engineer": "Member"}.get(u.get("Role") or "Engineer", u.get("Role") or "Member")
        data["LabMembers"].append({"Title": email, "FullName": u.get("FullName") or email.split("@")[0],
                                   "Lab": "EDS", "Role": role, "Department": u.get("BusinessUnit") or "",
                                   "Active": "Yes"})
    lead = next((m for m in data["LabMembers"] if m["Role"] == "Lab Lead"), None)
    if lead:   # the EDS lead starts as lead of the two new labs too; change it in Team & Roles
        for lab in ("EC", "3DP"):
            data["LabMembers"].append(dict(lead, Lab=lab))

    # ---------------------------------------------------------------- Items + Moves (EDS)
    sign = {"RECEIPT": 1, "RETURN": 1, "ADJUST+": 1, "ISSUE": -1, "SCRAP": -1, "ADJUST-": -1}
    onhand = {}
    moves = [m for m in rows_of(wb, "Movements") if m.get("PartNo") and not is_sample(m)]
    for i, m in enumerate(moves, 1):
        p = pn(m["PartNo"]).upper()
        t = str(m.get("Type") or "").upper().strip()
        q = abs(float(m.get("Qty") or 0))
        onhand[p] = onhand.get(p, 0) + sign.get(t, 0) * q
        data["LabMoves"].append({"Title": "M%06d" % i, "Lab": "EDS", "PartNo": pn(m["PartNo"]), "MoveType": t, "Qty": q,
                                 "Reference": str(m["Reference"]) if m.get("Reference") is not None else None,
                                 "UnitCost": m.get("UnitCost") if isinstance(m.get("UnitCost"), (int, float)) else None,
                                 "ByEmail": m.get("By"), "ByName": None, "Reason": m.get("Reason"),
                                 "MoveDate": at_noon(m.get("Date"))})
    seen_p = set()
    for p in rows_of(wb, "Parts"):
        if not p.get("PartNo") or is_sample(p):
            continue
        part = pn(p["PartNo"])
        if part.upper() in seen_p:
            continue
        seen_p.add(part.upper())
        num = lambda v: v if isinstance(v, (int, float)) else None
        data["LabItems"].append({
            "Title": part, "Lab": "EDS", "Kind": "Part", "Description": p.get("Description"),
            "Category": p.get("Category"), "SubCategory": p.get("SubCategory"), "UOM": p.get("UOM") or "NO",
            "Location": p.get("Location"), "Supplier": p.get("Supplier"), "UnitCost": num(p.get("UnitCost")),
            "ReorderLevel": num(p.get("ReorderRefQty")), "OnHand": round(onhand.get(part.upper(), 0), 3), "Reserved": 0,
            "Active": "No" if str(p.get("Active") or "").strip().lower() == "no" else "Yes"})
    for i, lic in enumerate([r for r in rows_of(wb, "Licenses") if r.get("SoftwareName")], 1):
        data["LabItems"].append({
            "Title": "LIC-%03d" % i, "Lab": "EC", "Kind": "Licence", "Description": lic["SoftwareName"],
            "Category": lic.get("LicenseType"), "Make": lic.get("Vendor"), "Supplier": lic.get("Vendor"),
            "SeatsTotal": lic.get("SeatsTotal"), "SeatsUsed": lic.get("SeatsInUse"),
            "ExpiryDate": at_noon(lic.get("ExpiryDate")), "AnnualCost": lic.get("AnnualCost"), "Active": "Yes",
            "Notes": "Imported from the EDS workbook licence sheet; check seats and renewal date.", "UOM": "NO",
            "OnHand": 0, "Reserved": 0})

    # ---------------------------------------------------------------- Purchasing (from Procurement)
    for i, pr in enumerate([r for r in rows_of(wb, "Procurement") if not is_sample(r) and r.get("PRNumber")], 1):
        st = str(pr.get("Stage") or "PR RAISED").upper()
        st = {"DELIVERED (CLOSED)": "DELIVERED", "GRN IN PROGRESS": "PO RAISED"}.get(st, st)
        data["LabPurchasing"].append({
            "Title": "EDS-PUR-%05d" % i, "Lab": "EDS", "Kind": str(pr.get("ServiceType") or "MATERIAL").upper(),
            "Summary": pr.get("Summary"), "Qty": pr.get("Qty") or 1, "Stage": st, "PRNumber": str(pr["PRNumber"]),
            "PONumber": pr.get("PONumber"), "Vendor": pr.get("Vendor"), "Amount": pr.get("POAmount") or pr.get("PRAmount"),
            "RaisedByName": pr.get("RaisedBy"), "DateRaised": at_noon(pr.get("DateRaised")), "Notes": pr.get("Notes")})

    # ---------------------------------------------------------------- Settings
    old = {r["Key"]: r for r in rows_of(wb, "Settings") if r.get("Key")}
    def s(key, val, note):
        data["LabSettings"].append({"Title": key, "Lab": "EDS", "SettingValue": str(val), "Notes": note})
    for k in ("LowStockPct_Connector", "LowStockPct_Terminal", "LowStockPct_Default"):
        if k in old:
            s(k, old[k]["Value"], old[k].get("Notes") or "")
    for k, v, n in [("CircuitsPerHour", 7.5, "Harness assembly speed (circuits per hour)"),
                    ("MachineDepreciationPA", 41800, "Finance: machine depreciation per year (₹)"),
                    ("StandardHoursPA", 3600, "Finance: standard machine hours per year"),
                    ("ManpowerRatePerHour", 1239, "Finance: manpower rate (₹ per hour)"),
                    ("ElectricityPerHour", 10, "Finance: electricity (₹ per hour)"),
                    ("TransportFlat", (old.get("TransportCostFlat") or {}).get("Value") or 200, "Flat transport per job card (₹)")]:
        s(k, v, n)

    for n in ORDER:      # lists with nothing real yet get a typed SAMPLE row
        if not data[n] or n == "LabItems":
            data[n].append(sample_row(n))
    return data


def write_xlsx(data):
    out = openpyxl.Workbook()
    out.remove(out.active)
    hdr_fill = PatternFill("solid", fgColor="111214")
    readme = out.create_sheet("READ ME")
    lines = ["Lab Inventory — import workbook for Microsoft Lists (one table per list)",
             "",
             "For each sheet below: Microsoft Lists > New list > From Excel > upload this file > pick the table.",
             "Choose the column named Title as the Title column. Set column types as in the setup guide",
             "(docs/17-v3-Setup.md): numbers as Number, dates as Date and time, everything else as text.",
             "Name each list exactly like its sheet (LabItems, LabMoves, ...).",
             "Rows with Lab = SAMPLE only teach Lists the column types; the app never shows them.", ""]
    for n in ORDER:
        lines.append("%-16s %4d rows   %s" % (n, len(data[n]), LISTS[n][0]))
    for i, l in enumerate(lines, 1):
        readme.cell(row=i, column=1, value=l).font = Font(name="Consolas" if i > 8 else "Calibri", bold=i == 1, size=12 if i == 1 else 10)
    readme.column_dimensions["A"].width = 120
    for n in ORDER:
        ws = out.create_sheet(n)
        cs = cols(n)
        ty = types(n)
        for j, c in enumerate(cs, 1):
            cell = ws.cell(row=1, column=j, value=c)
            cell.font = Font(bold=True, color="FCB026")
            cell.fill = hdr_fill
        for i, r in enumerate(data[n], 2):
            for j, c in enumerate(cs, 1):
                v = r.get(c)
                cell = ws.cell(row=i, column=j, value=v)
                if ty[c] == "d" and v is not None:
                    cell.number_format = "dd-mmm-yyyy"
                if ty[c] == "m":
                    cell.alignment = Alignment(wrap_text=False)
        ref = "A1:%s%d" % (get_column_letter(len(cs)), len(data[n]) + 1)
        tab = Table(displayName=n, ref=ref)
        tab.tableStyleInfo = TableStyleInfo(name="TableStyleMedium2", showRowStripes=True)
        ws.add_table(tab)
        for j, c in enumerate(cs, 1):
            ws.column_dimensions[get_column_letter(j)].width = max(10, min(40, len(c) + 4))
        ws.freeze_panes = "A2"
    out.save(OUT)


def write_json(data):
    os.makedirs(os.path.dirname(DATA), exist_ok=True)
    res = {}
    for n in ORDER:
        ty = {c: {"n": "n", "d": "d"}.get(t, "s") for c, t in types(n).items()}
        ty["ID"] = "n"
        rows = []
        for i, r in enumerate(data[n], 1):
            row = {"ID": i}
            for c, t in ty.items():
                v = r.get(c)
                if v is None or c == "ID":
                    continue
                if t == "n":
                    row[c] = float(v)
                elif t == "d":
                    row[c] = (v if isinstance(v, dt.datetime) else dt.datetime.combine(v, NOON)).isoformat()
                else:
                    row[c] = str(v)
            rows.append(row)
        res[n] = {"types": ty, "rows": rows}
    json.dump(res, open(DATA, "w"), ensure_ascii=False)


if __name__ == "__main__":
    d = build()
    write_xlsx(d)
    write_json(d)
    print("import workbook:", OUT)
    print(", ".join("%s %d" % (n, len(d[n])) for n in ORDER))
    eds = [r for r in d["LabItems"] if r.get("Lab") == "EDS"]
    print("EDS items %d, stock total %.3f, negative on hand %d" % (
        len(eds), sum(r["OnHand"] for r in eds), sum(1 for r in eds if r["OnHand"] < 0)))
