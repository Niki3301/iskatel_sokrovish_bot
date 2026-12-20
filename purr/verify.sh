#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
if [[ -n "${DATABASE_URL:-}" ]]; then
  echo 'Запусти тесты без DATABASE_URL' >&2
  exit 1
fi
python -m unittest -q
for suite in spectate89_test trials89_test team88_test clan87_test contracts87_test field86_test wild86_test dojo85_test spire84_test canals83_test dam82_test depot81_test paths79_test gear78_test expedition77_test rain76_test arena75_test arena73_test dojo72_test dojo71_test first_cycle69_test fellowship68_test sequel66_test patrol65_test raid_test inventory_test landmarks_test landscape_test weather_test witness_test descent_test wayfarers_test awakening_test texture_test poses_test coast_test lineage_test ranges_test stage_test evolution_test living_test frontier_test village_test hunt_test fireflies_test paths_test night_test archive_test touch_test dawn_test wild_test shop_test echo_test trail_test moon_test ember_test social_test smoke platforms interface_test performance_test; do
  echo "Running $suite"
  python "$suite.py"
done
python build.py
python - <<'PY'
from zipfile import ZipFile
import build
with ZipFile('PURR-Yandex.zip') as z:
    assert z.testzip() is None
    assert set(z.namelist())=={'index.html','practice.js','client.js','pack.js','ui.js','ui.css','engine.js',*build.ASSETS}
    assert b'data-platform="ya"' in z.read('index.html')
    print('Yandex client archive OK')
PY
