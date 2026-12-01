"""
Pack app/Src/*.pa.yaml (v3) into app/Lab-Inventory-v<version>.msapp. Same shell and guards as tools/make_msapp.py
(Power Fx 1.0 ON, no data sources: the 11 SharePoint lists + Office 365 Users are added in Studio, see docs/17).

    python3 tools/v3/make_msapp3.py            # -> app/Lab-Inventory-v3.0.msapp
    python3 tools/v3/make_msapp3.py OUT.msapp  # anywhere else (test pack)
"""
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
TOOLS = os.path.dirname(HERE)
ROOT = os.path.dirname(TOOLS)
sys.path.insert(0, TOOLS)
import make_msapp as m  # noqa: E402


def version():
    src = open(os.path.join(HERE, "fx3.py"), encoding="utf-8").read()
    return re.search(r'APP_VERSION\s*=\s*"([0-9.]+)', src).group(1)


base_clean = m.clean


def clean(name, data):
    out = base_clean(name, data)
    if name == "msapp/Properties.json":
        p = json.loads(out)
        p.update({"Id": "7b1f8c52-3d0e-5a7e-9c1d-1ab3c0de3a01", "FileID": "7b1f8c52-3d0e-5a7e-9c1d-1ab3c0de3a02",
                  "AppDescription": "JCB Design Centre Lab Inventory - stock, requests, equipment, licences, "
                                    "print jobs, purchasing and job costing on SharePoint lists."})
        return json.dumps(p, indent=2).encode()
    if name == "msapp/Resources/PublishInfo.json":
        p = json.loads(out)
        p.update({"AppName": "Lab Inventory", "BackgroundColor": "RGBA(21,22,26,1)", "IconColor": "RGBA(252,176,38,1)",
                  "IconName": "Box"})
        return json.dumps(p).encode()
    return out


def main():
    v = version()
    m.NAME = "Lab-Inventory"
    m.OUT = sys.argv[1] if len(sys.argv) > 1 else os.path.join(ROOT, "app", "Lab-Inventory-v%s.msapp" % v)
    m.STAGE = os.path.join(TOOLS, "out", "pack3")
    m.clean = clean
    m.main()
    print("written:", os.path.relpath(m.OUT, ROOT) if m.OUT.startswith(ROOT) else m.OUT)


if __name__ == "__main__":
    main()
