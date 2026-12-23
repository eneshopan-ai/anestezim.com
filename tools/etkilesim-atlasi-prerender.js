#!/usr/bin/env node
/* Etkileşim Atlası giriş ekranının metnini arama motorları için HTML'ye yazar (/etkilesim-atlasi/ ve /en/etkilesim-atlasi/).
   Uygulama tarayıcıda çizilir; bu betik sayfayı bir kez açıp giriş ekranını <div id="root"> içine kopyalar. Metin yazılmaz,
   yalnızca uygulamadaki metin (src/App.tsx Welcome, src/components/About.tsx) kopyalanır. Arama kutusu kopyalanmaz: yerinde,
   veriler inene kadar uygulamanın kendi yükleme göstergesi durur; giriş metni ([data-intro]) o sırada da ekranda kalır.
   tools/build-etkilesim-atlasi.sh çağırır. */
const { chromium } = require('playwright');
const http = require('http'), fs = require('fs'), path = require('path');
const ROOT = path.resolve(__dirname, '..');
const TYPES = { '.html': 'text/html', '.js': 'text/javascript', '.css': 'text/css', '.json': 'application/json', '.svg': 'image/svg+xml' };

(async () => {
  const srv = http.createServer((q, r) => {
    let f = path.join(ROOT, decodeURIComponent(q.url.split('?')[0]));
    if (f.endsWith('/')) f += 'index.html';
    fs.readFile(f, (e, d) => {
      if (e) { r.writeHead(404); return r.end(); }
      r.writeHead(200, { 'content-type': TYPES[path.extname(f)] || 'application/octet-stream' }); r.end(d);
    });
  });
  await new Promise(ok => srv.listen(0, ok));
  const base = 'http://localhost:' + srv.address().port, browser = await chromium.launch();
  for (const p of ['etkilesim-atlasi/', 'en/etkilesim-atlasi/']) {
    const ctx = await browser.newContext({ locale: 'tr-TR', colorScheme: 'light', serviceWorkers: 'block' });
    await ctx.route(u => !u.href.startsWith(base), r => r.abort());
    const page = await ctx.newPage(), errs = [];
    page.on('pageerror', e => errs.push(e.message));
    await page.goto(base + '/' + p);
    await page.waitForSelector('.about');
    const html = await page.evaluate(() => {
      const app = document.querySelector('.app').cloneNode(true), en = document.documentElement.lang === 'en';
      app.querySelector('.side').innerHTML = '<div class="loading" role="status"><div class="spinner" aria-hidden="true"></div><p>' +
        (en ? 'Loading the interaction database…' : 'Etkileşim veritabanı yükleniyor…') + '</p></div>';
      app.querySelector('.content').setAttribute('data-intro', '');
      return app.outerHTML;
    });
    if (errs.length) throw new Error(p + ': ' + errs.join('; '));
    const f = path.join(ROOT, p, 'index.html'), src = fs.readFileSync(f, 'utf8');
    const out = src.replace(/<div id="root">[\s\S]*<\/div>(?=\s*<noscript>)/, () => '<div id="root">' + html + '</div>');
    if (out === src) throw new Error(p + ': <div id="root"> bulunamadı');
    fs.writeFileSync(f, out);
    console.log(p, html.replace(/<svg[\s\S]*?<\/svg>/g, ' ').replace(/<[^>]+>/g, ' ').trim().split(/\s+/).length, 'kelime');
    await ctx.close();
  }
  await browser.close(); srv.close();
})().catch(e => { console.error(e); process.exit(1); });
