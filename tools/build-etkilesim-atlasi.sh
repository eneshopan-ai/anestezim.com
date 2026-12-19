#!/usr/bin/env bash
# Etkileşim Atlası (React + Vite PWA) derlemesi: kaynak tools/etkilesim-atlasi/, çıktı /etkilesim-atlasi/.
# Kaynak: eneshopan-ai/claude-i-in, claude/jolly-hamilton-f80drh dalı, etkilesim-atlasi/ (taşındı, 2026-12-19).
# Kullanım: bash tools/build-etkilesim-atlasi.sh
set -euo pipefail
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
SRC="$ROOT/tools/etkilesim-atlasi"
OUT="$ROOT/etkilesim-atlasi"
cd "$SRC"
npm ci --no-audit --no-fund
npm test
# GitHub Pages'te sunucu işlevi yok: açıklama isteği kapalı, kart DDInter'e bağlantı verir.
VITE_DETAIL_API='' npm run build
rm -rf "$OUT"
cp -R dist "$OUT"
# Site geneli: kanonik adres ve Cloudflare Web Analytics (token tools/build.py CF_BEACON_TOKEN ile aynı).
# Bu sayfada reklam (AdSense) yüklenmez: DDInter verisi CC BY-NC-SA 4.0 (ticari olmayan) lisanslıdır.
TOKEN="$(sed -n "s/^CF_BEACON_TOKEN = '\(.*\)'/\1/p" "$ROOT/tools/build.py")"
python3 - "$OUT/index.html" "$TOKEN" <<'PY'
import sys
p, tok = sys.argv[1], sys.argv[2]
s = open(p, encoding='utf-8').read()
extra = '    <link rel="canonical" href="https://anestezim.com/etkilesim-atlasi/" />\n'
if tok:
    extra += ("    <!-- Cloudflare Web Analytics --><script type='module' src='https://static.cloudflareinsights.com/beacon.min.js' "
              "data-cf-beacon='{\"token\": \"%s\"}'></script><!-- End Cloudflare Web Analytics -->\n" % tok)
s = s.replace('</head>', extra + '</head>', 1)
open(p, 'w', encoding='utf-8').write(s)
PY
echo "Etkileşim Atlası → $OUT"
