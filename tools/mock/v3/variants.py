"""Three alternative v3 looks in the JCB palette (black, JCB yellow, white, greys), same content, for the user to choose.

    python3 tools/mock/v3/variants.py      -> docs/preview/v3/variants/html/<A|B|C>-<screen>.html
    node tools/verify/shoot.js docs/preview/v3/variants/html docs/preview/v3/variants

Fonts are ones Power Apps ships: Lato (400/700/900 = Lato Black) and Open Sans Condensed (700).
A  Midnight Industrial: black frame, yellow accents, condensed bold headings (closest to JCB machines/signage)
B  JCB Yellow: yellow header and hero, white work area, black buttons (brand-forward, brochure feel)
C  Graphite Dark: full dark interface, yellow highlights (premium dashboard, easy on eyes in the lab)
"""
import base64
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(HERE)))
OUT = os.path.join(ROOT, "docs", "preview", "v3", "variants", "html")
sys.path.insert(0, HERE)
from build import icon  # noqa: E402


def font_css():
    css = ""
    for fam, f, w in (("Lato", "lato-latin-400-normal", 400), ("Lato", "lato-latin-700-normal", 700),
                      ("Lato", "lato-latin-900-normal", 900), ("Open Sans Condensed", "open-sans-condensed-latin-700-normal", 700)):
        data = base64.b64encode(open(os.path.join(HERE, "fonts", f + ".woff2"), "rb").read()).decode()
        css += "@font-face{font-family:'%s';font-weight:%d;src:url(data:font/woff2;base64,%s) format('woff2')}" % (fam, w, data)
    return css


JCB_Y = "#FCB026"

THEMES = {
    "A": dict(name="Midnight Industrial", head="'Open Sans Condensed'", headw=700, up=True,
              canvas="#F3F4F5", surface="#FFFFFF", line="#E3E5E8", line2="#EEF0F2", ink="#111214", ink2="#454A54", mute="#8B909A",
              top="#0E0E0F", topink="#FFFFFF", topmute="#9A9DA4", rail="#161718", railink="#C4C7CC", railmute="#6E727A",
              on="#FCB026", onink="#111214", tile="#141516", tileink="#FFFFFF", tilemute="#A3A7AE", tileline="#2A2C30",
              btn="#FCB026", btnink="#111214", kpinum="#111214", soft="#FFF4D6", ok="#1E8E5A", warn="#C26A00", bad="#C62828", info="#2563EB", av="#FCB026", avink="#111214"),
    "B": dict(name="JCB Yellow", head="'Lato'", headw=900, up=False,
              canvas="#F5F5F5", surface="#FFFFFF", line="#E4E4E4", line2="#EFEFEF", ink="#141414", ink2="#4A4A4A", mute="#8E8E8E",
              top=JCB_Y, topink="#141414", topmute="#5A4200", rail="#FFFFFF", railink="#3C3C3C", railmute="#9A9A9A",
              on="#141414", onink=JCB_Y, tile="#FFFFFF", tileink="#141414", tilemute="#7A7A7A", tileline="#ECECEC",
              btn="#141414", btnink="#FFFFFF", kpinum="#141414", soft="#FFF4D6", ok="#1E8E5A", warn="#C26A00", bad="#C62828", info="#2563EB", av="#141414", avink="#FCB026"),
    "C": dict(name="Graphite Dark", head="'Lato'", headw=900, up=False,
              canvas="#0F1012", surface="#18191C", line="#2A2C31", line2="#222428", ink="#F3F3F3", ink2="#C2C5CC", mute="#878B94",
              top="#0F1012", topink="#F3F3F3", topmute="#878B94", rail="#141518", railink="#B9BCC3", railmute="#6B6F78",
              on="#FCB026", onink="#111214", tile="#18191C", tileink="#F3F3F3", tilemute="#9A9EA6", tileline="#2A2C31",
              btn="#FCB026", btnink="#111214", kpinum="#FFFFFF", soft="#2A2416", ok="#3CC47C", warn="#F0A33A", bad="#FF6B6B", info="#7AA7FF", av="#FCB026", avink="#111214"),
}

LABS = [("eds", "EDS Lab", "Electrical Distribution System", "cable",
         "Harness components, wires, connectors and tools. Check a BOM, request material, track release.",
         [("418", "Items"), ("10", "Out of stock"), ("3", "My open requests")], "Lab Lead", 1),
        ("enc", "E&amp;C Lab", "Electronics &amp; Control", "cpu",
         "Analysers, CAN tools, test instruments and software licences. Issue, return and calibration.",
         [("64", "Equipment"), ("12", "Issued now"), ("2", "Overdue")], "Member", 2),
        ("tdp", "3D Printing Lab", "Additive Manufacturing", "printer",
         "Filament, resin and printer spares. Request a print, track material and orders.",
         [("38", "Materials"), ("4", "Jobs in queue"), ("1", "Low material")], "Member", 2)]


def base_css(t):
    up = "text-transform:uppercase;letter-spacing:.4px;" if t["up"] else "letter-spacing:-.2px;"
    return """
:root{--canvas:%(canvas)s;--surface:%(surface)s;--line:%(line)s;--line2:%(line2)s;--ink:%(ink)s;--ink2:%(ink2)s;--mute:%(mute)s;
 --y:#FCB026;--top:%(top)s;--topink:%(topink)s;--topmute:%(topmute)s;--rail:%(rail)s;--railink:%(railink)s;--railmute:%(railmute)s;
 --on:%(on)s;--onink:%(onink)s;--tile:%(tile)s;--tileink:%(tileink)s;--tilemute:%(tilemute)s;--tileline:%(tileline)s;
 --btn:%(btn)s;--btnink:%(btnink)s;--kpinum:%(kpinum)s;--soft:%(soft)s;
 --ok:%(ok)s;--warn:%(warn)s;--bad:%(bad)s;--info:%(info)s}
*{box-sizing:border-box;margin:0;padding:0}
html,body{width:1366px;height:768px;overflow:hidden;background:var(--canvas);font-family:'Lato',sans-serif;color:var(--ink);font-size:13.5px}
.ic{display:inline-flex;align-items:center;justify-content:center;line-height:0}
.H{font-family:%(head)s;font-weight:%(headw)d;%(up)s}
.top{position:absolute;left:0;top:0;right:0;height:60px;background:var(--top);display:flex;align-items:center;padding:0 24px;gap:14px;z-index:3}
.logo{display:inline-flex;align-items:center;background:#111214;color:#fff;font-family:'Open Sans Condensed';font-weight:700;font-size:17px;letter-spacing:.6px;
 height:30px;padding:0 10px 0 23px;border-radius:5px;position:relative;box-shadow:inset 0 0 0 1.5px #fff}
.logo:before{content:'';position:absolute;left:8px;top:9px;width:9px;height:9px;background:var(--y)}
.brand b{display:block;font-size:14.5px;font-weight:900;color:var(--topink);line-height:1.15}.brand span{font-size:11.5px;color:var(--topmute);font-weight:700}
.sp{flex:1}
.me{display:flex;align-items:center;gap:10px}.me b{display:block;font-size:13px;color:var(--topink)}.me span{font-size:11.5px;color:var(--topmute);font-weight:700}
.av{width:34px;height:34px;border-radius:50%%;background:%(av)s;color:%(avink)s;font-weight:900;font-size:12.5px;display:flex;align-items:center;justify-content:center}
.btn{white-space:nowrap;display:inline-flex;align-items:center;gap:8px;height:38px;padding:0 18px;border-radius:7px;font-weight:900;font-size:13px;background:var(--btn);color:var(--btnink)}
.btn.ghost{background:transparent;color:var(--ink);box-shadow:inset 0 0 0 1.5px var(--line)}
.pill{display:inline-flex;align-items:center;gap:6px;height:23px;padding:0 10px;border-radius:12px;font-size:11.5px;font-weight:700;white-space:nowrap}
.pill:before{content:'';width:6px;height:6px;border-radius:50%%;background:currentColor}
.ok{color:var(--ok);background:color-mix(in srgb,var(--ok) 13%%,transparent)}.warn{color:var(--warn);background:color-mix(in srgb,var(--warn) 14%%,transparent)}
.bad{color:var(--bad);background:color-mix(in srgb,var(--bad) 12%%,transparent)}.info{color:var(--info);background:color-mix(in srgb,var(--info) 12%%,transparent)}
.card{background:var(--surface);border:1px solid var(--line);border-radius:10px}
.card-h{display:flex;align-items:center;padding:14px 18px;border-bottom:1px solid var(--line2)}.card-h h3{font-size:15px}.card-h a{margin-left:auto;font-size:12px;font-weight:700;color:var(--ink2)}
table{width:100%%;border-collapse:collapse}th{white-space:nowrap;font-size:11px;font-weight:700;color:var(--mute);text-transform:uppercase;letter-spacing:.6px;text-align:left;padding:9px 18px;border-bottom:1px solid var(--line2)}
td{padding:0 18px;height:46px;border-bottom:1px solid var(--line2);color:var(--ink)} td.r,th.r{text-align:right}
.sub{display:block;font-size:11.5px;color:var(--mute);margin-top:1px}.b{font-weight:700}
.bar{height:6px;border-radius:3px;background:var(--line2);width:110px;overflow:hidden}.bar i{display:block;height:100%%;border-radius:3px}
""" % dict(t, up=up)


def topbar(t, role="Lab Lead · EDS"):
    return ("<div class='top'><span class='logo'>JCB</span><div class='brand'><b>Lab Inventory</b><span>JCB Design Centre, Pune</span></div>"
            "<div class='sp'></div><span class='ic' style='color:var(--topink);margin-right:8px'>%s</span>"
            "<div class='me'><div class='av'>GS</div><div><b>Gaurav Shelke</b><span>%s</span></div></div></div>"
            % (icon("bell", 19), role))


def page(t, body, extra=""):
    return ("<!doctype html><html><head><meta charset='utf-8'><style>%s%s%s</style></head><body>%s</body></html>"
            % (font_css(), base_css(t), extra, body))


# --------------------------------------------------------------------------------------------- welcome
def welcome(k, t):
    acct = ("<div class='acct'><div class='av' style='width:46px;height:46px;font-size:15px'>GS</div><div><b>Gaurav Shelke</b>"
            "<span>gaurav.shelke@jcb.com</span><em>%sSigned in with your JCB Microsoft account</em></div></div>" % icon("shield-check", 14, "#1E8E5A"))
    if k == "A":
        extra = """
.l{position:absolute;left:0;top:0;bottom:0;width:640px;background:#0E0E0F;padding:64px 64px;color:#fff}
.l .logo{height:42px;font-size:24px;padding:0 14px 0 34px}.l .logo:before{left:11px;top:13px;width:14px;height:14px}
.l h1{font-size:64px;line-height:1;margin-top:150px;color:#fff}.l h1 span{color:var(--y)}
.l p{color:#A3A7AE;font-size:16px;margin-top:18px;font-weight:700}.blk{width:72px;height:8px;background:var(--y);margin-top:26px}
.l .ft{position:absolute;left:64px;bottom:40px;color:#6E727A;font-size:12px;font-weight:700}
.r{position:absolute;left:640px;right:0;top:0;bottom:0;display:flex;flex-direction:column;justify-content:center;padding:0 110px}
.r h2{font-size:30px}.r .lead{color:var(--ink2);font-size:14.5px;margin-top:8px}
.acct{display:flex;gap:14px;align-items:center;margin-top:30px;padding:18px;border:1px solid var(--line);border-radius:10px}
.acct b{display:block;font-size:15px;font-weight:900}.acct span{font-size:12.5px;color:var(--mute)}
.acct em{display:flex;align-items:center;gap:6px;font-style:normal;font-size:12px;font-weight:700;color:#1E8E5A;margin-top:3px}
.go{margin-top:16px;height:48px;justify-content:center;font-size:14.5px}
"""
        body = ("<div class='l'><span class='logo'>JCB</span><h1 class='H'>Lab<br><span>Inventory</span></h1><div class='blk'></div>"
                "<p>JCB Design Centre · Pune</p><div class='ft'>Version 3.0</div></div>"
                "<div class='r'><h2 class='H'>Welcome back</h2><div class='lead'>Stock, requests and equipment for every lab, in one place.</div>"
                "%s<div class='btn go'>Continue %s</div></div>" % (acct, icon("arrow-right", 17)))
    elif k == "B":
        extra = """
body{background:var(--y)}
.w{position:absolute;inset:0;display:flex;align-items:center;justify-content:center}
.c{width:520px;background:#fff;border-radius:14px;padding:44px 48px;box-shadow:0 24px 60px rgba(80,55,0,.25)}
.c .logo{height:40px;font-size:22px;padding:0 13px 0 32px}.c .logo:before{left:11px;top:12px;width:13px;height:13px}
.c h1{font-size:34px;margin-top:26px}.c .lead{color:var(--ink2);font-size:14.5px;margin-top:6px}
.acct{display:flex;gap:14px;align-items:center;margin-top:28px;padding:16px;background:#F7F7F7;border-radius:10px}
.acct b{display:block;font-size:15px;font-weight:900}.acct span{font-size:12.5px;color:var(--mute)}
.acct em{display:flex;align-items:center;gap:6px;font-style:normal;font-size:12px;font-weight:700;color:#1E8E5A;margin-top:3px}
.go{margin-top:16px;width:100%;height:48px;justify-content:center;font-size:14.5px}
.ft{position:absolute;bottom:26px;left:0;right:0;text-align:center;font-size:12px;font-weight:700;color:#5A4200}
"""
        body = ("<div class='w'><div class='c'><span class='logo'>JCB</span><h1 class='H'>Lab Inventory</h1>"
                "<div class='lead'>JCB Design Centre · stock, requests and equipment for every lab</div>%s"
                "<div class='btn go'>Continue %s</div></div></div><div class='ft'>Version 3.0 · JCB India, Pune</div>"
                % (acct, icon("arrow-right", 17)))
    else:
        extra = """
.w{position:absolute;inset:0;display:flex;flex-direction:column;align-items:center;justify-content:center}
.big{height:58px;font-size:30px;padding:0 18px 0 44px;border-radius:8px}.big:before{left:14px;top:18px;width:18px;height:18px}
.w h1{font-size:40px;margin-top:30px}.w .lead{color:var(--ink2);font-size:15px;margin-top:8px}
.acct{display:flex;gap:14px;align-items:center;margin-top:40px;width:440px;padding:18px;background:var(--surface);border:1px solid var(--line);border-radius:12px}
.acct b{display:block;font-size:15px;font-weight:900}.acct span{font-size:12.5px;color:var(--mute)}
.acct em{display:flex;align-items:center;gap:6px;font-style:normal;font-size:12px;font-weight:700;color:#3CC47C;margin-top:3px}
.go{margin-top:16px;width:440px;height:48px;justify-content:center;font-size:14.5px}
.ft{position:absolute;bottom:26px;left:0;right:0;text-align:center;font-size:12px;font-weight:700;color:var(--mute)}
.glow{position:absolute;left:50%;top:-260px;width:900px;height:520px;margin-left:-450px;border-radius:50%;background:radial-gradient(closest-side,rgba(252,176,38,.16),rgba(252,176,38,0))}
"""
        body = ("<div class='glow'></div><div class='w'><span class='logo big'>JCB</span><h1 class='H'>Lab Inventory</h1>"
                "<div class='lead'>JCB Design Centre · stock, requests and equipment for every lab</div>%s"
                "<div class='btn go'>Continue %s</div></div><div class='ft'>Version 3.0 · JCB India, Pune</div>"
                % (acct.replace("#1E8E5A", "#3CC47C"), icon("arrow-right", 17)))
    return page(t, body, extra)


# --------------------------------------------------------------------------------------------- lab picker
def labs(k, t):
    extra = """
.wrap{position:absolute;left:0;right:0;top:60px;bottom:0;padding:34px 56px}
.wrap h1{font-size:%s}.wrap .lead{color:var(--ink2);font-size:14px;margin-top:4px;font-weight:700}
.grid{display:grid;grid-template-columns:repeat(3,1fr);gap:24px;margin-top:26px}
.lab{background:var(--tile);border-radius:12px;padding:24px;height:330px;position:relative;display:flex;flex-direction:column;border:1px solid var(--tileline)}
.lab .ico{width:56px;height:56px;border-radius:12px;display:flex;align-items:center;justify-content:center}
.lab h2{font-size:22px;margin-top:18px;color:var(--tileink)}.lab .full{font-size:12.5px;color:var(--tilemute);font-weight:700;margin-top:3px}
.lab .desc{font-size:13.5px;color:var(--tilemute);margin-top:12px;line-height:1.5}
.lab .st{display:flex;margin-top:auto;border-top:1px solid var(--tileline);padding-top:14px;padding-right:56px}
.lab .st div{flex:1}.lab .st b{display:block;font-size:20px;color:var(--tileink);font-weight:900}.lab .st span{font-size:11px;font-weight:700;color:var(--tilemute)}
.lab .role{position:absolute;right:20px;top:22px;font-size:11px;font-weight:900;padding:4px 10px;border-radius:12px}
.lab .open{position:absolute;right:20px;bottom:18px;width:38px;height:38px;border-radius:8px;display:flex;align-items:center;justify-content:center}
.soon{display:grid;grid-template-columns:repeat(3,1fr);gap:24px;margin-top:22px}
.ghost{height:150px;border-radius:12px;border:1.5px dashed var(--line);position:relative;overflow:hidden}
.ghost .bl{position:absolute;inset:0;padding:22px;filter:blur(5px);opacity:.5}
.ghost .bl i{display:block;width:46px;height:46px;border-radius:12px;background:var(--mute)}
.ghost .bl s{display:block;width:150px;height:12px;border-radius:6px;background:var(--mute);margin-top:14px}
.ghost .tag{position:absolute;inset:0;display:flex;align-items:center;justify-content:center;gap:8px;font-weight:700;font-size:13px;color:var(--mute)}
""" % ("30px" if t["up"] else "26px")
    hero = ""
    if k == "A":
        tile_ico = lambda: "background:var(--y)"
        icol, role_css, open_css = "#111214", "background:#2A2C30;color:#FCB026", "background:var(--y)"
        oarrow = "#111214"
    elif k == "B":
        extra += ".band{position:absolute;left:0;right:0;top:60px;height:210px;background:var(--y)}.wrap .lead{color:#5A4200}.lab{box-shadow:0 10px 30px rgba(0,0,0,.08)}"
        hero = "<div class='band'></div>"
        tile_ico = lambda: "background:#141414"
        icol, role_css, open_css, oarrow = "#FCB026", "background:#FFF4D6;color:#5A4200", "background:#141414", "#FCB026"
    else:
        tile_ico = lambda: "background:rgba(252,176,38,.12);box-shadow:inset 0 0 0 1px rgba(252,176,38,.35)"
        icol, role_css, open_css, oarrow = "#FCB026", "background:#26282D;color:#C2C5CC", "background:var(--y)", "#111214"
    tiles = "".join(
        "<div class='lab'><span class='role' style='%s'>%s</span><div class='ico' style='%s'>%s</div><h2 class='H'>%s</h2>"
        "<div class='full'>%s</div><div class='desc'>%s</div><div class='st'>%s</div><div class='open' style='%s'>%s</div></div>"
        % (role_css, role, tile_ico(), icon(ic, 28, icol, 1.8), n, full, desc,
           "".join("<div><b%s>%s</b><span>%s</span></div>" % (" style='color:var(--bad)'" if j == red else "", v, l)
                   for j, (v, l) in enumerate(st)), open_css, icon("arrow-right", 18, oarrow))
        for key, n, full, ic, desc, st, role, red in LABS)
    body = (topbar(t) + hero + "<div class='wrap' style='z-index:1'><h1 class='H'>Good afternoon, Gaurav</h1>"
            "<div class='lead'>Choose a lab to open its stock, requests and equipment.</div><div class='grid'>%s</div><div class='soon'>%s</div></div>"
            % (tiles, "".join("<div class='ghost'><div class='bl'><i></i><s></s></div><div class='tag'>%sSpace for a future lab</div></div>"
                              % icon("plus", 16) for _ in range(3))))
    return page(t, body, extra)


# --------------------------------------------------------------------------------------------- EDS overview
def overview(k, t):
    extra = """
.rail{position:absolute;left:0;top:60px;bottom:0;width:236px;background:var(--rail);padding:16px 12px;border-right:1px solid %s}
.sw{display:flex;align-items:center;gap:10px;padding:10px;border-radius:10px;margin-bottom:16px;background:%s}
.sw .ico{width:34px;height:34px;border-radius:8px;display:flex;align-items:center;justify-content:center;background:var(--y)}
.sw b{display:block;font-size:13.5px;font-weight:900;color:%s}.sw span{font-size:11px;font-weight:700;color:var(--railmute)}
.nh{font-size:10.5px;font-weight:900;letter-spacing:1px;color:var(--railmute);text-transform:uppercase;margin:14px 10px 6px}
.nav{display:flex;align-items:center;gap:11px;height:38px;padding:0 10px;border-radius:7px;color:var(--railink);font-weight:700;margin-bottom:2px}
.nav.on{background:var(--on);color:var(--onink)}
.nav em{margin-left:auto;font-style:normal;font-size:11px;font-weight:900;background:var(--y);color:#111214;border-radius:9px;padding:1px 7px}
.nav.on em{background:var(--onink);color:var(--on)}
.main{position:absolute;left:236px;top:60px;right:0;bottom:0;padding:24px 28px}
.ph{display:flex;align-items:flex-end;margin-bottom:18px}.ph h1{font-size:%s}.ph .crumb{font-size:12px;font-weight:700;color:var(--mute)}
.ph p{color:var(--mute);font-size:12.5px;margin-top:2px;font-weight:700}.ph .acts{margin-left:auto;display:flex;gap:10px}
.kpis{display:grid;grid-template-columns:repeat(4,1fr);gap:16px;margin-bottom:18px}
.kpi{padding:16px 18px;position:relative}.kpi span{display:flex;align-items:center;gap:8px;font-size:12.5px;font-weight:700;color:var(--ink2)}
.kpi b{display:block;font-size:32px;margin-top:6px;line-height:1.05;color:var(--kpinum)}.kpi small{font-size:11.5px;color:var(--mute);font-weight:700}
.cols{display:grid;grid-template-columns:1.45fr 1fr;gap:18px}
""" % ("transparent" if k == "A" else "var(--line)", "#232427" if k == "A" else ("#F5F5F5" if k == "B" else "#1D1E22"),
       "#FFFFFF" if k in "AC" else "#141414", "30px" if t["up"] else "24px")
    if k == "A":
        extra += ".kpi{border-top:3px solid #111214}.kpi.y{border-top-color:var(--y)}"
    nav = [("layout-dashboard", "Overview", "", 1), ("package", "Stock", "", 0), ("clipboard-list", "Requests", "3", 0),
           ("shopping-cart", "Purchasing", "", 0), ("receipt", "Job Costing", "", 0)]
    adm = [("users", "Team &amp; Roles"), ("settings", "Lab Settings")]
    rail = ("<div class='rail'><div class='sw'><div class='ico'>%s</div><div><b>EDS Lab</b><span>Electrical Distribution System</span></div></div>"
            "<div class='nh'>Workspace</div>%s<div class='nh'>Lab admin</div>%s</div>"
            % (icon("cable", 18, "#111214"),
               "".join("<div class='nav%s'>%s%s%s</div>" % (" on" if on else "", icon(i, 18), n, "<em>%s</em>" % b if b else "") for i, n, b, on in nav),
               "".join("<div class='nav'>%s%s</div>" % (icon(i, 18), n) for i, n in adm)))
    kc = lambda ic, col, tt, v, s, y=False: ("<div class='card kpi%s'><span>%s%s</span><b class='H'>%s</b><small>%s</small></div>"
                                              % (" y" if y else "", icon(ic, 16, col), tt, v, s))
    reqs = [("REQ-2026-00042", "405/F8525 · 3CX 74KW", "Akshay Kakde", "5 lines · 3 short", "warn", "Waiting approval"),
            ("REQ-2026-00041", "402/RX2039 · USB flashing", "Amol Savatkar", "2 lines", "info", "Ready to issue"),
            ("REQ-2026-00039", "405/F8411 · 4CX Proto", "Alpesh Kumbhar", "7 lines · 2 short", "bad", "Purchase needed"),
            ("REQ-2026-00038", "405/F8302 · Loadall", "Anan Jadhav", "4 lines", "ok", "Issued"),
            ("REQ-2026-00037", "405/F8290 · 3DX Super", "Akshay Rodge", "6 lines · 1 short", "warn", "Waiting approval"),
            ("REQ-2026-00036", "402/RX2011 · CAN loom", "Amol Savatkar", "3 lines", "ok", "Issued")]
    rr = "".join("<tr><td><span class='b'>%s</span><span class='sub'>%s</span></td><td>%s<span class='sub'>%s</span></td><td><span class='pill %s'>%s</span></td></tr>" % r for r in reqs)
    low = [("7211/0025", "1 Way TS312 male housing", 1, 5, "bad"), ("7214/0024", "4 Way DT04 pin housing", 1, 10, "bad"),
           ("7216/0052", "6 Way Matenlok housing", 2, 20, "warn"), ("7213/0080", "3 Way HPSL female housing", 8, 10, "warn"),
           ("7204/0025", "DT size 16 pin terminal", 18, 70, "warn"), ("7216/0059", "6 Way Metri-Pack housing", 10, 28, "warn"),
           ("7243/0530", "Alternator terminal cover", 24, 50, "warn")]
    lr = "".join("<tr><td><span class='b'>%s</span><span class='sub'>%s</span></td><td class='r'><b>%d</b><span style='color:var(--mute)'> / %d</span></td>"
                 "<td><div class='bar'><i style='width:%d%%;background:var(--%s)'></i></div></td></tr>" % (p, d, a, m, max(6, 100 * a // m), c) for p, d, a, m, c in low)
    body = (topbar(t) + rail
            + "<div class='main'><div class='ph'><div><div class='crumb'>EDS Lab</div><h1 class='H'>Overview</h1><p>Live from the lab lists · updated 2 min ago</p></div>"
              "<div class='acts'><div class='btn ghost'>%sCheck a BOM</div><div class='btn'>%sNew Request</div></div></div>" % (icon("file-spreadsheet", 16), icon("plus", 16))
            + "<div class='kpis'>" + kc("clipboard-list", "var(--y)" if k != "B" else "#141414", "Open requests", "6", "2 waiting for approval", True)
            + kc("circle-check", "var(--ok)", "Ready to issue", "2", "reserved, not yet handed over")
            + kc("triangle-alert", "var(--warn)", "Low stock", "37", "below reorder level")
            + kc("package", "var(--bad)", "Out of stock", "10", "4 already on order") + "</div>"
            + "<div class='cols'><div class='card'><div class='card-h'><h3 class='H'>Needs your action</h3><a>All requests ›</a></div>"
              "<table><tr><th>Request</th><th>Raised by</th><th>Status</th></tr>%s</table></div>" % rr
            + "<div class='card'><div class='card-h'><h3 class='H'>Low and out of stock</h3><a>Stock ›</a></div>"
              "<table><tr><th>Part</th><th class='r'>On hand</th><th>Level</th></tr>%s</table></div></div></div>" % lr)
    return page(t, body, extra)


if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    for k, t in THEMES.items():
        for name, fn in (("1-welcome", welcome), ("2-labs", labs), ("3-overview", overview)):
            open(os.path.join(OUT, "%s-%s.html" % (k, name)), "w").write(fn(k, t))
    print("wrote", 3 * len(THEMES), "pages to", OUT)
