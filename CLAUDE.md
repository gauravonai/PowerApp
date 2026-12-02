# v3 = Lab Inventory · JCB Design Centre (CURRENT, Dec 2026)
- Generator `tools/v3/*.py` (lists.py = list schemas, fx3.py = theme/formulas, ui3.py = blocks, screens3.py, build3.py)
  → `app/Src/*.pa.yaml` (overwrites v2 sources; v2 lives in git history) + `paste/*`. Data = 11 SharePoint Lists
  (Labs, LabMembers, LabItems, LabMoves, LabRequests, LabRequestLines, LabLoans, LabPrintJobs, LabPurchasing,
  LabSettings, LabInvoices) + Office 365 Users. `tools/v3/make_import.py` turns the v2 workbook into
  `excel/Lab-Inventory-Lists-Import.xlsx`. Setup guide: `docs/17-v3-Setup.md`.
- Run `bash tools/v3/run_v3.sh` (all checks + 22 shots in tools/out/png3); `PACK=1` also packs
  `app/Lab-Inventory-v<APP_VERSION>.msapp` (APP_VERSION in fx3.py). Same rules: screenshots first, OK, then msapp.
- No custom login: Microsoft sign-in (`User().Email`); role per lab from LabMembers (Title = lower-case email,
  Lab or ALL, Role Member/Lab Admin/Lab Lead/Manager; not listed = Member). Look = **B "Amber Outline"** (user pick,
  02-Dec-2026): black top bar + black rail, light grey page, white cards/lab tiles with 2px amber border, dark-text
  statuses. Looks live in fx3.THEMES (`LI_THEME=night|a|b|c`, default b); `tools/v3/theme_shots.sh` renders them. Labs: EDS (Electrical Distribution System), E&C (Electronics & Control), 3DP; 3 blurred
  future tiles. Delegation: filter with `=` on Lab/Title/RequestNo; numbers from highest Title (zero-padded).

# v2 (below) = EDS Lab Material Portal on Excel — kept for history; its import rules still apply to v3.

# EDS Lab Material Portal (Power Apps) — rules learned from real Studio imports

Generator: `tools/*.py` → `app/Src/*.pa.yaml`, `paste/*`, `app/EDS-Lab-Portal.msapp`. Never hand-edit generated files.

## Studio import rules (each one broke a real import; the build now refuses them)
1. **No control versions.** Write `GroupContainer`, `Classic/Button`… never `@1.4.0` (PA2105). Studio uses its current version.
2. **Classic/DatePicker** accepts no `CalendarHeaderFill`, `HoverColor`, `HoverFill`, `HoverBorderColor`, `HoverDateFill`,
   `PressedColor`, `PressedFill`, `PressedBorderColor`, `SelectedDateFill` (PA2108). TextInput/DropDown DO accept Hover*/Pressed*.
3. Microsoft template manifests (`tools/verify/control_props.json`) can be older than Studio: a property listed there can
   still be rejected. When Studio reports a PA2108, remove it in `pa.py`, in `control_props.json`, and add it to `tools/fix_src.py`.
4. **Power Fx 1.0 must be ON** in the packed app (`AppPreviewFlagsMap.powerfxv1 = true`, set in make_msapp.py).
   The base sample had it off; v2.0.2 opened fine but every list was empty (Distinct/Split semantics differ from the
   V1 engine all formulas are tested with). Studio shows no import error for this: only System Check reveals it.
5. **Data source names = the TABLE name inside the workbook** (file name/path never matter); Studio adds `_1` only when
   that name is already connected in the same app (duplicate add). A fresh import always gets plain names, so ship PLAIN.
   v2.0.4 was built with `_1` for one duplicated app and failed on the next fresh import (lesson: never build for `_1`;
   fix duplicates in the Data panel instead). `tools/datasources.json` (all identity now) can still remap if ever needed;
   run_all pass 1 = plain (sim/smoke/screens), pass 2 = mapped (static + bind) then pack.
6. `tools/fix_src.py` repairs any old .msapp/folder; `check()` is the build guard (build.py + make_msapp.py).

## Every release
- **Send UI screenshots first and wait for the user's OK before packing/sending the msapp** (user rule, v2.0.6).
- Bump `APP_VERSION` in `tools/screens.py` (shown on Welcome) and send the msapp as `EDS-Lab-Portal-v<version>.msapp`
  (same file name as an older build caused the user to import the wrong one).
- Run `tools/verify/run_all.sh`: schema, serializer, property names, parse, bind = 0 errors; simulation all pass;
  smoke test 0 runtime errors; pack prints the import guards line.
- v2.0.5 = plain names again (v2.0.4 `_1` build was wrong for a fresh import). v2.0.2 imports in the user's Studio but showed no data (Power Fx 1.0 off). v2.0.3 = fix + System Check screen
  (Login → System Check) + docs/10 hand-built live test. Ask for the System Check screenshot first when data looks wrong.
- v2.0.8 = Team Access fixed (dropdown back, Reset Password, no Lab-Lead-only blocks). Sim 168.
- v2.0.7 = simple login (see Product decisions) + login box shows even without OnStart. Sim 163 checks + Phase 1 (15).
- v2.0.6 = audit fixes (docs/11): BOM reader (Sr/desc/units), username identity + login guard on every screen,
  per-request purchase rows, invoice/new-part/team fixes, System Check 18 rows incl. BOM reader test. Sim 156 checks.

## Product decisions (agreed with the user)
- Login KEPT SIMPLE (user, v2.0.7; v2.0.6 locked people out): username + password. Empty Password cell → choose one.
  **Forgot Password?** → type username → set a new one (no Lab Lead, no M365 check, no attempt lock, min 4 chars).
  A plain password typed in the Users sheet also works (admin rescue). Saved passwords scrambled `p1$`; Lab Lead temp
  codes `t1$` still work. Register → Role "Pending"; multi-role via comma list; View as; Log Out.
  Never add login hurdles again without asking.
- Team Access (v2.0.8): Lab Admin + Lab Lead see it; NO role checks on its buttons (Studio testing without login must
  work). Role = dropdown (incl. "Engineer, Manager", "Lab Admin, Manager"). Reset Password = clear the cell.
- No backend words (Excel/OneDrive/Microsoft) on screens ordinary users see; Data Health + Photo check are admin-only.
- Title Case for titles/buttons/headers/labels/pills (`pa.tc`); statuses stay UPPERCASE in Excel, display via `nfPill.D`.
- Clickable things are buttons/icons (hand cursor), never labels (`lbl(onselect=)` raises).
- Inputs light with dark text in every state. Named formulas never use variables.
- Communication: user likes terse replies (caveman), asks questions only when blocked.
