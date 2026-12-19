// public/icons/icon.svg dosyasından PWA ve iOS için PNG ikonları üretir.
// Kullanım: node scripts/icons.mjs
import { createRequire } from 'node:module';
import { readFile } from 'node:fs/promises';
import { fileURLToPath } from 'node:url';
import { dirname, join } from 'node:path';

// Playwright ortamda global kurulu olabilir; CommonJS çözümlemesi NODE_PATH'i kullanır.
const { chromium } = createRequire(import.meta.url)('playwright');

const root = join(dirname(fileURLToPath(import.meta.url)), '..');
const svg = await readFile(join(root, 'public/icons/icon.svg'), 'utf8');

const targets = [
  { file: 'icon-192.png', size: 192, pad: 0 },
  { file: 'icon-512.png', size: 512, pad: 0 },
  { file: 'apple-touch-icon.png', size: 180, pad: 0, square: true },
  // Maskelenebilir ikon: köşeleri yuvarlatılmamış tam kare zemin; kapsüller merkezden en çok 185 birim
  // uzaktadır (güvenli alan yarıçapı 205), bu yüzden ayrıca kenar boşluğu gerekmez.
  { file: 'icon-512-maskable.png', size: 512, pad: 0, square: true },
];

const browser = await chromium.launch();
const page = await browser.newPage();
for (const t of targets) {
  const inner = Math.round(t.size * (1 - t.pad * 2));
  const body = t.square
    ? svg.replaceAll('rx="116"', 'rx="0"')
    : svg;
  await page.setViewportSize({ width: t.size, height: t.size });
  await page.setContent(
    `<html><body style="margin:0;display:grid;place-items:center;width:${t.size}px;height:${t.size}px;background:${t.pad ? '#4f46e5' : 'transparent'}">
      <div style="width:${inner}px;height:${inner}px">${body.replace('<svg ', `<svg width="${inner}" height="${inner}" `)}</div>
    </body></html>`,
  );
  await page.screenshot({ path: join(root, 'public/icons', t.file), omitBackground: !t.pad && !t.square });
  console.log('✓', t.file);
}
await browser.close();
