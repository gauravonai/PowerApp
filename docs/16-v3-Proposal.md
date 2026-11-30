# v3 proposal: JCB Design Centre · Lab Inventory (multi-lab, Microsoft sign-in, SharePoint Lists)

Status: **UI for approval, no app code yet.** Screens: [`preview/v3/`](preview/v3) (built by `tools/mock/v3/build.py`).

## What changes
| v2 (EDS Lab Material Portal) | v3 (Lab Inventory) |
|---|---|
| One lab (EDS) | Lab picker: EDS, E&C (Electronics & Control), 3D Printing + 3 reserved tiles. New lab = one row in the Labs list, no code |
| Own username/password, Register, Forgot Password | None. Power Apps already knows the person (`User().Email`, name, photo) |
| Roles typed in the Users sheet | Members list: Email + Lab + Role. Not listed = Member (view stock, raise requests). Admin/Lead/Manager per lab |
| Dark photo theme, taglines, hex icons | Light, white cards, one accent (JCB yellow), Open Sans, status colours only where they mean something |
| BOM Compare and New Request on two screens | One flow: paste BOM → stock check → project details → submit |
| 26 screens | About 12 shared screens; each lab switches modules on or off (BOM, Equipment loans, Print jobs, Job costing) |
| Excel workbook in one person's OneDrive | SharePoint Lists on a Design Centre site |

## Roles (from the Microsoft login)
- `gRole = Coalesce(LookUp(Members, Email = Lower(User().Email) && Lab = gLab).Role, "Member")`
- Member: stock, own requests, borrow/return, print requests. Lab Admin: approve, reserve, issue, inward, purchasing.
  Lab Lead: + Team & Roles, Lab Settings. Manager: read all + approvals.
- Office 365 Users connector: people picker ("Issued to"), job title, manager, photo.

## Why SharePoint Lists instead of Excel
| Problem seen with Excel | With Lists |
|---|---|
| Reconnect renamed 10 of 12 tables to `_1`, 2 kept plain → half the formulas blank | List names never change on reconnect |
| Workbook lives in one person's OneDrive (`me,` dataset): app breaks if they leave; everyone needs edit rights on the file | Lives on a team site, owned by the team, permissions by group |
| Two people saving at once → conflicts/locks; slow | Many users at once, row-level saves |
| 2000-row ceiling, no delegation | Filter/Sort on Lab, Status, Email delegate; big lists fine |
| No history of who changed what | Version history on every item |
| Photos/attachments awkward | Attachments per item (harness photos, STL files) |
| — | Power Automate triggers: Teams/mail on approve, overdue return, low stock |

Cost: standard connector, no premium licence. Dataverse would need premium; Dataverse for Teams only if the app lives inside Teams.

Rule that keeps it fast: **OnHand is a column on Items**, updated in the same save as each Movement row
(Movements stay as the audit trail). No live Sum over all movements (that is what made `nfStock` heavy and non-delegable).

## Lists (one set for all labs, every list has a Lab column)
Labs · Members · Items (consumables, equipment, materials: Type column) · Movements · Requests · RequestLines ·
Loans (equipment out/in) · PrintJobs · Purchasing (PR/PO) · Settings. EDS job costing/invoices: later, same pattern.
Migration: current workbook → Lists with a one-time import (Lists "From Excel" or a script), OnHand computed once.

## Lessons from v2 kept in v3
- One name per data source, never `_1`; System Check screen stays (admin only).
- Small formulas per screen; no giant nested parser. BOM paste: split lines, normalise tab/comma/semicolon, last number = qty.
- Every Patch checks its result and tells the user.
