#!/usr/bin/env bash
# Render the real app in every look (night, a, b, c) for side-by-side choice. Output: tools/out/theme-<name>/png
# Leaves app/Src built in the default (night) look afterwards.
set -euo pipefail
cd "$(dirname "$0")/../.."
FX=tools/verify/fx3/bin/Release/net8.0/fx3.dll
for t in ${THEMES:-a b c}; do
  O=tools/out/theme-$t; rm -rf $O; mkdir -p $O
  LI_THEME=$t python3 tools/v3/build3.py >/dev/null
  python3 tools/verify/prep_bind3.py tools/out/app.json $O/bind.json >/dev/null
  dotnet $FX bind tools/out/data3.json $O/bind.json | tail -1
  dotnet $FX shots tools/out/data3.json $O/bind.json $O/shots | tail -1
  python3 tools/verify/draw_html.py $O/shots $O/html >/dev/null && node tools/verify/shoot.js $O/html $O/png "" ${SCALE:-1}
  echo "theme $t -> $O/png"
done
python3 tools/v3/build3.py >/dev/null
