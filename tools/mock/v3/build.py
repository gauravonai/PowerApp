"""v3 UI mockups (JCB Design Centre · Lab Inventory): static 1366x768 pages for approval before any app code.

    python3 tools/mock/v3/build.py            -> docs/preview/v3/html/*.html
    node tools/mock/v3/shoot.js               -> docs/preview/v3/*.png

Every element maps to a Power Apps classic control: rectangles/containers (radius, light shadow), labels,
buttons, galleries, text inputs, dropdowns, images (SVG icons as data URIs, one pre-blurred PNG for the
"coming soon" tiles). Font: Open Sans (built into Power Apps). No CSS-only effects the app cannot copy.
"""
import base64
import os
import re

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(HERE)))
OUT = os.path.join(ROOT, "docs", "preview", "v3", "html")


def icon(name, size=18, color="currentColor", sw=1.8):
    svg = open(os.path.join(HERE, "icons", name + ".svg")).read()
    svg = re.sub(r"<!--.*?-->", "", svg, flags=re.S).strip()
    svg = re.sub(r'class="[^"]*"', "", svg)
    svg = svg.replace('width="24"', 'width="%d"' % size).replace('height="24"', 'height="%d"' % size)
    svg = svg.replace('stroke="currentColor"', 'stroke="%s"' % color).replace('stroke-width="2"', 'stroke-width="%s"' % sw)
    return "<span class='ic'>%s</span>" % svg


def fonts():
    css = ""
    for w in (400, 500, 600, 700):
        p = os.path.join(HERE, "fonts", "open-sans-latin-%d-normal.woff2" % w)
        css += ("@font-face{font-family:'Open Sans';font-weight:%d;src:url(data:font/woff2;base64,%s) format('woff2')}"
                % (w, base64.b64encode(open(p, "rb").read()).decode()))
    return css


# ----------------------------------------------------------------------------------------------- design tokens
CSS = r"""
:root{
 --canvas:#F4F5F7; --surface:#FFFFFF; --line:#E6E8EC; --line2:#EEF0F3;
 --ink:#15171C; --ink2:#4A5060; --mute:#8A90A0;
 --brand:#FCB026; --brand-ink:#15171C; --brand-soft:#FFF5DD; --charcoal:#1C1E22;
 --eds:#E09B00; --eds-soft:#FFF4DA; --enc:#2F6FED; --enc-soft:#EAF1FE; --tdp:#0E9F97; --tdp-soft:#E3F6F4;
 --ok:#12805C; --ok-soft:#E5F4EE; --warn:#B45309; --warn-soft:#FDF1E3; --bad:#B42318; --bad-soft:#FDECEA;
 --info:#2F6FED; --info-soft:#EAF1FE; --grey-soft:#F0F1F4;
 --r:12px; --sh:0 1px 2px rgba(16,24,40,.05),0 1px 3px rgba(16,24,40,.08);
}
*{box-sizing:border-box;margin:0;padding:0}
html,body{width:1366px;height:768px;overflow:hidden;background:var(--canvas);font-family:'Open Sans',sans-serif;color:var(--ink);font-size:13px}
.ic{display:inline-flex;align-items:center;justify-content:center;line-height:0}
/* top bar */
.top{position:absolute;left:0;top:0;right:0;height:60px;background:var(--surface);border-bottom:1px solid var(--line);display:flex;align-items:center;padding:0 24px;gap:14px;z-index:2}
.logo{display:inline-flex;align-items:center;justify-content:center;background:var(--charcoal);color:#fff;font-weight:700;font-size:15px;letter-spacing:.5px;
 height:30px;padding:0 10px 0 22px;border-radius:6px;position:relative}
.logo:before{content:'';position:absolute;left:8px;top:8px;width:8px;height:8px;background:var(--brand);border-radius:1px}
.brand b{display:block;font-size:14px;font-weight:700;line-height:1.15} .brand span{font-size:11.5px;color:var(--mute)}
.sp{flex:1}
.search{display:flex;align-items:center;gap:8px;width:340px;height:36px;border:1px solid var(--line);border-radius:8px;padding:0 12px;color:var(--mute);background:var(--canvas)}
.iconbtn{width:36px;height:36px;border-radius:8px;display:flex;align-items:center;justify-content:center;color:var(--ink2);position:relative}
.iconbtn i{position:absolute;right:8px;top:7px;width:7px;height:7px;border-radius:50%;background:var(--bad);border:1.5px solid #fff}
.me{display:flex;align-items:center;gap:10px;padding-left:12px;border-left:1px solid var(--line)}
.av{width:34px;height:34px;border-radius:50%;background:#2B2F36;color:#fff;font-weight:600;font-size:12.5px;display:flex;align-items:center;justify-content:center}
.me b{display:block;font-size:13px;font-weight:600;line-height:1.2} .me span{font-size:11.5px;color:var(--mute)}
/* buttons, pills, inputs */
.btn{white-space:nowrap;display:inline-flex;align-items:center;gap:8px;height:36px;padding:0 16px;border-radius:8px;font-weight:600;font-size:13px;border:1px solid var(--line);background:var(--surface);color:var(--ink)}
.btn.pri{background:var(--brand);border-color:var(--brand);color:var(--brand-ink)}
.btn.dark{background:var(--charcoal);border-color:var(--charcoal);color:#fff}
.btn.sm{height:30px;padding:0 12px;font-size:12px}
.pill{display:inline-flex;align-items:center;gap:6px;height:22px;padding:0 9px;border-radius:11px;font-size:11.5px;font-weight:600;white-space:nowrap}
.pill:before{content:'';width:6px;height:6px;border-radius:50%;background:currentColor}
.ok{color:var(--ok);background:var(--ok-soft)} .warn{color:var(--warn);background:var(--warn-soft)} .bad{color:var(--bad);background:var(--bad-soft)}
.info{color:var(--info);background:var(--info-soft)} .grey{color:var(--ink2);background:var(--grey-soft)}
.chip{display:inline-flex;align-items:center;height:28px;padding:0 12px;border-radius:14px;border:1px solid var(--line);background:var(--surface);font-weight:600;font-size:12px;color:var(--ink2)}
.chip.on{background:var(--charcoal);border-color:var(--charcoal);color:#fff}
.chip em{font-style:normal;margin-left:6px;color:var(--mute);font-weight:600} .chip.on em{color:#C9CDD6}
.field{display:flex;flex-direction:column;gap:6px} .field label{font-size:12px;font-weight:600;color:var(--ink2)}
.inp{height:36px;border:1px solid var(--line);border-radius:8px;background:var(--surface);display:flex;align-items:center;padding:0 12px;gap:8px;color:var(--ink)}
.inp.hint{color:var(--mute)}
.card{background:var(--surface);border:1px solid var(--line);border-radius:var(--r);box-shadow:var(--sh)}
.card-h{display:flex;align-items:center;gap:10px;padding:14px 18px;border-bottom:1px solid var(--line2)}
.card-h h3{font-size:14px;font-weight:700} .card-h .sp{flex:1} .card-h a{font-size:12px;font-weight:600;color:var(--ink2)}
/* workspace */
.rail{position:absolute;left:0;top:60px;bottom:0;width:236px;background:var(--surface);border-right:1px solid var(--line);padding:16px 12px}
.lab-sw{display:flex;align-items:center;gap:10px;padding:10px;border:1px solid var(--line);border-radius:10px;margin-bottom:18px}
.lab-ic{width:34px;height:34px;border-radius:9px;display:flex;align-items:center;justify-content:center}
.lab-sw b{display:block;font-size:13px} .lab-sw span{font-size:11px;color:var(--mute)}
.nav-h{font-size:10.5px;font-weight:700;letter-spacing:.8px;color:var(--mute);text-transform:uppercase;margin:14px 10px 6px}
.nav{display:flex;align-items:center;gap:11px;height:38px;padding:0 10px;border-radius:8px;color:var(--ink2);font-weight:600;font-size:13px;margin-bottom:2px}
.nav.on{background:var(--brand-soft);color:var(--ink)} .nav.on .ic{color:#B57A00}
.nav em{margin-left:auto;font-style:normal;font-size:11px;font-weight:700;background:var(--charcoal);color:#fff;border-radius:9px;padding:1px 7px}
.rail-foot{position:absolute;left:12px;right:12px;bottom:14px}
.main{position:absolute;left:236px;top:60px;right:0;bottom:0;padding:24px 28px;overflow:hidden}
.ph{display:flex;align-items:flex-end;gap:12px;margin-bottom:18px}
.ph h1{font-size:22px;font-weight:700;line-height:1.2} .ph p{color:var(--mute);font-size:12.5px;margin-top:3px}
.crumb{font-size:12px;color:var(--mute);font-weight:600;margin-bottom:4px}
.kpis{display:grid;grid-template-columns:repeat(4,1fr);gap:16px;margin-bottom:18px}
.kpi{padding:16px 18px} .kpi span{font-size:12px;color:var(--ink2);font-weight:600;display:flex;align-items:center;gap:8px}
.kpi b{display:block;font-size:28px;font-weight:700;margin-top:6px;line-height:1.1} .kpi small{font-size:11.5px;color:var(--mute)}
table{width:100%;border-collapse:collapse} th{white-space:nowrap;font-size:11px;font-weight:700;color:var(--mute);text-transform:uppercase;letter-spacing:.5px;text-align:left;padding:9px 18px;background:#FAFBFC;border-bottom:1px solid var(--line2)}
td{padding:0 18px;height:46px;border-bottom:1px solid var(--line2);font-size:13px;color:var(--ink)} td.m{color:var(--ink2)} td.r,th.r{text-align:right}
.mono{font-family:'Open Sans';font-weight:600;letter-spacing:.2px}
.sub{display:block;font-size:11.5px;color:var(--mute);margin-top:1px}
.bar{height:6px;border-radius:3px;background:var(--grey-soft);overflow:hidden;width:120px} .bar i{display:block;height:100%;border-radius:3px}
"""


def page(title, body, extra=""):
    return ("<!doctype html><html><head><meta charset='utf-8'><title>%s</title><style>%s%s%s</style></head><body>%s</body></html>"
            % (title, fonts(), CSS, extra, body))


def topbar(user=("GS", "Gaurav Shelke", "Lab Lead · EDS"), search=True):
    return ("<div class='top'><span class='logo'>JCB</span><div class='brand'><b>Lab Inventory</b><span>JCB Design Centre, Pune</span></div>"
            "<div class='sp'></div>%s<div class='iconbtn'>%s<i></i></div>"
            "<div class='me'><div class='av'>%s</div><div><b>%s</b><span>%s</span></div>%s</div></div>"
            % ("<div class='search'>%sSearch parts, requests, equipment…</div>" % icon("search", 16) if search else "",
               icon("bell", 19), user[0], user[1], user[2], icon("chevron-down", 16, "#8A90A0")))


LABS = {"eds": ("EDS Lab", "Electrical Development", "cable", "var(--eds)", "var(--eds-soft)"),
        "enc": ("ENC Lab", "Electronics & Control", "cpu", "var(--enc)", "var(--enc-soft)"),
        "tdp": ("3D Printing Lab", "Additive Manufacturing", "printer", "var(--tdp)", "var(--tdp-soft)")}


def rail(lab, active, items, admin):
    n, full, ic, col, soft = LABS[lab]
    nav = "".join("<div class='nav%s'>%s%s%s</div>" % (" on" if k == active else "", icon(i, 18), t,
                                                     "<em>%s</em>" % b if b else "") for k, i, t, b in items)
    adm = "".join("<div class='nav%s'>%s%s</div>" % (" on" if k == active else "", icon(i, 18), t) for k, i, t in admin)
    return ("<div class='rail'><div class='lab-sw'><div class='lab-ic' style='background:%s'>%s</div><div><b>%s</b><span>%s</span></div>"
            "<div class='sp'></div>%s</div><div class='nav-h'>Workspace</div>%s<div class='nav-h'>Lab admin</div>%s"
            "<div class='rail-foot'><div class='nav'>%sAll labs</div></div></div>"
            % (soft, icon(ic, 18, col), n, full, icon("chevron-down", 16, "#8A90A0"), nav, adm, icon("layout-dashboard", 18)))


EDS_NAV = [("ov", "layout-dashboard", "Overview", ""), ("stock", "package", "Stock", ""), ("req", "clipboard-list", "Requests", "3"),
           ("buy", "shopping-cart", "Purchasing", ""), ("bill", "receipt", "Job Costing", "")]
ADMIN = [("team", "users", "Team & Roles"), ("set", "settings", "Lab Settings")]


# ----------------------------------------------------------------------------------------------- 01 welcome
def welcome():
    extra = r"""
body{background:#FFFFFF}
.w{position:absolute;inset:0;display:flex;flex-direction:column;align-items:center;justify-content:center}
.w .logo{height:46px;font-size:22px;padding:0 16px 0 34px;border-radius:9px}.w .logo:before{left:12px;top:13px;width:12px;height:12px}
.w h1{font-size:34px;font-weight:700;margin-top:28px;letter-spacing:-.3px} .w p{font-size:15px;color:var(--ink2);margin-top:8px}
.who{margin-top:40px;width:420px;padding:18px 20px;display:flex;align-items:center;gap:14px}
.who .av{width:44px;height:44px;font-size:15px}.who b{display:block;font-size:14px}.who span{font-size:12px;color:var(--mute)}
.ms{display:flex;align-items:center;gap:6px;font-size:11.5px;color:var(--ok);font-weight:600;margin-top:3px}
.go{margin-top:18px;width:420px;height:46px;justify-content:center;font-size:14px}
.foot{position:absolute;bottom:24px;left:0;right:0;text-align:center;font-size:11.5px;color:var(--mute)}
.line{position:absolute;left:0;right:0;top:0;height:4px;background:var(--brand)}
"""
    body = ("<div class='line'></div><div class='w'><span class='logo'>JCB</span><h1>Lab Inventory</h1>"
            "<p>JCB Design Centre · stock, requests and equipment for every lab</p>"
            "<div class='card who'><div class='av'>GS</div><div><b>Gaurav Shelke</b><span>gaurav.shelke@jcb.com</span>"
            "<div class='ms'>%sSigned in with your JCB Microsoft account</div></div></div>"
            "<div class='btn pri go'>Continue %s</div></div>"
            "<div class='foot'>Version 3.0 · JCB India, Pune</div>" % (icon("shield-check", 14, "var(--ok)"), icon("arrow-right", 17)))
    return page("Welcome", body, extra)


# ----------------------------------------------------------------------------------------------- 02 lab hub
def hub():
    extra = r"""
.wrap{position:absolute;left:0;right:0;top:60px;bottom:0;padding:34px 56px}
.wrap h1{font-size:24px;font-weight:700} .wrap p.l{color:var(--ink2);font-size:13.5px;margin-top:4px}
.labs{display:grid;grid-template-columns:repeat(3,1fr);gap:24px;margin-top:26px}
.lab{padding:24px;height:340px;display:flex;flex-direction:column;position:relative}
.lab .big{width:56px;height:56px;border-radius:14px;display:flex;align-items:center;justify-content:center}
.lab h2{font-size:19px;font-weight:700;margin-top:18px} .lab .full{font-size:12.5px;color:var(--mute);margin-top:2px}
.lab .desc{font-size:13px;color:var(--ink2);margin-top:12px;line-height:1.5}
.stats{display:flex;gap:0;margin-top:auto;border-top:1px solid var(--line2);padding-top:14px;padding-right:48px}
.stats div{flex:1} .stats b{display:block;font-size:18px;font-weight:700} .stats span{font-size:11px;color:var(--mute);font-weight:600}
.role{position:absolute;right:20px;top:22px}
.open{position:absolute;right:20px;bottom:18px;width:34px;height:34px;border-radius:9px;background:var(--charcoal);display:flex;align-items:center;justify-content:center}
.soon{display:grid;grid-template-columns:repeat(3,1fr);gap:24px;margin-top:22px}
.ghost{height:150px;border-radius:var(--r);border:1px dashed #D4D8DF;background:#FAFBFC;position:relative;overflow:hidden}
.ghost .blur{position:absolute;inset:0;padding:20px 22px;filter:blur(5px);opacity:.55}
.ghost .blur i{display:block;width:46px;height:46px;border-radius:12px;background:#DADDE3}
.ghost .blur s{display:block;width:150px;height:12px;border-radius:6px;background:#DADDE3;margin-top:14px;text-decoration:none}
.ghost .blur u{display:block;width:220px;height:9px;border-radius:5px;background:#E4E6EA;margin-top:9px;text-decoration:none}
.ghost .tag{position:absolute;inset:0;display:flex;align-items:center;justify-content:center;gap:8px;font-weight:600;font-size:12.5px;color:var(--mute)}
"""
    def lab(k, desc, stats, role):
        n, full, ic, col, soft = LABS[k]
        return ("<div class='card lab'><span class='pill grey role'>%s</span><div class='big' style='background:%s'>%s</div><h2>%s</h2>"
                "<div class='full'>%s</div><div class='desc'>%s</div><div class='stats'>%s</div><div class='open'>%s</div></div>"
                % (role, soft, icon(ic, 28, col, 1.7), n, full, desc,
                   "".join("<div><b%s>%s</b><span>%s</span></div>" % (" style='color:var(--bad)'" if w else "", v, t) for v, t, w in stats),
                   icon("arrow-right", 17, "#fff")))
    body = (topbar() + "<div class='wrap'><h1>Good afternoon, Gaurav</h1><p class='l'>Choose a lab to open its stock, requests and equipment.</p>"
            "<div class='labs'>"
            + lab("eds", "Harness components, wires, connectors and tools. Check a BOM, request material, track release.",
                  [("418", "Items", 0), ("10", "Out of stock", 1), ("3", "My open requests", 0)], "Lab Lead")
            + lab("enc", "Analysers, CAN tools, test instruments and software licences. Book out, return, calibration.",
                  [("64", "Equipment", 0), ("12", "Issued now", 0), ("2", "Overdue", 1)], "Member")
            + lab("tdp", "Filament, resin and printer spares. Request a print, track material and orders.",
                  [("38", "Materials", 0), ("4", "Jobs in queue", 0), ("1", "Low material", 1)], "Member")
            + "</div><div class='soon'>"
            + "".join("<div class='ghost'><div class='blur'><i></i><s></s><u></u></div><div class='tag'>%sSpace for a future lab</div></div>"
                      % icon("plus", 16, "#8A90A0") for _ in range(3))
            + "</div></div>")
    return page("Labs", body, extra)


# ----------------------------------------------------------------------------------------------- 03 EDS overview
def eds_overview():
    extra = r"""
.cols{display:grid;grid-template-columns:1.45fr 1fr;gap:18px}
.qa{display:flex;gap:10px;margin-left:auto}
.low td{height:44px}
"""
    kpi = lambda ic, col, t, v, s: ("<div class='card kpi'><span>%s%s</span><b>%s</b><small>%s</small></div>" % (icon(ic, 16, col), t, v, s))
    reqs = [("REQ-2026-00042", "405/F8525 · 3CX 74KW", "Akshay Kakde", "warn", "Waiting approval", "5 lines · 3 short"),
            ("REQ-2026-00041", "402/RX2039 · USB flashing", "Amol Savatkar", "info", "Ready to issue", "2 lines"),
            ("REQ-2026-00039", "405/F8411 · 4CX Proto", "Alpesh Kumbhar", "bad", "Purchase needed", "7 lines · 2 short"),
            ("REQ-2026-00038", "405/F8302 · Loadall", "Anan Jadhav", "ok", "Issued", "4 lines")]
    rrows = "".join("<tr><td><span class='mono'>%s</span><span class='sub'>%s</span></td><td class='m'>%s<span class='sub'>%s</span></td>"
                    "<td><span class='pill %s'>%s</span></td></tr>" % (a, b, c, f, d, e) for a, b, c, d, e, f in reqs)
    low = [("7211/0025", "1 Way TS312 male hsg", 1, 5, "bad"), ("7214/0024", "4 Way DT04 pin housing", 1, 10, "bad"),
           ("7216/0052", "6 Way Matenlok fem hsg", 2, 20, "warn"), ("7213/0080", "3 Way HPSL fem hsg brown", 8, 10, "warn"),
           ("7204/0025", "DT size 16 pin term nickel", 18, 70, "warn")]
    lrows = "".join("<tr><td><span class='mono'>%s</span><span class='sub'>%s</span></td><td class='r'><b>%d</b> <span class='sub' style='display:inline'>/ %d</span></td>"
                    "<td><div class='bar'><i style='width:%d%%;background:var(--%s)'></i></div></td></tr>"
                    % (p, d, a, m, max(6, min(100, 100 * a // m)), c) for p, d, a, m, c in low)
    body = (topbar() + rail("eds", "ov", EDS_NAV, ADMIN)
            + "<div class='main'><div class='ph'><div><div class='crumb'>EDS Lab</div><h1>Overview</h1><p>Live from the lab list · updated 2 min ago</p></div>"
              "<div class='qa'><div class='btn'>%sCheck a BOM</div><div class='btn pri'>%sNew request</div></div></div>"
              % (icon("file-spreadsheet", 16), icon("plus", 16))
            + "<div class='kpis'>" + kpi("clipboard-list", "#B57A00", "Open requests", "6", "2 waiting for approval")
            + kpi("circle-check", "var(--ok)", "Ready to issue", "2", "reserved, not yet handed over")
            + kpi("triangle-alert", "var(--warn)", "Low stock", "37", "below reorder level")
            + kpi("package", "var(--bad)", "Out of stock", "10", "4 already on order") + "</div>"
            + "<div class='cols'><div class='card'><div class='card-h'><h3>Needs your action</h3><div class='sp'></div><a>All requests ›</a></div>"
              "<table><tr><th>Request</th><th>Raised by</th><th>Status</th></tr>%s</table></div>" % rrows
            + "<div class='card low'><div class='card-h'><h3>Low and out of stock</h3><div class='sp'></div><a>Stock ›</a></div>"
              "<table><tr><th>Part</th><th class='r'>On hand</th><th>Level</th></tr>%s</table></div></div></div>" % lrows)
    return page("EDS overview", body, extra)


# ----------------------------------------------------------------------------------------------- 04 EDS new request (BOM)
def eds_request():
    extra = r"""
.grid2{display:grid;grid-template-columns:1fr 300px;gap:18px}
.steps{display:flex;gap:8px;margin-left:auto;align-items:center}
.st{display:flex;align-items:center;gap:8px;font-size:12.5px;font-weight:600;color:var(--mute)}
.st b{width:24px;height:24px;border-radius:50%;border:1.5px solid #CDD1D8;display:flex;align-items:center;justify-content:center;font-size:11.5px;color:var(--mute)}
.st.done b{background:var(--ok);border-color:var(--ok);color:#fff} .st.on{color:var(--ink)} .st.on b{background:var(--charcoal);border-color:var(--charcoal);color:#fff}
.st+.st:before{content:'';width:26px;height:1.5px;background:#D6D9DF;margin-right:2px}
.paste{display:flex;align-items:center;gap:12px;padding:12px 16px;border-bottom:1px solid var(--line2);background:#FAFBFC}
.paste .file{display:flex;align-items:center;gap:8px;font-weight:600;font-size:12.5px}
.paste span{font-size:12px;color:var(--mute)}
.sum{padding:18px} .sum h3{font-size:14px;font-weight:700;margin-bottom:12px}
.srow{display:flex;align-items:center;justify-content:space-between;height:34px;font-size:13px;color:var(--ink2);border-bottom:1px dashed var(--line2)}
.srow b{color:var(--ink);font-size:14px}
.total{display:flex;justify-content:space-between;align-items:baseline;margin-top:14px} .total b{font-size:22px}
.note{margin-top:14px;padding:10px 12px;border-radius:8px;background:var(--warn-soft);color:#7A3E06;font-size:12px;line-height:1.45}
.bom td{height:43px}
"""
    lines = [(1, "MC00001A3XXXXX001", "Wire CLA 1 sq mm", 10, "2,000", "ok", "Available"),
             (2, "MC000RVT1CXX2SQ001", "Revine Tech 1 sq mm, 2 sq mm HST", 6, "1", "warn", "Short 5"),
             (3, "7214/0024", "4 Way DT04 pin housing", 4, "1", "warn", "Short 3"),
             (4, "7211/0025", "1 Way TS312 male hsg", 3, "0", "bad", "Out of stock"),
             (5, "NEW/PART-0099", "Not in the lab list", 2, "—", "info", "New part")]
    rows = "".join("<tr><td class='m'>%d</td><td><span class='mono'>%s</span><span class='sub'>%s</span></td><td class='r'><b>%d</b></td>"
                   "<td class='r m'>%s</td><td><span class='pill %s'>%s</span></td></tr>" % l for l in lines)
    body = (topbar() + rail("eds", "req", EDS_NAV, ADMIN)
            + "<div class='main'><div class='ph'><div><div class='crumb'>EDS Lab › Requests</div><h1>New request</h1>"
              "<p>Paste the BOM from Excel. Stock is checked line by line before you add project details.</p></div>"
              "<div class='steps'><div class='st done'><b>✓</b>BOM</div><div class='st on'><b>2</b>Check stock</div>"
              "<div class='st'><b>3</b>Project details</div><div class='st'><b>4</b>Submit</div></div></div>"
            + "<div class='grid2'><div class='card bom'><div class='paste'><div class='file'>%sPasted from Excel</div>"
              "<span>5 lines read · same part on two lines is added up</span><div class='sp' style='flex:1'></div>"
              "<div class='btn sm'>%sPaste again</div></div>"
              "<table><tr><th>#</th><th>Part</th><th class='r'>Need</th><th class='r'>Available</th><th>Status</th></tr>%s</table></div>"
              % (icon("file-spreadsheet", 16, "var(--ok)"), icon("upload", 14), rows)
            + "<div class='card sum'><h3>Summary</h3>"
              "<div class='srow'>Lines<b>5</b></div><div class='srow'>Available now<b style='color:var(--ok)'>1</b></div>"
              "<div class='srow'>Short / out of stock<b style='color:var(--warn)'>3</b></div><div class='srow'>New parts<b style='color:var(--info)'>1</b></div>"
              "<div class='total'><span class='m' style='color:var(--ink2)'>Est. material value</span><b>₹1,284</b></div>"
              "<div class='note'>Short lines are added to Purchasing automatically when the store reserves your request.</div>"
              "<div class='btn pri' style='width:100%%;justify-content:center;margin-top:16px;height:42px'>Continue to project details %s</div>"
              "</div></div></div>" % icon("arrow-right", 16))
    return page("New request", body, extra)


# ----------------------------------------------------------------------------------------------- 05 ENC issue & return
def enc_equipment():
    extra = r"""
.main{right:380px}
.chips{display:flex;gap:8px;margin-bottom:14px}
.eq td{height:52px}
.thumb{flex:0 0 34px;width:34px;height:34px;border-radius:8px;background:var(--enc-soft);display:inline-flex;align-items:center;justify-content:center}
.eqc{display:flex;align-items:center;gap:12px;white-space:nowrap}
.drawer{position:absolute;right:0;top:60px;bottom:0;width:380px;background:var(--surface);border-left:1px solid var(--line);box-shadow:-8px 0 24px rgba(16,24,40,.06);padding:22px 24px}
.drawer h2{font-size:17px;font-weight:700} .drawer .x{position:absolute;right:20px;top:20px;color:var(--mute)}
.asset{display:flex;gap:12px;align-items:center;padding:12px;border-radius:10px;background:var(--canvas);margin:16px 0 18px}
.asset b{display:block;font-size:13.5px} .asset span{font-size:11.5px;color:var(--mute)}
.drawer .field{margin-bottom:14px}
.person{display:flex;align-items:center;gap:10px} .person .av{width:24px;height:24px;font-size:10px;background:#5B6472}
.foot2{position:absolute;left:24px;right:24px;bottom:20px;display:flex;gap:10px} .foot2 .btn{flex:1;justify-content:center;height:42px}
"""
    nav = [("ov", "layout-dashboard", "Overview", ""), ("eq", "arrow-left-right", "Equipment", ""), ("stock", "package", "Consumables", ""),
           ("lic", "shield-check", "Software Licences", ""), ("cal", "calendar", "Calibration", "2"), ("buy", "shopping-cart", "Purchasing", "")]
    eq = [("Vector VN1640A CAN interface", "ENC-0012 · CAN/LIN", "ok", "Available", "Mar 2027", "Issue"),
          ("Keysight DSOX3024T scope", "ENC-0003 · 200 MHz, 4 ch", "info", "Rohan M. · due 2 Dec", "Jan 2027", "Return"),
          ("PEAK PCAN-USB Pro FD", "ENC-0021 · CAN FD", "bad", "Overdue · Sneha P.", "Not needed", "Return"),
          ("Fluke 87V multimeter", "ENC-0007 · True RMS", "warn", "Calibration due", "Due 05 Dec", "Calibrate"),
          ("Chroma 62012P DC supply", "ENC-0015 · 600 W", "ok", "Available", "Aug 2027", "Issue")]
    rows = "".join("<tr><td><div class='eqc'><span class='thumb'>%s</span><span><b style='font-weight:600'>%s</b><span class='sub'>%s</span></span></div></td>"
                   "<td><span class='pill %s'>%s</span></td><td class='m' style='white-space:nowrap'>%s</td><td class='r'><span class='btn sm%s'>%s</span></td></tr>"
                   % (icon("cpu", 17, "var(--enc)"), a, b, c, d, e, " dark" if f == "Issue" else "", f) for a, b, c, d, e, f in eq)
    body = (topbar(("GS", "Gaurav Shelke", "Member · ENC")) + rail("enc", "eq", nav, ADMIN)
            + "<div class='main'><div class='ph'><div><div class='crumb'>ENC Lab</div><h1>Equipment</h1><p>Book out instruments and tools, see who has what and when it comes back.</p></div></div>"
              "<div class='chips'><span class='chip on'>All<em>64</em></span><span class='chip'>Available<em>49</em></span><span class='chip'>Issued<em>12</em></span>"
              "<span class='chip'>Overdue<em>2</em></span><span class='chip'>Calibration due<em>3</em></span></div>"
              "<div class='card eq'><table><tr><th>Equipment</th><th>Status</th><th>Calibration</th><th></th></tr>%s</table></div></div>" % rows
            + "<div class='drawer'><span class='x'>%s</span><h2>Issue equipment</h2>"
              "<div class='asset'><span class='thumb' style='margin:0'>%s</span><div><b>Vector VN1640A CAN interface</b><span>ENC-0012 · Shelf C-2</span></div></div>"
              "<div class='field'><label>Issued to</label><div class='inp'><span class='person'><span class='av'>AK</span>Akshay Kakde</span>"
              "<span style='margin-left:auto;font-size:11.5px;color:var(--mute)'>from JCB directory</span></div></div>"
              "<div class='field'><label>Project / reason</label><div class='inp'>3CX 74KW CAN logging, cab harness proto</div></div>"
              "<div class='field'><label>Return by</label><div class='inp'>%s 05 Dec 2026</div></div>"
              "<div class='field'><label>Condition at issue</label><div class='inp hint'>Optional note, e.g. cable set complete</div></div>"
              "<div class='foot2'><div class='btn'>Cancel</div><div class='btn pri'>Issue now</div></div></div>"
              % (icon("x", 18), icon("cpu", 17, "var(--enc)"), icon("calendar", 15, "#8A90A0")))
    return page("ENC equipment", body, extra)


# ----------------------------------------------------------------------------------------------- 06 3D printing
def tdp_jobs():
    extra = r"""
.mats{display:grid;grid-template-columns:repeat(4,1fr);gap:14px;margin-bottom:18px}
.mat{padding:14px 16px} .mat .t{display:flex;align-items:center;gap:10px}
.sw{width:30px;height:30px;border-radius:50%;border:3px solid #fff;box-shadow:0 0 0 1px var(--line)}
.mat b{display:block;font-size:13px} .mat span{font-size:11.5px;color:var(--mute)}
.mat .q{display:flex;align-items:baseline;justify-content:space-between;margin-top:12px} .mat .q b{font-size:18px}
.mat .bar{width:100%;margin-top:8px}
.jobs td{height:50px}
.prog{display:flex;align-items:center;gap:8px} .prog .bar{width:90px}
"""
    nav = [("ov", "layout-dashboard", "Overview", ""), ("jobs", "printer", "Print Jobs", "4"), ("stock", "package", "Materials", ""),
           ("eq", "wrench", "Printers & Spares", ""), ("buy", "shopping-cart", "Purchasing", "")]
    mats = [("#1C1E22", "PLA · Black", "Bambu · 1.75 mm", "3.1 kg", 62, "ok"), ("#F4F4F2", "ABS · White", "Bambu · 1.75 mm", "0.4 kg", 12, "bad"),
            ("#8C8F96", "PA12 Nylon · Grey", "Stratasys F370", "2.2 kg", 55, "ok"), ("#E9C46A", "Tough 2000 resin", "Formlabs Form 3+", "1.1 L", 37, "warn")]
    mc = "".join("<div class='card mat'><div class='t'><span class='sw' style='background:%s'></span><div><b>%s</b><span>%s</span></div></div>"
                 "<div class='q'><b>%s</b><span>%d%%</span></div><div class='bar'><i style='width:%d%%;background:var(--%s)'></i></div></div>"
                 % (c, n, s, q, p, p, k) for c, n, s, q, p, k in mats)
    jobs = [("PRJ-0188", "Connector cover bracket ×12", "Rohan Mehta", "Bambu X1C #2", "PLA · Black", "printing", 64),
            ("PRJ-0187", "Cab switch panel prototype", "Sneha Patil", "Stratasys F370", "PA12 Nylon", "queued", 0),
            ("PRJ-0186", "Harness clip, 3 variants", "Akshay Kakde", "Form 3+", "Tough 2000", "queued", 0),
            ("PRJ-0185", "ECU mounting jig", "Amol Savatkar", "Bambu X1C #1", "ABS · White", "done", 100)]
    st = {"printing": ("info", "Printing"), "queued": ("grey", "Queued"), "done": ("ok", "Done · collect")}
    jr = "".join("<tr><td><span class='mono'>%s</span><span class='sub'>%s</span></td><td class='m'>%s</td><td class='m'>%s<span class='sub'>%s</span></td>"
                 "<td><span class='pill %s'>%s</span></td><td>%s</td></tr>"
                 % (a, b, c, d, e, st[f][0], st[f][1], "<div class='prog'><div class='bar'><i style='width:%d%%;background:var(--info)'></i></div>%d%%</div>" % (g, g) if f == "printing" else "<span class='m' style='color:var(--mute)'>—</span>")
                 for a, b, c, d, e, f, g in jobs)
    body = (topbar(("GS", "Gaurav Shelke", "Member · 3D Printing")) + rail("tdp", "jobs", nav, ADMIN)
            + "<div class='main'><div class='ph'><div><div class='crumb'>3D Printing Lab</div><h1>Print jobs</h1><p>Request a print, follow it on the printer, collect when done.</p></div>"
              "<div style='margin-left:auto' class='btn pri'>%sNew print request</div></div>" % icon("plus", 16)
            + "<div class='mats'>%s</div>" % mc
            + "<div class='card jobs'><div class='card-h'><h3>Queue</h3><div class='sp'></div><span class='chip on'>Active<em>3</em></span><span class='chip'>Done<em>41</em></span></div>"
              "<table><tr><th>Job</th><th>Requested by</th><th>Printer · material</th><th>Status</th><th>Progress</th></tr>%s</table></div></div>" % jr)
    return page("3D printing", body, extra)


# ----------------------------------------------------------------------------------------------- 07 team & roles
def team():
    extra = r"""
.info2{display:flex;gap:12px;align-items:flex-start;padding:14px 16px;border-radius:10px;background:var(--info-soft);color:#1E4FB8;font-size:12.5px;line-height:1.5;margin-bottom:16px}
.tm td{height:52px} .person{display:flex;align-items:center;gap:12px} .person .av{width:32px;height:32px;font-size:11.5px}
.dd{display:inline-flex;align-items:center;gap:6px;height:30px;padding:0 10px;border:1px solid var(--line);border-radius:7px;font-size:12px;font-weight:600;min-width:118px;justify-content:space-between}
.dd.none{color:var(--mute);font-weight:500}
"""
    ppl = [("GS", "#2B2F36", "Gaurav Shelke", "gaurav.shelke@jcb.com", "Lab Lead", "Member", "Member"),
           ("AD", "#6B4E16", "Abhijit Dubey", "abhijit.dubey@jcb.com", "Lab Admin", "—", "—"),
           ("AP", "#245C4A", "Akshay Pawar", "akshay.pawar@jcb.com", "Lab Admin", "—", "—"),
           ("RM", "#1E4FB8", "Rohan Mehta", "rohan.mehta@jcb.com", "—", "Lab Admin", "—"),
           ("SP", "#7A2E5A", "Sneha Patil", "sneha.patil@jcb.com", "—", "—", "Lab Admin"),
           ("VK", "#5B6472", "Vikas Kulkarni", "vikas.kulkarni@jcb.com", "Manager", "Manager", "Manager")]
    dd = lambda v: "<span class='dd%s'>%s%s</span>" % (" none" if v == "—" else "", "Everyone" if v == "—" else v, icon("chevron-down", 14, "#8A90A0"))
    rows = "".join("<tr><td><div class='person'><span class='av' style='background:%s'>%s</span><div><b style='font-weight:600'>%s</b><span class='sub'>%s</span></div></div></td>"
                   "<td>%s</td><td>%s</td><td>%s</td></tr>" % (c, i, n, e, dd(a), dd(b), dd(d)) for i, c, n, e, a, b, d in ppl)
    body = (topbar() + rail("eds", "team", EDS_NAV, ADMIN)
            + "<div class='main'><div class='ph'><div><div class='crumb'>Lab admin</div><h1>Team & roles</h1><p>Roles follow the JCB sign-in. No passwords, no registration.</p></div>"
              "<div style='margin-left:auto;display:flex;gap:10px'><div class='inp hint' style='width:260px'>%sSearch people</div><div class='btn pri'>%sAdd person</div></div></div>"
              % (icon("search", 15), icon("plus", 16))
            + "<div class='info2'>%s<div><b>Everyone with a JCB account can open the app, see stock and raise requests.</b> "
              "Add people here only to make them Lab Admin, Lab Lead or Manager for a lab.</div></div>" % icon("shield-check", 18, "#1E4FB8")
            + "<div class='card tm'><table><tr><th>Person</th><th>EDS Lab</th><th>ENC Lab</th><th>3D Printing</th></tr>%s</table></div></div>" % rows)
    return page("Team", body, extra)


PAGES = [("01-welcome", welcome), ("02-labs", hub), ("03-eds-overview", eds_overview), ("04-eds-new-request", eds_request),
         ("05-enc-equipment", enc_equipment), ("06-3d-print-jobs", tdp_jobs), ("07-team-roles", team)]

if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    for name, fn in PAGES:
        open(os.path.join(OUT, name + ".html"), "w").write(fn())
    print("wrote", len(PAGES), "pages to", OUT)
