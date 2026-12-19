// Derlenmiş uygulamayı iPhone boyutunda gezer, ekran görüntüsü alır ve
// konsol hatalarını raporlar. Önce `npm run build` çalıştırılmalıdır.
// Kullanım: node scripts/shots.mjs [çıktı-dizini]
import { createRequire } from 'node:module';
import { spawn } from 'node:child_process';
import { mkdir } from 'node:fs/promises';
import { fileURLToPath } from 'node:url';
import { dirname, join, resolve } from 'node:path';

const { chromium } = createRequire(import.meta.url)('playwright');
const root = join(dirname(fileURLToPath(import.meta.url)), '..');
const out = resolve(process.argv[2] ?? join(root, 'shots'));
await mkdir(out, { recursive: true });

const PORT = 4173;
// BASE verilirse var olan sunucu kullanılır; yoksa vite önizlemesi başlatılır.
let server;
let base = process.env.BASE;
if (!base) {
  server = spawn(join(root, 'node_modules/.bin/vite'), ['preview', '--port', String(PORT), '--strictPort'], { cwd: root, stdio: 'pipe' });
  // Betik hata ile sonlansa bile önizleme sunucusu açık kalmasın.
  process.on('exit', () => server.kill());
  await new Promise((ok, fail) => {
    const t = setTimeout(() => fail(new Error('önizleme sunucusu başlamadı')), 20000);
    server.stdout.on('data', (d) => String(d).includes(String(PORT)) && (clearTimeout(t), ok()));
  });
  base = `http://localhost:${PORT}/`;
}

const errors = [];
const browser = await chromium.launch();

async function run(theme) {
  const ctx = await browser.newContext({
    viewport: { width: 390, height: 844 },
    deviceScaleFactor: 2,
    colorScheme: theme,
    isMobile: true,
    hasTouch: true,
  });
  const page = await ctx.newPage();
  // nysora.com'a erişim ağ politikasına bağlıdır; dış kaynak yükleme hataları
  // uygulama hatası sayılmaz.
  page.on('console', (m) => m.type() === 'error' && !/Failed to load resource|nysora/i.test(m.text()) && errors.push(`[${theme}] ${m.text()}`));
  page.on('pageerror', (e) => errors.push(`[${theme}] ${e.message}`));

  const shot = async (name, full = false) => {
    await page.waitForTimeout(450);
    console.log(`  ${theme}-${name}`);
    await page.screenshot({ path: join(out, `${theme}-${name}.png`), fullPage: full });
  };
  const go = async (hash) => {
    await page.goto(base + '#' + hash);
    await page.waitForLoadState('networkidle');
  };

  await go('/');
  await shot('01-ana-sayfa');
  await go('/bolge/ust-ekstremite');
  await shot('02-bolge');
  await go('/blok/interskalen');
  await page.getByRole('button', { name: 'Kaydet' }).click();
  await shot('03-blok-nysora');
  await page.evaluate(() => window.scrollTo(0, 700));
  await shot('03b-blok-kaynaklar');
  await go('/blok/interskalen/oku/0');
  await shot('04-nysora-okuyucu');
  await go('/blok/interskalen/ozet');
  await shot('05-turkce-ozet');
  await go('/blok/interskalen/ozet/sono-anatomi');
  await page.waitForTimeout(1300);
  await shot('06-sono-anatomi');
  await go('/blok/interskalen/ozet/komplikasyonlar');
  await page.locator('sup.cite a').first().click();
  await shot('07-kaynak-paneli');
  await go('/ara?q=kalça kırığı');
  await shot('08-arama');
  await go('/gunluk');
  await page.locator('.option').first().click();
  await shot('09-gunluk-soru');
  await go('/araclar');
  await page.getByRole('button', { name: 'Bilateral' }).click();
  await shot('10-araclar');
  await go('/araclar/last');
  await shot('11-last');
  await go('/kayitli');
  await shot('12-kayitli');
  await go('/bolge/alt-ekstremite');
  await shot('13-alt-ekstremite');
  await go('/hakkinda');
  await shot('14-hakkinda');

  await ctx.close();
}

await run('light');
await run('dark');

// Her blok × bölüm sayfasını gez: boş içerik ya da hata yakala.
const ctx = await browser.newContext({ viewport: { width: 390, height: 844 } });
const page = await ctx.newPage();
page.on('pageerror', (e) => errors.push(`[tarama] ${e.message}`));
const blocks = new Set();
for (const region of ['bas-boyun', 'ust-ekstremite', 'alt-ekstremite', 'toraks-karin']) {
  await page.goto(`${base}#/bolge/${region}`);
  await page.waitForSelector('a.block-row', { timeout: 5000 });
  for (const href of await page.locator('a.block-row').evaluateAll((as) => as.map((a) => a.getAttribute('href')))) {
    blocks.add(href.replace('#/blok/', ''));
  }
}
let notes = 0;
let sections = [];
for (const id of blocks) {
  await page.goto(`${base}#/blok/${id}`);
  try {
    await page.waitForSelector('.ext-link', { timeout: 3000 });
  } catch {
    errors.push(`[tarama] NYSORA kaynakları görünmüyor: ${id}`);
  }
  if (!(await page.locator(`a[href="#/blok/${id}/ozet"]`).count())) continue;
  notes++;
  await page.goto(`${base}#/blok/${id}/ozet`);
  await page.waitForSelector('a.section-link', { timeout: 5000 });
  sections = await page.locator('a.section-link').evaluateAll((as) => as.map((a) => a.getAttribute('href').split('/').pop()));
  for (const s of sections) {
    await page.goto(`${base}#/blok/${id}/ozet/${s}`);
    const prose = page.locator('.prose');
    try {
      await prose.waitFor({ timeout: 3000 });
      if ((await prose.innerText()).trim().length < 20) errors.push(`[tarama] boş bölüm: ${id}/${s}`);
    } catch {
      errors.push(`[tarama] açılmadı: ${id}/${s}`);
    }
  }
}
console.log(`✓ ${blocks.size} NYSORA blok sayfası, ${notes} Türkçe özet × ${sections.length} bölüm tarandı`);
await ctx.close();

await browser.close();
server?.kill();

if (errors.length) {
  console.error('Hatalar:\n' + errors.join('\n'));
  process.exit(1);
}
console.log(`✓ Ekran görüntüleri: ${out}`);
