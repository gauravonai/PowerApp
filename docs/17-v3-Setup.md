# Lab Inventory v3 — Setup (SharePoint Lists + Power Apps)

JCB Design Centre, Pune · EDS Lab · E&C Lab · 3D Printing Lab · app version 3.0

You need: your SharePoint site (or Team), Power Apps Studio, and two files:

- `excel/Lab-Inventory-Lists-Import.xlsx`: your existing data, converted. There is one sheet and one Excel table per list.
- `app/Lab-Inventory-v3.0.msapp`: the app.

The whole setup takes about 30–40 minutes, done once.

---

## 1. Create the 11 lists (about 20 min)

Do this once per sheet, in this order: Labs, LabMembers, LabItems, LabMoves, LabRequests, LabRequestLines, LabLoans, LabPrintJobs, LabPurchasing, LabSettings, LabInvoices.

1. Open your SharePoint site and select **New → List → From Excel**.
2. Upload `Lab-Inventory-Lists-Import.xlsx` the first time; after that, pick it from the site's Documents.
3. **Select a table**: choose the table with the same name as the list, for example `LabItems`.
4. On the column screen, check every column's type against the table below:
   - The **Title** column stays *Single line of text*. It is the key column; leave its name as **Title**.
   - Columns in the **Number** cell → *Number*.
   - Columns in the **Date** cell → *Date and time*.
   - Columns in the **Multiple lines** cell → *Multiple lines of text*. If you cannot pick that type here, see the note under the table.
   - **Every other column → *Single line of text***, even when it looks like a number: PRNumber, PONumber, Reference, SettingValue, CostCentre, SerialNo, part numbers, and so on. Lists sometimes guesses Number for these; change it back to text.
5. **Name** the list exactly like the table: `LabItems`, not "Lab Items" and not "LabItems1". Then select **Create**.

| List | Number | Date and time | Multiple lines of text (plain) |
|---|---|---|---|
| **Labs** | SortOrder | — | — |
| **LabMembers** | — | — | — |
| **LabItems** | UnitCost, ReorderLevel, OnHand, Reserved, CalIntervalMonths, SeatsTotal, SeatsUsed, AnnualCost | DueBack, CalDue, ExpiryDate | Notes |
| **LabMoves** | Qty, UnitCost | MoveDate | — |
| **LabRequests** | NoOfCircuits | DateRaised, RequiredBy, LastUpdated | Scope, History |
| **LabRequestLines** | Sr, QtyRequested, QtyReserved, QtyReleased, UnitCost | — | — |
| **LabLoans** | — | IssuedOn, DueBack, ReturnedOn | — |
| **LabPrintJobs** | Quantity, Progress, MaterialUsed | NeededBy, DateRaised | Notes |
| **LabPurchasing** | Qty, Amount | DateRaised, ExpectedDate | Notes |
| **LabSettings** | — | — | — |
| **LabInvoices** | NoOfCircuits, MaterialCost, AssemblyCost, TransportCost, TotalCost | InvoiceDate | JobDescription, LinesJson |


**Multiple lines columns.** If the import offered no *Multiple lines* type, do this after the list is created:

1. Open the column → **Edit** → *Type* = **Multiple lines of text**.
2. Under *More options*, set **Use enhanced rich text** = **Off**. The app needs plain text.

This matters for History, Scope and LinesJson, which grow past 255 characters.

**Rows with Lab = SAMPLE** exist only to teach Lists the column types. The app never shows them, so you can delete them later if you like.

**Limit.** The Lists import takes up to 5,000 rows per table. Your biggest list, LabMoves, has 775 rows.

## 2. Who can open it (2 min)

- Everyone who uses the app needs **Edit** permission on the site, through the site's *Members* group. The app reads and writes the lists as the signed-in person.
- In Power Apps, after step 3: **Share** the app with the same people, or with the Team / M365 group.

## 3. Import the app and connect the lists (about 10 min)

1. Go to make.powerapps.com → **Apps → Import canvas app**, or in Studio: **Open → Browse** → `Lab-Inventory-v3.0.msapp`.
2. Studio opens it with red error marks everywhere. That is expected: no lists are connected yet.
3. Open **Data** (left bar) → **Add data**:
   - Choose **SharePoint** → your site → tick **all 11 lists** → **Connect**.
     - The names must appear exactly as Labs, LabMembers, LabItems, and so on. If Studio shows `LabItems_1`, the list was added twice: remove both and add it once.
   - **Add data** again → **Office 365 Users** → **Connect**. This powers the people search when you issue equipment or add a person.
4. Open **Settings → General → Data row limit** and set it to **2000**.
5. Make sure **Settings → Updates → Power Fx 1.0** is **On**. It is already on in this file; check it once anyway.
6. Select **App → OnStart → Run OnStart**, then press **Play** (F5).
7. The red marks disappear after step 3. If any remain, open **App checker** and send me a screenshot.
8. **Save**, then **Publish**.

## 4. Check it (1 min)

On the lab picker, select **System Check** (top right). Every row should say **OK**:

- Each list shows its row count. *Not connected* means the list name differs from the one above.
- **Office 365 Users** shows your name.
- **You (Microsoft sign-in)** shows your JCB email.
- **Your roles** shows "EDS: Lab Lead, EC: Lab Lead, 3DP: Lab Lead" for you.

If **Your roles** says *Member everywhere*, your sign-in email is not the one in LabMembers. Fix the Title cell of your LabMembers row so it matches the email shown on System Check exactly, in lower case.

## 5. People and roles (no passwords, no registration)

The app signs people in with their Microsoft account automatically.

| Role | What they get |
|---|---|
| *(not listed)* = **Member** | Sees stock, raises requests and print jobs, sees their own items |
| **Lab Admin** | + approves and issues, moves stock, equipment and licences, purchasing, job costing |
| **Lab Lead** | + Team & Roles, Lab Settings, adds labs |
| **Manager** | Approves / rejects requests and sees the admin pages of the labs they are given (Lab = ALL for every lab) |

- **In the app**: open **Team & Roles** in a lab and use **+ Add Person**:
  - Search by name. This needs Office 365 Users.
  - Pick a role; change it with the dropdown; remove a person with **Remove**.
  - Only the Lab Lead can do this, and never on their own row.
- **Rescue path**: edit the **LabMembers** list directly.
  - Title = email in lower case.
  - Lab = EDS / EC / 3DP, or **ALL** for every lab.
  - Role = one of the four roles above.
  - Active = Yes / No.
- The 99 people from your old workbook were imported as `username@jcb.com` with their old roles:
  - Engineer → Member.
  - Gaurav Shelke is also Lab Lead of E&C and 3DP.
  - If JCB emails use a different pattern, fix the Title column once, either in the list's grid view (**Edit in grid view**) or in Excel.

## 6. Everyday admin without touching the app

- **Add a lab**: either add a row to **Labs**, or use **Lab Settings → Add a new lab → Add Lab**. It appears on the start page at once, in one of the blurred future tiles.
- **Low-stock rule and cost rates**: set these in **LabSettings**, or in **Lab Settings** in the app:
  - `LowStockPct_*`
  - `CircuitsPerHour`
  - `ManpowerRatePerHour`
  - `MachineDepreciationPA`
  - `StandardHoursPA`
  - `ElectricityPerHour`
  - `TransportFlat`
- **Numbering** is automatic and per lab: EDS-REQ-00001, EDS-PUR-00001, EC-LN-00001, 3DP-PJ-00001, EDS-JC-00001.
- **Stock is never typed in.** OnHand changes only through Stock Movement, issue, receive and return. Every change also writes a row to LabMoves (Stock Transactions).

## 7. If something looks wrong

1. Open **System Check** first and send a screenshot.
2. Lists look empty → check that the data row limit is 2000, the list names are exact, and Power Fx 1.0 is on.
3. "Could not save: …" → that is SharePoint's own message. Usually it is a column type mismatch, for example a text column created as Number. Fix the column type in the list.
