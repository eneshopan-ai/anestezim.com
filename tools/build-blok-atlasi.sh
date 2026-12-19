#!/usr/bin/env bash
# Blok Atlası (React + Vite PWA) derlemesi: kaynak tools/blok-atlasi/, çıktı /blok-atlasi/.
# Kaynak: eneshopan-ai/claude-i-in deposundaki blok-atlasi/ klasörü (taşındı, 2026-12-19).
# Kullanım: bash tools/build-blok-atlasi.sh   (ardından python3 tools/build.py gerekmez)
set -euo pipefail
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
SRC="$ROOT/tools/blok-atlasi"
OUT="$ROOT/blok-atlasi"
cd "$SRC"
npm ci --no-audit --no-fund
npm test
npm run build
rm -rf "$OUT"
cp -R dist "$OUT"
# Site geneli: Cloudflare Web Analytics ve kanonik adres (token tools/build.py CF_BEACON_TOKEN ile aynı).
TOKEN="$(sed -n "s/^CF_BEACON_TOKEN = '\(.*\)'/\1/p" "$ROOT/tools/build.py")"
python3 - "$OUT/index.html" "$TOKEN" <<'PY'
import sys
p, tok = sys.argv[1], sys.argv[2]
s = open(p, encoding='utf-8').read()
extra = '    <link rel="canonical" href="https://anestezim.com/blok-atlasi/" />\n'
if tok:
    extra += ("    <!-- Cloudflare Web Analytics --><script type='module' src='https://static.cloudflareinsights.com/beacon.min.js' "
              "data-cf-beacon='{\"token\": \"%s\"}'></script><!-- End Cloudflare Web Analytics -->\n" % tok)
s = s.replace('  </head>', extra + '  </head>', 1)
open(p, 'w', encoding='utf-8').write(s)
PY
echo "Blok Atlası → $OUT"
