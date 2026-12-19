// Derlenmiş uygulamayı (vite preview) Chromium'da gezip ekran görüntüsü alır ve
// tarayıcı konsolundaki hataları raporlar.
// Kullanım: npm run build && npm run shots   (çıktı: shots/)
import { spawn } from 'node:child_process';
import { createRequire } from 'node:module';
import { mkdir } from 'node:fs/promises';
import { fileURLToPath } from 'node:url';
import { dirname, join } from 'node:path';

const { chromium } = createRequire(import.meta.url)('playwright');
const root = join(dirname(fileURLToPath(import.meta.url)), '..');
const out = join(root, 'shots');
await mkdir(out, { recursive: true });

const port = 4174;
const server = spawn(process.execPath, [join(root, 'node_modules/vite/bin/vite.js'), 'preview', '--port', String(port), '--strictPort'], {
  cwd: root,
  stdio: 'pipe',
});
await new Promise((resolve) => server.stdout.on('data', (d) => /Local/.test(String(d)) && resolve()));
const base = `http://localhost:${port}/`;

const proxy = process.env.HTTPS_PROXY ? { server: process.env.HTTPS_PROXY, bypass: 'localhost' } : undefined;
const browser = await chromium.launch(proxy ? { proxy } : {});
const errors = [];

async function session(name, options, fn) {
  const ctx = await browser.newContext(options);
  const page = await ctx.newPage();
  page.on('console', (m) => m.type() === 'error' && errors.push(`${name}: ${m.text()}`));
  page.on('pageerror', (e) => errors.push(`${name}: ${e.message}`));
  await page.goto(base);
  await page.waitForSelector('.picker');
  await fn(page);
  await ctx.close();
}

const shot = (page, file, full = false) => page.screenshot({ path: join(out, file), fullPage: full });

await session('desktop', { viewport: { width: 1360, height: 900 }, deviceScaleFactor: 1 }, async (page) => {
  await shot(page, '01-bos.png');
  await page.fill('.combo input', 'varfarin');
  await page.waitForSelector('.combo-opt');
  await shot(page, '02-arama.png');
  await page.keyboard.press('Escape');
  await page.fill('.combo input', '');
  await page.click('text=Örnek liste');
  await page.waitForSelector('.pair');
  await page.waitForFunction(() => !document.body.innerText.includes('yükleniyor…'), null, { timeout: 30000 }).catch(() => {});
  await shot(page, '03-sonuc.png', true);
  const toggle = page.locator('.pair .ev-toggle').first();
  await toggle.click();
  await page.waitForTimeout(300);
  await page.locator('.pair').first().screenshot({ path: join(out, '04-fda-alinti.png') });
  await page.click('.seg button:has-text("Matris")');
  await page.waitForSelector('.matrix');
  await shot(page, '05-matris.png');
  await page.click('.seg button:has-text("Liste")');
  await page.click('.chip-main >> nth=0');
  await page.waitForSelector('.sheet');
  await page.waitForTimeout(300);
  await shot(page, '06-ilac.png');
  await page.keyboard.press('Escape');
  await page.goto(base + '#/kaynaklar');
  await page.waitForSelector('.prose');
  await shot(page, '07-kaynaklar.png', true);
});

await session('mobile', { viewport: { width: 390, height: 844 }, deviceScaleFactor: 2, isMobile: true, hasTouch: true }, async (page) => {
  await page.click('text=Örnek liste');
  await page.waitForSelector('.pair');
  await page.waitForTimeout(1500);
  await shot(page, '08-mobil.png', true);
  const overflow = await page.evaluate(() => document.documentElement.scrollWidth - window.innerWidth);
  if (overflow > 0) errors.push(`mobile: yatay taşma ${overflow}px`);
});

await session('dark', { viewport: { width: 1360, height: 900 }, colorScheme: 'dark' }, async (page) => {
  await page.click('text=Örnek liste');
  await page.waitForSelector('.pair');
  await page.waitForTimeout(1500);
  await shot(page, '09-koyu.png');
});

await browser.close();
server.kill();
if (errors.length) {
  console.error('Tarayıcı hataları:\n' + errors.join('\n'));
  process.exitCode = 1;
} else console.log('✓ ekran görüntüleri shots/ klasöründe, tarayıcı hatası yok');
