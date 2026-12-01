"""
Build Lab Inventory v3 (JCB Design Centre) canvas app sources.

    python3 tools/v3/make_import.py   # import workbook + test data (tools/out/data3.json)
    python3 tools/v3/build3.py        # app/Src/*.pa.yaml, paste/*, tools/out/{formulas,app}.json

The verification scripts in tools/verify read these same paths (see tools/v3/run_v3.sh).
"""
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
TOOLS = os.path.dirname(HERE)
ROOT = os.path.dirname(TOOLS)
sys.path.insert(0, TOOLS)
sys.path.insert(0, HERE)

import pa  # noqa: E402
import ui3  # noqa: E402,F401  (patches pa: header, guard)
import fx3  # noqa: E402
import screens3  # noqa: E402
from lists import ORDER, types  # noqa: E402

SRC = os.path.join(ROOT, "app", "Src")
PASTE = os.path.join(ROOT, "paste")
OUT = os.path.join(TOOLS, "out")


def sample_bom():
    """Three EDS parts with stock, one at zero, one unknown: same idea as the v2 sample harness."""
    d = json.load(open(os.path.join(OUT, "data3.json")))
    rows = [r for r in d["LabItems"]["rows"] if r.get("Lab") == "EDS" and r.get("Kind") == "Part" and " " not in r["Title"]]
    good = [r["Title"] for r in rows if r.get("OnHand", 0) >= 20][:3]
    out = [r["Title"] for r in rows if r.get("OnHand", 0) <= 0][:1]
    lines = ["1\t%s\tPart one\t10 NOS" % good[0], "2\t%s\tPart two\t5" % good[1], "3\t%s,2" % good[2],
             "4\t%s\t4" % (out[0] if out else "NEW/PART-0002"), "5\tNEW/PART-0001\tNot in the list\t3"]
    return " & Char(10) & ".join(pa.q(l.replace("\t", "    ")) for l in lines)


def screen_props(sname, on_visible):
    p = {"Fill": "cBg" if sname != "scrJobCard" else "RGBA(255, 255, 255, 1)"}
    if on_visible:
        p["OnVisible"] = on_visible
    return p


def main():
    os.makedirs(SRC, exist_ok=True)
    os.makedirs(PASTE, exist_ok=True)
    os.makedirs(OUT, exist_ok=True)
    for d in (SRC, PASTE):
        for f in os.listdir(d):
            if f.endswith((".yaml", ".txt")):
                os.remove(os.path.join(d, f))
    formulas = fx3.formulas() + "\n\n// sample harness for New Request (real EDS part numbers)\nnfSampleBom = " + sample_bom() + ";"
    onstart = fx3.onstart()
    start = fx3.STARTSCREEN
    scr = screens3.build_all()

    seen = {}
    for sname, root, _ in scr:
        for c in root.walk():
            if c.name in seen:
                raise SystemExit("duplicate control name %s (in %s and %s)" % (c.name, seen[c.name], sname))
            seen[c.name] = sname

    with open(os.path.join(SRC, "App.pa.yaml"), "w") as f:
        f.write(pa.emit_app({"Formulas": formulas, "OnStart": onstart, "StartScreen": start}))
    with open(os.path.join(SRC, "_EditorState.pa.yaml"), "w") as f:
        f.write(pa.HEADER + "EditorState:\n  ScreensOrder:\n" + "".join("    - %s\n" % s for s, _, _ in scr))
    for sname, root, ov in scr:
        with open(os.path.join(SRC, sname + ".pa.yaml"), "w") as f:
            f.write(pa.emit_screen(sname, screen_props(sname, ov), root))

    with open(os.path.join(PASTE, "00-App.Formulas.txt"), "w") as f:
        f.write(formulas + "\n")
    with open(os.path.join(PASTE, "01-App.OnStart.txt"), "w") as f:
        f.write(onstart + "\n")
    with open(os.path.join(PASTE, "02-App.StartScreen.txt"), "w") as f:
        f.write(start + "\n")
    for i, (sname, root, _) in enumerate(scr):
        with open(os.path.join(PASTE, "%02d-%s.yaml" % (i + 10, sname)), "w") as f:
            f.write(pa.emit_paste(root))

    allf = [{"id": "App.Formulas", "f": formulas, "kind": "formulas"}, {"id": "App.OnStart", "f": onstart},
            {"id": "App.StartScreen", "f": start}]
    for sname, root, ov in scr:
        for k, v in screen_props(sname, ov).items():
            allf.append({"id": "%s.%s" % (sname, k), "f": v})
        for c in root.walk():
            for k, v in c.props.items():
                allf.append({"id": "%s.%s.%s" % (sname, c.name, k), "f": pa._fmt(v)})
    with open(os.path.join(OUT, "formulas.json"), "w") as f:
        json.dump(allf, f, ensure_ascii=False, indent=0)

    model = {"formulas": formulas, "onstart": onstart, "startscreen": start, "screens": [s for s, _, _ in scr], "controls": [],
             "lists": {n: types(n) for n in ORDER}}

    def flat(c, sname, gal, parent):
        model["controls"].append({"name": c.name, "type": c.ctype, "screen": sname, "gallery": gal, "parent": parent,
                                  "props": {k: pa._fmt(v) for k, v in c.props.items()}})
        for ch in c.children:
            flat(ch, sname, c.name if c.ctype == pa.GALLERY else gal, c.name)
    for sname, root, ov in scr:
        model["controls"].append({"name": sname + "_screen", "type": "Screen", "screen": sname, "gallery": None, "parent": None,
                                  "props": screen_props(sname, ov)})
        flat(root, sname, None, None)
    with open(os.path.join(OUT, "app.json"), "w") as f:
        json.dump(model, f, ensure_ascii=False)

    from fix_src import check
    for d in (SRC, PASTE):
        for f in os.listdir(d):
            probs = check(open(os.path.join(d, f), encoding="utf-8").read())
            if probs:
                raise SystemExit("%s/%s would fail Studio import: %s" % (d, f, "; ".join(probs)))

    nctl = sum(1 for _, r, _ in scr for _ in r.walk())
    print("screens: %d, controls: %d, formulas: %d" % (len(scr), nctl, len(allf)))
    print("App.Formulas: %d named formulas, %d chars" % (len(re.findall(r"^\s*\w+\s*=", formulas, re.M)), len(formulas)))


if __name__ == "__main__":
    main()
