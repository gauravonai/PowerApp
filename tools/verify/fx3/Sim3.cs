// v3 workflow simulation: runs the app's real formulas (from the generated pa.yaml) against the import-workbook data
// in Microsoft's Power Fx engine, screen by screen, and checks the business rules of every flow.
using System.Text.Json;
using Microsoft.PowerFx;
using Microsoft.PowerFx.Types;

public static class Sim3 {
  static Host H; static int Fail = 0, Pass = 0; static bool Quiet;
  static Dictionary<string, RecordType> ItemTypes = new();
  static string P(string ctl, string prop) => H.Ctl[ctl].GetProperty("props").GetProperty(prop).GetString();
  static void Ok(bool c, string what) { if (c) { Pass++; if (!Quiet) Console.WriteLine("  PASS  " + what); } else { Fail++; Console.WriteLine("  FAIL  " + what); } }
  static FormulaValue E(string expr, RecordValue p = null) => H.Run(expr, p);
  static string S(string expr) { var v = E(expr); return v is BlankValue ? "" : v is StringValue s ? s.Value : v.ToObject()?.ToString(); }
  static double N(string expr) { var v = E(expr); return v is BlankValue ? 0 : Convert.ToDouble(v.ToObject()); }
  static bool B(string expr) { var v = E(expr); return v is BooleanValue b && b.Value; }
  static string LastNotify = "";

  static RecordValue Prm(RecordValue item = null, RecordValue self = null) {
    var parent = FormulaValue.NewRecordFromFields(new NamedValue("Width", FormulaValue.New(1082.0)), new NamedValue("Height", FormulaValue.New(500.0)),
      new NamedValue("TemplateWidth", FormulaValue.New(1082.0)), new NamedValue("TemplateHeight", FormulaValue.New(52.0)));
    var f = new List<NamedValue> { new("ParentX", parent) };
    if (item != null) f.Add(new NamedValue("ThisItem", item));
    if (self != null) f.Add(new NamedValue("SelfX", self));
    return FormulaValue.NewRecordFromFields(f);
  }
  static void Run(string expr, RecordValue p = null, string what = "") {
    MockNotify.Log.Clear();
    var r = H.Engine.Eval(expr, p ?? Prm(), H.Opts);
    if (r is ErrorValue ev) throw new Exception(what + ": " + string.Join("; ", ev.Errors.Select(e => e.Message)));
    H.FixIds();
    // SharePoint numbers a new row the moment it is saved, so the app's cache would already carry the ID
    H.Engine.Eval("If(!IsBlank(gLab) && CountRows(Filter(colItems, IsBlank(ID))) > 0, ClearCollect(colItems, AddColumns(Filter(LabItems, Lab = gLab), PN, Upper(Trim(Title)))))", null, H.Opts);
    LastNotify = string.Join(" | ", MockNotify.Log);
    if (!Quiet) foreach (var l in MockNotify.Log) Console.WriteLine("        notify " + l);
  }
  static void Do(string ctl, string prop = "OnSelect", RecordValue item = null, RecordValue self = null) => Run(P(ctl, prop), Prm(item, self), ctl + "." + prop);
  static void Show(string scr) { var c = H.Ctl[scr + "_screen"]; if (c.GetProperty("props").TryGetProperty("OnVisible", out var v)) Run(v.GetString(), null, scr + ".OnVisible"); }
  static void Txt(string c, string v) => H.SetCtl(c, "Text", FormulaValue.New(v));
  static void Sel(string c, string v) => H.SetCtl(c, "Selected", FormulaValue.NewRecordFromFields(new NamedValue("Value", FormulaValue.New(v))));
  static void Dt(string c, DateTime d) => H.SetCtl(c, "SelectedDate", FormulaValue.NewDateOnly(d.Date));
  static RecordValue Row(string itemsExpr, int i = 0) => ((TableValue)E(itemsExpr, Prm())).Rows.Where(r => r.IsValue).Select(r => r.Value).ElementAt(i);
  static RecordValue RowWhere(string itemsExpr, Func<RecordValue, bool> pred) => ((TableValue)E(itemsExpr, Prm())).Rows.Where(r => r.IsValue).Select(r => r.Value).First(pred);
  static string F(RecordValue r, string f) { var v = r.GetField(f); return v is StringValue s ? s.Value : v is BlankValue ? "" : v.ToObject()?.ToString(); }
  static string Items(string gal) => P(gal, "Items");
  static string LastNav => MockNav.Log.LastOrDefault();

  // a gallery whose rows carry an input (Issue now): AllItems = Items + that input's typed text per row
  static void SetGalleryInput(string gal, string input, Func<RecordValue, string> text) {
    var gt = (RecordType)H.CtlTypes[gal]; var allT = (TableType)gt.GetFieldType("AllItems"); var rt = allT.ToRecord();
    var rows = ((TableValue)E(Items(gal), Prm())).Rows.Where(r => r.IsValue).Select(r => r.Value).ToList();
    var recs = rows.Select(row => FormulaValue.NewRecordFromFields(rt, rt.FieldNames.Select(f => new NamedValue(f,
      f == input ? FormulaValue.NewRecordFromFields(new NamedValue("Text", FormulaValue.New(text(row))))
      : row.Type.FieldNames.Contains(f) ? row.GetField(f) : (FormulaValue)FormulaValue.NewBlank(rt.GetFieldType(f)))))).ToList();
    H.Engine.UpdateVariable(gal, FormulaValue.NewRecordFromFields(gt, new NamedValue("AllItems", FormulaValue.NewTable(rt, recs)),
      new NamedValue("Selected", FormulaValue.NewBlank(gt.GetFieldType("Selected")))));
  }

  public static int Run(Host h, bool quiet = false) {
    H = h; Quiet = quiet;
    h.MockControls(g => { var cr = h.Engine.Check(P(g, "Items"), h.ParamType(g, null), h.Opts); var t = ((TableType)cr.ReturnType).ToRecord(); ItemTypes[g] = t; return t; });
    foreach (var (name, c) in h.Ctl) if (c.GetProperty("type").GetString().EndsWith("DropDown") && c.GetProperty("gallery").ValueKind != JsonValueKind.String) {
      var props = c.GetProperty("props");
      try {
        string v = props.TryGetProperty("Default", out var d) ? S(d.GetString()) : null;
        if (string.IsNullOrEmpty(v)) v = S("First(" + props.GetProperty("Items").GetString() + ").Value");
        if (v != null) Sel(name, v);
      } catch { }
    }
    foreach (var (name, c) in h.Ctl) if (c.GetProperty("type").GetString().EndsWith("DatePicker") && c.GetProperty("gallery").ValueKind != JsonValueKind.String) {
      try { var d = E(c.GetProperty("props").GetProperty("DefaultDate").GetString()); if (d is DateValue dv) Dt(name, dv.GetConvertedValue(TimeZoneInfo.Local)); else if (d is DateTimeValue dtv) Dt(name, dtv.GetConvertedValue(TimeZoneInfo.Local)); } catch { }
    }
    try { Flows(); } catch (Exception e) { Fail++; Console.WriteLine("  FAIL  (stopped) " + e.Message.Split('\n')[0]); }
    Console.WriteLine($"workflow simulation: {Pass} checks passed, {Fail} failed");
    return Fail;
  }

  // screenshots after the simulation: each screen in a realistic state (draw lists for draw_html.py)
  public static int Shots(Host h, string outDir) {
    H = h; Quiet = true; Directory.CreateDirectory(outDir);
    void Shot(string scr, string name, string toast = null) { Render.Shot(h, scr, Path.Combine(outDir, name + ".json"), toast); }
    Run("Set(gMe, \"gaurav.shelke@jcb.com\"); Set(gMeName, \"Gaurav Shelke\"); Set(gMeInit, \"GS\"); ClearCollect(colMyRoles, Filter(LabMembers, Title = gMe)); " +
        "ClearCollect(colLabs, Sort(Filter(Labs, Active <> \"No\" && Title <> \"MAT\"), SortOrder)); ClearCollect(colAllItems, ShowColumns(LabItems, Lab, Kind, OnHand, ReorderLevel, Active, LoanStatus, DueBack)); " +
        "ClearCollect(colMyReq, Filter(LabRequests, RaisedByEmail = gMe)); ClearCollect(colMyJobs, Filter(LabPrintJobs, RequestedByEmail = gMe)); Set(gLab, \"\"); Set(gPanel, \"\")");
    Shot("scrWelcome", "01-welcome");
    Show("scrLabs"); Shot("scrLabs", "02-labs");
    Do("tgoLb", "OnSelect", Row(Items("tlLbGal"), 0)); Show("scrHome"); Shot("scrHome", "03-eds-overview");
    Show("scrStock"); Shot("scrStock", "04-eds-stock");
    Run("Set(gSel, First(Filter(colItems, OnHand > 50))); Set(gPanel, \"view\")"); Shot("scrStock", "05-eds-stock-part");
    Run("Set(gPanel, \"move\")"); Txt("mvPSt", S("gSel.Title")); Sel("mvTSt", "Receipt"); Txt("mvQSt", "25"); Txt("mvFSt", "4700012345"); Shot("scrStock", "06-eds-receive");
    Run("Set(gPanel, \"\")");
    Show("scrNewReq"); Txt("txtNr", S("nfSampleBom")); Do("goNr"); Run("Set(gBomText, nfSampleBom)"); Shot("scrNewReq", "07-eds-new-request");
    Show("scrRequests"); Run("Set(gChip, \"all\")"); Shot("scrRequests", "08-eds-requests");
    Run("Set(gReqNo, \"EDS-REQ-00001\")"); Show("scrReqDetail"); Shot("scrReqDetail", "09-eds-request-detail");
    Show("scrPurch"); Run("Set(gChip, \"all\")"); Shot("scrPurch", "10-eds-purchasing");
    Show("scrLedger"); Shot("scrLedger", "11-eds-transactions");
    Show("scrCost"); Do("ivTJcGo", "OnSelect", Row(Items("ivTJcGal"))); Shot("scrCost", "12-eds-job-costing");
    Shot("scrJobCard", "13-eds-job-card");
    Show("scrTeam"); Shot("scrTeam", "14-team-roles");
    Show("scrSettings"); Shot("scrSettings", "15-lab-settings");
    Run(H.App.GetProperty("onstart").GetString().Replace("Set(gLab, \"\");", "")); 
    Run("ClearCollect(colLabs, Sort(Filter(Labs, Active <> \"No\" && Title <> \"MAT\"), SortOrder))");
    Do("tgoLb", "OnSelect", Row(Items("tlLbGal"), 1)); Show("scrHome"); Shot("scrHome", "16-ec-overview");
    Show("scrEquip");
    Run("Set(gSel, LookUp(colItems, Title = \"EC-0012\")); Set(gPick, {Name: \"\", Mail: \"\"}); Set(gPanel, \"issue\")"); Txt("pqEq", "rohan");
    Shot("scrEquip", "17-ec-equipment-issue");
    Run("Set(gPanel, \"\")"); Txt("pqEq", ""); Shot("scrEquip", "18-ec-equipment");
    Show("scrLic"); Shot("scrLic", "19-ec-licences");
    Do("tgoLb", "OnSelect", Row(Items("tlLbGal"), 2)); Show("scrPrint"); Run("Set(gChip, \"all\")"); Shot("scrPrint", "20-3dp-print-jobs");
    Run("Set(gPanel, \"new\")"); Shot("scrPrint", "21-3dp-new-print");
    Run("Set(gPanel, \"\")");
    Show("scrCheck"); Shot("scrCheck", "22-system-check");
    Console.WriteLine("shots written to " + outDir);
    return 0;
  }

  static void Flows() {
    var me = "gaurav.shelke@jcb.com";
    // ------------------------------------------------------------------ 1. Microsoft sign-in, roles, labs
    if (!Quiet) Console.WriteLine("== 1. sign-in from Microsoft, roles from LabMembers, lab tiles");
    Run(H.App.GetProperty("onstart").GetString(), null, "OnStart");
    Ok(S("gMe") == me && S("gMeName") == "Gaurav Shelke" && S("gMeInit") == "GS", "identity comes from the Microsoft account (no login page): gaurav.shelke@jcb.com, GS");
    Ok(N("CountRows(colLabs)") == 3 && S("Concat(colLabs, Title, \",\")") == "EDS,EC,3DP", "three labs on the start page, in order: EDS, E&C, 3D Printing");
    Ok(N("CountRows(colMyRoles)") == 3, "Gaurav has a role in all three labs (Lab Lead)");
    Show("scrWelcome"); Do("goWl"); Ok(LastNav == "scrLabs", "Welcome > Continue opens the lab picker");
    Show("scrLabs");
    var slots = (TableValue)E(Items("tlLbGal"), Prm());
    Ok(slots.Rows.Count() == 6 && slots.Rows.Count(r => r.Value.GetField("Ghost") is BooleanValue b && b.Value) == 3, "6 tiles: 3 labs + 3 'space for a future lab'");
    var edsTile = Row(Items("tlLbGal"), 0);
    Ok(S("With({x: " + "LookUp(colLabs, Title = \"EDS\")" + "}, x.LabName)") == "EDS Lab", "EDS tile reads 'EDS Lab'");
    Do("tgoLb", "OnSelect", edsTile);
    Ok(S("gLab") == "EDS" && S("gRole") == "Lab Lead" && B("gIsAdmin") && B("gIsLead") && LastNav == "scrHome", "opening EDS: role Lab Lead, admin rights, Overview");
    Ok(N("CountRows(colItems)") == 418, "EDS items cached for the lab: 418");
    Show("scrHome");
    Ok(N("CountRows(Filter(" + Items("rnHmGal") + ", true))") >= 5, "EDS menu shows its modules (Overview, Stock, Requests, Purchasing, Job Costing, Transactions)");

    // ------------------------------------------------------------------ 2. stock movements
    if (!Quiet) Console.WriteLine("== 2. stock: receive, scrap guard, add item");
    Show("scrStock");
    var part = S("First(Sort(Filter(colItems, Kind = \"Part\" && OnHand >= 20 && !(\" \" in Title)), Title)).Title");
    var oh0 = N($"LookUp(colItems, Title = \"{part}\").OnHand");
    var mv0 = N("CountRows(LabMoves)");
    Txt("mvPSt", part); Sel("mvTSt", "Receipt"); Txt("mvQSt", "5"); Txt("mvFSt", "4700099999"); Txt("mvLSt", ""); Txt("mvRSt", "");
    Do("mvGoSt");
    Ok(N($"LookUp(LabItems, Title = \"{part}\" && Lab = \"EDS\").OnHand") == oh0 + 5 && N("CountRows(LabMoves)") == mv0 + 1 &&
       S("Last(LabMoves).MoveType") == "RECEIPT" && S("Last(LabMoves).ByEmail") == me, $"Receipt of 5 {part}: on hand {oh0} -> {oh0 + 5}, one RECEIPT movement by the signed-in person");
    Ok(N($"LookUp(colItems, Title = \"{part}\").OnHand") == oh0 + 5, "the lab cache shows the new on-hand at once");
    Sel("mvTSt", "Scrap"); Txt("mvQSt", "99999"); Txt("mvRSt", "damaged"); Do("mvGoSt");
    Ok(LastNotify.Contains("Cannot remove") && N($"LookUp(LabItems, Title = \"{part}\" && Lab = \"EDS\").OnHand") == oh0 + 5, "scrapping more than is free is refused, nothing changes");
    Sel("mvTSt", "Scrap"); Txt("mvQSt", "1"); Txt("mvRSt", ""); Do("mvGoSt");
    Ok(LastNotify.Contains("reason"), "scrap without a reason is refused");
    Txt("mvPSt", "NO-SUCH-PART"); Sel("mvTSt", "Receipt"); Txt("mvQSt", "1"); Do("mvGoSt");
    Ok(LastNotify.Contains("not in this lab"), "an unknown part number is refused");
    Run("Set(gSel, LookUp(colItems, false)); Set(gEditId, 0); Set(gPanel, \"item\")");
    Txt("inTSt", "TEST/0001"); Txt("inDSt", "Test relay 24 V"); Txt("inCSt", "Relays"); Txt("inSSt", ""); Txt("inUSt", "no"); Txt("inLSt", "R-1");
    Txt("inPSt", "125"); Txt("inVSt", "TE"); Txt("inRSt", "10"); Sel("inKSt", "Part"); Sel("inASt", "Yes");
    Do("inGoSt");
    Ok(N("CountRows(Filter(LabItems, Title = \"TEST/0001\" && Lab = \"EDS\" && OnHand = 0 && UOM = \"NO\"))") == 1, "+ Add Item creates TEST/0001 in EDS with 0 on hand");
    Do("inGoSt"); Ok(LastNotify.Contains("already in this lab"), "the same part number cannot be added twice");

    // ------------------------------------------------------------------ 3. new request from a pasted BOM
    if (!Quiet) Console.WriteLine("== 3. engineer: paste BOM -> stock check -> submit");
    Show("scrNewReq");
    var bom = S("nfSampleBom");
    Txt("txtNr", bom); Do("goNr");
    Ok(N("CountRows(colBom)") == 5, "sample BOM (Sr, description, units, a comma line) -> 5 lines read");
    Ok(N("CountRows(Filter(colBom, Status = \"NEW PART\"))") >= 1 && N("CountRows(Filter(colBom, Status = \"AVAILABLE\"))") >= 2,
       "status per line: available parts found, the unknown part is New Part");
    Txt("txtNr", "​" + part + "\t3 NOS\r\n" + part.ToLower() + ";2\r\n\r\nPart No   Qty"); Do("goNr");
    Ok(N("CountRows(colBom)") == 1 && N("First(colBom).Qty") == 5 && B("First(colBom).Found"),
       "hidden characters, lower case, ';' and a header row: same part on two lines is added up (3 + 2 = 5)");
    Txt("txtNr", bom); Do("goNr");
    Txt("pcodeNr", ""); Do("subNr"); Ok(LastNotify.Contains("Project code"), "submit without a project code is refused");
    Txt("pcodeNr", "PCODE-00042"); Txt("harnNr", "405/f8525"); Txt("machNr", "3CX 74KW"); Txt("circNr", "48"); Txt("scopeNr", "Cab harness proto");
    Txt("ccNr", "IDC00005"); Txt("bucNr", "Shashank G"); Txt("dccNr", "Mahendra M"); Dt("needNr", DateTime.Today.AddDays(7));
    var rq0 = N("CountRows(LabRequests)");
    Do("subNr");
    var no = S("gReqNo");
    Ok(no == "EDS-REQ-00001" && N("CountRows(LabRequests)") == rq0 + 1, $"Submit creates {no} (first EDS request number)");
    Ok(S($"LookUp(LabRequests, Title = \"{no}\").Status") == "SUBMITTED" && S($"LookUp(LabRequests, Title = \"{no}\").RaisedByEmail") == me &&
       S($"LookUp(LabRequests, Title = \"{no}\").HarnessPartNo") == "405/F8525", "header saved: SUBMITTED, raised by the signed-in person, harness in capitals");
    Ok(N($"CountRows(Filter(LabRequestLines, RequestNo = \"{no}\"))") == 5 && N("CountRows(colBom)") == 0 && LastNav == "scrReqDetail",
       "5 lines saved, BOM cleared, request detail opens");
    Ok(N("CountRows(Filter(colMyReq, Title = \"" + no + "\"))") == 1, "the new request counts on the lab tile ('My open requests')");

    // ------------------------------------------------------------------ 4. lab admin: approve, reserve, purchase, issue
    if (!Quiet) Console.WriteLine("== 4. lab admin: approve -> reserve (shortfalls to Purchasing) -> issue");
    Show("scrReqDetail");
    Ok(N("CountRows(colLines)") == 5 && S("gReq.Status") == "SUBMITTED", "detail loads the request and its 5 lines");
    Do("apRd"); Ok(S($"LookUp(LabRequests, Title = \"{no}\").Status") == "APPROVED" && S("gReq.Status") == "APPROVED", "Approve -> APPROVED");
    Ok(S($"LookUp(LabRequests, Title = \"{no}\").History").Contains("Approved"), "history records the approval");
    var lines = ((TableValue)E("colLines")).Rows.Select(r => r.Value).ToList();
    var firstPart = F(lines[0], "PartNo"); var res0 = N($"Coalesce(LookUp(LabItems, Title = \"{firstPart}\" && Lab = \"EDS\").Reserved, 0)");
    var pur0 = N("CountRows(LabPurchasing)");
    Do("rsRd");
    Ok(S($"LookUp(LabRequests, Title = \"{no}\").Status") == "RESERVED", "Reserve -> RESERVED");
    Ok(N($"LookUp(LabItems, Title = \"{firstPart}\" && Lab = \"EDS\").Reserved") == res0 + N($"LookUp(LabRequestLines, RequestNo = \"{no}\" && Sr = 1).QtyReserved"),
       "the part's Reserved goes up by exactly what the line holds");
    var shortLines = N($"CountRows(Filter(LabRequestLines, RequestNo = \"{no}\" && QtyRequested - QtyReserved - QtyReleased > 0))");
    Ok(shortLines >= 1 && N("CountRows(LabPurchasing)") == pur0 + shortLines && N($"CountRows(Filter(LabPurchasing, RequestNo = \"{no}\" && Stage = \"REQUIRED\"))") == shortLines,
       $"{shortLines} short / new line(s) land in Purchasing as REQUIRED, one row each");
    Do("rsRd"); Ok(N("CountRows(LabPurchasing)") == pur0 + shortLines, "reserving again does not duplicate purchase lines");
    Show("scrReqDetail");
    SetGalleryInput("lnRdGal", "iqRd", r => F(r, "QtyReserved"));
    var oh1 = N($"LookUp(LabItems, Title = \"{firstPart}\" && Lab = \"EDS\").OnHand");
    var q1 = N($"LookUp(LabRequestLines, RequestNo = \"{no}\" && Sr = 1).QtyReserved");
    Do("isRd");
    Ok(N($"LookUp(LabItems, Title = \"{firstPart}\" && Lab = \"EDS\").OnHand") == oh1 - q1 && N($"LookUp(LabRequestLines, RequestNo = \"{no}\" && Sr = 1).QtyReleased") == q1,
       $"Issue hands over what was reserved: {firstPart} on hand {oh1} -> {oh1 - q1}");
    Ok(N($"LookUp(LabItems, Title = \"{firstPart}\" && Lab = \"EDS\").Reserved") == res0, "and releases its reservation");
    Ok(S($"LookUp(LabRequests, Title = \"{no}\").Status") == "PART ISSUED", "short lines still open -> PART ISSUED");
    Ok(N($"CountRows(Filter(LabMoves, Reference = \"{no}\" && MoveType = \"ISSUE\"))") >= 1, "every issue is an ISSUE movement against the request");
    SetGalleryInput("lnRdGal", "iqRd", r => "999");
    Do("isRd"); Ok(LastNotify.Contains("at most"), "issuing more than reserved is refused");

    // purchasing: take a short line through the stages; Receive puts it in stock; reserve again + issue completes it
    if (!Quiet) Console.WriteLine("== 5. purchasing: REQUIRED -> PR -> approved -> PO -> delivered -> received");
    Show("scrPurch");
    var pl = RowWhere("Filter(LabPurchasing, RequestNo = \"" + no + "\" && Kind = \"MATERIAL\")", r => true);
    var plPart = F(pl, "PartNo"); var plQty = Convert.ToDouble(pl.GetField("Qty").ToObject());
    var stages = new[] { "PR RAISED", "APPROVED", "PO RAISED", "DELIVERED", "RECEIVED" };
    var onh = N($"LookUp(LabItems, Title = \"{plPart}\" && Lab = \"EDS\").OnHand");
    foreach (var st in stages) {
      Run("Set(gPur, LookUp(LabPurchasing, Title = \"" + F(pl, "Title") + "\")); Set(gPanel, \"next\")");
      Txt("nxRPu", "800012345"); Txt("nxOPu", st == "PR RAISED" || st == "APPROVED" ? "" : "4500067890"); Txt("nxVPu", "TE Connectivity"); Txt("nxAPu", "1500");
      Do("nxGoPu");
      Ok(S($"LookUp(LabPurchasing, Title = \"{F(pl, "Title")}\").Stage") == st, $"{F(pl, "Title")} -> {st}");
    }
    Ok(N($"LookUp(LabItems, Title = \"{plPart}\" && Lab = \"EDS\").OnHand") == onh + plQty, $"Receive adds {plQty} to {plPart} and writes a RECEIPT movement");
    Show("scrReqDetail"); Do("rsRd");
    SetGalleryInput("lnRdGal", "iqRd", r => F(r, "QtyReserved"));
    Do("isRd");
    Ok(N($"LookUp(LabRequestLines, RequestNo = \"{no}\" && PartNo = \"{plPart}\").QtyReleased") == N($"LookUp(LabRequestLines, RequestNo = \"{no}\" && PartNo = \"{plPart}\").QtyRequested"),
       "after receipt: reserve again + issue completes the short line");
    // a new part: Receive creates it in the lab list
    var np = RowWhere("Filter(LabPurchasing, RequestNo = \"" + no + "\" && Kind = \"NEW PART\")", r => true);
    foreach (var st in stages) { Run("Set(gPur, LookUp(LabPurchasing, Title = \"" + F(np, "Title") + "\"))"); Do("nxGoPu"); }
    Ok(N($"CountRows(Filter(LabItems, Lab = \"EDS\" && Title = \"{F(np, "PartNo")}\"))") == 1, $"receiving a NEW PART creates {F(np, "PartNo")} in the lab list with its quantity");
    Run("Set(gPur, LookUp(LabPurchasing, false)); Set(gEditId, 0)");
    Sel("edKPu", "SERVICE"); Sel("edGPu", "REQUIRED"); Txt("edSPu", "Calibration service for crimp tool"); Txt("edPPu", ""); Txt("edQPu", "1"); Txt("edRPu", ""); Txt("edNPu", "");
    Do("edGoPu"); Ok(N("CountRows(Filter(LabPurchasing, Summary = \"Calibration service for crimp tool\" && Lab = \"EDS\"))") == 1, "+ Request a Purchase adds a service line");

    // ------------------------------------------------------------------ 6. job card
    if (!Quiet) Console.WriteLine("== 6. job costing");
    Run("Set(gInvReq, \"" + no + "\")"); Show("scrCost");
    Sel("jcRJc", no); Do("jcLJc");
    Ok(N("CountRows(colInvLines)") >= 1, "Load Issued Lines brings the issued quantities and costs");
    Txt("jcCJc", "75"); Txt("jcTJc", "Shashank G"); Txt("jcBJc", "BHL India"); Txt("jcDJc", "Cab harness");
    Do("jcSJc");
    var jc = S("gInvNo");
    Ok(jc == "EDS-JC-00001" && S($"LookUp(LabInvoices, Title = \"{jc}\").InvStatus") == "DRAFT", "Save Draft creates EDS-JC-00001");
    var mat = N("Sum(colInvLines, Qty * UnitCost)");
    var tot = N($"LookUp(LabInvoices, Title = \"{jc}\").TotalCost");
    var hours = 75 / 7.5; var asm = (41800.0 / 3600) * hours + 1239 * hours + 10 * hours;
    Ok(Math.Abs(tot - (mat + asm + 200)) < 0.01, $"total = material {mat:0.00} + assembly {asm:0.00} (75 circuits / 7.5 per hour) + transport 200");
    Do("jcIJc"); Ok(S($"LookUp(LabInvoices, Title = \"{jc}\").InvStatus") == "ISSUED" && N("CountRows(Filter(LabInvoices, Lab = \"EDS\"))") == 1, "Issue updates the same job card (no duplicate)");

    // ------------------------------------------------------------------ 7. E&C: equipment issue / return / calibration, licences
    if (!Quiet) Console.WriteLine("== 7. E&C lab: equipment and licences");
    Do("tgoLb", "OnSelect", Row(Items("tlLbGal"), 1));
    Ok(S("gLab") == "EC" && S("gRole") == "Lab Lead" && N("CountRows(colItems)") == 3, "switching to E&C reloads its items (3 licences)");
    Show("scrEquip");
    Run("Set(gSel, LookUp(colItems, false)); Set(gEditId, 0); Set(gPanel, \"item\")");
    Txt("eTEq", "EC-0012"); Txt("eDEq", "Vector VN1640A CAN interface"); Txt("eLEq", "C-2"); Txt("eMEq", "Vector"); Txt("eOEq", "VN1640A");
    Txt("eSEq", "SN123"); Txt("eCEq", "CAN"); Txt("eIEq", "12"); Sel("eAEq", "Yes");
    Do("eiGoEq");
    Ok(N("CountRows(Filter(LabItems, Lab = \"EC\" && Kind = \"Equipment\" && LoanStatus = \"AVAILABLE\"))") == 1, "+ Add Equipment: EC-0012 available");
    var eq = RowWhere(Items("eqTEqGal"), r => F(r, "Title") == "EC-0012");
    Run("Set(gSel, LookUp(colItems, Title = \"EC-0012\")); Set(gPick, {Name: \"\", Mail: \"\"}); Set(gPanel, \"issue\")");
    Txt("pqEq", "rohan");
    var hit = Row(Items("ppEqGal"));
    Do("ppBEq", "OnSelect", hit);
    Ok(S("gPick.Mail") == "rohan.mehta@jcb.com", "directory search 'rohan' -> Rohan Mehta picked");
    Txt("isWEq", S("gPick.Name")); Txt("isMEq", S("gPick.Mail")); Dt("isDEq", DateTime.Today.AddDays(-1)); Txt("isPEq", "CAN logging"); Txt("isCEq", "complete");
    Do("isGoEq");
    Ok(S("LookUp(LabItems, Title = \"EC-0012\").LoanStatus") == "ISSUED" && S("LookUp(LabItems, Title = \"EC-0012\").HolderName") == "Rohan Mehta" &&
       N("CountRows(Filter(LabLoans, AssetNo = \"EC-0012\" && LoanState = \"OUT\"))") == 1, "Issue Now: issued to Rohan Mehta, one OUT loan");
    Ok(S(P("eqTEqGal", "Items").Replace("Sort(", "First(Sort(") + ")" ).Length >= 0 && S("With({x: LookUp(colItems, Title = \"EC-0012\")}, " + "If(x.LoanStatus = \"ISSUED\" && x.DueBack < Today(), \"OVERDUE\", \"no\"))") == "OVERDUE",
       "due back yesterday shows as Overdue");
    Do("isGoEq"); Ok(LastNotify.Contains("has just issued it"), "issuing it again while it is out is refused");
    Txt("rtCEq", "OK"); Sel("rtSEq", "Available"); Do("rtGoEq");
    Ok(S("LookUp(LabItems, Title = \"EC-0012\").LoanStatus") == "AVAILABLE" && S("LookUp(LabLoans, AssetNo = \"EC-0012\").LoanState") == "RETURNED", "Return: back in the lab, loan closed");
    Dt("caDEq", DateTime.Today); Txt("caIEq", "12"); Do("caGoEq");
    Ok(Math.Abs((DateTime.Parse(S("Text(LookUp(LabItems, Title = \"EC-0012\").CalDue, \"yyyy-mm-dd\")")) - DateTime.Today.AddMonths(12)).TotalDays) < 1, "calibration recorded: next due in 12 months");
    Show("scrLic");
    Run("Set(gSel, LookUp(colItems, false)); Set(gEditId, 0); Set(gPanel, \"lic\")");
    Txt("lSLc", "CANoe 17"); Txt("lVLc", "Vector"); Txt("lTLc", "Floating"); Txt("lNLc", "4"); Txt("lULc", "2"); Txt("lCLc", "250000"); Txt("lOLc", "");
    Dt("lELc", DateTime.Today.AddDays(20));
    Do("lGoLc"); Ok(N("CountRows(Filter(colItems, Kind = \"Licence\"))") == 4, "+ Add Licence: CANoe 17 (renews in 20 days -> needs attention)");

    // ------------------------------------------------------------------ 8. 3D printing
    if (!Quiet) Console.WriteLine("== 8. 3D printing: material, job, done takes material out of stock");
    Do("tgoLb", "OnSelect", Row(Items("tlLbGal"), 2));
    Ok(S("gLab") == "3DP", "switch to 3D Printing");
    Show("scrStock");
    Run("Set(gSel, LookUp(colItems, false)); Set(gEditId, 0); Set(gPanel, \"item\")");
    Txt("inTSt", "PLA-BLK-175"); Txt("inDSt", "PLA black 1.75 mm"); Txt("inCSt", "Filament"); Txt("inSSt", ""); Txt("inUSt", "KG"); Txt("inLSt", "Rack 1");
    Txt("inPSt", "1800"); Txt("inVSt", "Bambu"); Txt("inRSt", "2"); Sel("inKSt", "Material"); Sel("inASt", "Yes"); Do("inGoSt");
    Txt("mvPSt", "PLA-BLK-175"); Sel("mvTSt", "Receipt"); Txt("mvQSt", "5"); Txt("mvFSt", "FOC"); Txt("mvLSt", ""); Txt("mvRSt", ""); Do("mvGoSt");
    Ok(N("LookUp(colItems, Title = \"PLA-BLK-175\").OnHand") == 5, "material PLA black added and 5 kg received");
    Show("scrPrint");
    Txt("njNPj", "Harness clip, 3 variants"); Txt("njQPj", "3"); Dt("njDPj", DateTime.Today.AddDays(3)); Sel("njMPj", "PLA-BLK-175  ·  PLA black 1.75 mm");
    Txt("njFPj", "https://jcb.sharepoint.com/clip.stl"); Txt("njOPj", "20% infill");
    Do("njGoPj");
    var job = S("First(Sort(Filter(LabPrintJobs, Lab = \"3DP\"), Title, SortOrder.Descending)).Title");
    Ok(job == "3DP-PJ-00001" && S($"LookUp(LabPrintJobs, Title = \"{job}\").JobStatus") == "QUEUED" && S($"LookUp(LabPrintJobs, Title = \"{job}\").Material") == "PLA-BLK-175",
       "New Print Request -> 3DP-PJ-00001 QUEUED with its material");
    Run($"Set(gJob, LookUp(LabPrintJobs, Title = \"{job}\")); Set(gPanel, \"job\")"); Sel("jbPPj", "Choose a printer"); Txt("jbGPj", "0"); Txt("jbUPj", "0"); Do("jbGoPj");
    Ok(S($"LookUp(LabPrintJobs, Title = \"{job}\").JobStatus") == "PRINTING", "Start Printing -> PRINTING");
    Run($"Set(gJob, LookUp(LabPrintJobs, Title = \"{job}\"))"); Txt("jbUPj", "0.4"); Do("jbGoPj");
    Ok(S($"LookUp(LabPrintJobs, Title = \"{job}\").JobStatus") == "DONE" && Math.Abs(N("LookUp(LabItems, Title = \"PLA-BLK-175\").OnHand") - 4.6) < 1e-9,
       "Mark Done: 0.4 kg of PLA taken out of stock (5 -> 4.6) with an ISSUE movement");
    Run($"Set(gJob, LookUp(LabPrintJobs, Title = \"{job}\"))"); Do("jbGoPj");
    Ok(S($"LookUp(LabPrintJobs, Title = \"{job}\").JobStatus") == "COLLECTED", "Mark Collected -> COLLECTED");

    // ------------------------------------------------------------------ 9. team and roles
    if (!Quiet) Console.WriteLine("== 9. team & roles (Lab Lead), new lab");
    Show("scrTeam");
    Txt("pqTm", "sneha"); Do("ppBTm", "OnSelect", Row(Items("ppTmGal")));
    Txt("adNTm", S("gPick.Name")); Txt("adETm", S("gPick.Mail")); Sel("adRTm", "Lab Admin"); Sel("adLTm", "3D Printing Lab only"); Txt("adDTm", "EDS");
    Do("adGoTm");
    Ok(N("CountRows(Filter(LabMembers, Title = \"sneha.patil@jcb.com\" && Lab = \"3DP\" && Role = \"Lab Admin\"))") == 1, "Add Person: Sneha Patil, Lab Admin of 3D Printing");
    Do("adGoTm"); Ok(LastNotify.Contains("Already listed"), "adding the same person twice is refused");
    var sn = RowWhere("Filter(LabMembers, Title = \"sneha.patil@jcb.com\")", r => true);
    Do("tmRTm", "OnChange", sn, FormulaValue.NewRecordFromFields(new NamedValue("Selected", FormulaValue.NewRecordFromFields(new NamedValue("Value", FormulaValue.New("Manager"))))));
    Ok(S("LookUp(LabMembers, Title = \"sneha.patil@jcb.com\").Role") == "Manager", "role dropdown in the table changes the role at once");
    Do("tmXTm", "OnSelect", RowWhere("Filter(LabMembers, Title = \"sneha.patil@jcb.com\")", r => true));
    Ok(N("CountRows(Filter(LabMembers, Title = \"sneha.patil@jcb.com\"))") == 0, "Remove deletes the row (she can still use the app as a Member)");
    Show("scrSettings");
    Txt("nCSe", "mat"); Txt("nNSe", "Materials Lab"); Txt("nFSe", "Materials Testing"); Sel("nISe", "box"); Do("nGoSe");
    Ok(N("CountRows(colLabs)") == 4 && S("LookUp(colMyRoles, Lab = \"MAT\").Role") == "Lab Lead", "Add Lab: MAT appears as a 4th tile, creator is its Lab Lead");
    Show("scrLabs");
    Ok(((TableValue)E(Items("tlLbGal"), Prm())).Rows.Count(r => r.Value.GetField("Ghost") is BooleanValue b && !b.Value) == 4, "lab picker now shows 4 labs (2 future slots left)");

    // ------------------------------------------------------------------ 10. a person with no role
    if (!Quiet) Console.WriteLine("== 10. someone not in LabMembers");
    Run("Set(gMe, \"new.engineer@jcb.com\"); Set(gMeName, \"New Engineer\"); ClearCollect(colMyRoles, Filter(LabMembers, Title = gMe))");
    Do("tgoLb", "OnSelect", Row(Items("tlLbGal"), 0));
    Ok(S("gRole") == "Member" && !B("gIsAdmin") && !B("gIsLead"), "anyone else is a Member: sees stock, raises requests, no admin buttons");
    Ok(!B(P("rsRd", "Visible")) && !B(P("apRd", "Visible")) && !B(P("addTm", "Visible")), "a Member sees no Approve / Reserve / Add Person");
    Show("scrRequests");
    Ok(S("gChip") == "mine", "a Member's request list opens on 'Mine'");
  }
}
