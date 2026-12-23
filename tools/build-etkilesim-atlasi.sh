#!/usr/bin/env bash
# Etkileşim Atlası (React + Vite PWA) derlemesi: kaynak tools/etkilesim-atlasi/, çıktı /etkilesim-atlasi/ ve /en/etkilesim-atlasi/.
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
# Kanonik adres, hreflang, Web Analytics ve İngilizce sayfa (/en/etkilesim-atlasi/); sonra giriş metni HTML'ye yazılır.
cd "$ROOT"
python3 tools/etkilesim_sayfa.py
node tools/etkilesim-atlasi-prerender.js
echo "Etkileşim Atlası → $OUT ve $ROOT/en/etkilesim-atlasi. Site haritası için: python3 tools/build.py"
