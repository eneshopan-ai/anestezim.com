/*
 * Antitrombotik ilaç alan hastada blok zamanlaması: arayüz.
 * Karar mantığı assets/js/antikoagulan.js içindedir (eneshopan-ai/claude-i-in rejyonel motorunun karşılığı).
 * Hasta verisi yalnızca bu sayfanın belleğinde tutulur: kaydedilmez, gönderilmez.
 */
(function () {
  var A = window.Antikoagulan;
  var root = document.getElementById('bz');
  if (!A || !root) return;

  var $ = function (s, el) { return (el || document).querySelector(s); };
  var esc = function (s) { return String(s).replace(/[&<>"]/g, function (c) { return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]; }); };
  var num = function (v) { var x = parseFloat(String(v).replace(',', '.').trim()); return isFinite(x) ? x : null; };

  // Kullanıcı değiştirmedikçe kullanılan yaş ve kilo.
  var VARSAYILAN_YAS = '45', VARSAYILAN_KILO = '75';
  var NORMAL_KLERENS_NOTU = 'Kreatinin girilmedi; kreatinin klerensi normal kabul edildi (böbrek ayarlaması yapılmadı).';

  var st = {
    girisim: 'spinal',
    yas: VARSAYILAN_YAS, kilo: VARSAYILAN_KILO, kre: '', cins: null, inr: 'bilinmiyor', trom: 'bilinmiyor',
    ilaclar: [], sayac: 0,
    form: null
  };

  function yeniForm() {
    return { sinif: 'DOAK', ilac: 'apiksaban', doz: '', siklik: 'gunde2', yol: 'subkutan', profilaksi: false, sonDoz: new Date(), hizli: 0 };
  }
  st.form = yeniForm();

  // ---------------------------------------------------------------- Biçimleme
  function tarihSaat(d) {
    return d.toLocaleString('tr-TR', { day: 'numeric', month: 'long', weekday: 'long', hour: '2-digit', minute: '2-digit' });
  }
  function kisaTarih(d) { return d.toLocaleString('tr-TR', { day: 'numeric', month: 'short', hour: '2-digit', minute: '2-digit' }); }
  function kalanSure(ms) {
    var dk = Math.max(0, Math.ceil(ms / 60000));
    var gun = Math.floor(dk / 1440), saat = Math.floor((dk % 1440) / 60), m = dk % 60, p = [];
    if (gun > 0) p.push(gun + ' gün');
    if (saat > 0) p.push(saat + ' sa');
    if (m > 0 || !p.length) p.push(m + ' dk');
    return p.join(' ');
  }
  function gecen(d, simdi) { var f = simdi - d; return f < 60000 ? 'şimdi' : kalanSure(f) + ' önce'; }
  function aralik(saat) { return (saat > 72 && saat % 24 === 0) ? (saat / 24) + ' gün' : Math.trunc(saat) + ' saat'; }
  function yerelInput(d) {
    var p = function (n) { return String(n).padStart(2, '0'); };
    return d.getFullYear() + '-' + p(d.getMonth() + 1) + '-' + p(d.getDate()) + 'T' + p(d.getHours()) + ':' + p(d.getMinutes());
  }

  // ---------------------------------------------------------------- Hesap
  function kilo() { return num(st.kilo); }
  function klerens() { return A.cockcroftGault(num(st.yas), kilo(), num(st.kre), st.cins); }
  function ucDurum(v) { return v === 'normal' ? true : (v === 'anormal' ? false : null); }

  function siniflama(g) {
    if (!A.ILAC[g.ilac].doz || !(g.tekDoz > 0)) return null;
    return A.siniflandir({ ilac: g.ilac, tekDoz: g.tekDoz, siklik: g.siklik, yol: g.yol, kilo: kilo(), profilaksi: g.profilaksi });
  }
  function kayit(g) {
    var s = siniflama(g);
    var yol = g.ilac === 'fraksiyoneHeparin' ? (g.siklik === 'infuzyon' ? 'intravenoz' : (g.yol || 'subkutan')) : null;
    return { ilac: g.ilac, doz: s ? s.duzey : null, yol: yol, sonDoz: g.sonDoz };
  }
  function kreatininGirildi() { return st.kre.trim() !== ''; }
  // Kreatinin boşsa klerens normal kabul edilir: motora CrCl eşiklerinin (<30, <50) hiçbirine girmeyen
  // bir değer verilir; ekranda sayı gösterilmez. Kreatinin girildiyse Cockcroft-Gault sonucu aynen kullanılır.
  function hasta() {
    return { kreatininKlerensi: kreatininGirildi() ? klerens() : Infinity, inrNormal: ucDurum(st.inr), trombositNormal: ucDurum(st.trom) };
  }
  function karar(simdi) {
    if (!st.ilaclar.length) return null;
    var kayitlar = st.ilaclar.map(kayit), h = hasta();
    var k = A.degerlendir(kayitlar, h, st.girisim, simdi);
    if (!kreatininGirildi()) {
      // Klerense bağlı kural kullanan ilaçlara kısa bilgi notu eklenir.
      var bos = A.degerlendir(kayitlar, { kreatininKlerensi: null, inrNormal: h.inrNormal, trombositNormal: h.trombositNormal }, st.girisim, simdi);
      k.ilacKararlari.forEach(function (ik, i) {
        var bagli = bos.ilacKararlari[i].uyarilar.some(function (u) { return u.indexOf('Kreatinin klerensi girilmedi') === 0; });
        if (bagli) ik.uyarilar = ik.uyarilar.concat([NORMAL_KLERENS_NOTU]);
      });
    }
    return k;
  }
  function dozMetni(g) {
    if (!A.ILAC[g.ilac].doz || !(g.tekDoz > 0)) return null;
    var b = g.ilac === 'dmah' ? 'mg' : (A.dozBirimi(g.ilac) === 'IU' ? 'IU' : 'mg'), s = A.sayi(g.tekDoz);
    switch (g.siklik) {
      case 'infuzyon': return s + ' ' + b + '/sa infüzyon';
      case 'gunde2': return s + ' ' + b + ' × 2';
      case 'gunde3': return s + ' ' + b + ' × 3';
      default: return s + ' ' + b + ' günde 1';
    }
  }

  // ---------------------------------------------------------------- Sonuç
  var ACIKLAMA = { evet: 'Girişim şu an yapılabilir.', hayir: 'Girişim şu an yapılamaz.', laboratuvarGerekli: 'Laboratuvar hedefi sağlanmalı.', onerilmez: 'Kılavuz bu girişimi önermez.' };

  // Laboratuvar hedefleri: yalnızca rejyonel/docs/kural-tablosu.md Bölüm 2'deki (ESAIC/ESRA 2022, Tablo 3, R1–R19) değerlerden.
  // Yalnızca açıklama metnidir; karar motoru bu tabloyu kullanmaz. Tabloda sayı yoksa "tanımlı değil" yazılır, uydurulmaz.
  var KAYNAK_LAB = 'ESAIC/ESRA 2022, Tablo 3';
  var LAB_VKA = { test: 'INR', hedef: 'INR normal (ör. 1,1); seçilmiş hastada <1,5 kabul edilebilir', ok: 'INR normal aralıkta ise girişim yapılabilir.', yok: 'INR hedefin üzerindeyse girişim yapılmaz; INR normale dönene dek beklenir.', kaynak: KAYNAK_LAB + ', R1 (kanıt 1C/2C)' };
  var LAB_DOAK = { test: 'DXA düzeyi (alternatif: anti-Xa)', hedef: '<30 ng/mL (alternatif: anti-Xa ≤0,1 IU/mL)', kosul: 'Yüksek doz ve CrCl <30 mL/dk.', ok: 'Düzey <30 ng/mL ise girişim yapılabilir.', yok: 'Düzey 30 ng/mL ve üzerindeyse (hedef sağlanmadıysa) girişim yapılmaz.', kaynak: KAYNAK_LAB + ', R4 (kanıt 1C/2C)' };
  var LAB = {
    varfarin: LAB_VKA, asenokumarol: LAB_VKA, fenprokumon: LAB_VKA, fluindion: LAB_VKA,
    rivaroksaban: LAB_DOAK, apiksaban: LAB_DOAK, edoksaban: LAB_DOAK,
    dabigatran: { test: 'DTI düzeyi (alternatif: trombin zamanı)', hedef: '<30 ng/mL (alternatif: trombin zamanı normal; değer kural tablosunda tanımlı değil)', kosul: 'Yüksek doz ve CrCl <50 mL/dk.', ok: 'Düzey <30 ng/mL ise girişim yapılabilir.', yok: 'Düzey 30 ng/mL ve üzerindeyse (hedef sağlanmadıysa) girişim yapılmaz.', kaynak: KAYNAK_LAB + ', R4 (kanıt 1C/2C)' },
    fraksiyoneHeparin: { test: 'aPTT, anti-Xa ya da ACT', hedef: 'Normal aralık (sayısal eşik kural tablosunda tanımlı değil; yerel laboratuvarın normal aralığı)', kosul: 'Yüksek doz.', ok: 'Seçilen test normal aralıktaysa girişim yapılabilir.', yok: 'Test normal aralığın dışındaysa girişim yapılmaz.', kaynak: KAYNAK_LAB + ', R10 (kanıt 2C)' },
    fondaparinuks: { test: 'Kalibre anti-Xa', hedef: '≤0,1 IU/mL', kosul: 'Yüksek doz: kılavuz önermez; kaçınılamıyorsa.', ok: 'Anti-Xa ≤0,1 IU/mL ise (kaçınılamıyorsa) girişim yapılabilir.', yok: 'Anti-Xa 0,1 IU/mL üzerindeyse girişim yapılmaz.', kaynak: KAYNAK_LAB + ', R13 (kanıt 1C/2C)' },
    dmah: { test: 'Anti-Xa', hedef: '≤0,1 IU/mL', kosul: 'Yüksek doz (24 sa; CrCl <30 ise 48 sa) ya da laboratuvar hedefi.', ok: 'Anti-Xa ≤0,1 IU/mL ise girişim yapılabilir.', yok: 'Anti-Xa 0,1 IU/mL üzerindeyse girişim yapılmaz.', kaynak: KAYNAK_LAB + ', R7 (kanıt 1C)' },
    aspirin: { test: 'Trombosit fonksiyon testi (gerekirse)', hedef: 'Hedef değer kural tablosunda tanımlı değil', ok: null, yok: null, kaynak: KAYNAK_LAB + ', R16 (kanıt 1C/2C)' },
    klopidogrel: { test: 'Laboratuvar hedefi (gerekirse)', hedef: 'Test ve hedef değer kural tablosunda tanımlı değil', ok: null, yok: null, kaynak: KAYNAK_LAB + ', R17 (kanıt 1C/2C)' },
    prasugrel: { test: 'Laboratuvar hedefi (gerekirse)', hedef: 'Test ve hedef değer kural tablosunda tanımlı değil', ok: null, yok: null, kaynak: KAYNAK_LAB + ', R17 (kanıt 1C/2C)' },
    tikagrelor: { test: 'Laboratuvar hedefi (gerekirse)', hedef: 'Test ve hedef değer kural tablosunda tanımlı değil', ok: null, yok: null, kaynak: KAYNAK_LAB + ', R17 (kanıt 1C/2C)' }
  };
  function labHTML(g) {
    var l = LAB[g.ilac]; if (!l) return '';
    return '<div class="bz-lab"><h4>Laboratuvar hedefi</h4><dl><dt>Test</dt><dd>' + esc(l.test) + '</dd><dt>Hedef</dt><dd><b>' + esc(l.hedef) + '</b></dd>' +
      (l.kosul ? '<dt>Ne zaman</dt><dd>' + esc(l.kosul) + '</dd>' : '') +
      (l.ok ? '<dt class="ok">Yapılabilir</dt><dd>' + esc(l.ok) + '</dd>' : '') + (l.yok ? '<dt class="yok">Yapılamaz</dt><dd>' + esc(l.yok) + '</dd>' : '') +
      '</dl><small>' + esc(l.kaynak) + '</small></div>';
  }
  function labOzet(k) {
    var seen = {}, h = '';
    k.ilacKararlari.forEach(function (x) {
      if (x.durum !== 'laboratuvarGerekli' && x.durum !== 'onerilmez') return;
      var l = LAB[x.kayit.ilac]; if (!l || seen[x.kayit.ilac]) return; seen[x.kayit.ilac] = 1;
      h += '<li><b>' + esc(A.ILAC[x.kayit.ilac].ad) + ':</b> ' + esc(l.test) + ' → ' + esc(l.hedef) + '</li>';
    });
    return h ? '<ul class="bz-labozet">' + h + '</ul>' : '';
  }

  function ilerleme(k, simdi) {
    if (k.durum === 'evet') return 1;
    if (k.durum === 'onerilmez') return 0;
    if (!k.enErken) return 0;
    var b = k.ilacKararlari.filter(function (x) { return x.enErken && x.enErken.getTime() === k.enErken.getTime(); })[0];
    if (!b) return 0;
    var top = k.enErken - b.kayit.sonDoz;
    if (top <= 0) return 1;
    return Math.min(1, Math.max(0, (simdi - b.kayit.sonDoz) / top));
  }

  function heroHTML(k, simdi) {
    if (!k) {
      return '<div class="bz-hero bos"><h2>Blok yapılabilir mi?</h2><p>Hastanın kullandığı antikoagülan ya da antiagregan ilacı, dozunu ve son doz saatini girin. Yanıt anında burada görünür.</p>' +
        '<button type="button" class="btn btn-light" data-ilac-ekle>İlaç ekle</button></div>';
    }
    var alt = '';
    if (k.durum !== 'evet' && k.enErken) {
      alt = '<div class="bz-alt"><div class="bz-alt-ust"><span>' + (k.durum === 'hayir' ? 'En erken' : 'Tahmini en erken') + '</span>' +
        (k.enErken > simdi ? '<span>' + esc(kalanSure(k.enErken - simdi)) + ' sonra</span>' : '') + '</div>' +
        '<strong>' + esc(tarihSaat(k.enErken)) + '</strong>' +
        (k.muhafazakarEnErken ? '<small>Muhafazakâr: ' + esc(tarihSaat(k.muhafazakarEnErken)) + '</small>' : '') + '</div>';
    }
    var p = Math.round(ilerleme(k, simdi) * 100);
    return '<div class="bz-hero ' + k.durum + '" role="status" aria-live="polite">' +
      '<span class="bz-gir">' + esc(A.GIRISIM[k.girisim].kisa) + '</span>' +
      '<h2>' + A.DURUM_BASLIK[k.durum] + '</h2><p>' + ACIKLAMA[k.durum] + '</p>' + ((k.durum === 'laboratuvarGerekli' || k.durum === 'onerilmez') ? labOzet(k) : '') +
      '<div class="bz-bar" aria-hidden="true"><i style="width:' + p + '%"></i></div>' + alt + '</div>';
  }

  function ilacKartiHTML(g, kk, simdi) {
    var s = siniflama(g), i = A.ILAC[g.ilac];
    var dm = dozMetni(g);
    var durum = kk ? '<span class="bz-etiket ' + kk.durum + '">' + (kk.durum === 'laboratuvarGerekli' ? 'LAB' : A.DURUM_BASLIK[kk.durum]) + '</span>' : '';
    var pr = '';
    if (kk && kk.enErken && kk.aralikSaat != null) {
      var top = kk.enErken - g.sonDoz, o = top > 0 ? Math.min(1, Math.max(0, (simdi - g.sonDoz) / top)) : null;
      if (o != null) {
        pr = '<div class="bz-kbar"><div class="bz-bar ' + kk.durum + '" aria-hidden="true"><i style="width:' + Math.round(o * 100) + '%"></i></div>' +
          '<div class="bz-krow"><span>Gereken aralık ' + aralik(kk.aralikSaat) + '</span><span>' + (kk.durum === 'evet' ? 'Tamamlandı' : esc(kisaTarih(kk.enErken))) + '</span></div></div>';
      }
    }
    var det = '';
    if (kk && (kk.durum === 'laboratuvarGerekli' || kk.durum === 'onerilmez')) det += labHTML(g);
    if (kk) {
      det += '<details class="bz-det"><summary>Gerekçe ve kaynak</summary><div class="bz-detay"><p>' + esc(kk.gerekce) + '</p>';
      if (s) {
        det += '<p class="bz-s">' + esc(s.aciklama) + '</p>';
        s.uyarilar.forEach(function (u) { det += '<p class="bz-w">' + esc(u) + '</p>'; });
      }
      kk.kosullar.forEach(function (c) { det += '<p class="bz-c">' + esc(c) + '</p>'; });
      kk.uyarilar.forEach(function (u) { det += '<p class="bz-w">' + esc(u) + '</p>'; });
      if (kk.sonrakiDoz) det += '<p class="bz-s">Sonraki doz: ' + esc(kk.sonrakiDoz) + '</p>';
      det += '<p class="bz-k">ESAIC/ESRA 2022 · ' + esc(kk.kaynak.yer) + (kk.kaynak.kanitDuzeyi ? ' · Kanıt ' + esc(kk.kaynak.kanitDuzeyi) : '') + '</p></div></details>';
    }
    return '<article class="bz-ilac s-' + i.sinif.toLowerCase() + '"><div class="bz-ilac-b"><div><h3>' + esc(i.ad) + '</h3><p>' + esc(i.sinif) + (dm ? ' · ' + esc(dm) : '') + '</p></div>' + durum +
      '<button type="button" class="bz-sil" data-sil="' + g.id + '" aria-label="' + esc(i.ad) + ' kaydını kaldır">Kaldır</button></div>' +
      '<div class="bz-meta">' + (s ? '<span class="bz-pill">' + (s.duzey === 'dusuk' ? 'Düşük doz' : 'Yüksek doz') + '</span>' : '') +
      '<span>Son doz ' + esc(kisaTarih(g.sonDoz)) + ' · ' + esc(gecen(g.sonDoz, simdi)) + '</span></div>' + pr + det + '</article>';
  }

  function renderSonuc() {
    var simdi = new Date(), k = karar(simdi);
    $('#bz-hero').innerHTML = heroHTML(k, simdi);
    var acik = {};
    [].forEach.call(root.querySelectorAll('#bz-liste details'), function (d, ix) { acik[ix] = d.open; });
    var html = st.ilaclar.length ? '' : '<p class="bz-bos">Henüz ilaç eklenmedi. “İlaç ekle” ile hastanın kullandığı ilaçları ekleyin.</p>';
    var say = $('#bz-say'); if (say) say.textContent = st.ilaclar.length ? String(st.ilaclar.length) : '';
    var sf = $('#bz-sifirla-ust'); if (sf) sf.hidden = !st.ilaclar.length;
    st.ilaclar.forEach(function (g, ix) { html += ilacKartiHTML(g, k ? k.ilacKararlari[ix] : null, simdi); });
    if (k && k.kombinasyonKaynagi) html += '<p class="bz-not">Birden çok ilaçta en uzun aralık geçerlidir (' + esc(k.kombinasyonKaynagi.yer) + ', kanıt ' + esc(k.kombinasyonKaynagi.kanitDuzeyi) + ').</p>';
    $('#bz-liste').innerHTML = html;
    [].forEach.call(root.querySelectorAll('#bz-liste details'), function (d, ix) { if (acik[ix]) d.open = true; });
    $('#bz-girisim-not').textContent = A.GIRISIM[st.girisim].yuksek
      ? 'Nöroaksiyel ve derin bloklar aynı kurala tabidir (ESAIC/ESRA 2022, Tablo 2–3).'
      : 'Yüzeyel bloklarda ilacın kesilmesi zorunlu değildir (Tablo 4).';
  }

  function renderKlerens() {
    var el = $('#bz-klerens'), c = klerens(), eksik = [];
    if (kreatininGirildi() && c == null) {
      if (num(st.yas) == null) eksik.push('yaş');
      if (kilo() == null) eksik.push('kilo');
      if (!st.cins) eksik.push('cinsiyet');
    }
    el.className = 'bz-klerens' + (c != null ? (c < 30 ? ' kotu' : (c < 50 ? ' orta' : ' iyi')) : '');
    el.innerHTML = '<small>Kreatinin klerensi (Cockcroft-Gault)</small>' + (c != null ? '<b>' + Math.round(c) + ' mL/dk</b>'
      : (eksik.length ? '<span class="w">Hesap için ' + eksik.join(', ') + ' girin</span>'
        : (kreatininGirildi() ? '<span class="w">Hesaplanamadı: değerleri kontrol edin (kreatinin 0,1–20 mg/dL, yaş 18–120, kilo 20–350 kg); motor güvenli (uzun) aralığı seçer</span>'
          : '<span>Kreatinin girilmedi: klerens normal kabul edildi</span>')));
  }

  // ---------------------------------------------------------------- Form
  function renderGirisim() {
    var h = '';
    Object.keys(A.GIRISIM).forEach(function (k) {
      var g = A.GIRISIM[k];
      h += '<button type="button" class="bz-gk" data-girisim="' + k + '" aria-pressed="' + (st.girisim === k) + '"><b>' + esc(g.kisa) + '</b><span>' + (g.yuksek ? 'Yüksek kanama riski' : 'Düşük kanama riski') + '</span></button>';
    });
    $('#bz-girisim').innerHTML = h;
  }

  function seg(ad, secenekler, secili, attr) {
    return '<div class="seg bz-seg" role="group" aria-label="' + esc(ad) + '">' + secenekler.map(function (s) {
      return '<button type="button" ' + attr + '="' + s[0] + '" aria-pressed="' + (secili === s[0]) + '">' + esc(s[1]) + '</button>';
    }).join('') + '</div>';
  }
  function renderUc() {
    var ucs = [['bilinmiyor', 'Bilinmiyor'], ['normal', 'Normal'], ['anormal', 'Anormal']];
    $('#bz-inr').innerHTML = seg('INR', ucs, st.inr, 'data-inr');
    $('#bz-trom').innerHTML = seg('Trombosit', ucs, st.trom, 'data-trom');
    $('#bz-cins').innerHTML = seg('Cinsiyet', [['erkek', 'Erkek'], ['kadin', 'Kadın']], st.cins, 'data-cins');
  }

  function renderEkle() {
    var f = st.form, ilac = A.ILAC[f.ilac], h = '';
    var adim = function (n, baslik, ic) { return '<section class="bz-adim"><h4><span class="bz-no">' + n + '</span>' + baslik + '</h4>' + ic + '</section>'; };
    var sin = A.SINIFLAR.filter(function (s) { return s.ad === f.sinif; })[0];
    h += adim(1, 'İlaç sınıfı', '<div class="bz-siniflar" role="group" aria-label="İlaç sınıfı">' + A.SINIFLAR.map(function (s) {
      return '<button type="button" class="bz-sk s-' + s.ad.toLowerCase() + '" data-sinif="' + s.ad + '" aria-pressed="' + (f.sinif === s.ad) + '">' + s.ad + '</button>';
    }).join('') + '</div>');
    h += adim(2, esc(sin.ad) + ' ilaçları', '<div class="bz-ilaclar" role="group" aria-label="' + esc(sin.ad) + ' ilaçları">' + sin.ilaclar.map(function (k) {
      return '<button type="button" class="bz-ik" data-ilac="' + k + '" aria-pressed="' + (f.ilac === k) + '"><i aria-hidden="true"></i>' + esc(A.ILAC[k].ad) + '</button>';
    }).join('') + '</div>');
    var dz = '';

    if (ilac.doz) {
      var onr = A.onerilenDozlar(f.ilac), birim = f.ilac === 'dmah' ? 'mg enoksaparin' : (f.ilac === 'fraksiyoneHeparin' ? (f.siklik === 'infuzyon' ? 'IU/saat' : 'IU') : 'mg');
      var tek = num(f.doz);
      if (onr.length) {
        dz += '<p class="bz-et">Sık kullanılan dozlar</p><div class="bz-chips" role="group" aria-label="Önerilen dozlar">' + onr.map(function (o, ix) {
          var b = f.ilac === 'fraksiyoneHeparin' ? (o.siklik === 'infuzyon' ? ' IU/sa' : ' IU') : ' mg';
          var t = A.sayi(o.mg) + b + (o.siklik === 'gunde2' ? ' × 2' : (o.siklik === 'gunde3' ? ' × 3' : ''));
          return '<button type="button" class="bz-chip" data-oneri="' + ix + '" aria-pressed="' + (tek === o.mg && f.siklik === o.siklik) + '">' + esc(t) + '</button>';
        }).join('') + '</div>';
      }
      dz += '<div class="field"><label for="bz-doz">Tek doz (' + birim + ')</label><input id="bz-doz" inputmode="decimal" autocomplete="off" value="' + esc(f.doz) + '" placeholder="örn. 5"></div>';
      var sk = A.sikliklar(f.ilac);
      if (sk.length > 1) dz += '<p class="bz-et">Sıklık</p>' + seg('Sıklık', sk.map(function (k) { return [k, A.SIKLIK[k].ad]; }), f.siklik, 'data-siklik');
      if (f.ilac === 'fraksiyoneHeparin' && f.siklik !== 'infuzyon') dz += '<p class="bz-et">Uygulama yolu</p>' + seg('Uygulama yolu', [['subkutan', 'Subkutan'], ['intravenoz', 'İntravenöz bolus']], f.yol, 'data-yol');
      if ((f.ilac === 'dmah' || f.ilac === 'fraksiyoneHeparin') && kilo() == null) {
        dz += '<p class="bz-w">Kilo girilmedi. Kg başına eşik için hasta kartına kiloyu girin; girilmezse güvenli taraf seçilir.</p>';
      }
      var s = tek > 0 ? A.siniflandir({ ilac: f.ilac, tekDoz: tek, siklik: f.siklik, yol: f.yol, kilo: kilo(), profilaksi: f.profilaksi }) : null;
      if (s) {
        dz += '<div class="bz-sinif"><b class="' + s.duzey + '">' + (s.duzey === 'dusuk' ? 'Düşük doz' : 'Yüksek doz') + '</b> <small>ESAIC/ESRA 2022</small><p>' + esc(s.aciklama) + '</p>' +
          s.uyarilar.map(function (u) { return '<p class="bz-w">' + esc(u) + '</p>'; }).join('') + '</div>';
        if (s.belirsiz) dz += '<label class="bz-tg"><input type="checkbox" data-profilaksi' + (f.profilaksi ? ' checked' : '') + '><span><b>Profilaksi amacıyla kullanılıyor</b><small>Bu doz kılavuzda hem tedavi hem profilaksi dozu olarak geçiyor.</small></span></label>';
      }
    } else {
      dz += '<p class="bz-not">' + (['klopidogrel', 'prasugrel', 'tikagrelor'].indexOf(f.ilac) > -1
        ? 'P2Y12 inhibitörlerinde bekleme süresi dozdan bağımsızdır (ESAIC/ESRA 2022, R17).'
        : "VKA'da ölçüt INR'dir; hasta kartında INR durumunu girin (R1).") + '</p>';
    }

    h += adim(3, 'Doz', dz);
    h += '<section class="bz-adim bz-son"><h4><span class="bz-no">4</span>Son doz zamanı</h4><div class="bz-chips">' + [0, 6, 12, 24, 48].map(function (s) {
      return '<button type="button" class="bz-chip" data-hizli="' + s + '" aria-pressed="' + (f.hizli === s) + '">' + (s === 0 ? 'Şimdi' : s + ' sa önce') + '</button>';
    }).join('') + '</div><div class="field"><label for="bz-tarih">Tarih ve saat</label><input id="bz-tarih" type="datetime-local" value="' + yerelInput(f.sonDoz) + '" max="' + yerelInput(new Date()) + '"></div>' +
      '<p class="bz-tsaat">' + esc(tarihSaat(f.sonDoz)) + '</p></section>';
    var ok = !ilac.doz || num(f.doz) > 0;
    h += '<div class="bz-eylem"><button type="button" class="btn btn-anes" data-ekle' + (ok ? '' : ' disabled') + '>İlacı listeye ekle</button></div>';
    $('#bz-ekle-icerik').innerHTML = h;
  }

  function ekle() {
    var f = st.form, ilac = A.ILAC[f.ilac];
    if (ilac.doz && !(num(f.doz) > 0)) return;
    st.ilaclar.push({ id: ++st.sayac, ilac: f.ilac, tekDoz: ilac.doz ? num(f.doz) : null, siklik: f.siklik, yol: f.ilac === 'fraksiyoneHeparin' ? f.yol : null, profilaksi: f.profilaksi, sonDoz: f.sonDoz });
    st.form = yeniForm();
    $('#bz-ekle').hidden = true;
    renderEkle(); renderSonuc();
    $('#bz-hero').scrollIntoView({ behavior: 'smooth', block: 'nearest' });
  }

  // ---------------------------------------------------------------- Olaylar
  root.addEventListener('click', function (e) {
    var b = e.target.closest('button, summary'); if (!b || !root.contains(b)) return;
    var f = st.form, d = b.dataset;
    if (d.girisim) { st.girisim = d.girisim; renderGirisim(); renderSonuc(); return; }
    if (d.inr) { st.inr = d.inr; renderUc(); renderSonuc(); return; }
    if (d.trom) { st.trom = d.trom; renderUc(); renderSonuc(); return; }
    if (d.cins) { st.cins = d.cins; renderUc(); renderKlerens(); renderSonuc(); return; }
    if (b.hasAttribute('data-ilac-ekle')) { $('#bz-ekle').hidden = false; $('#bz-ekle').scrollIntoView({ behavior: 'smooth', block: 'start' }); return; }
    if (b.hasAttribute('data-kapat')) { $('#bz-ekle').hidden = true; return; }
    if (d.sil) { st.ilaclar = st.ilaclar.filter(function (g) { return g.id !== +d.sil; }); renderSonuc(); return; }
    if (d.sinif) { f.sinif = d.sinif; f.ilac = A.SINIFLAR.filter(function (s) { return s.ad === d.sinif; })[0].ilaclar[0]; f.doz = ''; f.profilaksi = false; f.siklik = A.sikliklar(f.ilac)[0]; renderEkle(); return; }
    if (d.ilac) { f.ilac = d.ilac; f.doz = ''; f.profilaksi = false; f.siklik = A.sikliklar(f.ilac)[0]; if (f.ilac !== 'fraksiyoneHeparin') f.yol = 'subkutan'; renderEkle(); return; }
    if (d.oneri != null) { var o = A.onerilenDozlar(f.ilac)[+d.oneri]; f.doz = A.sayi(o.mg).replace('.', ','); f.siklik = o.siklik; renderEkle(); return; }
    if (d.siklik) { f.siklik = d.siklik; renderEkle(); return; }
    if (d.yol) { f.yol = d.yol; renderEkle(); return; }
    if (d.hizli != null) { var s = +d.hizli; f.sonDoz = new Date(Date.now() - s * 3600000); f.hizli = s; renderEkle(); return; }
    if (b.hasAttribute('data-ekle')) { ekle(); return; }
    if (b.hasAttribute('data-sifirla')) {
      st.girisim = 'spinal'; st.yas = VARSAYILAN_YAS; st.kilo = VARSAYILAN_KILO; st.kre = ''; st.cins = null; st.inr = st.trom = 'bilinmiyor'; st.ilaclar = []; st.form = yeniForm();
      $('#bz-yas').value = VARSAYILAN_YAS; $('#bz-kilo').value = VARSAYILAN_KILO; $('#bz-kre').value = '';
      $('#bz-ekle').hidden = true;
      renderGirisim(); renderUc(); renderKlerens(); renderEkle(); renderSonuc(); return;
    }
  });
  root.addEventListener('input', function (e) {
    var id = e.target.id;
    if (id === 'bz-yas') st.yas = e.target.value; else if (id === 'bz-kilo') st.kilo = e.target.value; else if (id === 'bz-kre') st.kre = e.target.value;
    else if (id === 'bz-doz') { st.form.doz = e.target.value; var pos = e.target.selectionStart; renderEkle(); var n = $('#bz-doz'); n.focus(); try { n.setSelectionRange(pos, pos); } catch (x) { } return; }
    else if (id === 'bz-tarih') { var v = new Date(e.target.value); if (!isNaN(v)) { st.form.sonDoz = v; st.form.hizli = null; $('.bz-tsaat', root).textContent = tarihSaat(v); } return; }
    else return;
    renderKlerens(); renderSonuc();
    if (!$('#bz-ekle').hidden) renderEkle();
  });
  root.addEventListener('change', function (e) {
    if (e.target.hasAttribute('data-profilaksi')) { st.form.profilaksi = e.target.checked; renderEkle(); }
  });

  renderGirisim(); renderUc(); renderKlerens(); renderEkle(); renderSonuc();
  setInterval(renderSonuc, 30000);
})();
