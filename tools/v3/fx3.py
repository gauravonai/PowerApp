"""v3 App.Formulas (theme, images, status pills, navigation table) and App.OnStart (identity, roles, caches).

Rules kept from v2: named formulas never use variables; statuses are stored UPPERCASE and shown via nfPill;
every write is wrapped by guard() so a failed save is never silent.
"""
import base64
import os
import re
import urllib.parse

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
ICONS = os.path.join(ROOT, "tools", "mock", "v3", "icons")
IMG = os.path.join(ROOT, "tools", "mock", "v3", "img")

APP_NAME = "Lab Inventory"
ORG = "JCB Design Centre, Pune"
APP_VERSION = "3.0 · 02-Dec-2026"

# Night Site palette (look C): graphite surfaces, JCB yellow accents, light inputs with dark text (v2 rule)
NIGHT = {
    "cBg": (15, 16, 18, 1), "cTop": (15, 16, 18, 0.94), "cRail": (20, 21, 24, 0.97), "cPanel": (24, 25, 28, 0.96),
    "cPanel2": (31, 32, 36, 1), "cSunk": (12, 13, 15, 0.70), "cLine": (255, 255, 255, 0.08),
    "cLine2": (255, 255, 255, 0.16), "cInk": (243, 243, 243, 1), "cInk2": (194, 197, 204, 1),
    "cInk3": (138, 143, 152, 1), "cJcb": (252, 176, 38, 1), "cOrange": (243, 156, 18, 1),
    "cOnJcb": (17, 18, 20, 1), "cJcbWash": (252, 176, 38, 0.14), "cRowHover": (252, 176, 38, 0.07),
    "cClear": (0, 0, 0, 0), "cOk": (60, 196, 124, 1), "cWarn": (240, 163, 58, 1), "cStop": (255, 107, 107, 1),
    "cSteel": (122, 167, 255, 1), "cInput": (244, 244, 242, 1), "cInputHover": (255, 246, 224, 1),
    "cInputInk": (21, 23, 28, 1), "cInputLine": (201, 205, 212, 1), "cScrim": (0, 0, 0, 0.55),
    "cOkWash": (60, 196, 124, 0.13), "cStopWash": (255, 107, 107, 0.12), "cWarnWash": (240, 163, 58, 0.14),
    "cSteelWash": (122, 167, 255, 0.13), "cGreyWash": (255, 255, 255, 0.07),
    # surfaces that can differ from the main area (top bar, left rail, cards): same as above in Night Site
    "cHead": (255, 255, 255, 0.03), "cBtn2": (255, 255, 255, 0.08), "cJcbText": (252, 176, 38, 1),
    "cFrame": (255, 255, 255, 0.08), "cStrip": (0, 0, 0, 0),
    "cTopBg": (15, 16, 18, 0.94), "cTopInk": (243, 243, 243, 1), "cTopInk3": (138, 143, 152, 1),
    "cTopEdge": (255, 255, 255, 0.08), "cTopBtn": (255, 255, 255, 0.08), "cTopBtnInk": (243, 243, 243, 1),
    "cTopBtnLine": (255, 255, 255, 0.16),
    "cRailBg": (20, 21, 24, 0.97), "cRailInk": (243, 243, 243, 1), "cRailInk2": (194, 197, 204, 1),
    "cRailInk3": (138, 143, 152, 1), "cRailPanel": (31, 32, 36, 1), "cRailLine": (255, 255, 255, 0.08),
    "cRailEdge": (255, 255, 255, 0.08), "cNavOn": (252, 176, 38, 1), "cNavOnInk": (17, 18, 20, 1),
    "cNavHover": (252, 176, 38, 0.14), "cNavOnChip": (17, 18, 20, 1), "cNavOnChipInk": (252, 176, 38, 1),
}

# White work area, black chrome, amber accents (Dec 2026 request: "only black and amber border and white main area")
_BLACK = (17, 18, 20, 1)
LIGHT = dict(NIGHT, **{
    "cBg": (255, 255, 255, 1), "cTop": _BLACK, "cRail": _BLACK, "cPanel": (255, 255, 255, 1), "cPanel2": (250, 250, 248, 1),
    "cSunk": (243, 243, 241, 1), "cLine": (17, 18, 20, 0.09), "cLine2": (17, 18, 20, 0.20), "cInk": (20, 21, 24, 1),
    "cInk2": (66, 70, 78, 1), "cInk3": (112, 117, 126, 1), "cJcbWash": (252, 176, 38, 0.18),
    "cRowHover": (252, 176, 38, 0.09), "cOk": (21, 128, 61, 1), "cWarn": (178, 98, 0, 1), "cStop": (200, 38, 38, 1),
    "cSteel": (37, 99, 235, 1), "cInput": (255, 255, 255, 1), "cInputHover": (255, 249, 235, 1),
    "cInputLine": (186, 190, 198, 1), "cScrim": (17, 18, 20, 0.40), "cOkWash": (21, 128, 61, 0.10),
    "cStopWash": (200, 38, 38, 0.09), "cWarnWash": (240, 163, 58, 0.16), "cSteelWash": (37, 99, 235, 0.09),
    "cGreyWash": (17, 18, 20, 0.06), "cHead": (17, 18, 20, 0.035), "cBtn2": (255, 255, 255, 1),
    "cJcbText": (150, 92, 0, 1), "cFrame": (17, 18, 20, 0.10),
    "cTopBg": _BLACK, "cTopEdge": (255, 255, 255, 0.10), "cTopBtn": (31, 32, 36, 1), "cRailBg": _BLACK,
    "cRailEdge": (255, 255, 255, 0.10),
})
_AMBER = (252, 176, 38, 1)
THEMES = {
    "night": {"palette": NIGHT, "canvas": "wm-c-canvas.jpg", "ghost": "ghost-tile.png", "nav_on_icon": "Dark",
              "edge_top": 1, "edge_rail": 1, "frame": 1, "radius": 12, "strip": 0, "label": "Night Site"},
    # A: black top bar + black rail, thick amber edges where the black meets the white page, grey-framed white cards
    "a": {"palette": dict(LIGHT, cTopEdge=_AMBER, cRailEdge=_AMBER), "canvas": None, "ghost": "ghost-light.png",
          "nav_on_icon": "Dark", "edge_top": 3, "edge_rail": 3, "frame": 1, "radius": 10, "strip": 0,
          "label": "A · Black Frame"},
    # B: black chrome, light grey page, every card / tile / KPI outlined in amber
    "b": {"palette": dict(LIGHT, cBg=(245, 245, 243, 1), cFrame=_AMBER, cHead=(252, 176, 38, 0.07)), "canvas": None,
          "ghost": "ghost-light.png", "nav_on_icon": "Dark", "edge_top": 1, "edge_rail": 1, "frame": 2, "radius": 10,
          "strip": 0, "label": "B · Amber Outline"},
    # C: black top bar only, white rail (active = black pill, amber text), cards with an amber top strip, faint backhoe
    "c": {"palette": dict(LIGHT, cTopEdge=_AMBER, cRailBg=(255, 255, 255, 0.97), cRailInk=(20, 21, 24, 1),
                          cRailInk2=(66, 70, 78, 1), cRailInk3=(112, 117, 126, 1), cRailPanel=(250, 250, 248, 1),
                          cRailLine=(17, 18, 20, 0.10), cRailEdge=(17, 18, 20, 0.10), cNavOn=_BLACK, cNavOnInk=_AMBER,
                          cNavHover=(252, 176, 38, 0.18), cNavOnChip=_AMBER, cNavOnChipInk=_BLACK, cStrip=_AMBER),
          "canvas": "wm-light-soft.jpg", "ghost": "ghost-light.png", "nav_on_icon": "", "edge_top": 3, "edge_rail": 1,
          "frame": 1, "radius": 6, "strip": 3, "label": "C · Black Bar, White Rail"},
}
THEME = os.environ.get("LI_THEME", "b")      # user chose B (02-Dec-2026); "night" = the earlier dark look
OPT = THEMES[THEME]
PALETTE = OPT["palette"]

PILL = [  # code, colour, wash, display
    ("IN STOCK", "cOk", "In Stock"), ("LOW STOCK", "cWarn", "Low Stock"), ("OUT OF STOCK", "cStop", "Out of Stock"),
    ("AVAILABLE", "cOk", "Available"), ("SHORTAGE", "cWarn", "Shortage"), ("NEW PART", "cSteel", "New Part"),
    ("SUBMITTED", "cSteel", "Submitted"), ("APPROVED", "cJcbText", "Approved"), ("RESERVED", "cJcbText", "Reserved"),
    ("PART ISSUED", "cWarn", "Part Issued"), ("ISSUED", "cOk", "Issued"), ("COMPLETED", "cInk2", "Completed"),
    ("REJECTED", "cStop", "Rejected"), ("CANCELLED", "cInk3", "Cancelled"), ("REQUIRED", "cStop", "Required"),
    ("PR RAISED", "cSteel", "PR Raised"), ("PO RAISED", "cJcbText", "PO Raised"), ("DELIVERED", "cOk", "Delivered"),
    ("RECEIVED", "cInk2", "Received"), ("RECEIPT", "cOk", "Receipt"), ("RETURN", "cOk", "Return"),
    ("ADJUST+", "cSteel", "Adjust +"), ("ADJUST-", "cWarn", "Adjust −"), ("SCRAP", "cStop", "Scrap"),
    ("OVERDUE", "cStop", "Overdue"), ("CAL DUE", "cWarn", "Calibration Due"), ("REPAIR", "cWarn", "In Repair"),
    ("QUEUED", "cInk2", "Queued"), ("PRINTING", "cSteel", "Printing"), ("DONE", "cOk", "Done · Collect"),
    ("COLLECTED", "cInk3", "Collected"), ("EXPIRED", "cStop", "Expired"), ("EXPIRING", "cWarn", "Expiring Soon"),
    ("ACTIVE", "cOk", "Active"), ("DRAFT", "cInk2", "Draft"), ("OUT", "cSteel", "Out"),
    ("LAB LEAD", "cJcbText", "Lab Lead"), ("LAB ADMIN", "cJcbText", "Lab Admin"), ("MANAGER", "cSteel", "Manager"),
    ("MEMBER", "cInk2", "Member"), ("OK", "cOk", "OK"), ("CHECK", "cWarn", "Check"), ("MISSING", "cStop", "Missing"),
    ("MATERIAL", "cInk2", "Material"), ("SERVICE", "cInk2", "Service"),
]
WASH = {"cJcbText": "cJcbWash", "cOk": "cOkWash", "cWarn": "cWarnWash", "cStop": "cStopWash", "cSteel": "cSteelWash", "cJcb": "cJcbWash",
        "cInk2": "cGreyWash", "cInk3": "cGreyWash"}

# navigation: module (must be in Labs.Modules, CORE = always), key, label, icon, admin-only
NAV = [
    ("CORE", "home", "Overview", "layout-dashboard", False),
    ("STOCK", "stock", "Stock", "package", False),
    ("REQUESTS", "req", "Requests", "clipboard-list", False),
    ("EQUIPMENT", "equip", "Equipment", "arrow-left-right", False),
    ("LICENCES", "lic", "Software Licences", "shield-check", False),
    ("PRINT", "print", "Print Jobs", "printer", False),
    ("PURCHASING", "purch", "Purchasing", "shopping-cart", False),
    ("COSTING", "cost", "Job Costing", "receipt", True),
    ("LEDGER", "ledger", "Stock Transactions", "history", True),
]
NAV_SCREEN = {"home": "scrHome", "stock": "scrStock", "req": "scrRequests", "equip": "scrEquip", "lic": "scrLic",
              "print": "scrPrint", "purch": "scrPurch", "cost": "scrCost", "ledger": "scrLedger", "team": "scrTeam",
              "set": "scrSettings", "check": "scrCheck"}
ADMIN_NAV = [("team", "Team & Roles", "users"), ("set", "Lab Settings", "settings"), ("check", "System Check", "circle-check")]


def rgba(c):
    return "RGBA(%d, %d, %d, %s)" % (c[0], c[1], c[2], ("%g" % c[3]))


def svg_icon(name, color="#FCB026", sw=1.8):
    s = open(os.path.join(ICONS, name + ".svg")).read()
    s = re.sub(r"<!--.*?-->", "", s, flags=re.S)
    s = re.sub(r'class="[^"]*"', "", s)
    s = s.replace('stroke="currentColor"', 'stroke="%s"' % color).replace('stroke-width="2"', 'stroke-width="%s"' % sw)
    s = re.sub(r"\s+", " ", s).replace("> <", "><").strip()
    return "data:image/svg+xml;utf8," + urllib.parse.quote(s, safe=" =/:;,.-'()")


def svg_uri(svg):
    return "data:image/svg+xml;utf8," + urllib.parse.quote(re.sub(r"\s+", " ", svg).strip(), safe=" =/:;,.-'()")


def jpg_uri(name):
    return "data:image/jpeg;base64," + base64.b64encode(open(os.path.join(IMG, name), "rb").read()).decode()


LOGO = ("<svg xmlns='http://www.w3.org/2000/svg' width='112' height='60' viewBox='0 0 112 60'>"
        "<rect x='1.5' y='1.5' width='109' height='57' rx='8' fill='#111214' stroke='#FFFFFF' stroke-width='3'/>"
        "<rect x='12' y='13' width='14' height='14' fill='#FCB026'/>"
        "<text x='68' y='45' text-anchor='middle' font-family='Arial Narrow, Arial, sans-serif' font-weight='700' "
        "font-size='36' fill='#FFFFFF'>JCB</text></svg>")

FQ = lambda s: '"' + s.replace('"', '""') + '"'   # Python text -> Power Fx text literal


def formulas():
    out = ["// ---------- Night Site theme (JCB black, yellow, white) ----------"]
    out += ["%s = %s;" % (k, rgba(v)) for k, v in PALETTE.items()]
    out += ['fUI = "Lato, \'Segoe UI\', sans-serif";', 'fHead = "\'Lato Black\', Lato, \'Segoe UI\', sans-serif";',
            'fMono = "Consolas, \'Courier New\', monospace";',
            "", "// ---------- Images (backhoe watermark from the lab photo, JCB badge, icons) ----------",
            "imgWelcome = %s;" % FQ(jpg_uri("wm-c-welcome.jpg")),
            "imgCanvas = %s;" % FQ(jpg_uri(OPT["canvas"] or "wm-c-canvas.jpg")),
            "imgLogo = %s;" % FQ(svg_uri(LOGO)),
            "imgGhost = %s;" % FQ("data:image/png;base64," + base64.b64encode(open(os.path.join(IMG, OPT["ghost"]), "rb").read()).decode()),
            "imgAvatar = %s;" % FQ(svg_uri("<svg xmlns='http://www.w3.org/2000/svg' width='80' height='80'><circle cx='40' cy='40' r='40' fill='#FCB026'/></svg>")),
            "imgDot = %s;" % FQ(svg_uri("<svg xmlns='http://www.w3.org/2000/svg' width='20' height='20'><circle cx='10' cy='10' r='6' fill='#3CC47C'/></svg>"))]
    icons = sorted({i for _, _, _, i, _ in NAV} | {i for _, _, i in ADMIN_NAV} |
                   {"cable", "cpu", "printer", "box", "wrench", "layers", "arrow-right", "plus", "search", "x",
                    "file-spreadsheet", "upload", "bell", "log-out", "user", "calendar", "truck", "triangle-alert",
                    "clock", "chevron-right", "lock", "sparkles", "list-checks", "filter"})
    for i in icons:
        key = "ico" + "".join(p.title() for p in i.split("-"))
        out.append("%s = %s;" % (key, FQ(svg_icon(i))))
        out.append("%sInk = %s;" % (key, FQ(svg_icon(i, "#C2C5CC"))))
        out.append("%sDark = %s;" % (key, FQ(svg_icon(i, "#111214"))))
    out.append("")
    out.append("// ---------- Status pills: stored UPPERCASE, shown in Title Case ----------")
    out.append("nfPill = Table(\n    " + ",\n    ".join('{K: "%s", C: %s, W: %s, D: "%s"}' % (k, c, WASH.get(c, "cGreyWash"), d)
                                              for k, c, d in PILL) + ");")
    rows = []
    for i, (mod, key, label, ico, adm) in enumerate(NAV):
        k = "ico" + "".join(p.title() for p in ico.split("-"))
        rows.append('{Seq: %d, Module: "%s", Key: "%s", Label: "%s", Ico: %s, IcoOn: %s%s, Admin: %s}'
                    % (i, mod, key, label, k, k, OPT["nav_on_icon"], "true" if adm else "false"))
    out.append("nfNav = Table(\n    " + ",\n    ".join(rows) + ");")
    rows = []
    for i, (key, label, ico) in enumerate(ADMIN_NAV):
        k = "ico" + "".join(p.title() for p in ico.split("-"))
        rows.append('{Seq: %d, Key: "%s", Label: "%s", Ico: %s, IcoOn: %s%s}' % (i, key, label, k, k, OPT["nav_on_icon"]))
    out.append("nfNavAdmin = Table(\n    " + ",\n    ".join(rows) + ");")
    out.append("nfLabIcon = Table(" + ", ".join('{K: "%s", I: ico%s, D: ico%sDark}' % (k, k.title(), k.title())
                                                for k in ("cable", "cpu", "printer", "box", "wrench", "layers")) + ");")
    out.append('nfRoles = ["Member", "Lab Admin", "Lab Lead", "Manager"];')
    out.append('nfStages = ["REQUIRED", "PR RAISED", "APPROVED", "PO RAISED", "DELIVERED", "RECEIVED", "REJECTED"];')
    out.append('nfMoveTypes = ["RECEIPT", "RETURN", "ADJUST+", "ADJUST-", "SCRAP"];')
    out.append('nfAppVersion = "%s";' % APP_VERSION)
    return "\n".join(out)


# Identity and roles. Runs in App.OnStart and again from Welcome > Continue (Studio "play" may skip OnStart).
INIT = (
    'Set(gMe, Lower(Trim(User().Email))); Set(gMeName, Coalesce(User().FullName, gMe)); '
    'Set(gMeInit, Upper(Left(gMeName, 1) & Left(Last(Split(Trim(gMeName), " ")).Value, 1))); '
    'ClearCollect(colMyRoles, Filter(LabMembers, Title = gMe)); '
    'ClearCollect(colLabs, Sort(Filter(Labs, Active <> "No"), SortOrder)); '
    'ClearCollect(colAllItems, ShowColumns(LabItems, Lab, Kind, OnHand, ReorderLevel, Active, LoanStatus, DueBack)); '
    'ClearCollect(colMyReq, Filter(LabRequests, RaisedByEmail = gMe)); '
    'ClearCollect(colMyJobs, Filter(LabPrintJobs, RequestedByEmail = gMe)); '
    'Set(gLastSync, Now())'
)

STATE = (
    'Set(gLab, ""); Set(gLabRec, LookUp(colLabs, false)); Set(gRole, "Member"); Set(gIsAdmin, false); Set(gIsLead, false); '
    'Set(gIsMgr, false); Set(gBusy, false); Set(gPanel, ""); Set(gReqNo, ""); Set(gBomText, ""); Set(gBomInfo, ""); '
    'Set(gEditId, 0); Set(gSel, LookUp(colItems, false)); Set(gQ, ""); Set(gChip, "open"); Set(gStep, 1); '
    'Set(gInvNo, ""); Set(gPrintBack, ""); Set(gToast, ""); '
    'ClearCollect(colItems, AddColumns(Filter(LabItems, false), PN, "")); '
    'ClearCollect(colBom, {Sr: 0, PartNo: "", PN: "", Qty: 0, Description: "", UOM: "", Location: "", OnHand: 0, '
    'Reserved: 0, Avail: 0, UnitCost: 0, Short: 0, Status: "", Found: false, ItemId: 0}); Clear(colBom); '
    'ClearCollect(colInvLines, {Sr: 0, PartNo: "", Description: "", Qty: 0, UnitCost: 0}); Clear(colInvLines); '
    'ClearCollect(colPeople, {Name: "", Mail: "", Job: ""}); Clear(colPeople)'
)


def onstart():
    return "// identity from the Microsoft sign-in; no passwords\n" + INIT.replace("; ", ";\n") + ";\n" + STATE.replace("; ", ";\n")


STARTSCREEN = "scrWelcome"


def role_expr(lab):
    """Highest role the signed-in person holds in a lab (rows for that lab or ALL); not listed = Member."""
    return ('With({rs: Filter(colMyRoles, (Lab = %s || Lab = "ALL") && Active <> "No")}, '
            'If(CountRows(Filter(rs, Role = "Lab Lead")) > 0, "Lab Lead", CountRows(Filter(rs, Role = "Lab Admin")) > 0, '
            '"Lab Admin", CountRows(Filter(rs, Role = "Manager")) > 0, "Manager", "Member"))' % (lab, ))


def enter_lab(lab_rec):
    """Open a lab: remember it, work out the role, cache its items (one delegable query)."""
    return ('Set(gLab, %(r)s.Title); Set(gLabRec, %(r)s); Set(gRole, %(role)s); '
            'Set(gIsLead, gRole = "Lab Lead"); Set(gIsAdmin, gRole in ["Lab Admin", "Lab Lead"]); Set(gIsMgr, gRole = "Manager"); '
            'Set(gPanel, ""); Set(gQ, ""); %(load)s; Navigate(scrHome, ScreenTransition.Fade)'
            % {"r": lab_rec, "role": role_expr(lab_rec + ".Title"), "load": LOAD_ITEMS})


LOAD_ITEMS = ('ClearCollect(colItems, AddColumns(Filter(LabItems, Lab = gLab), PN, Upper(Trim(Title)))); '
              'Set(gLowPct, Coalesce(IfError(Value(LookUp(LabSettings, Lab = gLab && Title = "LowStockPct_Default").SettingValue), 20), 20)); '
              'Set(gLastSync, Now())')


# Every global the formulas use, with an initial value of the right type (the test engine declares them up front;
# Power Apps infers them from the Set/ClearCollect calls).
GLOBALS = [
    ("gMe", '""'), ("gMeName", '""'), ("gMeInit", '""'), ("gLab", '""'), ("gLabRec", "LookUp(Labs, false)"), ("gRole", '"Member"'),
    ("gIsAdmin", "false"), ("gIsLead", "false"), ("gIsMgr", "false"), ("gBusy", "false"), ("gPanel", '""'), ("gReqNo", '""'),
    ("gBomText", '""'), ("gBomInfo", '""'), ("gEditId", "0"), ("gQ", '""'), ("gChip", '""'), ("gStep", "1"), ("gInvNo", '""'),
    ("gInvReq", '""'), ("gPrintBack", '""'), ("gToast", '""'), ("gLastSync", "Now()"), ("gPrinting", "false"), ("gFltAct", "false"),
    ("gMods", '""'), ("gLowPct", "20"), ("gReq", "LookUp(LabRequests, false)"), ("gJob", "LookUp(LabPrintJobs, false)"), ("gPur", "LookUp(LabPurchasing, false)"),
    ("gPick", '{Name: "", Mail: ""}'),
    ("gInvHdr", '{RequestNo: "", ToName: "", BusinessUnit: "", HarnessPartNo: "", JobDescription: "", NoOfCircuits: 0}'),
    ("colItems", 'AddColumns(Filter(LabItems, false), PN, "")'), ("gSel", 'LookUp(AddColumns(Filter(LabItems, false), PN, ""), false)'),
    ("colMyRoles", "Filter(LabMembers, false)"), ("colLabs", "Filter(Labs, false)"),
    ("colAllItems", "ShowColumns(Filter(LabItems, false), Lab, Kind, OnHand, ReorderLevel, Active, LoanStatus, DueBack)"),
    ("colMyReq", "Filter(LabRequests, false)"), ("colMyJobs", "Filter(LabPrintJobs, false)"), ("colReq", "Filter(LabRequests, false)"),
    ("colLines", "Filter(LabRequestLines, false)"), ("colSet", "Filter(LabSettings, false)"),
    ("colBom", 'Filter(Table({Sr: 0, PartNo: "", PN: "", Qty: 0, Description: "", UOM: "", Location: "", OnHand: 0, Reserved: 0, Avail: 0, '
               'UnitCost: 0, Short: 0, Status: "", Found: false, ItemId: 0}), false)'),
    ("colInvLines", 'Filter(Table({Sr: 0, PartNo: "", Description: "", Qty: 0, UnitCost: 0}), false)'),
    ("colPeople", 'Filter(Table({Name: "", Mail: "", Job: ""}), false)'),
]
