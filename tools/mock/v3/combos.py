"""Three mixes of looks A/B/C with the JCB backhoe as a watermark (images from make_wm.py).

    python3 tools/mock/v3/combos.py     -> docs/preview/v3/combos/html/<1|2|3>-<screen>.html
    node tools/verify/shoot.js docs/preview/v3/combos/html docs/preview/v3/combos

1 Black & Yellow: A welcome (machine in the black panel), A lab picker and overview on a light canvas with a grey machine.
2 JCB Yellow: B welcome and lab picker on a yellow duotone machine; overview = yellow top bar + black menu (A) on the light canvas.
3 Night Site: C, dark, the machine photo dimmed behind everything (closest to v2).
"""
import base64
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(HERE)))
OUT = os.path.join(ROOT, "docs", "preview", "v3", "combos", "html")
sys.path.insert(0, HERE)
from variants import THEMES, labs, overview, welcome  # noqa: E402


def img(name):
    return "data:image/jpeg;base64," + base64.b64encode(open(os.path.join(HERE, "img", name), "rb").read()).decode()


def inject(html, css="", body=""):
    return html.replace("</style>", css + "</style>", 1).replace("<body>", "<body>" + body, 1)


WM = "<img class='wm' src='%s'>"
WM_CSS = (".wm{position:absolute;left:0;top:60px;width:1366px;height:708px;z-index:0}"
          ".wrap,.main{z-index:1}.rail{z-index:2}.btn.ghost{background:var(--surface)}")

# B colours with the black menu of A, for the mixed overview
B_DARK_RAIL = dict(THEMES["B"], rail="#161718", railink="#C4C7CC", railmute="#6E727A", on="#FCB026", onink="#111214")


def combo1():
    t = THEMES["A"]
    return {"1-welcome": inject(welcome("A", t), ".l{background:url(%s) center/cover}.l h1{margin-top:96px}" % img("wm-a-panel.jpg")),
            "2-labs": inject(labs("A", t), WM_CSS, WM % img("wm-light.jpg")),
            "3-overview": inject(overview("A", t), WM_CSS, WM % img("wm-light.jpg"))}


def combo2():
    t = THEMES["B"]
    return {"1-welcome": inject(welcome("B", t), "body{background:url(%s) center/cover}.w{justify-content:flex-start;padding-left:150px}"
                                ".ft{text-align:left;left:150px}" % img("wm-b-welcome.jpg")),
            "2-labs": inject(labs("B", t), WM_CSS + ".band{background:url(%s) center/cover;z-index:1}.wrap{z-index:2}" % img("wm-b-band.jpg"),
                             WM % img("wm-light.jpg")),
            "3-overview": inject(overview("A", B_DARK_RAIL), WM_CSS, WM % img("wm-light.jpg"))}


def combo3():
    t = THEMES["C"]
    return {"1-welcome": inject(welcome("C", t), "body{background:url(%s) center/cover}.glow{display:none}"
                                ".acct{background:rgba(24,25,28,.92)}" % img("wm-c-welcome.jpg")),
            "2-labs": inject(labs("C", t), WM_CSS + ".lab{background:rgba(24,25,28,.94)}.ghost{background:rgba(15,16,18,.6)}",
                             WM % img("wm-c-canvas.jpg")),
            "3-overview": inject(overview("C", t), WM_CSS, WM % img("wm-c-canvas.jpg"))}


if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    n = 0
    for k, fn in (("1", combo1), ("2", combo2), ("3", combo3)):
        for name, html in fn().items():
            open(os.path.join(OUT, "%s-%s.html" % (k, name)), "w").write(html)
            n += 1
    print("wrote", n, "pages to", OUT)
