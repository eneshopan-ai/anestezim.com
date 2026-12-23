#!/usr/bin/env node
/* Hesaplayıcı sayfalarının içeriğini arama motorları için HTML'ye yazar.
   Hesaplayıcılar tarayıcıda JavaScript ile çizilir; bu betik her sayfayı bir kez açıp
   (1) ekranın ilk halini, (2) aracın "Hakkında / ilaç bilgisi" ekranındaki metinleri tools/prerender/<dil>.json'a kaydeder.
   tools/build.py bunları sayfalara yerleştirir. Metin yazılmaz, yalnızca uygulamadaki metin kopyalanır.
   Kullanım (asistan/js ya da asistan/i18n değişince):
     sh asistan/bump-build.sh && python3 tools/build.py && node tools/prerender.js && python3 tools/build.py */
const { chromium } = require('playwright');
const http = require('http'), fs = require('fs'), path = require('path');
const ROOT = path.resolve(__dirname, '..');
const TYPES = { '.html': 'text/html', '.js': 'text/javascript', '.css': 'text/css', '.json': 'application/json', '.svg': 'image/svg+xml', '.woff2': 'font/woff2' };

function serve() {
  const srv = http.createServer((q, r) => {
    let f = path.join(ROOT, decodeURIComponent(q.url.split('?')[0]));
    if (f.endsWith('/')) f += 'index.html';
    fs.readFile(f, (e, d) => {
      if (e) { r.writeHead(404); return r.end(); }
      r.writeHead(200, { 'content-type': TYPES[path.extname(f)] || 'application/octet-stream' }); r.end(d);
    });
  });
  return new Promise(ok => srv.listen(0, () => ok(srv)));
}

/* Tarayıcıda çalışır: sayfadaki aracın bilgi kartlarını döndürür. */
function collect(lang) {
  const AA = window.AA, T = AA.T, UI = AA.UI, route = window.AA_ROUTE, id = route.slice(2);
  const app = document.getElementById('app'), en = lang === 'en';
  const h1 = document.getElementById('sx-title').textContent;
  const first = app.innerHTML;
  const norm = s => s.replace(/\s+/g, ' ').trim();
  const shown = norm(app.textContent);
  const box = document.createElement('div');
  const btn = [...app.querySelectorAll('[data-act="nav"][data-to]')].map(b => b.getAttribute('data-to')).find(x => /^(info|ref)-/.test(x));
  const vaso = AA.VASO && AA.VASO[id];
  if (btn) box.innerHTML = AA.App.resolve(btn).body();
  const out = [];
  [...box.children].forEach(el => {
    if (!el.classList.contains('card') || el.querySelector('h1, h2.sec-title, .drug-head')) return; // ekran başlığı kartı
    // Araç sayfasında zaten görünen kart yinelenmez
    let all = 0, dup = 0;
    const w = document.createTreeWalker(el, NodeFilter.SHOW_TEXT);
    while (w.nextNode()) { const s = norm(w.currentNode.nodeValue); if (s.length < 12) continue; all += s.length; if (shown.includes(s)) dup += s.length; }
    if (all && dup / all > 0.6) return;
    out.push(el);
  });
  if (vaso) {
    const k = 'vaso.' + vaso.key, tint = vaso.tint, L = (a, b) => en ? b : a, holder = document.createElement('div');
    const n = c => Array.from({ length: c }, (_, i) => i + 1);
    holder.innerHTML =
      UI.card(UI.sectionHeader({ title: L('Doz aralıkları', 'Dose ranges'), icon: 'chart-column', tint }) +
        vaso.bands.map(b => '<div class="band-row" style="' + UI.tintStyle(b.tint) + '"><div class="bt"><b>' + UI.esc(T(k + '.band.' + b.id + '.title')) + '</b><span>' + UI.rich(T(k + '.band.' + b.id + '.detail')) + '</span></div></div>').join('')) +
      UI.card(UI.sectionHeader({ title: T('vaso.notesTitle'), icon: 'list-checks', tint }) + UI.bullets(n(vaso.noteCount).map(i => T(k + '.note' + i)), tint, true)) +
      UI.card(UI.sectionHeader({ title: L('Dikkat edilmesi gerekenler', 'Cautions'), icon: 'triangle-alert', tint: 'warning' }) +
        UI.bullets(n(vaso.warningCount).map(i => '**' + T(k + '.warn' + i + '.title') + ':** ' + T(k + '.warn' + i + '.message')), 'warning', true)) +
      (AA.refsCard ? AA.refsCard(id, tint) : '');
    // Sonuç çıkınca uygulama bu kartları kendisi gösterir; o zaman alttakiler gizlenir (asistan-site.css .ci-dup)
    [...holder.children].slice(1).forEach(c => c.classList.add('ci-dup'));
    out.push(...holder.children);
  }
  const what = T('info.what');
  const html = out.map(el => {
    el.querySelectorAll('.sec-title').forEach(t => {
      const h = document.createElement('h2'); h.className = 'sec-title';
      h.textContent = t.textContent === what ? h1 + (/Score|Scale|Index|Class|Criteria|Staging/.test(id) ? (en ? ': what is it and what is it for?' : ' nedir, ne işe yarar?') : ': ' + what.charAt(0).toLocaleLowerCase(en ? 'en' : 'tr') + what.slice(1)) : t.textContent;
      t.replaceWith(h);
    });
    return el.outerHTML;
  }).join('');
  return { app: first, info: html };
}

(async () => {
  const srv = await serve(), base = 'http://localhost:' + srv.address().port;
  const slugs = fs.readdirSync(path.join(ROOT, 'hesaplayici')).sort();
  const build = JSON.parse(fs.readFileSync(path.join(ROOT, 'asistan/version.json'), 'utf8')).build;
  const browser = await chromium.launch();
  fs.mkdirSync(path.join(__dirname, 'prerender'), { recursive: true });
  for (const lang of ['tr', 'en']) {
    const ctx = await browser.newContext({ locale: lang === 'tr' ? 'tr-TR' : 'en-GB', serviceWorkers: 'block' });
    await ctx.route(u => !u.href.startsWith(base), r => r.abort());
    const res = {};
    const queue = [...slugs];
    await Promise.all(Array.from({ length: 4 }, async () => {
      for (let s; (s = queue.shift());) {
        const p = await ctx.newPage(), errs = [];
        p.on('pageerror', e => errs.push(e.message));
        await p.goto(base + (lang === 'en' ? '/en' : '') + '/hesaplayici/' + s + '/', { waitUntil: 'commit' });
        await p.waitForFunction(() => window.AA && AA.App && AA.App.screen && document.querySelector('#app main') && document.getElementById('sx-title'));
        res[s] = await p.evaluate(collect, lang);
        if (errs.length) throw new Error(lang + ' ' + s + ': ' + errs.join('; '));
        await p.close();
      }
    }));
    fs.writeFileSync(path.join(__dirname, 'prerender', lang + '.json'), JSON.stringify({ build, pages: Object.fromEntries(slugs.map(s => [s, res[s]])) }, null, 1) + '\n');
    const len = Object.entries(res).map(([k, v]) => [k, v.info.replace(/<[^>]+>/g, ' ').trim().split(/\s+/).length]);
    console.log(lang, len.length, 'sayfa; bilgi bölümü en kısa:', len.sort((a, b) => a[1] - b[1]).slice(0, 14).map(x => x.join(' ')).join(', '));
    await ctx.close();
  }
  await browser.close(); srv.close();
})().catch(e => { console.error(e); process.exit(1); });
