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

/* Anestezi Asistanı — Cormack–Lehane dereceleri için özgün şematik laringoskopi çizimleri ve eğitim kartları.
 * Çizimler bu proje için sıfırdan hazırlanmış SVG'lerdir (dış kaynaktan kopya değildir).
 * Görüntü, hastanın başucundan direkt laringoskopiyle bakılmış gibidir: üst taraf anterior (bleyd, dil kökü,
 * epiglot), alt taraf posterior (aritenoidler, arka farenks duvarı). Oranlar öğretici amaçla sadeleştirilmiştir.
 * Hesaplama mantığına dokunmaz: yalnızca görsel ve metin üretir. */
(function () {
  'use strict';
  const AA = window.AA;
  const T = (k, p) => AA.T(k, p);
  const esc = s => AA.UI.esc(s);
  const rich = s => AA.UI.rich(s);

  // Epiglot serbest kenarının y konumu (dil kökü + epiglot bu çizgiye kadar iner, arkasındakileri örter).
  // Derece 4'te epiglot da görülmez: yalnızca dil kökü / yumuşak doku.
  const EDGE = { g1: 58, g2a: 96, g2b: 124, g3: 156, g4: 190 };
  // Derecelere göre görülen yapılar (Cormack & Lehane 1984; Yentis & Lee 1998).
  // cords: 2 = tamamı, 1 = arka bölümü, 3 = en fazla arka uç, 0 = görülmez.
  const VISIBLE = {
    g1: { epiglottis: 1, antComm: 1, cords: 2, arytenoids: 1 },
    g2a: { epiglottis: 1, antComm: 0, cords: 1, arytenoids: 1 },
    g2b: { epiglottis: 1, antComm: 0, cords: 3, arytenoids: 1 },
    g3: { epiglottis: 1, antComm: 0, cords: 0, arytenoids: 0 },
    g4: { epiglottis: 0, antComm: 0, cords: 0, arytenoids: 0 }
  };
  const STRUCTS = ['epiglottis', 'antComm', 'cords', 'arytenoids'];
  const GRADES = ['g1', 'g2a', 'g2b', 'g3', 'g4'];
  let uid = 0;

  /** Laringoskopik görüntünün şematik çizimi. g: 'g1'..'g4'; labels: etiketler gösterilsin mi. */
  function figure(g, { labels = true } = {}) {
    const n = ++uid, E = EDGE[g], v = VISIBLE[g];
    const clip = 'cl-v-' + n, gclip = 'cl-g-' + n, grad = 'cl-b-' + n;
    const vb = labels ? '-150 4 540 182' : '38 14 164 162';
    const L = k => T('airway.cormack.fig.' + k);
    const title = T('airway.cormack.option.' + g);
    const desc = T('airway.cormack.fig.alt.' + g);
    const aperture = 'M120 66 L104 128 Q120 134 136 128 Z';
    let s = '<svg class="mf-svg" viewBox="' + vb + '" role="img" aria-labelledby="cl-t' + n + ' cl-d' + n + '" xmlns="http://www.w3.org/2000/svg">' +
      '<title id="cl-t' + n + '">' + esc(title) + '</title><desc id="cl-d' + n + '">' + esc(desc) + '</desc>' +
      '<defs><clipPath id="' + clip + '"><circle cx="120" cy="95" r="72"/></clipPath>' +
      '<clipPath id="' + gclip + '"><path d="' + aperture + '"/></clipPath>' +
      '<linearGradient id="' + grad + '" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#DDE2E8"/><stop offset="1" stop-color="#9EA7B2"/></linearGradient></defs>' +
      // laringoskop görüş alanı çerçevesi
      '<circle cx="120" cy="95" r="79" fill="#23262C"/>' +
      '<g clip-path="url(#' + clip + ')">' +
        '<rect x="40" y="16" width="160" height="160" fill="#3B0E19"/>' +
        // arka farenks duvarı ve özofagus girişi
        '<ellipse cx="120" cy="172" rx="92" ry="34" fill="#7A2838"/>' +
        '<ellipse cx="120" cy="160" rx="16" ry="4" fill="#2A0A12"/>' +
        // ariepiglottik plikalar ve vestibül
        '<path d="M76 58 Q70 110 96 146 Q120 160 144 146 Q170 110 164 58 Z" fill="#D9727C"/>' +
        '<path d="M86 62 Q82 108 102 138 Q120 148 138 138 Q158 108 154 62 Z" fill="#B8505C"/>' +
        // vestibüler (yalancı) kordlar
        '<path d="M112 64 L96 128 M128 64 L144 128" stroke="#E08A92" stroke-width="9" stroke-linecap="round"/>' +
        // glottik açıklık ve trakea halkaları
        '<path d="' + aperture + '" fill="#1A060C"/>' +
        '<g clip-path="url(#' + gclip + ')" fill="none" stroke="#4E1C28" stroke-width="3">' +
          '<path d="M104 92 Q120 88 136 92"/><path d="M102 106 Q120 102 138 106"/><path d="M100 120 Q120 116 140 120"/></g>' +
        // gerçek vokal kordlar
        '<path d="M119 66 L103 127 M121 66 L137 127" stroke="#F6EFE9" stroke-width="5" stroke-linecap="round"/>' +
        // aritenoidler ve interaritenoid bölge
        '<path d="M106 139 Q120 146 134 139" fill="none" stroke="#C9606A" stroke-width="3"/>' +
        '<ellipse cx="101" cy="136" rx="10" ry="8" fill="#EFA3A8" stroke="#C9606A" stroke-width="1.5"/>' +
        '<ellipse cx="139" cy="136" rx="10" ry="8" fill="#EFA3A8" stroke="#C9606A" stroke-width="1.5"/>' +
        // dil kökü (anterior doku): epiglot kenarına kadar iner
        '<path d="M30 0 L210 0 L210 ' + (E - 14) + ' Q120 ' + (E - 2) + ' 30 ' + (E - 14) + ' Z" fill="#E07F86"/>' +
        '<path d="M120 30 L120 ' + Math.max(40, E - 34) + '" stroke="#C9606A" stroke-width="2" stroke-linecap="round" opacity=".5"/>' +
        // epiglot
        (v.epiglottis ? '<path d="M72 ' + (E - 30) + ' Q72 ' + (E - 6) + ' 96 ' + (E - 2) + ' Q120 ' + (E + 4) + ' 144 ' + (E - 2) + ' Q168 ' + (E - 6) + ' 168 ' + (E - 30) + ' Z" fill="#F0B0B2" stroke="#C9606A" stroke-width="1.5"/>' +
          '<path d="M80 ' + (E - 13) + ' Q120 ' + (E + 2) + ' 160 ' + (E - 13) + '" fill="none" stroke="#FAD6D4" stroke-width="2" stroke-linecap="round"/>' : '') +
        // laringoskop bleydi
        '<path d="M40 0 L200 0 L200 28 Q120 42 40 28 Z" fill="url(#' + grad + ')" stroke="#8A939E" stroke-width="1.2"/>' +
        '<path d="M64 30 Q120 38 176 30" fill="none" stroke="#F4F6F8" stroke-width="1.6" opacity=".8"/>' +
      '</g>';
    if (labels) {
      const lab = (key, ax, ay, side, ly) => {
        const x2 = side === 'l' ? 4 : 236, tx = side === 'l' ? 0 : 240;
        return '<g><path d="M' + ax + ' ' + ay + ' L' + (side === 'l' ? 24 : 216) + ' ' + ly + ' L' + x2 + ' ' + ly + '" fill="none"/>' +
          '<circle cx="' + ax + '" cy="' + ay + '" r="2.6"/>' +
          '<text x="' + tx + '" y="' + (ly + 4) + '" text-anchor="' + (side === 'l' ? 'end' : 'start') + '">' + esc(L(key)) + '</text></g>';
      };
      s += '<g class="mf-labels">' +
        lab('blade', 160, 24, 'r', 20) +
        (g === 'g4' ? lab('softTissue', 150, 110, 'r', 100) : g !== 'g1' ? lab('tongue', 156, E - 32, 'r', E - 30) : '') +
        (v.epiglottis ? lab('epiglottis', 92, E - 8, 'l', E - 12) : '') +
        (v.antComm ? lab('antComm', 120, 67, 'l', 70) : '') +
        (v.cords === 2 ? lab('glottis', 116, 108, 'l', 104) : '') +
        (v.cords === 2 ? lab('cords', 131, 104, 'r', 96) : v.cords === 1 ? lab('cordsPost', 134, 116, 'r', 112) : '') +
        (v.arytenoids ? lab('arytenoids', 141, 138, 'r', 140) : '') +
        (g !== 'g4' ? lab('wall', 160, 162, 'r', 164) : '') +
        '</g>';
    }
    return s + '</svg>';
  }

  const tick = on => on ? '<span class="mf-y" aria-label="' + esc(T('airway.cormack.edu.seen')) + '">✓</span>' : '<span class="mf-n" aria-label="' + esc(T('airway.cormack.edu.notSeen')) + '">–</span>';
  const cell = (g, st) => {
    const val = VISIBLE[g][st];
    if (st === 'cords' && val === 1) return '<span class="mf-p">' + esc(T('airway.cormack.edu.partPost')) + '</span>';
    if (st === 'cords' && val === 3) return '<span class="mf-p">' + esc(T('airway.cormack.edu.tipOnly')) + '</span>';
    return tick(!!val);
  };

  /** Seçili derecenin büyük, etiketli çizimi (sonuç kartına). */
  function resultFigure(g) {
    return '<figure class="mf-big">' + figure(g) +
      '<figcaption><b>' + esc(T('airway.cormack.option.' + g)) + '</b> · ' + esc(T('airway.cormack.optionDetail.' + g)) + '</figcaption></figure>';
  }

  /** Eğitim kartları: derecelendirme tekniği, yapı tablosu, klinik anlam ve sınırlılıklar. */
  function eduCards(card, sectionHeader, tint) {
    const step = i => '<li><span class="mf-num">' + i + '</span><span>' + rich(T('airway.cormack.edu.step' + i)) + '</span></li>';
    const technique = card(sectionHeader({ title: T('airway.cormack.edu.techTitle'), subtitle: T('airway.cormack.edu.techSub'), icon: 'stethoscope', tint }) +
      '<ol class="mf-steps">' + [1, 2, 3, 4, 5].map(step).join('') + '</ol>' +
      '<p class="mf-p2">' + rich(T('airway.cormack.edu.history')) + '</p>');
    const table = card(sectionHeader({ title: T('airway.cormack.edu.tableTitle'), subtitle: T('airway.cormack.edu.tableSub'), icon: 'table', tint }) +
      '<div class="mf-gallery g5">' + GRADES.map(g => '<figure>' + figure(g, { labels: false }) + '<figcaption>' + esc(T('airway.cormack.option.' + g)) + '</figcaption></figure>').join('') + '</div>' +
      '<div class="mf-tw"><table class="mf-t"><thead><tr><th scope="col">' + esc(T('airway.cormack.edu.structure')) + '</th>' +
      GRADES.map(g => '<th scope="col">' + esc(T('airway.cormack.option.' + g)) + '</th>').join('') + '</tr></thead><tbody>' +
      STRUCTS.map(st => '<tr><th scope="row">' + esc(T('airway.cormack.fig.' + st)) + '</th>' + GRADES.map(g => '<td>' + cell(g, st) + '</td>').join('') + '</tr>').join('') +
      '</tbody></table></div><p class="mf-note">' + esc(T('airway.cormack.edu.tableNote')) + '</p>');
    const evidence = card(sectionHeader({ title: T('airway.cormack.edu.evTitle'), subtitle: T('airway.cormack.edu.evSub'), icon: 'scale', tint }) +
      '<div class="mf-ev">' + [1, 2, 3, 4].map(i => '<p>' + rich(T('airway.cormack.edu.ev' + i)) + '</p>').join('') + '</div>');
    return technique + table + evidence;
  }

  AA.CormackEdu = { figure, resultFigure, eduCards, thumb: g => figure(g, { labels: false }) };
})();
