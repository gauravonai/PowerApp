"""v3 data model: the SharePoint lists (one set for every lab, each row has a Lab column).

Single source of truth for: the import workbook (make_import.py), the setup guide (column types),
the test data of the verification engine, and the column names used by the app formulas.

Column types:  t = Single line of text   m = Multiple lines of text   n = Number   d = Date and time
The first column of every list is "Title": choose it as the Title column when importing from Excel.
"""

LISTS = {
    "Labs": ("Labs shown on the start page. Add a row to add a lab (no app change).", [
        ("Title", "t", "Lab code: EDS, EC, 3DP"), ("LabName", "t", "Short name shown on the tile"),
        ("FullName", "t", "Long name under the tile title"), ("Blurb", "t", "One-line description"),
        ("IconKey", "t", "cable / cpu / printer / box / flask / wrench"),
        ("Modules", "t", "Pages the lab uses, comma separated"), ("SortOrder", "n", "Tile order"),
        ("Active", "t", "Yes / No")]),
    "LabMembers": ("Who has which role in which lab. Not listed = Member (view stock, raise requests).", [
        ("Title", "t", "Work email, lower case"), ("FullName", "t", ""), ("Lab", "t", "EDS / EC / 3DP / ALL"),
        ("Role", "t", "Member / Lab Admin / Lab Lead / Manager"), ("Department", "t", ""), ("Active", "t", "Yes / No")]),
    "LabItems": ("Everything a lab stocks or lends: parts, materials, equipment, software licences.", [
        ("Title", "t", "Part number / asset number"), ("Lab", "t", ""), ("Kind", "t", "Part / Material / Equipment / Licence"),
        ("Description", "t", ""), ("Category", "t", ""), ("SubCategory", "t", ""), ("UOM", "t", "NO / M / KG / L / G"),
        ("Location", "t", "Shelf"), ("Supplier", "t", ""), ("UnitCost", "n", "₹"), ("ReorderLevel", "n", ""),
        ("OnHand", "n", "Physical stock (kept by the app)"), ("Reserved", "n", "Held for requests (kept by the app)"),
        ("Active", "t", "Yes / No"), ("SerialNo", "t", ""), ("Make", "t", ""), ("Model", "t", ""),
        ("LoanStatus", "t", "AVAILABLE / ISSUED / REPAIR"), ("HolderEmail", "t", ""), ("HolderName", "t", ""),
        ("DueBack", "d", ""), ("CalDue", "d", "Next calibration"), ("CalIntervalMonths", "n", ""),
        ("SeatsTotal", "n", ""), ("SeatsUsed", "n", ""), ("ExpiryDate", "d", "Licence renewal"),
        ("AnnualCost", "n", "₹ per year"), ("Notes", "m", "")]),
    "LabMoves": ("Every stock movement (audit trail). The app adds rows; nobody edits them.", [
        ("Title", "t", "Entry id"), ("Lab", "t", ""), ("PartNo", "t", ""),
        ("MoveType", "t", "RECEIPT / ISSUE / RETURN / ADJUST+ / ADJUST- / SCRAP"), ("Qty", "n", ""),
        ("Reference", "t", "PO, request or job number"), ("UnitCost", "n", ""), ("ByEmail", "t", ""), ("ByName", "t", ""),
        ("Reason", "t", ""), ("MoveDate", "d", "")]),
    "LabRequests": ("Material requests (header).", [
        ("Title", "t", "Request number"), ("Lab", "t", ""), ("Kind", "t", "MATERIAL"),
        ("Status", "t", "SUBMITTED / APPROVED / RESERVED / PART ISSUED / ISSUED / COMPLETED / REJECTED / CANCELLED"),
        ("RaisedByEmail", "t", ""), ("RaisedByName", "t", ""), ("DateRaised", "d", ""), ("Machine", "t", ""),
        ("ProjectCode", "t", ""), ("HarnessPartNo", "t", ""), ("BuildStage", "t", ""), ("BusinessUnit", "t", ""),
        ("CostCentre", "t", ""), ("BUContact", "t", ""), ("DCContact", "t", ""), ("NoOfCircuits", "n", ""),
        ("RequiredBy", "d", ""), ("Scope", "m", ""), ("History", "m", "Kept by the app"), ("LastUpdated", "d", ""),
        ("LastUpdatedBy", "t", "")]),
    "LabRequestLines": ("Material request lines.", [
        ("Title", "t", "Request number - line"), ("RequestNo", "t", ""), ("Lab", "t", ""), ("Sr", "n", ""),
        ("PartNo", "t", ""), ("Description", "t", ""), ("QtyRequested", "n", ""), ("QtyReserved", "n", ""),
        ("QtyReleased", "n", ""), ("UOM", "t", ""), ("LineStatus", "t", ""), ("UnitCost", "n", "")]),
    "LabLoans": ("Equipment issued and returned.", [
        ("Title", "t", "Loan number"), ("Lab", "t", ""), ("AssetNo", "t", ""), ("AssetName", "t", ""),
        ("IssuedToEmail", "t", ""), ("IssuedToName", "t", ""), ("IssuedByName", "t", ""), ("IssuedOn", "d", ""),
        ("DueBack", "d", ""), ("ReturnedOn", "d", ""), ("Purpose", "t", ""), ("ConditionOut", "t", ""),
        ("ConditionIn", "t", ""), ("LoanState", "t", "OUT / RETURNED")]),
    "LabPrintJobs": ("3D print requests and their progress.", [
        ("Title", "t", "Job number"), ("Lab", "t", ""), ("JobName", "t", ""), ("RequestedByEmail", "t", ""),
        ("RequestedByName", "t", ""), ("Printer", "t", ""), ("Material", "t", "Material part number"),
        ("Quantity", "n", ""), ("NeededBy", "d", ""), ("JobStatus", "t", "QUEUED / PRINTING / DONE / COLLECTED / CANCELLED"),
        ("Progress", "n", "0-100"), ("MaterialUsed", "n", "In the material's unit"), ("FileLink", "t", "Link to the model file"),
        ("Notes", "m", ""), ("DateRaised", "d", ""), ("LastUpdatedBy", "t", "")]),
    "LabPurchasing": ("Everything to buy: shortfalls, new parts, PR / PO tracking.", [
        ("Title", "t", "Purchase line number"), ("Lab", "t", ""), ("Kind", "t", "MATERIAL / SERVICE / NEW PART"),
        ("Summary", "t", ""), ("PartNo", "t", ""), ("Qty", "n", ""), ("RequestNo", "t", ""),
        ("Stage", "t", "REQUIRED / PR RAISED / APPROVED / PO RAISED / DELIVERED / RECEIVED / REJECTED"),
        ("PRNumber", "t", ""), ("PONumber", "t", ""), ("Vendor", "t", ""), ("Amount", "n", "₹"),
        ("RaisedByName", "t", ""), ("DateRaised", "d", ""), ("ExpectedDate", "d", ""), ("Notes", "m", "")]),
    "LabSettings": ("Per-lab settings (low-stock %, cost rates).", [
        ("Title", "t", "Setting key"), ("Lab", "t", ""), ("SettingValue", "t", ""), ("Notes", "t", "")]),
    "LabInvoices": ("EDS job cards / invoices.", [
        ("Title", "t", "Invoice number"), ("Lab", "t", ""), ("RequestNo", "t", ""), ("InvoiceDate", "d", ""),
        ("ToName", "t", ""), ("BusinessUnit", "t", ""), ("HarnessPartNo", "t", ""), ("JobDescription", "m", ""),
        ("NoOfCircuits", "n", ""), ("MaterialCost", "n", ""), ("AssemblyCost", "n", ""), ("TransportCost", "n", ""),
        ("TotalCost", "n", ""), ("InvStatus", "t", "DRAFT / ISSUED"), ("LinesJson", "m", "Kept by the app"),
        ("CreatedBy", "t", "")]),
}

ORDER = list(LISTS)


def cols(name):
    return [c for c, _, _ in LISTS[name][1]]


def types(name):
    return {c: t for c, t, _ in LISTS[name][1]}


LABS = [
    # code, short name, full name, blurb, icon, modules, order
    ("EDS", "EDS Lab", "Electrical Distribution System",
     "Harness components, wires, connectors and tools. Check a BOM, request material, track release.",
     "cable", "STOCK,REQUESTS,PURCHASING,COSTING,LEDGER", 1),
    ("EC", "E&C Lab", "Electronics & Control",
     "Analysers, CAN tools, test instruments and software licences. Issue, return and calibration.",
     "cpu", "STOCK,REQUESTS,EQUIPMENT,LICENCES,PURCHASING,LEDGER", 2),
    ("3DP", "3D Printing Lab", "Additive Manufacturing",
     "Filament, resin and printer spares. Request a print, track material and orders.",
     "printer", "STOCK,PRINT,EQUIPMENT,PURCHASING,LEDGER", 3),
]

STATUS_REQ = ["SUBMITTED", "APPROVED", "RESERVED", "PART ISSUED", "ISSUED", "COMPLETED", "REJECTED", "CANCELLED"]
STAGES = ["REQUIRED", "PR RAISED", "APPROVED", "PO RAISED", "DELIVERED", "RECEIVED", "REJECTED"]
ROLES = ["Member", "Lab Admin", "Lab Lead", "Manager"]
