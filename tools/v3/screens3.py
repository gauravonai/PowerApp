"""v3 screens (Night Site look). Each screen = one root container, so it can also be pasted as one block.

Data rules (SharePoint delegation): every list query filters on Lab / Title / RequestNo with "=" (delegated);
a lab's items are cached in colItems when the lab is opened (one query, <= 2000 rows per lab) and re-read after
every stock change; request numbers come from the highest Title of the lab (text sort, delegated).
"""
from pa import Ctl, box, lbl, rect, btn, inp, dd, date, gallery, img, q, tc, MONO, UI, TIMER
from ui3 import (H, pill, tag, sec, head, card, kpis, Col, table, field, chips, drawer, money, money2, money_short,
                 num, fdate, noon, SCREENS, W)
from fx3 import OPT
from fx3 import (INIT, STATE, LOAD_ITEMS, enter_lab, role_expr, APP_NAME, ORG, NAV_SCREEN)

ADMIN, LEAD, MGR = "gIsAdmin", "gIsLead", "gIsMgr"
MODS = "gLabRec.Modules"


def prepend(first, table_expr):
    """A one-column (Value) table with an extra first option ("All categories", "Choose ...")."""
    return ('With({T: %s}, ForAll(Sequence(CountRows(T) + 1) As I, If(I.Value = 1, {Value: %s}, {Value: Index(T, I.Value - 1).Value})))'
            % (table_expr, first))


def has(mod):
    return '("%s" in %s)' % (mod, MODS)


LOAD_REQ = 'ClearCollect(colReq, Filter(LabRequests, Lab = gLab))'
REFRESH = ('Refresh(LabItems); Refresh(LabRequests); Refresh(LabRequestLines); Refresh(LabPurchasing); '
           + LOAD_ITEMS + '; ' + LOAD_REQ)
OPEN_REQ = '!(Status in ["COMPLETED", "REJECTED", "CANCELLED"])'
LOW = ('(Kind in ["Part", "Material"] && Active <> "No" && Coalesce(ReorderLevel, 0) > 0 && OnHand > 0 && '
       'OnHand <= ReorderLevel * gLowPct / 100)')
OUT = '(Kind in ["Part", "Material"] && Active <> "No" && OnHand <= 0)'
AVAIL = "(OnHand - Coalesce(Reserved, 0))"


def nav_to(key_expr):
    return "Switch(%s, %s)" % (key_expr, ", ".join('"%s", Navigate(%s, ScreenTransition.None)' % (k, s)
                                                 for k, s in NAV_SCREEN.items()))


def next_no(lst, code):
    """Next number of a lab: highest Title of that lab (text sort is delegated; numbers are zero-padded)."""
    return ('With({last: First(Sort(Filter(%s, Lab = gLab), Title, SortOrder.Descending))}, '
            'gLab & "-%s-" & Text(Coalesce(IfError(Value(Right(last.Title, 5)), 0), 0) + 1, "00000"))' % (lst, code))


MOVE_ID = '"MV-" & Text(Now(), "yymmddhhmmss") & "-" & Left(Text(GUID()), 4)'


def move(part, mtype, qty, ref, reason, cost="0"):
    return ('Collect(LabMoves, {Title: %s, Lab: gLab, PartNo: %s, MoveType: %s, Qty: %s, Reference: %s, '
            'UnitCost: %s, ByEmail: gMe, ByName: gMeName, Reason: %s, MoveDate: Now()})'
            % (MOVE_ID, part, mtype, qty, ref, cost, reason))


def hist(req, action):
    """Append one {t, by, a} event to a request's History (JSON array), never overwrite."""
    return ('With({h: Trim(Coalesce(LookUp(LabRequests, Title = %s).History, "")), e: JSON({t: Text(Now(), '
            '"yyyy-mm-dd hh:mm"), by: gMeName, a: %s}, JSONFormat.Compact)}, If(Left(h, 1) <> "[" || Right(h, 1) <> "]" '
            '|| h = "[]", "[" & e & "]", Left(h, Len(h) - 1) & "," & e & "]"))' % (req, action))


# ============================================================================================== shell
def topbar(K):
    on_lab = "!IsBlank(gLab)"
    return [
        rect("tpBg" + K, 0, 0, 1366, 60, "cTopBg"),
        rect("tpLn" + K, 0, 60 - OPT["edge_top"], 1366, OPT["edge_top"], "cTopEdge"),
        img("tpLogo" + K, 24, 15, 56, 30, "imgLogo"),
        lbl("tpApp" + K, q(APP_NAME), 92, 9, 300, 24, size=14, bold=True, color="cTopInk"),
        lbl("tpOrg" + K, q(ORG), 92, 31, 300, 18, size=10, color="cTopInk3"),
        btn("tpLabs" + K, '"All Labs"', 996, 14, 112, 32, 'Set(gLab, ""); Navigate(scrLabs, ScreenTransition.Fade)',
            kind="secondary", size=10, visible=on_lab, extra={"Tooltip": q("Back to the lab picker"), "Fill": "cTopBtn",
                                                              "Color": "cTopBtnInk", "BorderColor": "cTopBtnLine"}),
        img("tpAv" + K, 1124, 13, 34, 34, "imgAvatar"),
        lbl("tpAvT" + K, "gMeInit", 1124, 13, 34, 34, size=11, bold=True, color="cOnJcb", align="Center"),
        lbl("tpNm" + K, "gMeName", 1168, 10, 186, 20, size=11, bold=True, color="cTopInk"),
        lbl("tpRl" + K, 'If(IsBlank(gLab), "Signed in with Microsoft", gRole & " · " & gLabRec.LabName)', 1168, 30, 186, 18,
            size=9, color="cTopInk3"),
    ]


def rail(K, key):
    act = 'ThisItem.Key = "%s"' % key
    cnt = ('Switch(ThisItem.Key, "req", If(gIsAdmin, CountRows(Filter(colReq, Status = "SUBMITTED")), '
           'CountRows(Filter(colReq, RaisedByEmail = gMe && %s))), "print", CountRows(Filter(LabPrintJobs, Lab = gLab && '
           'JobStatus = "QUEUED")), 0)' % OPEN_REQ)
    row = [
        btn("rnB" + K, "ThisItem.Label", 12, 4, 212, 36, nav_to("ThisItem.Key"), kind="ghost", size=11, align="Left",
            radius=8, extra={"PaddingLeft": 44, "Fill": "If(%s, cNavOn, cClear)" % act, "Color": "If(%s, cNavOnInk, cRailInk2)" % act,
                             "HoverFill": "If(%s, cNavOn, cNavHover)" % act, "HoverColor": "If(%s, cNavOnInk, cRailInk)" % act,
                             "PressedFill": "If(%s, cNavOn, cNavHover)" % act, "PressedColor": "If(%s, cNavOnInk, cRailInk)" % act,
                             "FontWeight": "If(%s, FontWeight.Bold, FontWeight.Semibold)" % act}),
        img("rnI" + K, 26, 13, 18, 18, "If(%s, ThisItem.IcoOn, ThisItem.Ico)" % act),
        btn("rnC" + K, cnt, 186, 13, 28, 18, nav_to("ThisItem.Key"), kind="ghost", size=9, radius=9,
            visible="%s > 0" % cnt, extra={"Fill": "If(%s, cNavOnChip, cJcb)" % act, "Color": "If(%s, cNavOnChipInk, cOnJcb)" % act,
                                          "PaddingLeft": 0, "PaddingRight": 0}),
    ]
    arow = [
        btn("raB" + K, "ThisItem.Label", 12, 4, 212, 36, nav_to("ThisItem.Key"), kind="ghost", size=11, align="Left",
            radius=8, extra={"PaddingLeft": 44, "Fill": "If(%s, cNavOn, cClear)" % act, "Color": "If(%s, cNavOnInk, cRailInk2)" % act,
                             "HoverFill": "If(%s, cNavOn, cNavHover)" % act, "HoverColor": "If(%s, cNavOnInk, cRailInk)" % act,
                             "PressedFill": "If(%s, cNavOn, cNavHover)" % act, "PressedColor": "If(%s, cNavOnInk, cRailInk)" % act,
                             "FontWeight": "If(%s, FontWeight.Bold, FontWeight.Semibold)" % act}),
        img("raI" + K, 26, 13, 18, 18, "If(%s, ThisItem.IcoOn, ThisItem.Ico)" % act),
    ]
    navitems = 'Filter(nfNav, (Module = "CORE" || Module in %s) && (!Admin || gIsAdmin || gIsMgr))' % MODS
    ay = "172 + CountRows(rn%sGal.AllItems) * 44 + 14" % K
    return [
        rect("rlBg" + K, 0, 60, 236, 708, "cRailBg"),
        rect("rlLn" + K, 236 - OPT["edge_rail"], 60, OPT["edge_rail"], 708, "cRailEdge"),
        box("rlLab" + K, 12, 76, 212, 62, [
            box("rlLabI" + K, 12, 14, 34, 34, [img("rlLabG" + K, 8, 8, 18, 18, 'LookUp(nfLabIcon, K = gLabRec.IconKey).D')],
                fill="cJcb", border="cJcb", radius=8),
            lbl("rlLabN" + K, "gLabRec.LabName", 56, 10, 150, 22, size=12, bold=True, color="cRailInk"),
            lbl("rlLabF" + K, "gLabRec.FullName", 56, 31, 154, 22, size=8, color="cRailInk3"),
        ], fill="cRailPanel", border="cRailLine", radius=10),
        lbl("rlW" + K, '"WORKSPACE"', 24, 150, 180, 18, size=9, bold=True, color="cRailInk3"),
        gallery("rn%sGal" % K, 0, 172, 236, "CountRows(%s) * 44" % navitems, navitems, 44, row,
                extra={"ShowScrollbar": "false"}),
        lbl("rlA" + K, '"LAB ADMIN"', 24, ay, 180, 18, size=9, bold=True, color="cRailInk3", visible="gIsAdmin || gIsMgr"),
        gallery("ra%sGal" % K, 0, "%s + 22" % ay, 236, "CountRows(nfNavAdmin) * 44", "nfNavAdmin", 44, arow,
                visible="gIsAdmin || gIsMgr", extra={"ShowScrollbar": "false"}),
    ]


def canvas(K):
    """Backhoe watermark behind the page (only in looks that have one; the white looks have a plain page)."""
    return [img("cv" + K, 0, 60, 1366, 708, "imgCanvas", extra={"ImagePosition": "ImagePosition.Fill"})] if OPT["canvas"] else []


def shell(K, scr, key, content, overlay=None, on_visible=None):
    body = box("body" + K, 236, 60, 1130, 708, content, fill="cClear", border="cClear", thick=0, auto=True,
               gap=16, pad=24, scroll=True)
    kids = canvas(K) + [body] + rail(K, key) + topbar(K) + (overlay or [])
    root = box("root" + K, 0, 0, 1366, 768, kids, fill="cBg", border="cBg", thick=0)
    SCREENS.append((scr, root, on_visible))
    return root


# ============================================================================================== welcome
def scr_welcome():
    K = "Wl"
    go = INIT + '; Navigate(scrLabs, ScreenTransition.Fade)'
    kids = [
        img("bg" + K, 0, 0, 1366, 768, "imgWelcome", extra={"ImagePosition": "ImagePosition.Fill"}),
        img("lg" + K, 623, 196, 120, 64, "imgLogo"),
        H("t" + K, q(APP_NAME), 283, 288, 800, 52, size=32, align="Center", color="cTopInk"),
        lbl("s" + K, q("JCB Design Centre · stock, requests and equipment for every lab"), 283, 342, 800, 24, size=12,
            color="RGBA(194, 197, 204, 1)", align="Center"),
        box("me" + K, 463, 398, 440, 92, [
            img("meA" + K, 18, 23, 46, 46, "imgAvatar"),
            lbl("meI" + K, "gMeInit", 18, 23, 46, 46, size=14, bold=True, color="cOnJcb", align="Center"),
            lbl("meN" + K, "gMeName", 80, 16, 340, 22, size=13, bold=True, color="cTopInk"),
            lbl("meE" + K, "gMe", 80, 38, 340, 18, size=10, color="cTopInk3"),
            img("meD" + K, 78, 60, 16, 16, "imgDot"),
            lbl("meS" + K, q("Signed in with your JCB Microsoft account"), 98, 58, 320, 20, size=10, bold=True, color="cOk"),
        ], fill="RGBA(24, 25, 28, 0.92)", border="RGBA(255, 255, 255, 0.10)", radius=12),
        btn("go" + K, '"Continue  →"', 463, 506, 440, 48, go, size=13, radius=8),
        lbl("v" + K, '"Version " & nfAppVersion & "  ·  JCB India, Pune"', 0, 728, 1366, 22, size=9, color="cTopInk3",
            align="Center"),
    ]
    root = box("root" + K, 0, 0, 1366, 768, kids, fill="cBg", border="cBg", thick=0)
    SCREENS.append(("scrWelcome", root, 'If(IsBlank(gMe), %s)' % INIT))


# ============================================================================================== lab picker
def scr_labs():
    K = "Lb"
    n = "CountRows(colLabs)"
    items = ('With({n: CountRows(colLabs)}, ForAll(Sequence(Max(6, RoundUp(n / 3, 0) * 3)) As I, '
             '{Slot: I.Value, Ghost: I.Value > n, L: If(n > 0, Index(colLabs, Min(I.Value, Max(1, n))))}))')
    L = "ThisItem.L"
    my_open = ('CountRows(Filter(colMyReq, Lab = %s.Title && %s)) + CountRows(Filter(colMyJobs, Lab = %s.Title && '
               'JobStatus in ["QUEUED", "PRINTING", "DONE"]))' % (L, OPEN_REQ, L))
    stats = [("CountRows(Filter(colAllItems, Lab = %s.Title && Active <> \"No\"))" % L, '"Items"', "cInk"),
             ('CountRows(Filter(colAllItems, Lab = %s.Title && %s))' % (L, OUT), '"Out of stock"',
              'If(CountRows(Filter(colAllItems, Lab = %s.Title && %s)) > 0, cStop, cInk)' % (L, OUT)),
             (my_open, '"My open requests"', "cInk")]
    real = "!ThisItem.Ghost"
    tile = [
        btn("tbg" + K, '""', 12, 0, "Parent.TemplateWidth - 24", 290, "false", kind="ghost", radius=OPT["radius"], visible=real,
            extra={"DisplayMode": "DisplayMode.Disabled", "DisabledFill": "cPanel", "DisabledBorderColor": "cFrame",
                   "Fill": "cPanel", "BorderColor": "cFrame", "BorderThickness": OPT["frame"]}),
        img("tgh" + K, 12, 0, "Parent.TemplateWidth - 24", 290, "imgGhost", visible="ThisItem.Ghost",
            extra={"ImagePosition": "ImagePosition.Fill", "BorderColor": "cLine2", "BorderThickness": 1,
                   "BorderStyle": "BorderStyle.Dashed"}),
        lbl("tgt" + K, '"+   Space for a future lab"', 12, 120, "Parent.TemplateWidth - 24", 40, size=11, bold=True,
            color="cInk3", align="Center", visible="ThisItem.Ghost"),
        box("tic" + K, 36, 24, 56, 56, [img("ticI" + K, 13, 13, 30, 30, 'LookUp(nfLabIcon, K = %s.IconKey).I' % L)],
            fill="cJcbWash", border="RGBA(252, 176, 38, 0.35)", radius=12, visible=real),
        pill("trl" + K, "Parent.TemplateWidth - 132", 26, 96, role_expr(L + ".Title"), visible=real),
        H("tnm" + K, L + ".LabName", 36, 92, "Parent.TemplateWidth - 72", 32, size=19, color="cInk"),
    ]
    tile[-1].props["Visible"] = real
    tile += [
        lbl("tfn" + K, L + ".FullName", 36, 124, "Parent.TemplateWidth - 72", 20, size=10, bold=True, color="cInk3", visible=real),
        lbl("tbl" + K, L + ".Blurb", 36, 150, "Parent.TemplateWidth - 72", 46, size=11, color="cInk2", wrap=True,
            valign="Top", visible=real),
        rect("tln" + K, 36, 214, "Parent.TemplateWidth - 72", 1, "cLine", visible=real),
    ]
    for i, (v, t, c) in enumerate(stats):
        x = "36 + %d * (Parent.TemplateWidth - 128) / 3" % i
        tile += [H("tv%d%s" % (i, K), v, x, 224, 110, 30, size=18, color=c),
                 lbl("tt%d%s" % (i, K), t, x, 254, 120, 18, size=9, bold=True, color="cInk3", visible=real)]
        tile[-2].props["Visible"] = real
    tile += [btn("tgo" + K, '""', 12, 0, "Parent.TemplateWidth - 24", 290, enter_lab(L), kind="overlay", radius=14,
                 visible=real, extra={"HoverFill": "RGBA(252, 176, 38, 0.05)", "Tooltip": '"Open " & %s.LabName' % L}),
             btn("tar" + K, '"→"', "Parent.TemplateWidth - 74", 226, 38, 38, enter_lab(L), size=14, radius=9,
                 visible=real, extra={"Tooltip": '"Open " & %s.LabName' % L})]
    hello = ('"Good " & If(Hour(Now()) < 12, "morning", Hour(Now()) < 17, "afternoon", "evening") & ", " & '
             'First(Split(gMeName, " ")).Value')
    kids = canvas(K) + [
            H("hi" + K, hello, 56, 80, 900, 40, size=24),
            lbl("hs" + K, q("Choose a lab to open its stock, requests and equipment."), 56, 120, 900, 22, size=12,
                color="cInk2", semibold=True),
            gallery("tl%sGal" % K, 44, 152, 1278, 612, items, 306, tile, extra={"WrapCount": 3}),
            lbl("emp" + K, q("No labs yet. Check that the Labs list is connected (System Check)."), 56, 300, 900, 30,
                size=13, bold=True, color="cInk2", visible="%s = 0" % n),
            btn("ck" + K, '"System Check"', 1190, 84, 132, 34, "Navigate(scrCheck, ScreenTransition.None)", kind="ghost", size=10,
                extra={"Tooltip": q("Is every list connected? Use this after setup.")}),
            ] + topbar(K)
    root = box("root" + K, 0, 0, 1366, 768, kids, fill="cBg", border="cBg", thick=0)
    SCREENS.append(("scrLabs", root, 'If(IsBlank(gMe), %s); Set(gLab, "")' % INIT))


# ============================================================================================== overview
def scr_home():
    K = "Hm"
    lab_items = "colItems"
    t1v = ('If(%s, CountRows(Filter(colReq, %s)), %s, CountRows(Filter(LabPrintJobs, Lab = gLab && JobStatus = "QUEUED")), '
           'CountRows(Filter(colItems, Active <> "No")))' % (has("REQUESTS"), OPEN_REQ, has("PRINT")))
    t1t = 'If(%s, "Open Requests", %s, "Jobs in Queue", "Items")' % (has("REQUESTS"), has("PRINT"))
    t1s = ('If(%s, CountRows(Filter(colReq, Status = "SUBMITTED")) & " waiting for approval", %s, "waiting for a printer", '
           '"in this lab")' % (has("REQUESTS"), has("PRINT")))
    t2v = ('If(%s, CountRows(Filter(colItems, Kind = "Equipment" && LoanStatus = "ISSUED")), %s, '
           'CountRows(Filter(colReq, Status = "RESERVED")), CountRows(Filter(LabPrintJobs, Lab = gLab && JobStatus = "PRINTING")))'
           % (has("EQUIPMENT"), has("REQUESTS")))
    t2t = 'If(%s, "Equipment Out", %s, "Ready to Issue", "Printing Now")' % (has("EQUIPMENT"), has("REQUESTS"))
    t2s = 'If(%s, "issued to people", %s, "reserved, not yet handed over", "on the printers")' % (has("EQUIPMENT"), has("REQUESTS"))
    t3v = ('If(%s, CountRows(Filter(colItems, Kind = "Equipment" && LoanStatus = "ISSUED" && DueBack < Today())) + '
           'CountRows(Filter(colItems, Kind = "Equipment" && !IsBlank(CalDue) && CalDue <= DateAdd(Today(), 30, TimeUnit.Days))), '
           'CountRows(Filter(colItems, %s)))' % (has("EQUIPMENT"), LOW))
    t3t = 'If(%s, "Overdue or Calibration Due", "Low Stock")' % has("EQUIPMENT")
    t3s = 'If(%s, "needs a reminder or booking", "at or below " & gLowPct & "%% of reorder level")' % has("EQUIPMENT")
    k = kpis("kp" + K, [
        ("icoClipboardList", "", t1v, t1s, None),
        ("icoCircleCheck", "", t2v, t2s, None),
        ("icoTriangleAlert", "", t3v, t3s, "If(%s > 0, cWarn, cInk)" % t3v),
        ("icoPackage", "Out of stock", 'CountRows(Filter(colItems, %s))' % OUT,
         '"parts and materials at zero"', 'If(CountRows(Filter(colItems, %s)) > 0, cStop, cInk)' % OUT)])
    # titles of the first three tiles depend on the lab's modules
    for i, t in enumerate((t1t, t2t, t3t)):
        next(c for c in k.children[i].children if c.name.endswith("T")).props["Text"] = t
    mine = 'RaisedByEmail = gMe'
    act_items = ('Sort(Filter(colReq, If(gIsAdmin || gIsMgr, Status in ["SUBMITTED", "APPROVED", "RESERVED", "PART ISSUED"], '
                 '%s && %s)), Title, SortOrder.Descending)' % (mine, OPEN_REQ))
    left = card("cdA" + K, 'If(gIsAdmin || gIsMgr, "Needs Your Action", "Your Open Requests")', 404, table(
        "ac" + K, act_items, [
            Col("Request", 190, "ThisItem.Title", "key", sub='Coalesce(ThisItem.HarnessPartNo, "") & If(IsBlank(ThisItem.Machine), "", " · " & ThisItem.Machine)'),
            Col("Raised by", None, "ThisItem.RaisedByName", sub=fdate("ThisItem.DateRaised")),
            Col("Status", 170, "ThisItem.Status", "pill")],
        h=352, onrow='Set(gReqNo, ThisItem.Title); Navigate(scrReqDetail, ScreenTransition.None)',
        empty="Nothing waiting", empty_sub="New requests appear here the moment they are submitted.", w=618),
        title_formula=True, visible=has("REQUESTS"),
        right=[btn("cdAgo" + K, '"All requests ›"', "Parent.Width - 136", 10, 120, 30, "Navigate(scrRequests, ScreenTransition.None)",
                   kind="ghost", size=10)])
    jobs = card("cdJ" + K, "Print queue", 404, table(
        "jb" + K, 'Sort(Filter(LabPrintJobs, Lab = gLab && (JobStatus = "QUEUED" || JobStatus = "PRINTING" || JobStatus = "DONE")), Title, SortOrder.Descending)', [
            Col("Job", 170, "ThisItem.Title", "key", sub="ThisItem.JobName"),
            Col("Requested by", None, "ThisItem.RequestedByName", sub='Coalesce(ThisItem.Printer, "Printer not set")'),
            Col("Status", 150, "ThisItem.JobStatus", "pill")], h=352, w=618,
        onrow="Navigate(scrPrint, ScreenTransition.None)", empty="The queue is empty"),
        visible="!%s && %s" % (has("REQUESTS"), has("PRINT")))
    for c in (left, jobs):
        c.props["FillPortions"] = 58
    low_items = ('Sort(Filter(colItems, %s || %s), OnHand / Max(1, Coalesce(ReorderLevel, 1)), SortOrder.Ascending)' % (LOW, OUT))
    right = card("cdL" + K, "Low and out of stock", 404, table(
        "lo" + K, low_items, [
            Col("Part", None, "ThisItem.Title", "key", sub="ThisItem.Description"),
            Col("On hand", 90, 'Text(ThisItem.OnHand, "#,##0.##") & " / " & Text(Coalesce(ThisItem.ReorderLevel, 0))',
                align="Right", bold=True, color="If(ThisItem.OnHand <= 0, cStop, cWarn)"),
            Col("Level", 120, None, "custom", make=lambda n, x, w, h: [
                rect(n + "b", x + 8, h / 2 - 3, 100, 6, "cLine2"),
                rect(n + "f", x + 8, h / 2 - 3, "Max(4, 100 * Min(1, ThisItem.OnHand / Max(1, Coalesce(ThisItem.ReorderLevel, 1))))", 6,
                     "If(ThisItem.OnHand <= 0, cStop, cWarn)")])],
        h=352, w=448, onrow='Set(gQ, ThisItem.Title); Navigate(scrStock, ScreenTransition.None)',
        empty="All stock above reorder level"),
        right=[btn("cdLgo" + K, '"Stock ›"', "Parent.Width - 96", 10, 80, 30, "Navigate(scrStock, ScreenTransition.None)",
                   kind="ghost", size=10)])
    right.props["FillPortions"] = 42
    cols = box("cols" + K, None, None, None, 404, [left, jobs, right], fill="cClear", border="cClear", thick=0, auto=True,
               direction="Horizontal", gap=16, extra={"FillPortions": 0, "LayoutMinHeight": 404})
    primary = btn("new" + K, 'If(%s, "+  New Request", %s, "+  New Print Request", "Stock")' % (has("REQUESTS"), has("PRINT")),
                  "Parent.Width - 190", 30, 190, 40,
                  'If(%s, Navigate(scrNewReq, ScreenTransition.None), %s, Set(gPanel, "new"); Navigate(scrPrint, ScreenTransition.None), '
                  'Navigate(scrStock, ScreenTransition.None))' % (has("REQUESTS"), has("PRINT")), size=11)
    refresh = btn("rf" + K, '"↻  Refresh"', "Parent.Width - 312", 30, 110, 40,
                  REFRESH + '; Notify("Up to date as of " & Text(Now(), "hh:mm") & ".", NotificationType.Information)',
                  kind="secondary", size=10)
    content = [head(K, "gLabRec.LabName & \" · \" & gLabRec.FullName", '"Overview"',
                    '"Live from the lab lists · updated " & Text(gLastSync, "hh:mm")', right=[refresh, primary]), k, cols]
    shell(K, "scrHome", "home", content, on_visible='If(IsBlank(gLab), Navigate(scrLabs, ScreenTransition.None), %s)' % LOAD_REQ)


# ============================================================================================== stock
MOVE_TYPES = [("Receipt", "RECEIPT", 1), ("Return", "RETURN", 1), ("Adjust +", "ADJUST+", 1), ("Adjust −", "ADJUST-", -1),
              ("Scrap", "SCRAP", -1)]


def item_status(r):
    return ('If(%(r)s.OnHand <= 0, "OUT OF STOCK", Coalesce(%(r)s.ReorderLevel, 0) > 0 && %(r)s.OnHand <= %(r)s.ReorderLevel * gLowPct / 100, '
            '"LOW STOCK", "IN STOCK")' % {"r": r})


def item_form(K, kinds):
    """Add / edit an item (parts, materials, equipment, licences share the list). gEditId = 0 means new."""
    F = lambda n: n + K
    rows = [("Part / asset number", "inT", 'If(gEditId = 0, "", gSel.Title)', 0, 0, 382, True),
            ("Description", "inD", "gSel.Description", 0, 1, 382, True),
            ("Category", "inC", "gSel.Category", 0, 2, 185, False), ("Sub category", "inS", "gSel.SubCategory", 197, 2, 185, False),
            ("UOM", "inU", 'Coalesce(gSel.UOM, "NO")', 0, 3, 120, False), ("Location", "inL", "gSel.Location", 132, 3, 120, False),
            ("Unit cost (₹)", "inP", 'If(IsBlank(gSel.UnitCost), "", Text(gSel.UnitCost))', 264, 3, 118, False),
            ("Supplier", "inV", "gSel.Supplier", 0, 4, 250, False),
            ("Reorder level", "inR", 'If(IsBlank(gSel.ReorderLevel), "", Text(gSel.ReorderLevel))', 262, 4, 120, False)]
    kids = []
    for label, n, default, x, r, w, req in rows:
        kids += field(F(n), label, 24 + x, 84 + r * 66, w, lambda nm, xx, yy, ww, hh, d=default, nn=n: inp(
            nm, xx, yy, ww, hh, default=d, number=nn in ("inP", "inR"), disabled="gEditId <> 0" if nn == "inT" else None),
                      req=req)
    kids += field(F("inK"), "Kind", 24, 84 + 5 * 66, 185, lambda nm, x, y, w, h: dd(nm, x, y, w, h, kinds,
                                                                                    default='Coalesce(gSel.Kind, First(%s).Value)' % kinds))
    kids += field(F("inA"), "Active", 221, 84 + 5 * 66, 185, lambda nm, x, y, w, h: dd(nm, x, y, w, h, '["Yes", "No"]',
                                                                                     default='If(gSel.Active = "No", "No", "Yes")'))
    val = lambda n: "Value(%s%s.Text)" % (n, K)
    rec = ('{Description: Trim(inD%(K)s.Text), Category: Trim(inC%(K)s.Text), SubCategory: Trim(inS%(K)s.Text), '
           'UOM: Upper(Trim(inU%(K)s.Text)), Location: Trim(inL%(K)s.Text), Supplier: Trim(inV%(K)s.Text), '
           'UnitCost: IfError(Value(inP%(K)s.Text), 0), ReorderLevel: IfError(Value(inR%(K)s.Text), 0), '
           'Kind: inK%(K)s.Selected.Value, Active: inA%(K)s.Selected.Value}' % {"K": K})
    save = ('With({pn: Upper(Trim(inT%(K)s.Text))}, If(gEditId = 0 && IsBlank(pn), Notify("Type the part or asset number.", '
            'NotificationType.Error), IsBlank(Trim(inD%(K)s.Text)), Notify("Type a description.", NotificationType.Error), '
            'gEditId = 0 && !IsBlank(LookUp(colItems, PN = pn)), Notify(pn & " is already in this lab.", NotificationType.Error), '
            'Set(gBusy, true); If(gEditId = 0, Collect(LabItems, Patch(%(rec)s, {Title: Trim(inT%(K)s.Text), Lab: gLab, '
            'OnHand: 0, Reserved: 0, LoanStatus: If(inK%(K)s.Selected.Value = "Equipment", "AVAILABLE", "")})), '
            'Patch(LabItems, LookUp(LabItems, ID = gEditId), %(rec)s)); %(load)s; Set(gBusy, false); Set(gPanel, ""); '
            'Notify("Saved " & Coalesce(pn, gSel.Title) & ".", NotificationType.Success)))'
            % {"K": K, "rec": rec, "load": LOAD_ITEMS})
    foot = [btn(F("inX"), '"Cancel"', 24, 646, 120, 40, 'Set(gPanel, "")', kind="secondary"),
            btn(F("inGo"), 'If(gEditId = 0, "Add to the Lab", "Save Changes")', 156, 646, 250, 40, save, disabled="gBusy")]
    return kids, foot


def scr_stock():
    K = "St"
    kinds = '["Part", "Material"]'
    st = item_status("ThisRecord")
    items = ('Sort(Filter(colItems, Kind in ["Part", "Material"] && (gFltAct || Active <> "No") && '
             '(IsBlank(gQ) || gQ in Title || gQ in Description || gQ in Location || gQ in Category) && '
             '(dCat%(K)s.Selected.Value = "All categories" || Category = dCat%(K)s.Selected.Value) && '
             '(gChip = "all" || (gChip = "low" && %(low)s) || (gChip = "out" && %(out)s) || (gChip = "ok" && !(%(low)s) && !(%(out)s))))'
             ', Title)' % {"K": K, "low": LOW, "out": OUT})
    cats = prepend('"All categories"', 'Sort(Distinct(Filter(colItems, Kind in ["Part", "Material"] && !IsBlank(Category)), Category), Value)')
    acts = lambda n, x, w, h: [
        btn(n + "m", '"Move"', x, (h - 30) / 2, 64, 30, 'Set(gSel, ThisItem); Set(gPanel, "move")', kind="secondary", size=9,
            visible=ADMIN, extra={"Tooltip": q("Receive, return, adjust or scrap")}),
        btn(n + "e", '"Edit"', x + 70, (h - 30) / 2, 52, 30, 'Set(gSel, ThisItem); Set(gEditId, ThisItem.ID); Set(gPanel, "item")',
            kind="ghost", size=9, visible=ADMIN)]
    cols = [Col("Part", None, "ThisItem.Title", "key", sub="ThisItem.Description"),
            Col("Category", 150, 'Coalesce(ThisItem.Category, "—")', sub="ThisItem.SubCategory", color="cInk2"),
            Col("Location", 92, 'Coalesce(ThisItem.Location, "—")', color="cInk2"),
            Col("On hand", 84, 'Text(ThisItem.OnHand, "#,##0.##")', align="Right", bold=True),
            Col("Reserved", 80, 'Text(Coalesce(ThisItem.Reserved, 0), "#,##0.##")', align="Right", color="cInk2"),
            Col("Available", 84, 'Text(ThisItem.OnHand - Coalesce(ThisItem.Reserved, 0), "#,##0.##") & " " & ThisItem.UOM',
                align="Right", bold=True, color="cJcb"),
            Col("Status", 130, st.replace("ThisRecord", "ThisItem"), "pill"),
            Col("", 130, None, "custom", make=acts)]
    tbl = card("cdT" + K, '"Stock · " & CountRows(stT%sGal.AllItems) & " shown"' % K, 560, table(
        "stT" + K, items, cols, h=508, onrow='Set(gSel, ThisItem); Set(gPanel, "view")', go_w="Parent.TemplateWidth - 140",
        empty="No matching parts", empty_sub="Clear the search or choose another filter."), title_formula=True)
    filt = sec("fl" + K, 40, [
        inp("q" + K, 0, 2, 320, 36, default="gQ", hint="Search part, description, location", onchange="Set(gQ, Trim(Self.Text))",
            extra={"DelayOutput": "true"}),
        dd("dCat" + K, 332, 2, 230, 36, cats),
    ] + chips(K, "gChip", [("all", "All"), ("ok", "In stock"), ("low", "Low"), ("out", "Out")], 576, 5))
    right = [btn("add" + K, '"+  Add Item"', "Parent.Width - 312", 30, 118, 40,
                 'Set(gSel, LookUp(colItems, false)); Set(gEditId, 0); Set(gPanel, "item")', kind="secondary", size=10,
                 visible=ADMIN),
             btn("rcv" + K, '"Receive Stock"', "Parent.Width - 182", 30, 182, 40,
                 'Set(gSel, LookUp(colItems, false)); Set(gPanel, "move")', size=11, visible=ADMIN)]
    # ---- drawer: movement
    sel_part = 'LookUp(colItems, PN = Upper(Trim(mvP%s.Text)))' % K
    signed = 'Switch(mvT%s.Selected.Value, %s)' % (K, ", ".join('"%s", %d' % (d, s) for d, _, s in MOVE_TYPES))
    code = 'Switch(mvT%s.Selected.Value, %s)' % (K, ", ".join('"%s", "%s"' % (d, c) for d, c, _ in MOVE_TYPES))
    mv_save = ('With({it: %(sel)s, qn: IfError(Value(mvQ%(K)s.Text), 0), sg: %(signed)s}, If(IsBlank(it), '
               'Notify("That part number is not in this lab. Add it first with + Add Item.", NotificationType.Error), '
               'qn <= 0, Notify("Enter a quantity greater than zero.", NotificationType.Error), '
               'sg < 0 && IsBlank(Trim(mvR%(K)s.Text)), Notify("A reason is needed for an adjustment or scrap.", NotificationType.Error), '
               'sg < 0 && qn > it.OnHand - Coalesce(it.Reserved, 0), Notify("Only " & Text(it.OnHand - Coalesce(it.Reserved, 0)) & " " & '
               'it.UOM & " free (not reserved). Cannot remove " & qn & ".", NotificationType.Error), '
               'Set(gBusy, true); With({fresh: LookUp(LabItems, ID = it.ID)}, Patch(LabItems, fresh, {OnHand: fresh.OnHand + sg * qn, '
               'Location: Coalesce(Trim(mvL%(K)s.Text), fresh.Location)})); %(move)s; %(load)s; Set(gBusy, false); Set(gPanel, ""); '
               'Notify(mvT%(K)s.Selected.Value & " of " & qn & " " & it.UOM & " recorded for " & it.Title & ". On hand now " & '
               'Text(LookUp(colItems, ID = it.ID).OnHand) & ".", NotificationType.Success)))'
               % {"K": K, "sel": sel_part, "signed": signed, "load": LOAD_ITEMS,
                  "move": move("it.Title", code, "qn", "Trim(mvF%s.Text)" % K, "Trim(mvR%s.Text)" % K,
                               "Coalesce(it.UnitCost, 0)")})
    mv = []
    mv += field("mvP" + K, "Part number", 24, 84, 382, lambda n, x, y, w, h: inp(n, x, y, w, h, default="gSel.Title",
                                                                              hint="Type or paste the part number", font=MONO), req=True)
    mv += [lbl("mvM" + K, 'With({it: %s}, If(IsBlank(Trim(mvP%s.Text)), "", IsBlank(it), "✕  Not in this lab", '
                          '"✓  " & it.Description & "  ·  on hand " & Text(it.OnHand) & " " & it.UOM))' % (sel_part, K),
               24, 142, 382, 36, size=10, bold=True, wrap=True, valign="Top",
               color='If(IsBlank(%s), cStop, cOk)' % sel_part)]
    mv += field("mvT" + K, "Type", 24, 186, 185, lambda n, x, y, w, h: dd(n, x, y, w, h, "[%s]" % ", ".join('"%s"' % d for d, _, _ in MOVE_TYPES)))
    mv += field("mvQ" + K, "Quantity", 221, 186, 185, lambda n, x, y, w, h: inp(n, x, y, w, h, number=True, hint="0"), req=True)
    mv += field("mvF" + K, "Reference (PO / FOC / note)", 24, 252, 382, lambda n, x, y, w, h: inp(n, x, y, w, h, hint="e.g. 4700012345"))
    mv += field("mvL" + K, "Store location (optional)", 24, 318, 382, lambda n, x, y, w, h: inp(n, x, y, w, h, default="gSel.Location"))
    mv += field("mvR" + K, "Reason (needed for adjust / scrap)", 24, 384, 382, lambda n, x, y, w, h: inp(n, x, y, w, h))
    mv += [lbl("mvH" + K, q("Stock changes only through this panel, so every unit can be traced in Stock Transactions."),
               24, 452, 382, 40, size=10, color="cInk3", wrap=True)]
    mv_foot = [btn("mvX" + K, '"Cancel"', 24, 646, 120, 40, 'Set(gPanel, "")', kind="secondary"),
               btn("mvGo" + K, '"Record Movement"', 156, 646, 250, 40, mv_save, disabled="gBusy")]
    # ---- drawer: view (anyone)
    recent = 'FirstN(Sort(Filter(LabMoves, Lab = gLab && PartNo = gSel.Title), MoveDate, SortOrder.Descending), 8)'
    vw = [H("vwP" + K, "gSel.Title", 24, 78, 382, 28, size=16),
          lbl("vwD" + K, "gSel.Description", 24, 106, 382, 40, size=11, color="cInk2", wrap=True, valign="Top"),
          pill("vwS" + K, 24, 150, 130, item_status("gSel"))]
    for i, (k, v) in enumerate([("On hand", 'Text(gSel.OnHand, "#,##0.##") & " " & gSel.UOM'),
                                ("Reserved", 'Text(Coalesce(gSel.Reserved, 0), "#,##0.##")'),
                                ("Available", 'Text(gSel.OnHand - Coalesce(gSel.Reserved, 0), "#,##0.##")'),
                                ("Location", 'Coalesce(gSel.Location, "—")'), ("Category", 'Coalesce(gSel.Category, "—")'),
                                ("Unit cost", 'If(IsBlank(gSel.UnitCost), "—", %s)' % money2("gSel.UnitCost"))]):
        x, y = 24 + (i % 3) * 128, 188 + (i // 3) * 54
        vw += [lbl("vwK%d%s" % (i, K), q(k.upper()), x, y, 120, 16, size=8, bold=True, color="cInk3"),
               lbl("vwV%d%s" % (i, K), v, x, y + 16, 124, 24, size=12, bold=True, color="cInk")]
    vw += [lbl("vwH" + K, '"RECENT MOVEMENTS"', 24, 300, 382, 18, size=8, bold=True, color="cInk3"),
           gallery("vw%sGal" % K, 24, 320, 382, 300, recent, 36, [
               lbl("vwA" + K, 'Text(ThisItem.MoveDate, "dd-mmm-yy")', 0, 0, 80, 36, size=10, color="cInk3"),
               pill("vwB" + K, 80, 6, 96, "ThisItem.MoveType", h=22),
               lbl("vwC" + K, 'Text(ThisItem.Qty, "#,##0.##")', 184, 0, 60, 36, size=11, bold=True, align="Right"),
               lbl("vwE" + K, "ThisItem.Reference", 252, 0, 130, 36, size=10, color="cInk3"),
               rect("vwL" + K, 0, 35, 382, 1, "cLine")]),
           lbl("vwN" + K, '"No movements recorded yet."', 24, 330, 382, 24, size=11, color="cInk3",
               visible="CountRows(vw%sGal.AllItems) = 0" % K)]
    vw_foot = [btn("vwM" + K, '"Move Stock"', 24, 646, 185, 40, 'Set(gPanel, "move")', kind="secondary", visible=ADMIN),
               btn("vwE2" + K, '"Edit Item"', 221, 646, 185, 40, 'Set(gEditId, gSel.ID); Set(gPanel, "item")', visible=ADMIN)]
    ik, ifoot = item_form(K, kinds)
    over = (drawer("Mv" + K, '"Stock Movement"', mv, 'gPanel = "move"', foot=mv_foot)
            + drawer("Vw" + K, '"Part Details"', vw, 'gPanel = "view"', foot=vw_foot)
            + drawer("It" + K, 'If(gEditId = 0, "Add Item", "Edit Item")', ik, 'gPanel = "item"', foot=ifoot))
    content = [head(K, "gLabRec.LabName", '"Stock"', '"Parts and materials · on hand, reserved for requests, and free to issue"',
                    right=right), filt, tbl]
    shell(K, "scrStock", "stock", content, overlay=over,
          on_visible='Set(gChip, "all"); Set(gFltAct, false); If(IsBlank(gLab), Navigate(scrLabs, ScreenTransition.None))')


# ============================================================================================== requests list
def scr_requests():
    K = "Rq"
    cond = ('(gChip = "all" || (gChip = "open" && %s) || (gChip = "new" && Status = "SUBMITTED") || '
            '(gChip = "ready" && Status in ["APPROVED", "RESERVED", "PART ISSUED"]) || (gChip = "mine" && RaisedByEmail = gMe))'
            % OPEN_REQ)
    items = ('Sort(Filter(colReq, %s && (IsBlank(gQ) || gQ in Title || gQ in HarnessPartNo || gQ in Machine || '
             'gQ in RaisedByName || gQ in ProjectCode)), Title, SortOrder.Descending)' % cond)
    cnt = lambda c: 'CountRows(Filter(colReq, %s))' % c
    tbl = card("cdT" + K, '"Requests · " & CountRows(rqT%sGal.AllItems)' % K, 560, table("rqT" + K, items, [
        Col("Request", 200, "ThisItem.Title", "key", sub='Coalesce(ThisItem.ProjectCode, "")'),
        Col("Harness / machine", None, 'Coalesce(ThisItem.HarnessPartNo, "—")', sub="ThisItem.Machine"),
        Col("Raised by", 190, "ThisItem.RaisedByName", sub=fdate("ThisItem.DateRaised")),
        Col("Required by", 120, fdate("ThisItem.RequiredBy"), color="If(!IsBlank(ThisItem.RequiredBy) && ThisItem.RequiredBy < Today() && %s, cStop, cInk2)" % OPEN_REQ.replace("Status", "ThisItem.Status")),
        Col("Status", 150, "ThisItem.Status", "pill")], h=508,
        onrow='Set(gReqNo, ThisItem.Title); Navigate(scrReqDetail, ScreenTransition.None)',
        empty="No requests here", empty_sub="Raise one with + New Request."), title_formula=True)
    filt = sec("fl" + K, 40, chips(K, "gChip", [("open", "Open"), ("new", "Waiting approval"), ("ready", "Approved / reserved"),
                                                ("mine", "Mine"), ("all", "All")], 0, 5,
                                   counts=[cnt(OPEN_REQ), cnt('Status = "SUBMITTED"'),
                                           cnt('Status in ["APPROVED", "RESERVED", "PART ISSUED"]'), cnt("RaisedByEmail = gMe"),
                                           "CountRows(colReq)"]) +
                   [inp("q" + K, "Parent.Width - 320", 2, 320, 36, default="gQ", hint="Search request, harness, person",
                        onchange="Set(gQ, Trim(Self.Text))", extra={"DelayOutput": "true"})])
    right = [btn("new" + K, '"+  New Request"', "Parent.Width - 182", 30, 182, 40, "Navigate(scrNewReq, ScreenTransition.None)",
                 size=11, visible='!gIsMgr')]
    content = [head(K, "gLabRec.LabName", '"Requests"', '"Every material request of this lab, from submission to issue"',
                    right=right), filt, tbl]
    shell(K, "scrRequests", "req", content,
          on_visible='Set(gQ, ""); Set(gChip, If(gIsAdmin, "open", "mine")); If(IsBlank(gLab), Navigate(scrLabs, ScreenTransition.None), %s)' % LOAD_REQ)


# ============================================================================================== new request (BOM)
def bom_lines(src):
    return ('Filter(ForAll(Split(Substitute(%s, Char(13), ""), Char(10)) As L, '
            '{Tok: Filter(Split(Trim(Substitute(Substitute(Substitute(Substitute(Substitute(Substitute(L.Value, UniChar(8203), ""), '
            'UniChar(65279), ""), Char(9), " "), Char(160), " "), ",", " "), ";", " ")), " "), !IsBlank(Value))}), CountRows(Tok) > 0)' % src)


def is_num(x):
    return '!IsBlank(IfError(Value(%s), Blank()))' % x


def bom_rows(src):
    return ('ForAll(%s As R, {T: LastN(R.Tok, CountRows(R.Tok) - If(CountRows(R.Tok) >= 3 && Len(First(R.Tok).Value) <= 3 && '
            '%s, 1, 0))})' % (bom_lines(src), is_num("First(R.Tok).Value")))


def bom_items(src):
    """Part number = longest run of the first 1-3 values that is a lab item (a few part numbers contain spaces)."""
    return ('ForAll(%s As R, With({t1: Upper(First(R.T).Value), '
            't2: If(CountRows(R.T) >= 2, Upper(Concat(FirstN(R.T, 2), Value, " ")), ""), '
            't3: If(CountRows(R.T) >= 3, Upper(Concat(FirstN(R.T, 3), Value, " ")), "")}, '
            'With({k: If(!IsBlank(t3) && !IsBlank(LookUp(colItems, PN = t3)), 3, '
            '!IsBlank(t2) && !IsBlank(LookUp(colItems, PN = t2)), 2, 1)}, '
            '{PN: Switch(k, 3, t3, 2, t2, t1), Rest: LastN(R.T, CountRows(R.T) - k)})))' % bom_rows(src))


def bom_parse(src):
    """Part number first, quantity = last number on the line; header rows and lines without a quantity drop out;
    the same part on several lines is added up."""
    return ('With({raw: Filter(ForAll(%s As R, With({nums: Filter(R.Rest, %s)}, '
            '{PN: R.PN, Q: If(CountRows(nums) = 0, 0, Value(Last(nums).Value))})), !IsBlank(PN) && Q > 0)}, '
            'ForAll(Distinct(raw, PN) As D, {PN: D.Value, Q: Sum(Filter(raw, PN = D.Value), Q)}))' % (bom_items(src), is_num("Value")))


def scr_newreq():
    K = "Nr"
    check = (LOAD_ITEMS + '; With({rows: %s}, ClearCollect(colBom, ForAll(Sequence(CountRows(rows)) As I, '
             'With({B: Index(rows, I.Value)}, With({p: LookUp(colItems, PN = B.PN && Kind in ["Part", "Material"] && Active <> "No")}, '
             'With({av: If(IsBlank(p), 0, p.OnHand - Coalesce(p.Reserved, 0))}, '
             '{Sr: I.Value, PartNo: Coalesce(p.Title, B.PN), PN: B.PN, Qty: B.Q, Description: Coalesce(p.Description, "Not in the lab list (new part)"), '
             'UOM: Coalesce(p.UOM, "NO"), Location: Coalesce(p.Location, "—"), OnHand: Coalesce(p.OnHand, 0), '
             'Reserved: Coalesce(p.Reserved, 0), Avail: av, UnitCost: Coalesce(p.UnitCost, 0), '
             'Short: If(IsBlank(p), B.Q, Max(0, B.Q - av)), '
             'Status: If(IsBlank(p), "NEW PART", B.Q <= av, "AVAILABLE", av <= 0, "OUT OF STOCK", "SHORTAGE"), '
             'Found: !IsBlank(p), ItemId: Coalesce(p.ID, 0)})))))); '
             'Set(gBomInfo, CountRows(%s) & " line(s) read · " & CountRows(colBom) & " part(s) · " & '
             'CountRows(Filter(colBom, !Found)) & " new"); '
             'If(CountRows(colBom) = 0, Notify("No line had a part number and a quantity. Paste part number first and quantity last.", '
             'NotificationType.Warning))' % (bom_parse("txt%s.Text" % K), bom_lines("txt%s.Text" % K)))
    has_b = "CountRows(colBom) > 0"
    paste = card("cdP" + K, "1 · Paste the BOM", 236, [
        inp("txt" + K, 20, 64, "Parent.Width - 40", 104, default="gBomText", mode="multi", font=MONO,
            hint="In Excel select the BOM rows (part number ... quantity), Ctrl+C, click here, Ctrl+V. One part per line also works."),
        btn("go" + K, '"Check Stock"', 20, 182, 160, 38, check),
        btn("smp" + K, '"Load a Sample"', 192, 182, 150, 38, 'Set(gBomText, nfSampleBom); Reset(txt%s)' % K, kind="secondary",
            visible='gLab = "EDS"'),
        btn("clr" + K, '"Clear"', 'If(gLab = "EDS", 354, 192)', 182, 90, 38,
            'Set(gBomText, ""); Set(gBomInfo, ""); Reset(txt%s); Clear(colBom)' % K, kind="secondary"),
        lbl("inf" + K, 'If(IsBlank(gBomInfo), "Part number first, quantity last. Sr, description and units like NOS are fine.", gBomInfo)',
            'If(gLab = "EDS", 462, 300)', 182, 600, 38, size=10, color="If(IsBlank(gBomInfo), cInk3, cJcb)", bold=True)])
    summ = [tag("sA" + K, '"Available " & CountRows(Filter(colBom, Status = "AVAILABLE"))', "Parent.Width - 520", 13, 112,
                fill="cOkWash", color="cOk"),
            tag("sB" + K, '"Short " & CountRows(Filter(colBom, Status in ["SHORTAGE", "OUT OF STOCK"]))', "Parent.Width - 400", 13, 96,
                fill="cWarnWash", color="cWarn"),
            tag("sC" + K, '"New " & CountRows(Filter(colBom, Status = "NEW PART"))', "Parent.Width - 296", 13, 80,
                fill="cSteelWash", color="cSteel"),
            tag("sD" + K, '"≈ " & ' + money("Sum(colBom, Qty * UnitCost)"), "Parent.Width - 208", 13, 188)]
    rm = lambda n, x, w, h: [btn(n + "x", '"✕"', x, (h - 28) / 2, 30, 28, "Remove(colBom, ThisItem)", kind="ghost", size=10,
                                 extra={"Tooltip": q("Remove this line")})]
    res = card("cdR" + K, "2 · Stock check", 120 + 46 * 6, table("bm" + K, "colBom", [
        Col("#", 44, "ThisItem.Sr", "muted"),
        Col("Part", None, "ThisItem.PartNo", "key", sub="ThisItem.Description"),
        Col("Need", 80, 'Text(ThisItem.Qty, "#,##0.##")', align="Right", bold=True),
        Col("Available", 90, 'If(ThisItem.Found, Text(ThisItem.Avail, "#,##0.##"), "—")', align="Right", color="cInk2"),
        Col("Short", 80, 'Text(ThisItem.Short, "#,##0.##")', align="Right", bold=True,
            color="If(ThisItem.Short > 0, cWarn, cInk3)"),
        Col("UOM", 60, "ThisItem.UOM", "muted"),
        Col("Status", 150, "ThisItem.Status", "pill"),
        Col("", 50, None, "custom", make=rm)], h=46 * 6 + 64, row_h=46,
        empty="No lines"), right=summ, visible=has_b)
    res.props["Height"] = "Min(120 + 46 * 6, 124 + 46 * CountRows(colBom))"
    res.props["LayoutMinHeight"] = res.props["Height"]
    F = []
    spec = [("Machine / variant", "machNr", 0, 0, 1, False, None), ("Project code", "pcodeNr", 1, 0, 1, True, None),
            ("Harness part number", "harnNr", 2, 0, 1, False, None),
            ("Build stage", "stageNr", 0, 1, 1, False, '["Concept", "Mule", "Proto", "Pilot", "Production", "Rework"]'),
            ("Business unit", "buNr", 1, 1, 1, False, '["BHL India", "EDS", "CE India", "Loadall", "Compact", "Other"]'),
            ("Cost centre", "ccNr", 2, 1, 1, False, None),
            ("Business unit contact", "bucNr", 0, 2, 1, False, None), ("Design contact", "dccNr", 1, 2, 1, False, None),
            ("No. of circuits", "circNr", 2, 2, 1, False, None)]
    cw = 334
    for label, n, cx, r, span, req, items in spec:
        x, y = 20 + cx * (cw + 16), 66 + r * 66
        if items:
            F += field(n, label, x, y, cw, lambda nm, xx, yy, ww, hh, it=items: dd(nm, xx, yy, ww, hh, it))
        else:
            F += field(n, label, x, y, cw, lambda nm, xx, yy, ww, hh, nn=n: inp(nm, xx, yy, ww, hh, number=nn == "circNr"), req=req)
    F += field("needNr", "Required by", 20, 264, cw, lambda nm, x, y, w, h: date(nm, x, y, w, h, default="DateAdd(Today(), 7, TimeUnit.Days)"),
               req=True)
    F += field("scopeNr", "Scope of work / notes", 20 + cw + 16, 264, cw * 2 + 16,
               lambda nm, x, y, w, h: inp(nm, x, y, w, h, hint="What is being built, any alternative you would accept"))
    no = next_no("LabRequests", "REQ")
    submit = ('If(IsBlank(Trim(pcodeNr.Text)), Notify("Project code is required.", NotificationType.Error), '
              'gLab = "EDS" && IsBlank(Trim(harnNr.Text)), Notify("Harness part number is required for EDS requests.", NotificationType.Error), '
              'needNr.SelectedDate < Today(), Notify("Required-by date is in the past.", NotificationType.Error), '
              'Set(gBusy, true); Refresh(LabRequests); With({no: %(no)s}, '
              'Collect(LabRequests, {Title: no, Lab: gLab, Kind: "MATERIAL", Status: "SUBMITTED", RaisedByEmail: gMe, '
              'RaisedByName: gMeName, DateRaised: Now(), Machine: Trim(machNr.Text), ProjectCode: Trim(pcodeNr.Text), '
              'HarnessPartNo: Upper(Trim(harnNr.Text)), BuildStage: stageNr.Selected.Value, BusinessUnit: buNr.Selected.Value, '
              'CostCentre: Trim(ccNr.Text), BUContact: Trim(bucNr.Text), DCContact: Trim(dccNr.Text), '
              'NoOfCircuits: IfError(Value(circNr.Text), 0), RequiredBy: %(need)s, Scope: Trim(scopeNr.Text), '
              'History: "[" & JSON({t: Text(Now(), "yyyy-mm-dd hh:mm"), by: gMeName, a: "Submitted with " & CountRows(colBom) & " line(s)"}, '
              'JSONFormat.Compact) & "]", LastUpdated: Now(), LastUpdatedBy: gMeName}); '
              'ForAll(colBom As B, Collect(LabRequestLines, {Title: no & "-" & Text(B.Sr, "00"), RequestNo: no, Lab: gLab, Sr: B.Sr, '
              'PartNo: B.PartNo, Description: B.Description, QtyRequested: B.Qty, QtyReserved: 0, QtyReleased: 0, UOM: B.UOM, '
              'LineStatus: B.Status, UnitCost: B.UnitCost})); '
              'If(IsBlank(LookUp(LabRequests, Title = no)), Set(gBusy, false); Notify("The request did not reach the list. Nothing '
              'was lost on screen; try Submit again.", NotificationType.Error), '
              'Set(gReqNo, no); %(load)s; Collect(colMyReq, LookUp(LabRequests, Title = no)); Clear(colBom); Set(gBomText, ""); '
              'Set(gBomInfo, ""); Set(gBusy, false); Notify(no & " is with the store. Track it here.", NotificationType.Success); '
              'Navigate(scrReqDetail, ScreenTransition.None))))' % {"no": no, "need": noon("needNr.SelectedDate"), "load": LOAD_REQ})
    det = card("cdD" + K, "3 · Project details", 350, F, visible=has_b)
    bar = sec("bar" + K, 52, [
        lbl("barT" + K, '"Ready to send " & CountRows(colBom) & " line(s) to the store."', 0, 6, 600, 40, size=12, bold=True,
            color="cInk2"),
        btn("back" + K, '"Cancel"', "Parent.Width - 330", 6, 120, 42, 'Navigate(scrRequests, ScreenTransition.None)', kind="secondary"),
        btn("sub" + K, '"Submit Request"', "Parent.Width - 198", 6, 198, 42, submit, disabled="gBusy")], visible=has_b)
    content = [head(K, 'gLabRec.LabName & " › Requests"', '"New Request"',
                    '"Paste the BOM, see what the store can supply, add the project details and submit."'), paste, res, det, bar]
    shell(K, "scrNewReq", "req", content, on_visible='If(IsBlank(gLab), Navigate(scrLabs, ScreenTransition.None))')


# ============================================================================================== request detail
def scr_reqdetail():
    K = "Rd"
    R = "gReq"
    load = ('Set(gReq, LookUp(LabRequests, Title = gReqNo)); ClearCollect(colLines, Sort(Filter(LabRequestLines, '
            'RequestNo = gReqNo), Sr))')
    st = R + ".Status"
    after = load + '; ' + LOAD_ITEMS + '; ' + LOAD_REQ

    def simple(status, msg, action, nt="Success"):
        return ('Set(gBusy, true); Patch(LabRequests, LookUp(LabRequests, Title = gReqNo), {Status: "%s", LastUpdated: Now(), '
                'LastUpdatedBy: gMeName, History: %s}); %s; Set(gBusy, false); Notify(gReqNo & "%s", NotificationType.%s)'
                % (status, hist("gReqNo", q(action)), after, msg, nt))

    pur_prefix = 'gLab & "-PUR-"'
    pur_base = ('Coalesce(IfError(Value(Right(First(Sort(Filter(LabPurchasing, Lab = gLab), Title, SortOrder.Descending)).Title, 5)), 0), 0)')
    reserve = (
        'Set(gBusy, true); ' + LOAD_ITEMS + '; '
        'With({calc: ForAll(colLines As L, With({p: LookUp(colItems, PN = Upper(Trim(L.PartNo)))}, '
        'With({rem: Max(0, L.QtyRequested - L.QtyReleased - L.QtyReserved), '
        'free: If(IsBlank(p), 0, Max(0, p.OnHand - Coalesce(p.Reserved, 0)))}, '
        '{LineId: L.ID, ItemId: Coalesce(p.ID, 0), PartNo: L.PartNo, Desc: L.Description, Found: !IsBlank(p), '
        'Take: Min(rem, free), Gap: rem - Min(rem, free), Res: L.QtyReserved + Min(rem, free), Rel: L.QtyReleased, Req: L.QtyRequested})))}, '
        'ForAll(calc As C, Patch(LabRequestLines, LookUp(LabRequestLines, ID = C.LineId), {QtyReserved: C.Res, '
        'LineStatus: If(C.Rel >= C.Req, "ISSUED", !C.Found, "NEW PART", C.Gap <= 0, "AVAILABLE", "SHORTAGE")})); '
        'ForAll(Filter(calc, Take > 0) As C, With({it: LookUp(LabItems, ID = C.ItemId)}, Patch(LabItems, it, {Reserved: Coalesce(it.Reserved, 0) + C.Take}))); '
        'With({gaps: Filter(calc As C, C.Gap > 0 && IsBlank(LookUp(LabPurchasing, Lab = gLab && RequestNo = gReqNo && PartNo = C.PartNo)))}, '
        'With({base: %(base)s}, ForAll(Sequence(CountRows(gaps)) As I, With({G: Index(gaps, I.Value)}, '
        'Collect(LabPurchasing, {Title: %(pfx)s & Text(base + I.Value, "00000"), Lab: gLab, Kind: If(G.Found, "MATERIAL", "NEW PART"), '
        'Summary: G.Desc, PartNo: G.PartNo, Qty: G.Gap, RequestNo: gReqNo, Stage: "REQUIRED", RaisedByName: gMeName, DateRaised: Now()})))); '
        'Patch(LabRequests, LookUp(LabRequests, Title = gReqNo), {Status: "RESERVED", LastUpdated: Now(), LastUpdatedBy: gMeName, '
        'History: %(h)s}); %(after)s; Set(gBusy, false); '
        'Notify(Sum(calc, Take) & " held for this request" & If(CountRows(Filter(calc, Gap > 0)) > 0, "; " & CountRows(Filter(calc, Gap > 0)) & " short line(s) are in Purchasing", "") & ".", '
        'NotificationType.Success)))' % {"base": pur_base, "pfx": pur_prefix, "after": after,
                                         "h": hist("gReqNo", '"Reserved " & Sum(calc, Take) & " unit(s); short lines: " & CountRows(Filter(calc, Gap > 0))')})
    issue = (
        'With({calc: ForAll(ln%(K)sGal.AllItems As G, With({qq: IfError(Value(G.iq%(K)s.Text), 0), p: LookUp(colItems, PN = Upper(Trim(G.PartNo)))}, '
        '{LineId: G.ID, ItemId: Coalesce(p.ID, 0), PartNo: G.PartNo, Q: qq, Res: G.QtyReserved, Rel: G.QtyReleased, Req: G.QtyRequested, '
        'Cost: Coalesce(G.UnitCost, 0), OnHand: Coalesce(p.OnHand, 0), Bad: qq < 0 || qq > G.QtyReserved || (qq > 0 && (IsBlank(p) || qq > p.OnHand))}))}, '
        'If(CountRows(Filter(calc, Bad)) > 0, Notify("Line " & First(Filter(calc, Bad)).PartNo & ": you can issue at most what is reserved for it '
        'and physically on the shelf.", NotificationType.Error), Sum(calc, Q) <= 0, Notify("Enter the quantity handed over on at least one line.", '
        'NotificationType.Warning), Set(gBusy, true); '
        'ForAll(Filter(calc, Q > 0) As C, With({it: LookUp(LabItems, ID = C.ItemId)}, Patch(LabItems, it, {OnHand: it.OnHand - C.Q, '
        'Reserved: Max(0, Coalesce(it.Reserved, 0) - C.Q)})); Patch(LabRequestLines, LookUp(LabRequestLines, ID = C.LineId), '
        '{QtyReleased: C.Rel + C.Q, QtyReserved: C.Res - C.Q, LineStatus: If(C.Rel + C.Q >= C.Req, "ISSUED", "PART ISSUED")}); '
        '%(move)s); '
        'With({done: CountRows(Filter(calc, Rel + Q < Req)) = 0}, Patch(LabRequests, LookUp(LabRequests, Title = gReqNo), '
        '{Status: If(done, "ISSUED", "PART ISSUED"), LastUpdated: Now(), LastUpdatedBy: gMeName, History: %(h)s})); '
        '%(after)s; Set(gBusy, false); Notify(Sum(calc, Q) & " unit(s) issued. Stock is reduced by exactly that.", NotificationType.Success)))'
        % {"K": K, "after": after, "move": move("C.PartNo", '"ISSUE"', "C.Q", "gReqNo", '"Issued to " & gReq.RaisedByName', "C.Cost"),
           "h": hist("gReqNo", '"Issued " & Sum(calc, Q) & " unit(s)"')})
    mine = '%s.RaisedByEmail = gMe' % R
    acts = [
        btn("cn" + K, '"Cancel Request"', 0, 6, 160, 40, simple("CANCELLED", " cancelled.", "Cancelled by the requester", "Warning"),
            kind="danger", visible='%s && %s = "SUBMITTED"' % (mine, st), disabled="gBusy"),
        btn("rj" + K, '"Reject"', "Parent.Width - 424", 6, 120, 40, simple("REJECTED", " rejected. The requester can still see it.", "Rejected", "Warning"),
            kind="danger", visible='(gIsAdmin || gIsMgr) && %s = "SUBMITTED"' % st, disabled="gBusy"),
        btn("ap" + K, '"Approve"', "Parent.Width - 292", 6, 130, 40, simple("APPROVED", " approved. The store can reserve it now.", "Approved"),
            visible='(gIsAdmin || gIsMgr) && %s = "SUBMITTED"' % st, disabled="gBusy"),
        btn("rs" + K, 'If(%s = "APPROVED", "Reserve Available Stock", "Reserve Again")' % st, "Parent.Width - 452", 6, 220, 40, reserve,
            kind='primary', visible='gIsAdmin && %s in ["APPROVED", "RESERVED", "PART ISSUED"]' % st, disabled="gBusy",
            extra={"Tooltip": q("Hold free stock for every line; what is short goes to Purchasing")}),
        btn("is" + K, '"Issue Material"', "Parent.Width - 220", 6, 220, 40, issue,
            visible='gIsAdmin && %s in ["RESERVED", "PART ISSUED"]' % st, disabled="gBusy",
            extra={"Tooltip": q("Hand over what is typed in Issue Now on each line")}),
        btn("jc" + K, '"Create Job Card"', "Parent.Width - 392", 6, 160, 40,
            'Set(gInvReq, gReqNo); Set(gInvNo, ""); Navigate(scrCost, ScreenTransition.None)', kind="secondary",
            visible='gIsAdmin && "COSTING" in gLabRec.Modules && %s in ["ISSUED", "COMPLETED", "PART ISSUED"]' % st),
        btn("cp" + K, '"Mark Completed"', "Parent.Width - 220", 6, 220, 40, simple("COMPLETED", " closed.", "Completed"),
            visible='gIsAdmin && %s = "ISSUED"' % st, disabled="gBusy"),
        lbl("ht" + K, 'Switch(%s, "SUBMITTED", "Waiting for the Lab Admin to approve.", "APPROVED", "Approved. The store reserves the stock next.", '
                      '"RESERVED", "Stock is held. Collect it from the store.", "PART ISSUED", "Part of it is handed over; the rest is coming.", '
                      '"ISSUED", "Everything is handed over.", "")' % st, 180, 6, 600, 40, size=11, color="cInk3",
            visible='!gIsAdmin')]
    ib = lambda n, x, w, h: [inp("iq" + K, x, (h - 32) / 2, w - 16, 32, default='Text(ThisItem.QtyReserved)', number=True,
                                 visible='gIsAdmin && gReq.Status in ["RESERVED", "PART ISSUED"] && ThisItem.QtyReserved > 0', size=11)]
    lines = card("cdL" + K, '"Lines · " & CountRows(colLines)', 120 + 48 * 8, table("ln" + K, "colLines", [
        Col("#", 40, "ThisItem.Sr", "muted"),
        Col("Part", None, "ThisItem.PartNo", "key", sub="ThisItem.Description"),
        Col("Need", 70, 'Text(ThisItem.QtyRequested, "#,##0.##")', align="Right", bold=True),
        Col("Free now", 80, 'With({p: LookUp(colItems, PN = Upper(Trim(ThisItem.PartNo)))}, If(IsBlank(p), "—", '
                            'Text(p.OnHand - Coalesce(p.Reserved, 0), "#,##0.##")))', align="Right", color="cInk2"),
        Col("Reserved", 80, 'Text(ThisItem.QtyReserved, "#,##0.##")', align="Right", color="cJcb", bold=True),
        Col("Issued", 70, 'Text(ThisItem.QtyReleased, "#,##0.##")', align="Right", color="cOk", bold=True),
        Col("Short", 64, 'Text(Max(0, ThisItem.QtyRequested - ThisItem.QtyReleased - ThisItem.QtyReserved), "#,##0.##")',
            align="Right", bold=True, color="If(ThisItem.QtyRequested - ThisItem.QtyReleased - ThisItem.QtyReserved > 0, cWarn, cInk3)"),
        Col("Status", 140, "ThisItem.LineStatus", "pill"),
        Col("Issue now", 104, None, "custom", make=ib)], h=48 * 8 + 64, row_h=48), title_formula=True)
    lines.props["Height"] = "Min(120 + 48 * 8, 124 + 48 * CountRows(colLines))"
    lines.props["LayoutMinHeight"] = lines.props["Height"]
    kv = [("Requested by", R + ".RaisedByName"), ("Raised on", fdate(R + ".DateRaised")), ("Required by", fdate(R + ".RequiredBy")),
          ("Project", 'Coalesce(%s.ProjectCode, "—")' % R), ("Machine", 'Coalesce(%s.Machine, "—")' % R),
          ("Harness", 'Coalesce(%s.HarnessPartNo, "—")' % R), ("Build stage", 'Coalesce(%s.BuildStage, "—")' % R),
          ("Business unit", 'Coalesce(%s.BusinessUnit, "—")' % R), ("Cost centre", 'Coalesce(%s.CostCentre, "—")' % R),
          ("Contacts", 'Coalesce(%s.BUContact, "—") & " · " & Coalesce(%s.DCContact, "—")' % (R, R)),
          ("Circuits", 'Text(Coalesce(%s.NoOfCircuits, 0))' % R), ("Last update", '%s.LastUpdatedBy & " · " & Text(%s.LastUpdated, "dd-mmm hh:mm")' % (R, R))]
    info = []
    for i, (k, v) in enumerate(kv):
        x, y = 20 + (i % 4) * 262, 64 + (i // 4) * 50
        info += [lbl("kK%d%s" % (i, K), q(k.upper()), x, y, 250, 16, size=8, bold=True, color="cInk3"),
                 lbl("kV%d%s" % (i, K), v, x, y + 16, 250, 24, size=11, bold=True, color="cInk")]
    info += [lbl("kSc" + K, '"Scope: " & Coalesce(%s.Scope, "—")' % R, 20, 216, "Parent.Width - 40", 22, size=11, color="cInk2")]
    hdr = card("cdH" + K, "Request", 252, info, right=[pill("stP" + K, "Parent.Width - 170", 14, 150, st, h=26, size=10)])
    hist_items = ('IfError(With({tb: ForAll(Table(ParseJSON(%s.History)) As X, {t: Text(X.Value.t), by: Text(X.Value.by), '
                  'a: Text(X.Value.a)})}, ForAll(Sequence(CountRows(tb)) As I, Index(tb, CountRows(tb) - I.Value + 1))), '
                  'Table({t: "", by: "", a: ""}))' % R)
    hc = card("cdY" + K, "History", 230, [gallery("hy%sGal" % K, 20, 60, "Parent.Width - 40", 160, 'Filter(%s, !IsBlank(a))' % hist_items, 32, [
        lbl("hyT" + K, "ThisItem.t", 0, 0, 140, 32, size=10, color="cInk3", font=MONO),
        lbl("hyB" + K, "ThisItem.by", 150, 0, 200, 32, size=10, bold=True, color="cInk2"),
        lbl("hyA" + K, "ThisItem.a", 360, 0, 640, 32, size=11, color="cInk")])])
    back = btn("bk" + K, '"‹  Back"', "Parent.Width - 110", 30, 110, 40, "Navigate(scrRequests, ScreenTransition.None)", kind="secondary")
    content = [head(K, 'gLabRec.LabName & " › Requests"', "gReqNo",
                    'Coalesce(%s.HarnessPartNo, "") & If(IsBlank(%s.Machine), "", " · " & %s.Machine)' % (R, R, R), right=[back]),
               hdr, lines, sec("act" + K, 52, acts), hc]
    shell(K, "scrReqDetail", "req", content, on_visible='If(IsBlank(gLab), Navigate(scrLabs, ScreenTransition.None), %s)' % load)


# ============================================================================================== equipment (E&C, 3DP)
def people_picker(K, x, y, w, var):
    """Search the JCB directory (Office 365 Users) and pick a person -> var = {Name, Mail}."""
    srch = 'Office365Users.SearchUserV2({searchTerm: Trim(pq%s.Text), top: 6}).value' % K
    return field("pq" + K, "Find a person (name or email)", x, y, w,
                 lambda n, xx, yy, ww, hh: inp(n, xx, yy, ww, hh, hint="Type 3 letters…", extra={"DelayOutput": "true"})) + [
        gallery("pp%sGal" % K, x, y + 58, w, 6 * 40, 'If(Len(Trim(pq%s.Text)) >= 3, %s)' % (K, srch), 40, [
            btn("ppB" + K, 'ThisItem.DisplayName & "   ·   " & ThisItem.Mail', 0, 2, w, 36,
                'Set(%s, {Name: ThisItem.DisplayName, Mail: Lower(ThisItem.Mail)}); Reset(pq%s)' % (var, K), kind="ghost",
                size=10, align="Left", extra={"Fill": "cPanel", "PaddingLeft": 12})],
                visible='Len(Trim(pq%s.Text)) >= 3' % K, extra={"ShowScrollbar": "false"}),
    ]


def eq_status(r):
    return ('If(%(r)s.LoanStatus = "REPAIR", "REPAIR", %(r)s.LoanStatus = "ISSUED" && !IsBlank(%(r)s.DueBack) && %(r)s.DueBack < Today(), '
            '"OVERDUE", %(r)s.LoanStatus = "ISSUED", "OUT", !IsBlank(%(r)s.CalDue) && %(r)s.CalDue <= DateAdd(Today(), 30, TimeUnit.Days), '
            '"CAL DUE", "AVAILABLE")' % {"r": r})


def scr_equip():
    K = "Eq"
    st = eq_status("ThisRecord")
    items = ('Sort(Filter(colItems, Kind = "Equipment" && Active <> "No" && (IsBlank(gQ) || gQ in Title || gQ in Description || '
             'gQ in Make || gQ in Model || gQ in HolderName) && (gChip = "all" || Lower(%s) = gChip || (gChip = "out" && LoanStatus = "ISSUED"))), Description)' % st)
    cnt = lambda c: 'CountRows(Filter(colItems, Kind = "Equipment" && Active <> "No" && %s))' % c
    acts = lambda n, x, w, h: [
        btn(n + "i", '"Issue"', x, (h - 30) / 2, 70, 30, 'Set(gSel, ThisItem); Set(gPick, {Name: "", Mail: ""}); Set(gPanel, "issue")',
            size=9, visible='gIsAdmin && ThisItem.LoanStatus <> "ISSUED" && ThisItem.LoanStatus <> "REPAIR"'),
        btn(n + "r", '"Return"', x, (h - 30) / 2, 70, 30, 'Set(gSel, ThisItem); Set(gPanel, "return")', kind="secondary", size=9,
            visible='gIsAdmin && ThisItem.LoanStatus = "ISSUED"'),
        btn(n + "c", '"Calibrate"', x + 76, (h - 30) / 2, 76, 30, 'Set(gSel, ThisItem); Set(gPanel, "cal")', kind="ghost", size=9,
            visible='gIsAdmin && Coalesce(ThisItem.CalIntervalMonths, 0) > 0')]
    tbl = card("cdT" + K, '"Equipment · " & CountRows(eqT%sGal.AllItems)' % K, 470, table("eqT" + K, items, [
        Col("Equipment", None, "ThisItem.Description", "key", sub='ThisItem.Title & If(IsBlank(ThisItem.Make), "", " · " & ThisItem.Make & " " & Coalesce(ThisItem.Model, ""))'),
        Col("Status", 150, st.replace("ThisRecord", "ThisItem"), "pill"),
        Col("With", 210, 'If(ThisItem.LoanStatus = "ISSUED", ThisItem.HolderName, "In the lab")',
            sub='If(ThisItem.LoanStatus = "ISSUED", "back by " & %s, Coalesce(ThisItem.Location, ""))' % fdate("ThisItem.DueBack")),
        Col("Calibration", 120, 'If(IsBlank(ThisItem.CalDue), "Not needed", Text(ThisItem.CalDue, "dd-mmm-yyyy"))', color="cInk2"),
        Col("", 164, None, "custom", make=acts)], h=418, onrow='Set(gSel, ThisItem); Set(gEditId, ThisItem.ID); If(gIsAdmin, Set(gPanel, "item"))',
        go_w="Parent.TemplateWidth - 170", empty="No equipment yet", empty_sub="Lab Admins add instruments with + Add Equipment."),
        title_formula=True)
    loans = card("cdLn" + K, "Recent issues and returns", 330, table("lnT" + K,
        'FirstN(Sort(Filter(LabLoans, Lab = gLab), Title, SortOrder.Descending), 30)', [
            Col("Loan", 150, "ThisItem.Title", "key", sub=fdate("ThisItem.IssuedOn")),
            Col("Equipment", None, "ThisItem.AssetName", sub="ThisItem.AssetNo"),
            Col("Issued to", 220, "ThisItem.IssuedToName", sub='"by " & ThisItem.IssuedByName'),
            Col("Back", 130, 'If(ThisItem.LoanState = "RETURNED", Text(ThisItem.ReturnedOn, "dd-mmm-yyyy"), "due " & ' + fdate("ThisItem.DueBack") + ')',
                color='If(ThisItem.LoanState = "OUT" && ThisItem.DueBack < Today(), cStop, cInk2)'),
            Col("State", 120, "ThisItem.LoanState", "pill")], h=278, empty="Nothing issued yet"))
    filt = sec("fl" + K, 40, chips(K, "gChip", [("all", "All"), ("available", "Available"), ("out", "Issued"), ("overdue", "Overdue"),
                                                ("cal due", "Calibration due")], 0, 5,
                                   counts=[cnt("true"), cnt('LoanStatus <> "ISSUED" && LoanStatus <> "REPAIR"'), cnt('LoanStatus = "ISSUED"'),
                                           cnt('LoanStatus = "ISSUED" && DueBack < Today()'),
                                           cnt('!IsBlank(CalDue) && CalDue <= DateAdd(Today(), 30, TimeUnit.Days)')]) +
                   [inp("q" + K, "Parent.Width - 300", 2, 300, 36, default="gQ", hint="Search equipment or person",
                        onchange="Set(gQ, Trim(Self.Text))", extra={"DelayOutput": "true"})])
    # ---- issue drawer
    iss = [box("isA" + K, 24, 80, 382, 64, [
        lbl("isN" + K, "gSel.Description", 14, 8, 354, 24, size=12, bold=True),
        lbl("isT" + K, 'gSel.Title & " · " & Coalesce(gSel.Location, "")', 14, 32, 354, 20, size=10, color="cInk3")],
        fill="cPanel", border="cLine", radius=10)]
    iss += people_picker(K, 24, 156, 382, "gPick")
    iss += field("isW" + K, "Issued to (name)", 24, 222, 185, lambda n, x, y, w, h: inp(n, x, y, w, h, default="gPick.Name"), req=True)
    iss += field("isM" + K, "Email", 221, 222, 185, lambda n, x, y, w, h: inp(n, x, y, w, h, default="gPick.Mail"))
    iss += field("isD" + K, "Return by", 24, 288, 185, lambda n, x, y, w, h: date(n, x, y, w, h, default="DateAdd(Today(), 7, TimeUnit.Days)"))
    iss += field("isP" + K, "Project / purpose", 24, 354, 382, lambda n, x, y, w, h: inp(n, x, y, w, h))
    iss += field("isC" + K, "Condition at issue", 24, 420, 382, lambda n, x, y, w, h: inp(n, x, y, w, h, hint="e.g. complete with cables"))
    # the directory results list sits over the fields below it while it is open
    iss = iss[:3] + iss[4:] + iss[3:4]
    do_issue = ('If(IsBlank(Trim(isW%(K)s.Text)), Notify("Who is taking it? Type or pick a name.", NotificationType.Error), '
                'Set(gBusy, true); With({it: LookUp(LabItems, ID = gSel.ID)}, If(it.LoanStatus = "ISSUED", Set(gBusy, false); '
                'Notify("Someone has just issued it to " & it.HolderName & ".", NotificationType.Error), '
                'Patch(LabItems, it, {LoanStatus: "ISSUED", HolderName: Trim(isW%(K)s.Text), HolderEmail: Lower(Trim(isM%(K)s.Text)), '
                'DueBack: %(due)s}); Collect(LabLoans, {Title: %(no)s, Lab: gLab, AssetNo: gSel.Title, AssetName: gSel.Description, '
                'IssuedToEmail: Lower(Trim(isM%(K)s.Text)), IssuedToName: Trim(isW%(K)s.Text), IssuedByName: gMeName, IssuedOn: Now(), '
                'DueBack: %(due)s, Purpose: Trim(isP%(K)s.Text), ConditionOut: Trim(isC%(K)s.Text), LoanState: "OUT"}); %(load)s; '
                'Set(gBusy, false); Set(gPanel, ""); Notify(gSel.Description & " issued to " & Trim(isW%(K)s.Text) & ".", NotificationType.Success))))'
                % {"K": K, "due": noon("isD%s.SelectedDate" % K), "no": next_no("LabLoans", "LN"), "load": LOAD_ITEMS})
    ret = [lbl("rtN" + K, '"Returning " & gSel.Description & " from " & gSel.HolderName', 24, 80, 382, 44, size=12, bold=True, wrap=True)]
    ret += field("rtC" + K, "Condition on return", 24, 136, 382, lambda n, x, y, w, h: inp(n, x, y, w, h, hint="OK, or what is damaged / missing"))
    ret += field("rtS" + K, "Status after return", 24, 202, 185, lambda n, x, y, w, h: dd(n, x, y, w, h, '["Available", "In repair"]'))
    do_ret = ('Set(gBusy, true); Patch(LabItems, LookUp(LabItems, ID = gSel.ID), {LoanStatus: If(rtS%(K)s.Selected.Value = "In repair", '
              '"REPAIR", "AVAILABLE"), HolderName: "", HolderEmail: "", DueBack: Blank()}); With({ln: LookUp(LabLoans, Lab = gLab && '
              'AssetNo = gSel.Title && LoanState = "OUT")}, If(!IsBlank(ln), Patch(LabLoans, ln, {ReturnedOn: Now(), '
              'ConditionIn: Trim(rtC%(K)s.Text), LoanState: "RETURNED"}))); %(load)s; Set(gBusy, false); Set(gPanel, ""); '
              'Notify(gSel.Description & " is back in the lab.", NotificationType.Success)' % {"K": K, "load": LOAD_ITEMS})
    cal = [lbl("caN" + K, '"Calibration of " & gSel.Description', 24, 80, 382, 44, size=12, bold=True, wrap=True)]
    cal += field("caD" + K, "Calibrated on", 24, 136, 185, lambda n, x, y, w, h: date(n, x, y, w, h, default="Today()"))
    cal += field("caI" + K, "Interval (months)", 221, 136, 185,
                 lambda n, x, y, w, h: inp(n, x, y, w, h, number=True, default="Text(Coalesce(gSel.CalIntervalMonths, 12))"))
    cal += [lbl("caH" + K, '"Next due: " & Text(DateAdd(caD%s.SelectedDate, IfError(Value(caI%s.Text), 12), TimeUnit.Months), "dd-mmm-yyyy")'
                % (K, K), 24, 206, 382, 24, size=12, bold=True, color="cJcb")]
    do_cal = ('Set(gBusy, true); Patch(LabItems, LookUp(LabItems, ID = gSel.ID), {CalIntervalMonths: IfError(Value(caI%(K)s.Text), 12), '
              'CalDue: %(due)s, LoanStatus: If(gSel.LoanStatus = "REPAIR", "AVAILABLE", gSel.LoanStatus)}); %(move)s; %(load)s; '
              'Set(gBusy, false); Set(gPanel, ""); Notify("Calibration recorded.", NotificationType.Success)'
              % {"K": K, "due": noon("DateAdd(caD%s.SelectedDate, IfError(Value(caI%s.Text), 12), TimeUnit.Months)" % (K, K)),
                 "load": LOAD_ITEMS, "move": move("gSel.Title", '"CALIBRATION"', "0", '"Calibrated " & Text(caD%s.SelectedDate, "dd-mmm-yyyy")' % K, '""')})
    eqf = []
    spec = [("Asset number", "eT", 'If(gEditId = 0, "", gSel.Title)', 0, 0, 185, True), ("Location", "eL", "gSel.Location", 197, 0, 185, False),
            ("Equipment name", "eD", "gSel.Description", 0, 1, 382, True),
            ("Make", "eM", "gSel.Make", 0, 2, 185, False), ("Model", "eO", "gSel.Model", 197, 2, 185, False),
            ("Serial number", "eS", "gSel.SerialNo", 0, 3, 185, False), ("Category", "eC", "gSel.Category", 197, 3, 185, False),
            ("Calibration every (months, 0 = none)", "eI", 'Text(Coalesce(gSel.CalIntervalMonths, 0))', 0, 4, 382, False)]
    for label, n, d, x, r, w, req in spec:
        eqf += field(n + K, label, 24 + x, 84 + r * 66, w, lambda nm, xx, yy, ww, hh, dd_=d, nn=n: inp(
            nm, xx, yy, ww, hh, default=dd_, number=nn == "eI", disabled="gEditId <> 0" if nn == "eT" else None), req=req)
    eqf += field("eA" + K, "Active", 24, 84 + 5 * 66, 185, lambda nm, x, y, w, h: dd(nm, x, y, w, h, '["Yes", "No"]',
                                                                                   default='If(gSel.Active = "No", "No", "Yes")'))
    rec = ('{Description: Trim(eD%(K)s.Text), Location: Trim(eL%(K)s.Text), Make: Trim(eM%(K)s.Text), Model: Trim(eO%(K)s.Text), '
           'SerialNo: Trim(eS%(K)s.Text), Category: Trim(eC%(K)s.Text), CalIntervalMonths: IfError(Value(eI%(K)s.Text), 0), '
           'Active: eA%(K)s.Selected.Value}' % {"K": K})
    do_eq = ('With({pn: Upper(Trim(eT%(K)s.Text))}, If(gEditId = 0 && IsBlank(pn), Notify("Type the asset number.", NotificationType.Error), '
             'IsBlank(Trim(eD%(K)s.Text)), Notify("Type the equipment name.", NotificationType.Error), '
             'gEditId = 0 && !IsBlank(LookUp(colItems, PN = pn)), Notify(pn & " is already in this lab.", NotificationType.Error), '
             'Set(gBusy, true); If(gEditId = 0, Collect(LabItems, Patch(%(rec)s, {Title: Trim(eT%(K)s.Text), Lab: gLab, Kind: "Equipment", '
             'UOM: "NO", OnHand: 1, Reserved: 0, LoanStatus: "AVAILABLE"})), Patch(LabItems, LookUp(LabItems, ID = gEditId), %(rec)s)); '
             '%(load)s; Set(gBusy, false); Set(gPanel, ""); Notify("Saved.", NotificationType.Success)))' % {"K": K, "rec": rec, "load": LOAD_ITEMS})
    f2 = lambda go_name, label, action, cancel="Cancel": [
        btn(go_name + "X" + K, q(cancel), 24, 646, 120, 40, 'Set(gPanel, "")', kind="secondary"),
        btn(go_name + K, q(label), 156, 646, 250, 40, action, disabled="gBusy")]
    over = (drawer("Is" + K, '"Issue Equipment"', iss, 'gPanel = "issue"', foot=f2("isGo", "Issue Now", do_issue))
            + drawer("Rt" + K, '"Return Equipment"', ret, 'gPanel = "return"', foot=f2("rtGo", "Record Return", do_ret))
            + drawer("Ca" + K, '"Record Calibration"', cal, 'gPanel = "cal"', foot=f2("caGo", "Save Calibration", do_cal))
            + drawer("Ei" + K, 'If(gEditId = 0, "Add Equipment", "Edit Equipment")', eqf, 'gPanel = "item"', foot=f2("eiGo", "Save", do_eq)))
    right = [btn("add" + K, '"+  Add Equipment"', "Parent.Width - 190", 30, 190, 40,
                 'Set(gSel, LookUp(colItems, false)); Set(gEditId, 0); Set(gPanel, "item")', size=11, visible=ADMIN)]
    content = [head(K, "gLabRec.LabName", '"Equipment"', '"Instruments and tools: who has what, when it comes back, when it needs calibration"',
                    right=right), filt, tbl, loans]
    shell(K, "scrEquip", "equip", content, overlay=over,
          on_visible='Set(gChip, "all"); Set(gQ, ""); Set(gPick, {Name: "", Mail: ""}); If(IsBlank(gLab), Navigate(scrLabs, ScreenTransition.None))')


# ============================================================================================== software licences
def scr_lic():
    K = "Lc"
    lic = 'Filter(colItems, Kind = "Licence" && Active <> "No")'
    st = ('If(IsBlank(ThisItem.ExpiryDate), "ACTIVE", ThisItem.ExpiryDate < Today(), "EXPIRED", '
          'ThisItem.ExpiryDate <= DateAdd(Today(), 60, TimeUnit.Days), "EXPIRING", "ACTIVE")')
    k = kpis("kp" + K, [
        ("icoShieldCheck", "Licences", "CountRows(%s)" % lic, '"tracked in this lab"', None),
        ("icoTriangleAlert", "Need attention", 'CountRows(Filter(%s, !IsBlank(ExpiryDate) && ExpiryDate <= DateAdd(Today(), 60, TimeUnit.Days)))' % lic,
         '"expired or renew within 60 days"', 'If(CountRows(Filter(%s, !IsBlank(ExpiryDate) && ExpiryDate <= DateAdd(Today(), 60, TimeUnit.Days))) > 0, cWarn, cInk)' % lic),
        ("icoUsers", "Seats in use", 'Sum(%s, Coalesce(SeatsUsed, 0)) & " / " & Sum(%s, Coalesce(SeatsTotal, 0))' % (lic, lic), '"used / bought"', None),
        ("icoReceipt", "Annual spend", money_short("Sum(%s, Coalesce(AnnualCost, 0))" % lic), '"per year"', None)])
    edit = lambda n, x, w, h: [btn(n + "e", '"Edit"', x, (h - 30) / 2, 60, 30,
                                   'Set(gSel, ThisItem); Set(gEditId, ThisItem.ID); Set(gPanel, "lic")', kind="secondary", size=9, visible=ADMIN)]
    tbl = card("cdT" + K, "Licences", 430, table("lcT" + K, 'Sort(%s, Description)' % lic, [
        Col("Software", None, "ThisItem.Description", "key", sub='Coalesce(ThisItem.Make, "") & If(IsBlank(ThisItem.Category), "", " · " & ThisItem.Category)'),
        Col("Seats", 150, 'Text(Coalesce(ThisItem.SeatsUsed, 0)) & " of " & Text(Coalesce(ThisItem.SeatsTotal, 0))', bold=True,
            sub='If(Coalesce(ThisItem.SeatsTotal, 0) > 0 && ThisItem.SeatsUsed >= ThisItem.SeatsTotal, "all seats taken", "")'),
        Col("Renewal", 130, fdate("ThisItem.ExpiryDate"), color="cInk2"),
        Col("Annual cost", 120, 'If(IsBlank(ThisItem.AnnualCost), "—", %s)' % money("ThisItem.AnnualCost"), align="Right"),
        Col("Status", 150, st, "pill"),
        Col("", 76, None, "custom", make=edit)], h=378, empty="No licences yet", empty_sub="Add one with + Add Licence."))
    lf = []
    spec = [("Software", "lS", "gSel.Description", 0, 0, 382), ("Vendor", "lV", "gSel.Make", 0, 1, 185),
            ("Licence type", "lT", "gSel.Category", 197, 1, 185), ("Seats bought", "lN", 'Text(Coalesce(gSel.SeatsTotal, 0))', 0, 2, 185),
            ("Seats in use", "lU", 'Text(Coalesce(gSel.SeatsUsed, 0))', 197, 2, 185),
            ("Annual cost (₹)", "lC", 'Text(Coalesce(gSel.AnnualCost, 0))', 0, 3, 185), ("Notes", "lO", "gSel.Notes", 0, 5, 382)]
    for label, n, d, x, r, w in spec:
        lf += field(n + K, label, 24 + x, 84 + r * 66, w, lambda nm, xx, yy, ww, hh, dd_=d, nn=n: inp(
            nm, xx, yy, ww, hh, default=dd_, number=nn in ("lN", "lU", "lC")), req=n == "lS")
    lf += field("lE" + K, "Renewal date", 221, 84 + 3 * 66, 185, lambda nm, x, y, w, h: date(nm, x, y, w, h,
                                                                                           default='Coalesce(gSel.ExpiryDate, DateAdd(Today(), 365, TimeUnit.Days))'))
    rec = ('{Description: Trim(lS%(K)s.Text), Make: Trim(lV%(K)s.Text), Supplier: Trim(lV%(K)s.Text), Category: Trim(lT%(K)s.Text), '
           'SeatsTotal: IfError(Value(lN%(K)s.Text), 0), SeatsUsed: IfError(Value(lU%(K)s.Text), 0), AnnualCost: IfError(Value(lC%(K)s.Text), 0), '
           'ExpiryDate: %(d)s, Notes: Trim(lO%(K)s.Text)}' % {"K": K, "d": noon("lE%s.SelectedDate" % K)})
    save = ('If(IsBlank(Trim(lS%(K)s.Text)), Notify("Type the software name.", NotificationType.Error), Set(gBusy, true); '
            'If(gEditId = 0, Collect(LabItems, Patch(%(rec)s, {Title: %(no)s, Lab: gLab, Kind: "Licence", UOM: "NO", OnHand: 0, Reserved: 0, '
            'Active: "Yes"})), Patch(LabItems, LookUp(LabItems, ID = gEditId), %(rec)s)); %(load)s; Set(gBusy, false); Set(gPanel, ""); '
            'Notify("Licence saved.", NotificationType.Success))'
            % {"K": K, "rec": rec, "load": LOAD_ITEMS,
               "no": '"LIC-" & Text(CountRows(Filter(colItems, Kind = "Licence")) + 1, "000") & "-" & Text(Now(), "ss")'})
    foot = [btn("lX" + K, '"Cancel"', 24, 646, 120, 40, 'Set(gPanel, "")', kind="secondary"),
            btn("lGo" + K, '"Save Licence"', 156, 646, 250, 40, save, disabled="gBusy")]
    over = drawer("Li" + K, 'If(gEditId = 0, "Add Licence", "Edit Licence")', lf, 'gPanel = "lic"', foot=foot)
    right = [btn("add" + K, '"+  Add Licence"', "Parent.Width - 170", 30, 170, 40,
                 'Set(gSel, LookUp(colItems, false)); Set(gEditId, 0); Set(gPanel, "lic")', size=11, visible=ADMIN)]
    content = [head(K, "gLabRec.LabName", '"Software Licences"', '"Seats, renewal dates and yearly cost of every licence the lab pays for"',
                    right=right), k, tbl]
    shell(K, "scrLic", "lic", content, overlay=over, on_visible='If(IsBlank(gLab), Navigate(scrLabs, ScreenTransition.None))')


# ============================================================================================== 3D print jobs
def scr_print():
    K = "Pj"
    mats = 'Sort(Filter(colItems, Kind = "Material" && Active <> "No"), OnHand / Max(1, Coalesce(ReorderLevel, 1)), SortOrder.Ascending)'
    mrow = [
        btn("mB" + K, '""', 0, 0, "Parent.TemplateWidth - 14", 96, "false", kind="ghost", radius=OPT["radius"],
            extra={"DisplayMode": "DisplayMode.Disabled", "DisabledFill": "cPanel", "DisabledBorderColor": "cFrame",
                   "Fill": "cPanel", "BorderColor": "cFrame", "BorderThickness": OPT["frame"]}),
        lbl("mN" + K, "ThisItem.Description", 16, 10, "Parent.TemplateWidth - 44", 22, size=11, bold=True),
        lbl("mT" + K, 'ThisItem.Title & If(IsBlank(ThisItem.Location), "", " · " & ThisItem.Location)', 16, 30, "Parent.TemplateWidth - 44", 18,
            size=9, color="cInk3"),
        H("mQ" + K, 'Text(ThisItem.OnHand, "#,##0.##") & " " & Lower(ThisItem.UOM)', 16, 50, 160, 26, size=16),
        rect("mBb" + K, 16, 80, "Parent.TemplateWidth - 46", 6, "cLine2"),
        rect("mBf" + K, 16, 80, "Max(4, (Parent.TemplateWidth - 46) * Min(1, ThisItem.OnHand / Max(1, 2 * Coalesce(ThisItem.ReorderLevel, 1))))", 6,
             "If(ThisItem.OnHand <= 0, cStop, ThisItem.OnHand <= Coalesce(ThisItem.ReorderLevel, 0), cWarn, cOk)")]
    matg = sec("mt" + K, 100, [gallery("mt%sGal" % K, 0, 0, W + 14, 100, 'FirstN(%s, 4)' % mats, 100, mrow, extra={"WrapCount": 4,
                                                                                                             "ShowScrollbar": "false"}),
                               lbl("mtE" + K, '"No materials yet: add filament or resin on the Stock page (Kind = Material)."', 0, 30, W, 30,
                                   size=11, color="cInk3", visible='CountRows(%s) = 0' % mats)])
    cond = ('(gChip = "all" || (gChip = "active" && JobStatus in ["QUEUED", "PRINTING", "DONE"]) || (gChip = "done" && JobStatus = "COLLECTED") '
            '|| (gChip = "mine" && RequestedByEmail = gMe))')
    items = 'Sort(Filter(LabPrintJobs, Lab = gLab), Title, SortOrder.Descending)'
    items = 'Filter(%s, %s)' % (items, cond)
    nxt = lambda n, x, w, h: [
        btn(n + "a", 'Switch(ThisItem.JobStatus, "QUEUED", "Start", "PRINTING", "Done", "DONE", "Collected", "")', x, (h - 30) / 2, 84, 30,
            'Set(gJob, ThisItem); Set(gPanel, "job")', size=9,
            visible='gIsAdmin && ThisItem.JobStatus in ["QUEUED", "PRINTING", "DONE"]')]
    q_tbl = card("cdQ" + K, '"Print queue · " & CountRows(pjT%sGal.AllItems)' % K, 440, table("pjT" + K, items, [
        Col("Job", 150, "ThisItem.Title", "key", sub=fdate("ThisItem.DateRaised")),
        Col("What", None, "ThisItem.JobName", sub='Text(ThisItem.Quantity) & " pc · need by " & ' + fdate("ThisItem.NeededBy")),
        Col("Requested by", 170, "ThisItem.RequestedByName"),
        Col("Printer · material", 190, 'Coalesce(ThisItem.Printer, "Not set")', sub="ThisItem.Material"),
        Col("Status", 130, "ThisItem.JobStatus", "pill"),
        Col("Progress", 96, 'If(ThisItem.JobStatus = "PRINTING", Text(Coalesce(ThisItem.Progress, 0)) & " %", "")', color="cSteel", bold=True),
        Col("", 92, None, "custom", make=nxt)], h=388, onrow='Set(gJob, ThisItem); Set(gPanel, "jobview")', go_w="Parent.TemplateWidth - 96",
        empty="Nothing in the queue", empty_sub="Anyone can add a job with + New Print Request."), title_formula=True)
    filt = sec("fl" + K, 40, chips(K, "gChip", [("active", "Active"), ("mine", "Mine"), ("done", "Collected"), ("all", "All")], 0, 5))
    # ---- new job drawer (anyone)
    mat_names = 'ForAll(Filter(colItems, Kind = "Material" && Active <> "No"), {Value: Title & "  ·  " & Description})'
    nj = []
    nj += field("njN" + K, "What to print", 24, 84, 382, lambda n, x, y, w, h: inp(n, x, y, w, h, hint="e.g. Harness clip, 3 variants"), req=True)
    nj += field("njQ" + K, "Quantity", 24, 150, 120, lambda n, x, y, w, h: inp(n, x, y, w, h, number=True, default='"1"'))
    nj += field("njD" + K, "Needed by", 156, 150, 250, lambda n, x, y, w, h: date(n, x, y, w, h, default="DateAdd(Today(), 3, TimeUnit.Days)"))
    nj += field("njM" + K, "Material", 24, 216, 382, lambda n, x, y, w, h: dd(n, x, y, w, h, prepend('"Lab will choose"', mat_names)))
    nj += field("njF" + K, "Link to the model file (SharePoint / Teams)", 24, 282, 382, lambda n, x, y, w, h: inp(n, x, y, w, h, hint="https://…"))
    nj += field("njO" + K, "Notes (finish, infill, colour)", 24, 348, 382, lambda n, x, y, w, h: inp(n, x, y, w, h, mode="multi"), h=90)
    new_job = ('If(IsBlank(Trim(njN%(K)s.Text)), Notify("Say what to print.", NotificationType.Error), Set(gBusy, true); '
               'With({no: %(no)s}, Collect(LabPrintJobs, {Title: no, Lab: gLab, JobName: Trim(njN%(K)s.Text), RequestedByEmail: gMe, '
               'RequestedByName: gMeName, Material: If(njM%(K)s.Selected.Value = "Lab will choose", "", First(Split(njM%(K)s.Selected.Value, "  ·  ")).Value), '
               'Quantity: Max(1, IfError(Value(njQ%(K)s.Text), 1)), NeededBy: %(need)s, JobStatus: "QUEUED", Progress: 0, MaterialUsed: 0, '
               'FileLink: Trim(njF%(K)s.Text), Notes: Trim(njO%(K)s.Text), DateRaised: Now(), LastUpdatedBy: gMeName}); '
               'Collect(colMyJobs, LookUp(LabPrintJobs, Title = no)); Set(gBusy, false); Set(gPanel, ""); '
               'Notify(no & " is in the queue.", NotificationType.Success)))'
               % {"K": K, "no": next_no("LabPrintJobs", "PJ"), "need": noon("njD%s.SelectedDate" % K)})
    # ---- job drawer (lab admin moves it on)
    printers = 'ForAll(Filter(colItems, Kind = "Equipment" && Active <> "No"), {Value: Description})'
    jb = [lbl("jbN" + K, 'gJob.Title & " · " & gJob.JobName', 24, 78, 382, 44, size=12, bold=True, wrap=True),
          lbl("jbR" + K, '"For " & gJob.RequestedByName & If(IsBlank(gJob.FileLink), "", " · file: " & gJob.FileLink)', 24, 122, 382, 40,
              size=10, color="cInk3", wrap=True, valign="Top")]
    jb += field("jbP" + K, "Printer", 24, 168, 382, lambda n, x, y, w, h: dd(n, x, y, w, h, prepend('Coalesce(gJob.Printer, "Choose a printer")', printers)))
    jb += field("jbG" + K, "Progress (%)", 24, 234, 185, lambda n, x, y, w, h: inp(n, x, y, w, h, number=True, default="Text(Coalesce(gJob.Progress, 0))"))
    jb += field("jbU" + K, "Material used (in its unit)", 221, 234, 185, lambda n, x, y, w, h: inp(n, x, y, w, h, number=True,
                                                                                               default="Text(Coalesce(gJob.MaterialUsed, 0))"))
    jb += [lbl("jbH" + K, '"Done takes the material used out of stock (" & Coalesce(gJob.Material, "no material set") & ")."', 24, 300, 382, 40,
               size=10, color="cInk3", wrap=True)]
    upd = lambda status, extra='': ('Set(gBusy, true); Patch(LabPrintJobs, LookUp(LabPrintJobs, Title = gJob.Title), {JobStatus: "%s", '
                                    'Printer: If(jbP%s.Selected.Value = "Choose a printer", gJob.Printer, jbP%s.Selected.Value), '
                                    'Progress: %s, LastUpdatedBy: gMeName%s}); ' % (status, K, K, "100" if status in ("DONE", "COLLECTED") else
                                                                                    "Min(100, Max(0, IfError(Value(jbG%s.Text), 0)))" % K, extra))
    done = (upd("DONE", ", MaterialUsed: IfError(Value(jbU%s.Text), 0)" % K) +
            'With({it: LookUp(LabItems, Lab = gLab && Title = gJob.Material), u: IfError(Value(jbU%(K)s.Text), 0)}, If(!IsBlank(it) && u > 0, '
            'Patch(LabItems, it, {OnHand: Max(0, it.OnHand - u)}); %(move)s)); %(load)s; Set(gBusy, false); Set(gPanel, ""); '
            'Notify(gJob.Title & " is done. Tell the requester it can be collected.", NotificationType.Success)'
            % {"K": K, "load": LOAD_ITEMS, "move": move("it.Title", '"ISSUE"', "u", "gJob.Title", '"3D print " & gJob.JobName', "Coalesce(it.UnitCost, 0)")})
    jb_foot = [
        btn("jbC" + K, '"Cancel Job"', 24, 600, 120, 36, upd("CANCELLED") + 'Set(gBusy, false); Set(gPanel, ""); Notify(gJob.Title & " cancelled.", NotificationType.Warning)',
            kind="danger", size=10, visible='gJob.JobStatus in ["QUEUED", "PRINTING"]'),
        btn("jbS" + K, '"Save Progress"', 156, 600, 250, 36, upd("PRINTING") + 'Set(gBusy, false); Notify("Progress saved.", NotificationType.Success)',
            kind="secondary", size=10, visible='gJob.JobStatus = "PRINTING"'),
        btn("jbGo" + K, 'Switch(gJob.JobStatus, "QUEUED", "Start Printing", "PRINTING", "Mark Done", "DONE", "Mark Collected", "Close")',
            24, 646, 382, 40, 'Switch(gJob.JobStatus, "QUEUED", %s, "PRINTING", %s, "DONE", %s, Set(gPanel, ""))'
            % (upd("PRINTING") + 'Set(gBusy, false); Set(gPanel, ""); Notify(gJob.Title & " is printing.", NotificationType.Success)', done,
               upd("COLLECTED") + 'Set(gBusy, false); Set(gPanel, ""); Notify(gJob.Title & " collected.", NotificationType.Success)'),
            disabled="gBusy")]
    jv = [lbl("jvN" + K, 'gJob.Title & " · " & gJob.JobName', 24, 78, 382, 44, size=12, bold=True, wrap=True),
          pill("jvS" + K, 24, 126, 140, "gJob.JobStatus"),
          lbl("jvD" + K, '"Requested by " & gJob.RequestedByName & " on " & ' + fdate("gJob.DateRaised") + ' & Char(10) & "Needed by " & ' +
              fdate("gJob.NeededBy") + ' & Char(10) & "Quantity " & gJob.Quantity & " · material " & Coalesce(gJob.Material, "lab will choose") & '
              'Char(10) & "Printer " & Coalesce(gJob.Printer, "not set") & Char(10) & Char(10) & Coalesce(gJob.Notes, "")',
              24, 164, 382, 200, size=11, color="cInk2", wrap=True, valign="Top"),
          btn("jvL" + K, '"Open Model File"', 24, 380, 200, 36, "Launch(gJob.FileLink)", kind="secondary", size=10,
              visible="!IsBlank(gJob.FileLink)")]
    jv_foot = [btn("jvC" + K, '"Cancel My Request"', 24, 646, 382, 40,
                   upd("CANCELLED").replace("jbP%s.Selected.Value = \"Choose a printer\"" % K, "true") + 'Set(gBusy, false); Set(gPanel, ""); Notify("Cancelled.", NotificationType.Warning)',
                   kind="danger", visible='gJob.RequestedByEmail = gMe && gJob.JobStatus = "QUEUED"')]
    over = (drawer("Nj" + K, '"New Print Request"', nj, 'gPanel = "new"', foot=[
        btn("njX" + K, '"Cancel"', 24, 646, 120, 40, 'Set(gPanel, "")', kind="secondary"),
        btn("njGo" + K, '"Send to the Queue"', 156, 646, 250, 40, new_job, disabled="gBusy")])
            + drawer("Jb" + K, '"Update Job"', jb, 'gPanel = "job"', foot=jb_foot)
            + drawer("Jv" + K, '"Print Job"', jv, 'gPanel = "jobview"', foot=jv_foot))
    right = [btn("new" + K, '"+  New Print Request"', "Parent.Width - 210", 30, 210, 40, 'Set(gPanel, "new")', size=11)]
    content = [head(K, "gLabRec.LabName", '"Print Jobs"', '"Request a print, follow it on the printer, collect it when it is done"',
                    right=right), matg, filt, q_tbl]
    shell(K, "scrPrint", "print", content, overlay=over,
          on_visible='Set(gChip, "active"); Set(gJob, LookUp(LabPrintJobs, false)); If(IsBlank(gLab), Navigate(scrLabs, ScreenTransition.None))')


# ============================================================================================== purchasing
STAGE_NEXT = [("REQUIRED", "PR RAISED", "Raise PR"), ("PR RAISED", "APPROVED", "Approve PR"), ("APPROVED", "PO RAISED", "Raise PO"),
              ("PO RAISED", "DELIVERED", "Delivered"), ("DELIVERED", "RECEIVED", "Receive")]


def scr_purch():
    K = "Pu"
    open_ = 'Stage in ["REQUIRED", "PR RAISED", "APPROVED", "PO RAISED", "DELIVERED"]'
    cond = ('(gChip = "all" || (gChip = "open" && %s) || (gChip = "need" && Stage = "REQUIRED") || (gChip = "order" && '
            'Stage in ["PR RAISED", "APPROVED", "PO RAISED"]) || (gChip = "done" && Stage in ["RECEIVED", "REJECTED"]))' % open_)
    items = 'Filter(Sort(Filter(LabPurchasing, Lab = gLab), Title, SortOrder.Descending), %s)' % cond
    nxt_lbl = "Switch(ThisItem.Stage, %s, \"\")" % ", ".join('"%s", "%s"' % (a, l) for a, _, l in STAGE_NEXT)
    acts = lambda n, x, w, h: [
        btn(n + "n", nxt_lbl, x, (h - 30) / 2, 96, 30, 'Set(gPur, ThisItem); Set(gPanel, "next")', size=9,
            visible='gIsAdmin && ThisItem.Stage in ["REQUIRED", "PR RAISED", "APPROVED", "PO RAISED", "DELIVERED"]'),
        btn(n + "e", '"Edit"', x + 102, (h - 30) / 2, 52, 30, 'Set(gPur, ThisItem); Set(gEditId, ThisItem.ID); Set(gPanel, "edit")',
            kind="ghost", size=9, visible=ADMIN)]
    cnt = lambda c: 'CountRows(Filter(LabPurchasing, Lab = gLab && %s))' % c
    tbl = card("cdT" + K, '"Purchasing · " & CountRows(puT%sGal.AllItems)' % K, 520, table("puT" + K, items, [
        Col("Line", 150, "ThisItem.Title", "key", sub="ThisItem.Kind"),
        Col("What", None, "ThisItem.Summary", sub='If(IsBlank(ThisItem.PartNo), "", ThisItem.PartNo & " · ") & "qty " & Text(ThisItem.Qty, "#,##0.##")'),
        Col("For request", 130, 'Coalesce(ThisItem.RequestNo, "—")', color="cInk2"),
        Col("PR / PO", 140, 'Coalesce(ThisItem.PRNumber, "—")', sub='Coalesce(ThisItem.PONumber, "")'),
        Col("Vendor", 140, 'Coalesce(ThisItem.Vendor, "—")', sub='If(Coalesce(ThisItem.Amount, 0) > 0, %s, "")' % money("ThisItem.Amount")),
        Col("Stage", 130, "ThisItem.Stage", "pill"),
        Col("", 162, None, "custom", make=acts)], h=468, onrow='Set(gPur, ThisItem); Set(gEditId, ThisItem.ID); Set(gPanel, "edit")',
        go_w="Parent.TemplateWidth - 168", empty="Nothing to buy", empty_sub="Short lines of reserved requests land here by themselves."),
        title_formula=True)
    filt = sec("fl" + K, 40, chips(K, "gChip", [("open", "Open"), ("need", "To order"), ("order", "On order"), ("done", "Closed"), ("all", "All")],
                                   0, 5, counts=[cnt(open_), cnt('Stage = "REQUIRED"'), cnt('Stage in ["PR RAISED", "APPROVED", "PO RAISED"]'),
                                                 cnt('Stage in ["RECEIVED", "REJECTED"]'), cnt("true")]))
    # ---- next-stage drawer
    to = 'Switch(gPur.Stage, %s, "")' % ", ".join('"%s", "%s"' % (a, b) for a, b, _ in STAGE_NEXT)
    nx = [lbl("nxN" + K, 'gPur.Title & " · " & gPur.Summary', 24, 78, 382, 44, size=12, bold=True, wrap=True),
          lbl("nxS" + K, '"Moves to: " & Coalesce(LookUp(nfPill, K = %s).D, %s)' % (to, to), 24, 124, 382, 24, size=12, bold=True, color="cJcb")]
    nx += field("nxR" + K, "PR number", 24, 160, 185, lambda n, x, y, w, h: inp(n, x, y, w, h, default="gPur.PRNumber"))
    nx += field("nxO" + K, "PO number", 221, 160, 185, lambda n, x, y, w, h: inp(n, x, y, w, h, default="gPur.PONumber"))
    nx += field("nxV" + K, "Vendor", 24, 226, 250, lambda n, x, y, w, h: inp(n, x, y, w, h, default="gPur.Vendor"))
    nx += field("nxA" + K, "Amount (₹)", 286, 226, 120, lambda n, x, y, w, h: inp(n, x, y, w, h, number=True, default="Text(Coalesce(gPur.Amount, 0))"))
    nx += [lbl("nxH" + K, 'If(gPur.Stage = "DELIVERED", "Receive adds " & Text(gPur.Qty) & " to stock of " & Coalesce(gPur.PartNo, gPur.Summary) & '
                          '" (a new part is created in the lab list if needed).", "")', 24, 300, 382, 60, size=10, color="cInk3", wrap=True, valign="Top")]
    base = ('Patch(LabPurchasing, LookUp(LabPurchasing, ID = gPur.ID), {Stage: %s, PRNumber: Trim(nxR%s.Text), PONumber: Trim(nxO%s.Text), '
            'Vendor: Trim(nxV%s.Text), Amount: IfError(Value(nxA%s.Text), 0)})' % (to, K, K, K, K))
    receive = ('With({pn: Coalesce(gPur.PartNo, Upper(Trim(gPur.Summary)))}, With({it: LookUp(LabItems, Lab = gLab && Title = pn)}, '
               'If(IsBlank(it), Collect(LabItems, {Title: pn, Lab: gLab, Kind: "Part", Description: gPur.Summary, UOM: "NO", OnHand: gPur.Qty, '
               'Reserved: 0, Active: "Yes", UnitCost: If(gPur.Qty > 0 && Coalesce(gPur.Amount, 0) > 0, gPur.Amount / gPur.Qty, 0)}), '
               'Patch(LabItems, it, {OnHand: it.OnHand + gPur.Qty})); %s))' %
               move("pn", '"RECEIPT"', "gPur.Qty", 'Coalesce(Trim(nxO%s.Text), gPur.Title)' % K, '"Received against " & gPur.Title'))
    do_next = ('Set(gBusy, true); %s; If(gPur.Stage = "DELIVERED", %s); %s; Set(gBusy, false); Set(gPanel, ""); '
               'Notify(gPur.Title & " moved on.", NotificationType.Success)' % (base, receive, LOAD_ITEMS))
    # ---- edit / new drawer
    ed = []
    ed += field("edK" + K, "Kind", 24, 84, 185, lambda n, x, y, w, h: dd(n, x, y, w, h, '["MATERIAL", "NEW PART", "SERVICE"]',
                                                                       default='Coalesce(gPur.Kind, "MATERIAL")'))
    ed += field("edG" + K, "Stage", 221, 84, 185, lambda n, x, y, w, h: dd(n, x, y, w, h, "nfStages", default='Coalesce(gPur.Stage, "REQUIRED")'))
    ed += field("edS" + K, "What is needed", 24, 150, 382, lambda n, x, y, w, h: inp(n, x, y, w, h, default="gPur.Summary",
                                                                                   hint="Part name, make, model, spec"), req=True)
    ed += field("edP" + K, "Part number (if known)", 24, 216, 250, lambda n, x, y, w, h: inp(n, x, y, w, h, default="gPur.PartNo", font=MONO))
    ed += field("edQ" + K, "Quantity", 286, 216, 120, lambda n, x, y, w, h: inp(n, x, y, w, h, number=True, default='Text(Coalesce(gPur.Qty, 1))'))
    ed += field("edR" + K, "For request (optional)", 24, 282, 185, lambda n, x, y, w, h: inp(n, x, y, w, h, default="gPur.RequestNo"))
    ed += field("edE" + K, "Expected by", 221, 282, 185, lambda n, x, y, w, h: date(n, x, y, w, h, default='Coalesce(gPur.ExpectedDate, DateAdd(Today(), 14, TimeUnit.Days))'))
    ed += field("edN" + K, "Notes", 24, 348, 382, lambda n, x, y, w, h: inp(n, x, y, w, h, default="gPur.Notes", mode="multi"), h=80)
    rec = ('{Kind: edK%(K)s.Selected.Value, Stage: edG%(K)s.Selected.Value, Summary: Trim(edS%(K)s.Text), PartNo: Upper(Trim(edP%(K)s.Text)), '
           'Qty: Max(0, IfError(Value(edQ%(K)s.Text), 1)), RequestNo: Upper(Trim(edR%(K)s.Text)), ExpectedDate: %(d)s, Notes: Trim(edN%(K)s.Text)}'
           % {"K": K, "d": noon("edE%s.SelectedDate" % K)})
    save = ('If(IsBlank(Trim(edS%(K)s.Text)), Notify("Say what is needed.", NotificationType.Error), Set(gBusy, true); '
            'If(gEditId = 0, Collect(LabPurchasing, Patch(%(rec)s, {Title: %(no)s, Lab: gLab, RaisedByName: gMeName, DateRaised: Now()})), '
            'Patch(LabPurchasing, LookUp(LabPurchasing, ID = gEditId), %(rec)s)); Set(gBusy, false); Set(gPanel, ""); '
            'Notify("Saved.", NotificationType.Success))' % {"K": K, "rec": rec, "no": next_no("LabPurchasing", "PUR")})
    over = (drawer("Nx" + K, '"Next Stage"', nx, 'gPanel = "next"', foot=[
        btn("nxX" + K, '"Cancel"', 24, 646, 120, 40, 'Set(gPanel, "")', kind="secondary"),
        btn("nxGo" + K, 'Coalesce(LookUp(nfPill, K = %s).D, "Save")' % to, 156, 646, 250, 40, do_next, disabled="gBusy")])
            + drawer("Ed" + K, 'If(gEditId = 0, "Request a Purchase", "Edit Purchase Line")', ed, 'gPanel = "edit"', foot=[
                btn("edX" + K, '"Cancel"', 24, 646, 120, 40, 'Set(gPanel, "")', kind="secondary"),
                btn("edGo" + K, '"Save"', 156, 646, 250, 40, save, disabled="gBusy",
                    visible="gIsAdmin || gEditId = 0")]))
    right = [btn("new" + K, '"+  Request a Purchase"', "Parent.Width - 214", 30, 214, 40,
                 'Set(gPur, LookUp(LabPurchasing, false)); Set(gEditId, 0); Set(gPanel, "edit")', size=11)]
    content = [head(K, "gLabRec.LabName", '"Purchasing"', '"Everything to buy: shortfalls, new parts and services, from PR to receipt"',
                    right=right), filt, tbl]
    shell(K, "scrPurch", "purch", content, overlay=over,
          on_visible='Set(gChip, "open"); Set(gPur, LookUp(LabPurchasing, false)); If(IsBlank(gLab), Navigate(scrLabs, ScreenTransition.None))')


# ============================================================================================== stock transactions
def scr_ledger():
    K = "Lg"
    items = ('Filter(FirstN(Sort(Filter(LabMoves, Lab = gLab), MoveDate, SortOrder.Descending), 500), (gChip = "all" || MoveType = gChip) && '
             '(IsBlank(gQ) || gQ in PartNo || gQ in Reference || gQ in ByName || gQ in Reason))')
    sign = 'If(ThisItem.MoveType in ["ISSUE", "SCRAP", "ADJUST-"], -1, ThisItem.MoveType = "CALIBRATION", 0, 1)'
    tbl = card("cdT" + K, '"Latest movements · " & CountRows(lgT%sGal.AllItems)' % K, 600, table("lgT" + K, items, [
        Col("Date", 130, 'Text(ThisItem.MoveDate, "dd-mmm-yyyy")', color="cInk2", sub='Text(ThisItem.MoveDate, "hh:mm")'),
        Col("Part", None, "ThisItem.PartNo", "key", sub='LookUp(colItems, PN = Upper(ThisItem.PartNo)).Description'),
        Col("Type", 130, "ThisItem.MoveType", "pill"),
        Col("Qty", 90, 'If(%s < 0, "−", %s > 0, "+", "") & Text(ThisItem.Qty, "#,##0.##")' % (sign, sign), align="Right", bold=True,
            color="If(%s < 0, cStop, %s > 0, cOk, cInk3)" % (sign, sign)),
        Col("Reference", 150, 'Coalesce(ThisItem.Reference, "—")', sub="ThisItem.Reason"),
        Col("By", 170, 'Coalesce(ThisItem.ByName, ThisItem.ByEmail)')], h=548, empty="No movements"), title_formula=True)
    filt = sec("fl" + K, 40, chips(K, "gChip", [("all", "All"), ("RECEIPT", "Receipts"), ("ISSUE", "Issues"), ("RETURN", "Returns"),
                                                ("ADJUST+", "Adjust +"), ("ADJUST-", "Adjust −"), ("SCRAP", "Scrap")], 0, 5) +
                   [inp("q" + K, "Parent.Width - 300", 2, 300, 36, default="gQ", hint="Search part, reference, person",
                        onchange="Set(gQ, Trim(Self.Text))", extra={"DelayOutput": "true"})])
    content = [head(K, "gLabRec.LabName", '"Stock Transactions"', '"Every unit in and out (latest 500). Nothing here can be edited."'), filt, tbl]
    shell(K, "scrLedger", "ledger", content, on_visible='Set(gChip, "all"); Set(gQ, ""); If(IsBlank(gLab), Navigate(scrLabs, ScreenTransition.None))')


# ============================================================================================== job costing (EDS)
def setting(key, default):
    return 'Coalesce(IfError(Value(LookUp(colSet, Title = "%s").SettingValue), %s), %s)' % (key, default, default)


COST = ('With({c: IfError(Value(jcC%(K)s.Text), 0), mat: Sum(colInvLines, Qty * UnitCost)}, With({h: c / Max(0.1, %(cph)s)}, '
        '{ckt: c, hours: h, mach: (%(dep)s / Max(1, %(std)s)) * h, man: %(rate)s * h, elec: %(kwh)s * h, mat: mat, trn: %(trn)s}))')


def scr_cost():
    K = "Jc"
    cost = COST % {"K": K, "cph": setting("CircuitsPerHour", 7.5), "dep": setting("MachineDepreciationPA", 41800),
                   "std": setting("StandardHoursPA", 3600), "rate": setting("ManpowerRatePerHour", 1239),
                   "kwh": setting("ElectricityPerHour", 10), "trn": setting("TransportFlat", 200)}
    asm = "(x.mach + x.man + x.elec)"
    tot = "(x.mat + x.mach + x.man + x.elec + x.trn)"
    load_req = ('ClearCollect(colInvLines, ForAll(Filter(LabRequestLines, RequestNo = jcR%(K)s.Selected.Value && QtyReleased > 0) As L, '
                '{Sr: L.Sr, PartNo: L.PartNo, Description: L.Description, Qty: L.QtyReleased, UnitCost: Coalesce(L.UnitCost, 0)})); '
                'With({r: LookUp(LabRequests, Title = jcR%(K)s.Selected.Value)}, Set(gInvHdr, {RequestNo: r.Title, ToName: r.RaisedByName, '
                'BusinessUnit: r.BusinessUnit, HarnessPartNo: r.HarnessPartNo, JobDescription: Coalesce(r.Scope, r.Machine), '
                'NoOfCircuits: Coalesce(r.NoOfCircuits, 0)})); Reset(jcC%(K)s); Reset(jcT%(K)s); Reset(jcD%(K)s)' % {"K": K})
    open_inv = ('Set(gInvNo, ThisItem.Title); Set(gInvHdr, {RequestNo: ThisItem.RequestNo, ToName: ThisItem.ToName, '
                'BusinessUnit: ThisItem.BusinessUnit, HarnessPartNo: ThisItem.HarnessPartNo, JobDescription: ThisItem.JobDescription, '
                'NoOfCircuits: ThisItem.NoOfCircuits}); ClearCollect(colInvLines, IfError(ForAll(Table(ParseJSON(ThisItem.LinesJson)) As X, '
                '{Sr: Value(X.Value.Sr), PartNo: Text(X.Value.PartNo), Description: Text(X.Value.Description), Qty: Value(X.Value.Qty), '
                'UnitCost: Value(X.Value.UnitCost)}), Filter(colInvLines, false))); Reset(jcC%(K)s); Reset(jcT%(K)s); Reset(jcD%(K)s)' % {"K": K})
    lst = card("cdI" + K, "Job cards", 600, table("ivT" + K, 'Sort(Filter(LabInvoices, Lab = gLab), Title, SortOrder.Descending)', [
        Col("Job card", None, "ThisItem.Title", "key", sub='Coalesce(ThisItem.RequestNo, "")'),
        Col("Total", 96, money("ThisItem.TotalCost"), align="Right", bold=True),
        Col("", 84, "ThisItem.InvStatus", "pill")], h=548, w=360, onrow=open_inv, empty="No job cards yet"))
    lst.props["FillPortions"] = 34
    reqs = prepend('Coalesce(gInvHdr.RequestNo, "Choose a request")', 'ForAll(Sort(Filter(colReq, Status in ["ISSUED", "COMPLETED", '
                   '"PART ISSUED"]), Title, SortOrder.Descending), {Value: Title})')
    ed = []
    ed += field("jcR" + K, "Request", 20, 64, 250, lambda n, x, y, w, h: dd(n, x, y, w, h, reqs))
    ed += [btn("jcL" + K, '"Load Issued Lines"', 282, 84, 160, 36, load_req, kind="secondary", size=10)]
    ed += field("jcT" + K, "To (name)", 20, 130, 210, lambda n, x, y, w, h: inp(n, x, y, w, h, default="gInvHdr.ToName"))
    ed += field("jcB" + K, "Business unit", 240, 130, 150, lambda n, x, y, w, h: inp(n, x, y, w, h, default="gInvHdr.BusinessUnit"))
    ed += field("jcC" + K, "No. of circuits", 400, 130, 120, lambda n, x, y, w, h: inp(n, x, y, w, h, number=True,
                                                                                    default="Text(Coalesce(gInvHdr.NoOfCircuits, 0))"))
    ed += field("jcD" + K, "Job description", 530, 130, 152, lambda n, x, y, w, h: inp(n, x, y, w, h, default="gInvHdr.JobDescription"))
    ed += [gallery("jl%sGal" % K, 20, 200, 662, 190, "colInvLines", 34, [
        lbl("jlA" + K, "ThisItem.PartNo", 0, 0, 170, 34, size=10, bold=True, font=MONO),
        lbl("jlB" + K, "ThisItem.Description", 176, 0, 250, 34, size=10, color="cInk2"),
        lbl("jlC" + K, 'Text(ThisItem.Qty, "#,##0.##") & " × " & ' + money2("ThisItem.UnitCost"), 430, 0, 140, 34, size=10, align="Right"),
        lbl("jlD" + K, money2("ThisItem.Qty * ThisItem.UnitCost"), 574, 0, 86, 34, size=10, bold=True, align="Right"),
        rect("jlL" + K, 0, 33, 662, 1, "cLine")]),
           lbl("jlE" + K, '"Choose a request and press Load Issued Lines."', 20, 240, 662, 30, size=11, color="cInk3", align="Center",
               visible="CountRows(colInvLines) = 0")]
    rows = [("Material", "x.mat"), ("Assembly · " & "" if False else "Assembly", asm), ("Transport", "x.trn")]
    ed += [lbl("jhH" + K, 'With({x: %s}, Text(x.hours, "0.00") & " assembly hours  (" & x.ckt & " circuits ÷ " & %s & " per hour)")' % (cost, setting("CircuitsPerHour", 7.5)),
               20, 400, 662, 22, size=10, color="cInk3")]
    for i, (k, v) in enumerate([("Material", "x.mat"), ("Assembly", asm), ("Transport", "x.trn"), ("Total", tot)]):
        x = 20 + i * 168
        ed += [lbl("jk%d%s" % (i, K), q(k.upper()), x, 428, 160, 16, size=8, bold=True, color="cInk3"),
               H("jv%d%s" % (i, K), 'With({x: %s}, %s)' % (cost, money2(v)), x, 444, 164, 30, size=15 if i < 3 else 17,
                 color="cJcb" if i == 3 else "cInk")]
    lines_json = 'JSON(ForAll(colInvLines As L, {Sr: L.Sr, PartNo: L.PartNo, Description: L.Description, Qty: L.Qty, UnitCost: L.UnitCost}), JSONFormat.Compact)'
    rec = ('With({x: %(cost)s}, {RequestNo: If(jcR%(K)s.Selected.Value = "Choose a request", "", jcR%(K)s.Selected.Value), InvoiceDate: Now(), '
           'ToName: Trim(jcT%(K)s.Text), BusinessUnit: Trim(jcB%(K)s.Text), HarnessPartNo: gInvHdr.HarnessPartNo, JobDescription: Trim(jcD%(K)s.Text), '
           'NoOfCircuits: x.ckt, MaterialCost: x.mat, AssemblyCost: %(asm)s, TransportCost: x.trn, TotalCost: %(tot)s, LinesJson: %(lj)s, '
           'CreatedBy: gMeName})' % {"K": K, "cost": cost, "asm": asm, "tot": tot, "lj": lines_json})
    save = lambda status: ('If(CountRows(colInvLines) = 0, Notify("Load the issued lines of a request first.", NotificationType.Error), '
                           'Set(gBusy, true); If(IsBlank(gInvNo), Set(gInvNo, %(no)s); Collect(LabInvoices, Patch(%(rec)s, {Title: gInvNo, '
                           'Lab: gLab, InvStatus: "%(st)s"})), Patch(LabInvoices, LookUp(LabInvoices, Lab = gLab && Title = gInvNo), Patch(%(rec)s, '
                           '{InvStatus: "%(st)s"}))); Set(gBusy, false); Notify(gInvNo & " saved as %(stl)s.", NotificationType.Success))'
                           % {"no": next_no("LabInvoices", "JC"), "rec": rec, "st": status, "stl": status.lower()})
    edc = card("cdE" + K, 'If(IsBlank(gInvNo), "New job card", gInvNo)', 600, ed, title_formula=True, right=[
        btn("jcN" + K, '"New"', "Parent.Width - 386", 10, 70, 30, 'Set(gInvNo, ""); Set(gInvHdr, {RequestNo: "", ToName: "", BusinessUnit: "", '
            'HarnessPartNo: "", JobDescription: "", NoOfCircuits: 0}); Clear(colInvLines); Reset(jcC%s)' % K, kind="ghost", size=10),
        btn("jcS" + K, '"Save Draft"', "Parent.Width - 310", 10, 96, 30, save("DRAFT"), kind="secondary", size=10, disabled="gBusy"),
        btn("jcI" + K, '"Issue"', "Parent.Width - 206", 10, 80, 30, save("ISSUED"), size=10, disabled="gBusy"),
        btn("jcP" + K, '"Print"', "Parent.Width - 118", 10, 100, 30, 'Navigate(scrJobCard, ScreenTransition.None)', kind="secondary",
            size=10, visible="!IsBlank(gInvNo)")])
    edc.props["FillPortions"] = 66
    cols = box("cols" + K, None, None, None, 600, [lst, edc], fill="cClear", border="cClear", thick=0, auto=True, direction="Horizontal",
               gap=16, extra={"FillPortions": 0, "LayoutMinHeight": 600})
    content = [head(K, "gLabRec.LabName", '"Job Costing"',
                    '"Job card for issued material: material at cost plus assembly from the finance rates in Lab Settings"'), cols]
    shell(K, "scrCost", "cost", content,
          on_visible='ClearCollect(colSet, Filter(LabSettings, Lab = gLab)); If(IsBlank(gLab), Navigate(scrLabs, ScreenTransition.None), '
                     '!IsBlank(gInvReq), Set(gInvNo, ""); Set(gInvHdr, {RequestNo: gInvReq, ToName: "", BusinessUnit: "", HarnessPartNo: "", '
                     'JobDescription: "", NoOfCircuits: 0}); Set(gInvReq, ""))')


def scr_jobcard():
    """Printable white job card (Print() prints the screen; the buttons hide while printing)."""
    K = "Jp"
    inv = 'LookUp(LabInvoices, Lab = gLab && Title = gInvNo)'
    ink, mute = "RGBA(20, 20, 20, 1)", "RGBA(110, 110, 110, 1)"
    kids = [rect("pg" + K, 0, 0, 1366, 768, "RGBA(255, 255, 255, 1)"),
            img("lg" + K, 60, 36, 84, 45, "imgLogo"),
            lbl("t" + K, '"Job Card"', 160, 34, 600, 34, size=20, bold=True, color=ink),
            lbl("s" + K, '"JCB Design Centre, Pune · " & gLabRec.LabName', 160, 66, 600, 20, size=10, color=mute),
            lbl("n" + K, 'gInvNo & "   ·   " & Text(%s.InvoiceDate, "dd-mmm-yyyy") & "   ·   " & Proper(%s.InvStatus)' % (inv, inv),
                700, 40, 606, 24, size=12, bold=True, color=ink, align="Right")]
    kv = [("To", "ToName"), ("Business unit", "BusinessUnit"), ("Request", "RequestNo"), ("Harness", "HarnessPartNo")]
    for i, (k, f) in enumerate(kv):
        kids += [lbl("k%d%s" % (i, K), q(k.upper()), 60 + i * 316, 104, 300, 16, size=8, bold=True, color=mute),
                 lbl("v%d%s" % (i, K), 'Coalesce(%s.%s, "—")' % (inv, f), 60 + i * 316, 120, 300, 22, size=12, color=ink)]
    kids += [lbl("jd" + K, '"Job: " & %s.JobDescription' % inv, 60, 150, 1246, 22, size=11, color=ink),
             rect("hl" + K, 60, 182, 1246, 1, "RGBA(200, 200, 200, 1)")]
    lines = ('IfError(ForAll(Table(ParseJSON(%s.LinesJson)) As X, {PartNo: Text(X.Value.PartNo), Description: Text(X.Value.Description), '
             'Qty: Value(X.Value.Qty), UnitCost: Value(X.Value.UnitCost)}), Table({PartNo: "", Description: "", Qty: 0, UnitCost: 0}))' % inv)
    hdr = [("Part number", 60, 220), ("Description", 290, 560), ("Qty", 860, 100), ("Unit cost", 970, 150), ("Amount", 1130, 176)]
    for i, (t, x, w) in enumerate(hdr):
        kids.append(lbl("h%d%s" % (i, K), q(t.upper()), x, 190, w, 22, size=8, bold=True, color=mute, align="Right" if i >= 2 else "Left"))
    kids.append(gallery("ln%sGal" % K, 60, 214, 1246, 330, lines, 30, [
        lbl("a" + K, "ThisItem.PartNo", 0, 0, 220, 30, size=10, color=ink, font=MONO),
        lbl("b" + K, "ThisItem.Description", 230, 0, 560, 30, size=10, color=ink),
        lbl("c" + K, 'Text(ThisItem.Qty, "#,##0.##")', 800, 0, 100, 30, size=10, color=ink, align="Right"),
        lbl("d" + K, money2("ThisItem.UnitCost"), 910, 0, 150, 30, size=10, color=ink, align="Right"),
        lbl("e" + K, money2("ThisItem.Qty * ThisItem.UnitCost"), 1070, 0, 176, 30, size=10, color=ink, align="Right", bold=True),
        rect("f" + K, 0, 29, 1246, 1, "RGBA(230, 230, 230, 1)")]))
    tot = [("Material", "MaterialCost"), ("Assembly (" & "" if False else "Assembly", "AssemblyCost"), ("Transport", "TransportCost"), ("Total", "TotalCost")]
    for i, (k, f) in enumerate([("Material", "MaterialCost"), ("Assembly", "AssemblyCost"), ("Transport", "TransportCost"), ("Total", "TotalCost")]):
        kids += [lbl("tk%d%s" % (i, K), q(k), 960, 556 + i * 28, 170, 26, size=11, bold=i == 3, color=ink, align="Right"),
                 lbl("tv%d%s" % (i, K), money2("%s.%s" % (inv, f)), 1130, 556 + i * 28, 176, 26, size=11 if i < 3 else 13, bold=True,
                     color=ink, align="Right")]
    kids += [lbl("sg1" + K, '"Prepared by: " & %s.CreatedBy' % inv, 60, 690, 400, 22, size=10, color=mute),
             lbl("sg2" + K, '"Checked by (Finance): ______________________"', 520, 690, 420, 22, size=10, color=mute),
             btn("bk" + K, '"‹  Back"', 1060, 704, 110, 40, "Navigate(scrCost, ScreenTransition.None)", kind="secondary", visible="!gPrinting",
                 extra={"Fill": "RGBA(240, 240, 240, 1)", "Color": "RGBA(20, 20, 20, 1)", "BorderColor": "RGBA(200, 200, 200, 1)",
                        "HoverFill": "RGBA(225, 225, 225, 1)", "HoverColor": "RGBA(20, 20, 20, 1)"}),
             btn("pr" + K, '"Print / PDF"', 1180, 704, 126, 40, 'Set(gPrinting, true); Print(); Set(gPrinting, false)', visible="!gPrinting")]
    root = box("root" + K, 0, 0, 1366, 768, kids, fill="RGBA(255, 255, 255, 1)", border="RGBA(255, 255, 255, 1)", thick=0)
    SCREENS.append(("scrJobCard", root, "Set(gPrinting, false)"))


# ============================================================================================== team & roles
def scr_team():
    K = "Tm"
    me = "ThisItem.Title = gMe"
    items = ('Sort(Filter(LabMembers, Lab = gLab || Lab = "ALL"), FullName)')
    items = 'Filter(%s, IsBlank(gQ) || gQ in FullName || gQ in Title || gQ in Role || gQ in Department)' % items
    role_dd = lambda n, x, w, h: [
        dd("tmR" + K, x, (h - 32) / 2, 150, 32, "nfRoles", default="ThisItem.Role", visible=LEAD + " && !(%s)" % me,
           onchange='If(Self.Selected.Value <> ThisItem.Role, Patch(LabMembers, LookUp(LabMembers, ID = ThisItem.ID), '
                    '{Role: Self.Selected.Value}); Notify(ThisItem.FullName & " is now " & Self.Selected.Value & ".", NotificationType.Success))',
           extra={"Size": 10}),
        pill("tmP" + K, x, (h - 24) / 2, 130, "ThisItem.Role", visible="!(%s) || (%s)" % (LEAD + " && !(%s)" % me, me))]
    rm = lambda n, x, w, h: [
        btn("tmX" + K, '"Remove"', x, (h - 30) / 2, 76, 30,
            'Remove(LabMembers, LookUp(LabMembers, ID = ThisItem.ID)); Notify(ThisItem.FullName & " removed from " & gLabRec.LabName & '
            '". They can still open the app as a Member.", NotificationType.Success)', kind="danger", size=9,
            visible="%s && !(%s)" % (LEAD, me))]
    tbl = card("cdT" + K, '"People · " & CountRows(tmT%sGal.AllItems)' % K, 560, table("tmT" + K, items, [
        Col("Person", None, "ThisItem.FullName", "key", sub="ThisItem.Title"),
        Col("Lab", 90, 'If(ThisItem.Lab = "ALL", "All labs", ThisItem.Lab)', color="cInk2"),
        Col("Department", 150, 'Coalesce(ThisItem.Department, "—")', color="cInk2"),
        Col("Role", 170, None, "custom", make=role_dd),
        Col("", 90, None, "custom", make=rm)], h=508, empty="Nobody listed yet",
        empty_sub="Everyone can already use the app as a Member. Add people only to give them a role."), title_formula=True)
    info = sec("in" + K, 56, [box("inB" + K, 0, 0, "Parent.Width", 56, [
        img("inI" + K, 16, 19, 18, 18, "icoShieldCheck"),
        lbl("inT" + K, 'If(gIsLead, "Everyone with a JCB account can open the app, see stock and raise requests. Add people here only to make them '
                       'Lab Admin, Lab Lead or Manager. Changes apply the next time they open the app.", '
                       '"Only the Lab Lead can change roles. Ask " & Coalesce(First(Filter(LabMembers, (Lab = gLab || Lab = "ALL") && '
                       'Role = "Lab Lead")).FullName, "your Lab Lead") & " to add or change someone.")', 44, 0, "Parent.Width - 60", 56, size=11,
            color="cSteel", wrap=True)], fill="cSteelWash", border="cSteelWash", radius=10)])
    # ---- add person drawer
    ad = people_picker(K, 24, 84, 382, "gPick")
    ad += field("adN" + K, "Name", 24, 150, 382, lambda n, x, y, w, h: inp(n, x, y, w, h, default="gPick.Name"), req=True)
    ad += field("adE" + K, "Work email", 24, 216, 382, lambda n, x, y, w, h: inp(n, x, y, w, h, default="gPick.Mail", hint="name@jcb.com"),
                req=True)
    ad += field("adR" + K, "Role", 24, 282, 185, lambda n, x, y, w, h: dd(n, x, y, w, h, '["Lab Admin", "Lab Lead", "Manager", "Member"]'))
    ad += field("adL" + K, "Applies to", 221, 282, 185, lambda n, x, y, w, h: dd(n, x, y, w, h, '[gLabRec.LabName & " only", "All labs"]'))
    ad += field("adD" + K, "Department (optional)", 24, 348, 382, lambda n, x, y, w, h: inp(n, x, y, w, h))
    ad = ad[:2] + ad[3:] + ad[2:3]
    add = ('With({em: Lower(Trim(adE%(K)s.Text)), lab: If(adL%(K)s.Selected.Value = "All labs", "ALL", gLab)}, If(IsBlank(Trim(adN%(K)s.Text)) || '
           '!IsMatch(em, Match.Email), Notify("Enter the name and a valid work email.", NotificationType.Error), '
           '!IsBlank(LookUp(LabMembers, Title = em && Lab = lab)), Notify("Already listed. Change the role in the table.", NotificationType.Warning), '
           'Collect(LabMembers, {Title: em, FullName: Trim(adN%(K)s.Text), Lab: lab, Role: adR%(K)s.Selected.Value, Department: Trim(adD%(K)s.Text), '
           'Active: "Yes"}); Set(gPanel, ""); Notify(Trim(adN%(K)s.Text) & " added as " & adR%(K)s.Selected.Value & ".", NotificationType.Success)))'
           % {"K": K})
    over = drawer("Ad" + K, '"Add a Person"', ad, 'gPanel = "add"', foot=[
        btn("adX" + K, '"Cancel"', 24, 646, 120, 40, 'Set(gPanel, "")', kind="secondary"),
        btn("adGo" + K, '"Add"', 156, 646, 250, 40, add)])
    right = [inp("q" + K, "Parent.Width - 470", 32, 270, 36, default="gQ", hint="Search people", onchange="Set(gQ, Trim(Self.Text))",
                 extra={"DelayOutput": "true"}),
             btn("add" + K, '"+  Add Person"', "Parent.Width - 186", 30, 186, 40, 'Set(gPick, {Name: "", Mail: ""}); Set(gPanel, "add")',
                 size=11, visible=LEAD)]
    content = [head(K, '"Lab admin"', '"Team & Roles"', '"Roles follow the Microsoft sign-in. No passwords, no registration."', right=right),
               info, tbl]
    shell(K, "scrTeam", "team", content, overlay=over,
          on_visible='Set(gQ, ""); Set(gPick, {Name: "", Mail: ""}); If(IsBlank(gLab), Navigate(scrLabs, ScreenTransition.None))')


# ============================================================================================== lab settings
MODULES = [("STOCK", "Stock"), ("REQUESTS", "Requests"), ("EQUIPMENT", "Equipment"), ("LICENCES", "Licences"), ("PRINT", "Print jobs"),
           ("PURCHASING", "Purchasing"), ("COSTING", "Job costing"), ("LEDGER", "Transactions")]


def scr_settings():
    K = "Se"
    lab = 'LookUp(Labs, Title = gLab)'
    f = []
    f += field("sN" + K, "Lab name (tile title)", 20, 64, 250, lambda n, x, y, w, h: inp(n, x, y, w, h, default="gLabRec.LabName"))
    f += field("sF" + K, "Full name", 282, 64, 300, lambda n, x, y, w, h: inp(n, x, y, w, h, default="gLabRec.FullName"))
    f += field("sB" + K, "One-line description", 20, 130, 562, lambda n, x, y, w, h: inp(n, x, y, w, h, default="gLabRec.Blurb"))
    f += [lbl("sM" + K, '"PAGES THIS LAB USES"', 600, 64, 460, 18, size=8, bold=True, color="cInk3")]
    for i, (code, label) in enumerate(MODULES):
        on = '"%s" in gMods' % code
        f.append(btn("sMo%d%s" % (i, K), q(label), 600 + (i % 4) * 116, 86 + (i // 4) * 40, 108, 32,
                     'Set(gMods, If(%s, Substitute(gMods, "%s", ""), gMods & ",%s"))' % (on, code, code), kind="ghost", size=10, radius=16,
                     extra={"Fill": "If(%s, cJcb, cPanel2)" % on, "Color": "If(%s, cOnJcb, cInk2)" % on, "BorderColor": "cLine2",
                            "BorderThickness": 1}))
    save_lab = ('Patch(Labs, %s, {LabName: Trim(sN%s.Text), FullName: Trim(sF%s.Text), Blurb: Trim(sB%s.Text), '
                'Modules: Concat(Filter(Split(gMods, ","), !IsBlank(Value)), Value, ",")}); ClearCollect(colLabs, Sort(Filter(Labs, Active <> "No"), SortOrder)); '
                'Set(gLabRec, LookUp(colLabs, Title = gLab)); Notify("Lab details saved.", NotificationType.Success)' % (lab, K, K, K))
    labc = card("cdLb" + K, "Lab details", 230, f, visible=LEAD, right=[btn("sGo" + K, '"Save"', "Parent.Width - 116", 10, 100, 30, save_lab, size=10)])
    srow = lambda n, x, w, h: [
        inp("svV" + K, x, (h - 32) / 2, 140, 32, default="ThisItem.SettingValue", size=11, disabled="!gIsLead"),
        btn("svS" + K, '"Save"', x + 150, (h - 30) / 2, 64, 30, 'Patch(LabSettings, LookUp(LabSettings, ID = ThisItem.ID), {SettingValue: '
            'Trim(svV%s.Text)}); ClearCollect(colSet, Filter(LabSettings, Lab = gLab)); Notify(ThisItem.Title & " saved.", NotificationType.Success)' % K,
            kind="secondary", size=9, visible=LEAD)]
    setc = card("cdSt" + K, "Settings", 470, table("seT" + K, "Sort(Filter(LabSettings, Lab = gLab), Title)", [
        Col("Setting", 260, "ThisItem.Title", "key"),
        Col("Meaning", None, "ThisItem.Notes", color="cInk2"),
        Col("Value", 230, None, "custom", make=srow)], h=418, empty="No settings for this lab",
        empty_sub="Defaults apply: low stock at the reorder level; cost rates from the finance sheet."), right=[
        btn("sAdd" + K, '"+  Add Setting"', "Parent.Width - 150", 10, 134, 30,
            'Collect(LabSettings, {Title: "NewSetting" & Text(Now(), "hhmmss"), Lab: gLab, SettingValue: "", Notes: "Rename in the list"}); '
            'Notify("Added. Rename the key in the LabSettings list if needed.", NotificationType.Information)', kind="ghost", size=10, visible=LEAD)])
    nl = []
    nl += field("nC" + K, "Code", 20, 64, 110, lambda n, x, y, w, h: inp(n, x, y, w, h, hint="e.g. MAT"))
    nl += field("nN" + K, "Lab name", 140, 64, 220, lambda n, x, y, w, h: inp(n, x, y, w, h, hint="e.g. Materials Lab"))
    nl += field("nF" + K, "Full name", 370, 64, 260, lambda n, x, y, w, h: inp(n, x, y, w, h, hint="e.g. Materials Testing"))
    nl += field("nI" + K, "Icon", 640, 64, 150, lambda n, x, y, w, h: dd(n, x, y, w, h, '["box", "wrench", "layers", "cable", "cpu", "printer"]'))
    add_lab = ('With({c: Upper(Trim(nC%(K)s.Text))}, If(IsBlank(c) || IsBlank(Trim(nN%(K)s.Text)), Notify("Code and name are needed.", '
               'NotificationType.Error), !IsBlank(LookUp(Labs, Title = c)), Notify(c & " already exists.", NotificationType.Error), '
               'Collect(Labs, {Title: c, LabName: Trim(nN%(K)s.Text), FullName: Trim(nF%(K)s.Text), Blurb: "", IconKey: nI%(K)s.Selected.Value, '
               'Modules: "STOCK,REQUESTS,PURCHASING,LEDGER", SortOrder: CountRows(colLabs) + 1, Active: "Yes"}); '
               'Collect(LabMembers, {Title: gMe, FullName: gMeName, Lab: c, Role: "Lab Lead", Department: "", Active: "Yes"}); '
               'ClearCollect(colLabs, Sort(Filter(Labs, Active <> "No"), SortOrder)); ClearCollect(colMyRoles, Filter(LabMembers, Title = gMe)); '
               'Notify(Trim(nN%(K)s.Text) & " added. It is on the start page now, with you as its Lab Lead.", NotificationType.Success)))' % {"K": K})
    newc = card("cdNl" + K, "Add a new lab", 140, nl + [btn("nGo" + K, '"Add Lab"', 800, 84, 140, 36, add_lab)], visible=LEAD)
    content = [head(K, '"Lab admin"', '"Lab Settings"', '"How this lab appears and behaves. Only the Lab Lead can change these."'),
               labc, setc, newc]
    shell(K, "scrSettings", "set", content,
          on_visible='Set(gMods, gLabRec.Modules); If(IsBlank(gLab), Navigate(scrLabs, ScreenTransition.None))')


# ============================================================================================== system check
CHECK_LISTS = ["Labs", "LabMembers", "LabItems", "LabMoves", "LabRequests", "LabRequestLines", "LabLoans", "LabPrintJobs",
               "LabPurchasing", "LabSettings", "LabInvoices"]


def scr_check():
    K = "Ck"
    rows = []
    for t in CHECK_LISTS:
        rows.append('{K: "%s", V: IfError(Text(CountRows(%s)) & " rows", "Not connected"), S: IfError(If(CountRows(%s) >= 2000, "CHECK", "OK"), "MISSING")}'
                    % (t, t, t))
    rows.append('{K: "Office 365 Users (people search)", V: IfError(Office365Users.MyProfileV2().displayName, "Not added"), '
                'S: IfError(If(IsBlank(Office365Users.MyProfileV2().displayName), "MISSING", "OK"), "MISSING")}')
    rows.append('{K: "You (Microsoft sign-in)", V: gMe, S: If(IsBlank(gMe), "MISSING", "OK")}')
    rows.append('{K: "Your roles", V: If(CountRows(colMyRoles) = 0, "Member everywhere (not in LabMembers)", Concat(colMyRoles, Lab & ": " & Role, ", ")), '
                'S: "OK"}')
    rows.append('{K: "Labs on the start page", V: Concat(colLabs, Title, ", "), S: If(CountRows(colLabs) = 0, "MISSING", "OK")}')
    items = "Table(" + ", ".join(rows) + ")"
    tbl = box("cd" + K, 236, 140, 894, 540, [
        H("cdT" + K, '"System Check"', 24, 14, 600, 36, size=20),
        lbl("cdS" + K, '"Every list the app needs, as this app sees it. A row that is not OK tells you exactly what to fix."', 24, 50, 840, 22,
            size=11, color="cInk3"),
        rect("cdL" + K, 0, 84, 894, 1, "cLine"),
        gallery("ck%sGal" % K, 0, 90, 894, 400, items, 26, [
            lbl("ckK" + K, "ThisItem.K", 24, 0, 300, 26, size=10, bold=True, color="cInk2"),
            lbl("ckV" + K, "ThisItem.V", 330, 0, 420, 26, size=10, color="cInk"),
            pill("ckS" + K, 770, 2, 100, "ThisItem.S", h=22, size=8)]),
        lbl("ckH" + K, '"Not connected: in Studio, Data > Add data > SharePoint > your site > tick the list. 2000 rows: raise Settings > '
                       'Data row limit to 2000 (lists above that need filtering, which the app does)."', 24, 494, 846, 40, size=10,
            color="cInk3", wrap=True)], fill="cPanel", border="cLine", radius=14)
    kids = canvas(K) + [tbl,
            btn("bk" + K, '"‹  Back"', 1150, 140, 110, 40, 'If(IsBlank(gLab), Navigate(scrLabs, ScreenTransition.None), '
                                                         'Navigate(scrHome, ScreenTransition.None))', kind="secondary"),
            btn("rf" + K, '"Check Again"', 1150, 190, 110, 40, INIT, size=10)] + topbar(K)
    root = box("root" + K, 0, 0, 1366, 768, kids, fill="cBg", border="cBg", thick=0)
    SCREENS.append(("scrCheck", root, None))


def build_all():
    del SCREENS[:]
    for f in (scr_welcome, scr_labs, scr_home, scr_stock, scr_requests, scr_newreq, scr_reqdetail, scr_equip, scr_lic, scr_print,
              scr_purch, scr_ledger, scr_cost, scr_jobcard, scr_team, scr_settings, scr_check):
        f()
    return list(SCREENS)
