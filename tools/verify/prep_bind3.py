"""v3: app.json -> bind.json for the fx3 engine: prep_bind.py's stand-ins plus SharePoint / Office 365 mocks,
and the list of globals (fx3.GLOBALS) the engine declares up front.

    python3 tools/verify/prep_bind3.py tools/out/app.json tools/out/bind3.json
"""
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(os.path.dirname(HERE), "v3"))
sys.path.insert(0, os.path.dirname(HERE))
import prep_bind  # noqa: E402
from lists import ORDER  # noqa: E402
import fx3  # noqa: E402

prep_bind.TABLES = list(ORDER)
prep_bind.HOST_ENUMS |= {"BorderStyle"}
_orig_prep = prep_bind.prep


def prep(f, email, name):
    f = re.sub(r"Office365Users\.SearchUserV2\(\{searchTerm: (.+?), top: \d+\}\)\.value", r"MockSearchUser(\1)", f)
    f = f.replace("Office365Users.MyProfileV2().displayName", "MockProfileName()")
    f = f.replace("Launch(", "MockLaunch(")
    f = re.sub(r"IsMatch\((\w+), Match\.Email\)", r'("@" in \1 && "." in \1)', f)   # IsMatch is not in the stand-alone engine
    return _orig_prep(f, email, name)


prep_bind.prep = prep

if __name__ == "__main__":
    app_json, out_json = sys.argv[1:3]
    prep_bind.main(app_json, out_json + ".tmp")
    d = json.load(open(out_json + ".tmp"))
    os.remove(out_json + ".tmp")
    d["globals"] = [{"name": n, "expr": e} for n, e in fx3.GLOBALS]
    json.dump(d, open(out_json, "w"), ensure_ascii=False)
    print("bind3: %d controls, %d named formulas, %d globals" % (len(d["controls"]), len(d["named"]), len(d["globals"])))
