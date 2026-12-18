/* Anestezi Asistanı — Mallampati sınıfları için özgün şematik çizimler ve eğitim kartları.
 * Çizimler bu proje için sıfırdan hazırlanmış SVG'lerdir (dış kaynaktan kopya değildir).
 * Ölçek şematiktir; anatomik oranlar öğretici amaçla sadeleştirilmiştir.
 * Hesaplama mantığına dokunmaz: yalnızca görsel ve metin üretir. */
(function () {
  'use strict';
  const AA = window.AA;
  const T = (k, p) => AA.T(k, p);
  const esc = s => AA.UI.esc(s);
  const rich = s => AA.UI.rich(s);

  // Sınıfa göre dilin en yüksek noktası (y). Küçük değer = dil daha yukarıda = daha az yapı görünür.
  // [orta nokta y, yan tümseklerin yüksekliği, iç kontrol noktası x, iç kontrol düşüşü, isteğe bağlı hazır yol]
  // Sınıf III'te dil, fauces kemerinin hemen üstüne oturur; böylece fauces görünmez, uvula tabanı açıkta kalır.
  const TONGUE = { i: [156, 38], ii: [118, 38], iii: [92, 0, 0, 0, 'M30 190 L30 152 Q44 99 90 84 Q104 79 110 81 Q120 100 130 81 Q136 79 150 84 Q196 99 210 152 L210 190 Z'], iv: [66, 10] };
  // Her sınıfta görülen yapılar (Samsoon & Young 1987 tanımı).
  const VISIBLE = {
    i: { hard: 1, soft: 1, fauces: 1, uvula: 2, pillars: 1 },
    ii: { hard: 1, soft: 1, fauces: 1, uvula: 2, pillars: 0 },
    iii: { hard: 1, soft: 1, fauces: 0, uvula: 1, pillars: 0 },
    iv: { hard: 1, soft: 0, fauces: 0, uvula: 0, pillars: 0 }
  };
  const STRUCTS = ['hard', 'soft', 'fauces', 'uvula', 'pillars'];
  const CLASSES = ['i', 'ii', 'iii', 'iv'];

  let uid = 0;
  const tonguePath = ([P, H, cx = 92, d = 8, path]) => path ||
    'M30 190 L30 ' + (P + 4) + ' C48 ' + (P - H) + ' ' + cx + ' ' + (P - H + d) + ' 120 ' + (P + 2) +
    ' C' + (240 - cx) + ' ' + (P - H + d) + ' 192 ' + (P - H) + ' 210 ' + (P + 4) + ' L210 190 Z';
  const mirror = d => d.replace(/(-?\d+(?:\.\d+)?) (-?\d+(?:\.\d+)?)/g, (m, x, y) => (240 - Number(x)) + ' ' + y);

  /** Ağız içi şematik çizim. cls: 'i'..'iv'; labels: etiketler gösterilsin mi. */
  function figure(cls, { labels = true, size = null } = {}) {
    const n = ++uid, P = TONGUE[cls][0], v = VISIBLE[cls];
    const clip = 'mf-cav-' + n;
    const vb = labels ? '-136 4 480 176' : '38 16 164 148';
    const L = k => T('airway.mallampati.fig.' + k);
    const title = T('airway.mallampati.option.' + cls);
    const desc = T('airway.mallampati.fig.alt.' + cls);
    const pillarL = 'M98 104 Q78 112 70 152';
    const pillarL2 = 'M105 106 Q92 118 90 152';
    let s = '<svg class="mf-svg" viewBox="' + vb + '" role="img" aria-labelledby="mf-t' + n + ' mf-d' + n + '"' + (size ? ' style="width:' + size + 'px"' : '') + ' xmlns="http://www.w3.org/2000/svg">' +
      '<title id="mf-t' + n + '">' + esc(title) + '</title><desc id="mf-d' + n + '">' + esc(desc) + '</desc>' +
      '<defs><clipPath id="' + clip + '"><ellipse cx="120" cy="92" rx="64" ry="62"/></clipPath></defs>' +
      // dudaklar
      '<ellipse cx="120" cy="92" rx="78" ry="74" fill="#E9A3A0"/>' +
      '<ellipse cx="120" cy="92" rx="72" ry="69" fill="#D7676F"/>' +
      '<g clip-path="url(#' + clip + ')">' +
        '<rect x="40" y="20" width="160" height="150" fill="#3B0E19"/>' +
        // arka farenks duvarı
        '<ellipse cx="120" cy="122" rx="34" ry="40" fill="#6E2232"/>' +
        '<ellipse cx="120" cy="126" rx="22" ry="30" fill="#82303F" opacity=".7"/>' +
        // yumuşak damak (fauces kemerini oluşturur)
        '<path d="M44 40 L196 40 L196 160 Q192 100 150 86 Q134 80 129 81 L111 81 Q106 80 90 86 Q48 100 44 160 Z" fill="#E7969B"/>' +
        // tonsil plikaları ve tonsiller
        '<path d="' + pillarL + '" fill="none" stroke="#C4545F" stroke-width="5" stroke-linecap="round"/>' +
        '<path d="' + mirror(pillarL) + '" fill="none" stroke="#C4545F" stroke-width="5" stroke-linecap="round"/>' +
        '<path d="' + pillarL2 + '" fill="none" stroke="#B4464F" stroke-width="4" stroke-linecap="round"/>' +
        '<path d="' + mirror(pillarL2) + '" fill="none" stroke="#B4464F" stroke-width="4" stroke-linecap="round"/>' +
        '<ellipse cx="80" cy="124" rx="6" ry="11" fill="#D97A83"/>' +
        '<ellipse cx="160" cy="124" rx="6.5" ry="12" fill="#D97A83"/>' +
        // uvula
        '<path d="M110 80 Q107 102 115 111 Q120 117 125 111 Q133 102 130 80 Z" fill="#E1838B" stroke="#C25C66" stroke-width="1.5"/>' +
        // sert damak ve rugalar
        '<ellipse cx="120" cy="34" rx="76" ry="38" fill="#F4C9C4"/>' +
        '<path d="M120 22 L120 66" stroke="#E2A9A4" stroke-width="2"/>' +
        '<path d="M100 36 Q110 42 118 38 M140 36 Q130 42 122 38 M96 50 Q108 56 118 52 M144 50 Q132 56 122 52" fill="none" stroke="#E2A9A4" stroke-width="2" stroke-linecap="round"/>' +
        // dil
        '<path d="' + tonguePath(TONGUE[cls]) + '" fill="#EB8A8F" stroke="#C9606A" stroke-width="1.5"/>' +
        '<path d="M120 ' + (P + 10) + ' L120 ' + (P + 56) + '" stroke="#C9606A" stroke-width="2" stroke-linecap="round" opacity=".7"/>' +
      '</g>';
    if (labels) {
      const lab = (key, ax, ay, side, ly, faint) => {
        const x2 = side === 'l' ? 4 : 236, tx = side === 'l' ? 0 : 240;
        return '<g class="mf-lab' + (faint ? ' off' : '') + '"><path d="M' + ax + ' ' + ay + ' L' + (side === 'l' ? 24 : 216) + ' ' + ly + ' L' + x2 + ' ' + ly + '" fill="none"/>' +
          '<circle cx="' + ax + '" cy="' + ay + '" r="2.6"/>' +
          '<text x="' + tx + '" y="' + (ly + 4) + '" text-anchor="' + (side === 'l' ? 'end' : 'start') + '">' + esc(L(key)) + '</text></g>';
      };
      s += '<g class="mf-labels">' +
        lab('hard', 150, 44, 'r', 28) +
        (v.soft ? lab('soft', 106, 76, 'l', 60) : '') +
        (v.uvula ? lab(v.uvula === 2 ? 'uvula' : 'uvulaBase', 120, v.uvula === 2 ? 100 : 86, 'r', 78) : '') +
        (v.pillars ? lab('pillars', 90, 110, 'l', 112) : '') +
        (v.fauces ? lab('fauces', 137, 100, 'r', 112) : '') +
        lab('tongue', 150, Math.min(148, P + 22), 'r', 158) +
        '</g>';
    }
    return s + '</svg>';
  }

  const tick = on => on ? '<span class="mf-y" aria-label="' + esc(T('airway.mallampati.edu.seen')) + '">✓</span>' : '<span class="mf-n" aria-label="' + esc(T('airway.mallampati.edu.notSeen')) + '">–</span>';
  const cell = (cls, st) => {
    const val = VISIBLE[cls][st];
    if (st === 'uvula' && val === 1) return '<span class="mf-p">' + esc(T('airway.mallampati.edu.baseOnly')) + '</span>';
    return tick(!!val);
  };

  /** Seçili sınıfın büyük, etiketli çizimi (sonuç kartına). */
  function resultFigure(cls) {
    return '<figure class="mf-big">' + figure(cls) +
      '<figcaption><b>' + esc(T('airway.mallampati.option.' + cls)) + '</b> · ' + esc(T('airway.mallampati.optionDetail.' + cls)) + '</figcaption></figure>';
  }

  /** Eğitim kartları: muayene tekniği, yapı tablosu, tanısal değer ve sınırlılıklar. */
  function eduCards(card, sectionHeader, tint) {
    const step = i => '<li><span class="mf-num">' + i + '</span><span>' + rich(T('airway.mallampati.edu.step' + i)) + '</span></li>';
    const technique = card(sectionHeader({ title: T('airway.mallampati.edu.techTitle'), subtitle: T('airway.mallampati.edu.techSub'), icon: 'stethoscope', tint }) +
      '<ol class="mf-steps">' + [1, 2, 3, 4].map(step).join('') + '</ol>' +
      '<p class="mf-p2">' + rich(T('airway.mallampati.edu.history')) + '</p>');
    const table = card(sectionHeader({ title: T('airway.mallampati.edu.tableTitle'), subtitle: T('airway.mallampati.edu.tableSub'), icon: 'table', tint }) +
      '<div class="mf-gallery">' + CLASSES.map(c => '<figure>' + figure(c, { labels: false }) + '<figcaption>' + esc(T('airway.mallampati.option.' + c)) + '</figcaption></figure>').join('') + '</div>' +
      '<div class="mf-tw"><table class="mf-t"><thead><tr><th scope="col">' + esc(T('airway.mallampati.edu.structure')) + '</th>' +
      CLASSES.map(c => '<th scope="col">' + esc(T('airway.mallampati.option.' + c)) + '</th>').join('') + '</tr></thead><tbody>' +
      STRUCTS.map(st => '<tr><th scope="row">' + esc(T('airway.mallampati.fig.' + st)) + '</th>' + CLASSES.map(c => '<td>' + cell(c, st) + '</td>').join('') + '</tr>').join('') +
      '</tbody></table></div><p class="mf-note">' + esc(T('airway.mallampati.edu.tableNote')) + '</p>');
    const evidence = card(sectionHeader({ title: T('airway.mallampati.edu.evTitle'), subtitle: T('airway.mallampati.edu.evSub'), icon: 'scale', tint }) +
      '<div class="mf-ev">' + [1, 2, 3, 4].map(i => '<p>' + rich(T('airway.mallampati.edu.ev' + i)) + '</p>').join('') + '</div>');
    return technique + table + evidence;
  }

  AA.MallampatiEdu = { figure, resultFigure, eduCards, thumb: cls => figure(cls, { labels: false }) };
})();
