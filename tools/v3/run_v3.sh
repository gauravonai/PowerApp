#!/usr/bin/env bash
# Lab Inventory v3: rebuild and run every check. Needs python3 (openpyxl, pyyaml, jsonschema), .NET 8 + 10, pac, node + playwright.
set -euo pipefail
cd "$(dirname "$0")/../.."
FX=tools/verify/fx3/bin/Release/net8.0/fx3.dll
echo "== import workbook";        python3 tools/v3/make_import.py | tail -2
echo "== build";                  python3 tools/v3/build3.py
echo "== yaml + schema";          python3 tools/verify/schema_check.py tools/verify/pa.schema.yaml
echo "== Microsoft serializer";   dotnet tools/verify/pav/bin/Release/net10.0/pav.dll app/Src paste
echo "== property names";         python3 tools/verify/prop_check.py
echo "== Power Fx parse";         python3 tools/verify/make_parse_list.py && dotnet tools/verify/fxparse/bin/Release/net8.0/fxh.dll parse tools/out/parse.json | tail -1
python3 tools/verify/prep_bind3.py tools/out/app.json tools/out/bind3.json >/dev/null
echo "== Power Fx bind";          dotnet $FX bind tools/out/data3.json tools/out/bind3.json | tail -1
echo "== workflow simulation";    dotnet $FX sim tools/out/data3.json tools/out/bind3.json > tools/out/sim3.log; grep -E "FAIL|workflow simulation" tools/out/sim3.log
echo "== every button";           dotnet $FX smoke tools/out/data3.json tools/out/bind3.json | tail -1
echo "== screenshots";            rm -rf tools/out/shots3 tools/out/html3 tools/out/png3; dotnet $FX shots tools/out/data3.json tools/out/bind3.json tools/out/shots3 | tail -1
python3 tools/verify/draw_html.py tools/out/shots3 tools/out/html3 >/dev/null && node tools/verify/shoot.js tools/out/html3 tools/out/png3
if [ "${PACK:-0}" = "1" ]; then echo "== pack .msapp"; python3 tools/v3/make_msapp3.py | tail -3; fi
