/*
 * Rejyonel anestezi öncesi antitrombotik zamanlama karar motoru.
 *
 * Kaynak: eneshopan-ai/claude-i-in, rejyonel/AntikoagulanMotoru (Swift) ve rejyonel/docs/kural-tablosu.md.
 * Bu dosya o motorun satır satır JavaScript karşılığıdır; kural, süre, doz eşiği ve metinler
 * Swift kaynağından değiştirilmeden alınmıştır. Yeni sayı eklemeyin: önce kural tablosuna yazılıp
 * klinik olarak onaylanmalıdır. Motor yalnızca ESAIC/ESRA 2022 kurallarını uygular
 * (Kietaibl S ve ark. Eur J Anaesthesiol 2022;39:100–132).
 *
 * Saf hesaplayıcıdır: ağ isteği, depolama ya da çerez kullanmaz; hasta verisi tarayıcıdan çıkmaz.
 */
(function (root, factory) {
  if (typeof module === 'object' && module.exports) module.exports = factory();
  else root.Antikoagulan = factory();
})(typeof self !== 'undefined' ? self : this, function () {
  'use strict';

  var GUN = 24;
  var ESAIC2022 = 'Kietaibl S, Ferrandis R, Godier A, et al. Regional anaesthesia in patients on antithrombotic drugs: Joint ESAIC/ESRA guidelines. Eur J Anaesthesiol. 2022;39(2):100–132. doi:10.1097/EJA.0000000000001600';
  var COCKCROFT = 'Cockcroft DW, Gault MH. Prediction of creatinine clearance from serum creatinine. Nephron. 1976;16(1):31–41. doi:10.1159/000180580';

  // ---------------------------------------------------------------- Modeller
  var ILAC = {
    varfarin: { ad: 'Varfarin', sinif: 'VKA', doz: false },
    asenokumarol: { ad: 'Asenokumarol', sinif: 'VKA', doz: false },
    fenprokumon: { ad: 'Fenprokumon', sinif: 'VKA', doz: false },
    fluindion: { ad: 'Fluindion', sinif: 'VKA', doz: false },
    rivaroksaban: { ad: 'Rivaroksaban', sinif: 'DOAK', doz: true },
    apiksaban: { ad: 'Apiksaban', sinif: 'DOAK', doz: true },
    edoksaban: { ad: 'Edoksaban', sinif: 'DOAK', doz: true },
    dabigatran: { ad: 'Dabigatran', sinif: 'DOAK', doz: true },
    dmah: { ad: 'DMAH (enoksaparin vb.)', sinif: 'Heparin', doz: true },
    fraksiyoneHeparin: { ad: 'Fraksiyone olmayan heparin', sinif: 'Heparin', doz: true },
    fondaparinuks: { ad: 'Fondaparinuks', sinif: 'Heparin', doz: true },
    aspirin: { ad: 'Aspirin', sinif: 'Antiagregan', doz: true },
    klopidogrel: { ad: 'Klopidogrel', sinif: 'Antiagregan', doz: false },
    prasugrel: { ad: 'Prasugrel', sinif: 'Antiagregan', doz: false },
    tikagrelor: { ad: 'Tikagrelor', sinif: 'Antiagregan', doz: false }
  };
  var SINIFLAR = [
    { ad: 'DOAK', ilaclar: ['apiksaban', 'rivaroksaban', 'edoksaban', 'dabigatran'] },
    { ad: 'Heparin', ilaclar: ['dmah', 'fraksiyoneHeparin', 'fondaparinuks'] },
    { ad: 'VKA', ilaclar: ['varfarin', 'asenokumarol', 'fenprokumon', 'fluindion'] },
    { ad: 'Antiagregan', ilaclar: ['aspirin', 'klopidogrel', 'prasugrel', 'tikagrelor'] }
  ];
  var GIRISIM = {
    spinal: { ad: 'Spinal anestezi', kisa: 'Spinal', yuksek: true },
    epidural: { ad: 'Epidural / kombine spinal-epidural', kisa: 'Epidural / KSE', yuksek: true },
    kateterCekme: { ad: 'Nöroaksiyel / derin kateter çekilmesi', kisa: 'Kateter çekme', yuksek: true },
    derinBlok: { ad: 'Derin periferik blok', kisa: 'Derin blok', yuksek: true },
    yuzeyelBlok: { ad: 'Yüzeyel periferik blok', kisa: 'Yüzeyel blok', yuksek: false }
  };
  var DURUM_AGIRLIK = { evet: 0, hayir: 1, laboratuvarGerekli: 2, onerilmez: 3 };
  var DURUM_BASLIK = { evet: 'EVET', hayir: 'HAYIR', laboratuvarGerekli: 'LABORATUVAR GEREKLİ', onerilmez: 'ÖNERİLMEZ' };

  function sureler(saat, ustSaat) { return { tur: 'sure', saat: saat, ustSaat: ustSaat == null ? null : ustSaat }; }
  function kaynak(yer, kanit) { return { kilavuz: ESAIC2022, yer: yer, kanitDuzeyi: kanit == null ? null : kanit }; }
  function kural(o) {
    return {
      tur: o.tur, gerekce: o.gerekce, kaynak: o.kaynak,
      kosullar: o.kosullar || [], uyarilar: o.uyarilar || [], sonrakiDoz: o.sonrakiDoz == null ? null : o.sonrakiDoz
    };
  }

  // ---------------------------------------------------------------- Klinik politika (kural-tablosu Bölüm 5, onaylı)
  var VARSAYILAN_POLITIKA = { vkaINRNormalseGunSartiYok: true, aralikliSatirlardaAltSinir: true };

  // ---------------------------------------------------------------- Böbrek fonksiyonu (Cockcroft-Gault)
  function cockcroftGault(yas, kilo, kreatinin, cinsiyet) {
    function say(x) { return typeof x === 'number' && isFinite(x); }
    if (!say(yas) || !say(kilo) || !say(kreatinin) || !cinsiyet) return null;
    if (!(yas >= 18 && yas <= 120) || !(kilo >= 20 && kilo <= 350) || !(kreatinin >= 0.1 && kreatinin <= 20)) return null;
    var erkek = (140 - yas) * kilo / (72 * kreatinin);
    return cinsiyet === 'kadin' ? erkek * 0.85 : erkek;
  }

  // ---------------------------------------------------------------- Doz sınıflaması
  var SIKLIK = {
    gunde1: { carpan: 1, ad: 'Günde 1' }, gunde2: { carpan: 2, ad: 'Günde 2' },
    gunde3: { carpan: 3, ad: 'Günde 3' }, infuzyon: { carpan: 24, ad: 'Saatlik infüzyon' }
  };
  function sayi(d) { return d === Math.round(d) ? String(Math.trunc(d)) : d.toFixed(1).replace('.', ','); }
  function yuvarla(x) { return Math.round(x); }

  function dozBirimi(ilac) { return ilac === 'fraksiyoneHeparin' ? 'IU' : 'mg'; }
  function sikliklar(ilac) {
    if (ilac === 'fraksiyoneHeparin') return ['gunde2', 'gunde3', 'infuzyon'];
    if (ilac === 'apiksaban' || ilac === 'dabigatran' || ilac === 'rivaroksaban' || ilac === 'dmah') return ['gunde1', 'gunde2'];
    return ['gunde1'];
  }

  // ESAIC/ESRA 2022 Tablo 1 (s. 102). Belirsiz satırlarda varsayılan yüksek dozdur.
  var TABLO1 = [
    { ilac: 'rivaroksaban', mg: 10, siklik: 'gunde1', duzey: 'dusuk', endikasyon: 'kalça/diz protezi sonrası ya da uzatılmış VTE profilaksisi', dusukAlternatif: null },
    { ilac: 'rivaroksaban', mg: 2.5, siklik: 'gunde2', duzey: 'dusuk', endikasyon: 'akut koroner sendrom ya da periferik arter hastalığı', dusukAlternatif: null },
    { ilac: 'rivaroksaban', mg: 15, siklik: 'gunde2', duzey: 'yuksek', endikasyon: 'akut VTE tedavisi (ilk 21 gün)', dusukAlternatif: null },
    { ilac: 'rivaroksaban', mg: 20, siklik: 'gunde1', duzey: 'yuksek', endikasyon: "AF'de inme önleme ya da VTE tedavisi", dusukAlternatif: "tekrarlayan DVT/PE'nin uzatılmış önlenmesi" },
    { ilac: 'rivaroksaban', mg: 15, siklik: 'gunde1', duzey: 'yuksek', endikasyon: "AF'de inme önleme ya da VTE tedavisi (CrCl 15–50 mL/dk)", dusukAlternatif: "uzatılmış önleme (CrCl 15–50 mL/dk'da 20 mg yerine)" },
    { ilac: 'apiksaban', mg: 2.5, siklik: 'gunde2', duzey: 'yuksek', endikasyon: "AF'de doz azaltılmış inme önleme", dusukAlternatif: 'kalça/diz protezi sonrası ya da uzatılmış VTE profilaksisi' },
    { ilac: 'apiksaban', mg: 5, siklik: 'gunde2', duzey: 'yuksek', endikasyon: "AF'de inme önleme ya da VTE tedavisi", dusukAlternatif: null },
    { ilac: 'apiksaban', mg: 10, siklik: 'gunde2', duzey: 'yuksek', endikasyon: 'akut VTE tedavisi (ilk 7 gün)', dusukAlternatif: null },
    { ilac: 'edoksaban', mg: 60, siklik: 'gunde1', duzey: 'yuksek', endikasyon: "AF'de inme önleme ya da VTE tedavisi", dusukAlternatif: null },
    { ilac: 'edoksaban', mg: 30, siklik: 'gunde1', duzey: 'yuksek', endikasyon: "AF'de inme önleme ya da VTE tedavisi (doz azaltılmış)", dusukAlternatif: null },
    { ilac: 'dabigatran', mg: 220, siklik: 'gunde1', duzey: 'dusuk', endikasyon: 'kalça/diz protezi sonrası VTE profilaksisi', dusukAlternatif: null },
    { ilac: 'dabigatran', mg: 150, siklik: 'gunde1', duzey: 'dusuk', endikasyon: 'kalça/diz protezi sonrası VTE profilaksisi (doz azaltılmış)', dusukAlternatif: null },
    { ilac: 'dabigatran', mg: 150, siklik: 'gunde2', duzey: 'yuksek', endikasyon: "AF'de inme önleme ya da VTE tedavisi", dusukAlternatif: null },
    { ilac: 'dabigatran', mg: 110, siklik: 'gunde2', duzey: 'yuksek', endikasyon: "AF'de inme önleme ya da VTE tedavisi (doz azaltılmış)", dusukAlternatif: null }
  ];

  function dsn(duzey, aciklama, belirsiz, uyarilar) { return { duzey: duzey, aciklama: aciklama, belirsiz: !!belirsiz, uyarilar: uyarilar || [] }; }

  function doakSinifla(ilac, tekDoz, siklik, profilaksi) {
    var satir = null;
    for (var i = 0; i < TABLO1.length; i++) {
      var s = TABLO1[i];
      if (s.ilac === ilac && s.mg === tekDoz && s.siklik === siklik) { satir = s; break; }
    }
    if (!satir) {
      return dsn('yuksek', sayi(tekDoz) + ' mg ' + SIKLIK[siklik].ad.toLowerCase() + " Tablo 1'de yer almıyor; güvenli taraf için yüksek doz kabul edildi.", false,
        ["Doz ve sıklığı kontrol edin; Tablo 1'deki dozlar dışında kalan rejimlerde yüksek doz aralığı uygulanır."]);
    }
    var etiket = ILAC[ilac].ad + ' ' + sayi(tekDoz) + ' mg ' + SIKLIK[siklik].ad.toLowerCase();
    if (satir.dusukAlternatif) {
      if (profilaksi) return dsn('dusuk', etiket + ', ' + satir.dusukAlternatif + ' amacıyla: düşük doz (Tablo 1).', true);
      return dsn('yuksek', etiket + ': ' + satir.endikasyon + ' dozu olarak yüksek doz kabul edildi (Tablo 1). Aynı doz ' + satir.dusukAlternatif + ' için düşük dozdur; bu amaçla kullanılıyorsa belirtin.', true);
    }
    return dsn(satir.duzey, etiket + ': ' + satir.endikasyon + ', ' + (satir.duzey === 'dusuk' ? 'düşük' : 'yüksek') + ' doz (Tablo 1).', false);
  }

  // Düşük doz: ≤50 IU anti-Xa/kg/gün ya da enoksaparin 40 mg/gün (Tablo 3; R7).
  function dmahSinifla(gunlukMg, kilo) {
    var gunlukIU = gunlukMg * 100;
    if (gunlukMg <= 40) return dsn('dusuk', 'Enoksaparin ' + sayi(gunlukMg) + ' mg/gün (≤40 mg/gün): düşük doz (Tablo 3; R7).');
    if (kilo == null) {
      return dsn('yuksek', 'Enoksaparin ' + sayi(gunlukMg) + ' mg/gün >40 mg/gün; kilo bilinmediği için yüksek doz kabul edildi.', false,
        ['Kilo girilirse ≤50 IU anti-Xa/kg/gün eşiği de değerlendirilir.']);
    }
    var kgBasina = gunlukIU / kilo;
    return kgBasina <= 50
      ? dsn('dusuk', 'Enoksaparin ' + sayi(gunlukMg) + ' mg/gün = ' + yuvarla(kgBasina) + ' IU anti-Xa/kg/gün (≤50): düşük doz (Tablo 3; R7).')
      : dsn('yuksek', 'Enoksaparin ' + sayi(gunlukMg) + ' mg/gün = ' + yuvarla(kgBasina) + ' IU anti-Xa/kg/gün (>50): yüksek doz (Tablo 3; R7).');
  }

  // Düşük doz: ≤200 IU/kg/gün SC ya da ≤100 IU/kg/gün IV (Tablo 3; R10).
  function ufhSinifla(gunlukIU, yol, kilo) {
    var esik = yol === 'intravenoz' ? 100 : 200;
    var yolAdi = yol === 'intravenoz' ? 'IV' : 'SC';
    if (kilo == null) {
      return dsn('yuksek', 'UFH ' + Math.trunc(gunlukIU) + ' IU/gün ' + yolAdi + '; kilo bilinmediği için yüksek doz kabul edildi.', false,
        ['Kilo girilirse ' + esik + ' IU/kg/gün eşiği değerlendirilir.']);
    }
    var kgBasina = gunlukIU / kilo;
    var dusuk = kgBasina <= esik;
    return dsn(dusuk ? 'dusuk' : 'yuksek', 'UFH ' + Math.trunc(gunlukIU) + ' IU/gün ' + yolAdi + ' = ' + yuvarla(kgBasina) + ' IU/kg/gün (' + (dusuk ? '≤' : '>') + esik + '): ' + (dusuk ? 'düşük' : 'yüksek') + ' doz (Tablo 3; R10).');
  }

  // o: { ilac, tekDoz, siklik, yol, kilo, profilaksi }; sınıflanamazsa null.
  function siniflandir(o) {
    var tekDoz = o.tekDoz;
    if (!(tekDoz > 0)) return null;
    var siklik = o.siklik || 'gunde1';
    var gunluk = tekDoz * SIKLIK[siklik].carpan;
    var kilo = o.kilo == null ? null : o.kilo;
    switch (o.ilac) {
      case 'rivaroksaban': case 'apiksaban': case 'edoksaban': case 'dabigatran':
        return doakSinifla(o.ilac, tekDoz, siklik, !!o.profilaksi);
      case 'dmah': return dmahSinifla(gunluk, kilo);
      case 'fraksiyoneHeparin': return ufhSinifla(gunluk, siklik === 'infuzyon' ? 'intravenoz' : (o.yol || 'subkutan'), kilo);
      case 'fondaparinuks':
        return gunluk <= 2.5
          ? dsn('dusuk', 'Günlük ' + sayi(gunluk) + ' mg ≤2,5 mg: düşük doz (Tablo 3; R13).')
          : dsn('yuksek', 'Günlük ' + sayi(gunluk) + ' mg >2,5 mg: yüksek doz (Tablo 3; R13).');
      case 'aspirin':
        return gunluk < 200
          ? dsn('dusuk', 'Günlük ' + sayi(gunluk) + ' mg <200 mg: düşük doz (Tablo 3; R16).')
          : dsn('yuksek', 'Günlük ' + sayi(gunluk) + ' mg ≥200 mg: yüksek doz (Tablo 3; R16).');
      default: return null;
    }
  }

  // Hızlı seçim için önerilen dozlar.
  function onerilenDozlar(ilac) {
    switch (ilac) {
      case 'rivaroksaban': case 'apiksaban': case 'edoksaban': case 'dabigatran':
        return TABLO1.filter(function (s) { return s.ilac === ilac; })
          .sort(function (a, b) {
            var ga = a.mg * SIKLIK[a.siklik].carpan, gb = b.mg * SIKLIK[b.siklik].carpan;
            return ga !== gb ? ga - gb : a.mg - b.mg;
          })
          .map(function (s) { return { mg: s.mg, siklik: s.siklik }; });
      case 'dmah': return [{ mg: 40, siklik: 'gunde1' }, { mg: 60, siklik: 'gunde1' }, { mg: 40, siklik: 'gunde2' }, { mg: 60, siklik: 'gunde2' }, { mg: 80, siklik: 'gunde2' }];
      case 'fraksiyoneHeparin': return [{ mg: 5000, siklik: 'gunde2' }, { mg: 5000, siklik: 'gunde3' }, { mg: 7500, siklik: 'gunde2' }, { mg: 1000, siklik: 'infuzyon' }];
      case 'fondaparinuks': return [{ mg: 2.5, siklik: 'gunde1' }, { mg: 5, siklik: 'gunde1' }, { mg: 7.5, siklik: 'gunde1' }, { mg: 10, siklik: 'gunde1' }];
      case 'aspirin': return [{ mg: 81, siklik: 'gunde1' }, { mg: 100, siklik: 'gunde1' }, { mg: 300, siklik: 'gunde1' }];
      default: return [];
    }
  }

  // ---------------------------------------------------------------- Kurallar (ESAIC/ESRA 2022)
  var KATETER_NOTU = 'Nöroaksiyel kateter yerindeyken bir sonraki doz ancak kateter çekildikten sonra verilmelidir.';

  function yuzeyelBlok(kayit) {
    var k = kural({
      tur: sureler(0),
      gerekce: 'Yüzeyel periferik bloklar ' + ILAC[kayit.ilac].ad + ' varlığında yapılabilir; ilacın kesilmesi zorunlu değildir.',
      kaynak: kaynak('Tablo 2, Tablo 4; R3, R6, R9, R12, R15, R18', '2C'),
      sonrakiDoz: 'Bir sonraki doz rutin olarak planlanan zamanda verilebilir.'
    });
    switch (kayit.ilac) {
      case 'varfarin': case 'asenokumarol': case 'fenprokumon': case 'fluindion':
        k.kosullar.push('INR hastanın bireysel terapötik aralığında ya da altında olmalı.'); break;
      case 'aspirin': case 'klopidogrel': case 'prasugrel': case 'tikagrelor':
        k.kosullar.push('Dikkatli risk-yarar değerlendirmesi yapılmalı (R18).'); break;
      default:
        if (kayit.doz === 'yuksek') k.kosullar.push('Yüksek dozda ilaç düzeyi hastanın bireysel terapötik aralığında ya da altında olmalı.');
    }
    k.uyarilar.push('Blok sınıflaması kesin değildir; teknik ve deneyime göre değişebilir (Tablo 2 dipnotu).');
    return k;
  }

  function vka(kayit, hasta, politika) {
    var gunSayisi = kayit.ilac === 'asenokumarol' ? 3 : (kayit.ilac === 'fenprokumon' ? 7 : 5);
    var kyn = kaynak('Tablo 3 (VKA); R1', '1C (INR), 2C (gün)');
    var sonraki = "VKA'nın bir sonraki dozu kateter çekildikten sonra verilmelidir; arada düşük doz DMAH kullanılabilir (R1).";
    if (hasta.inrNormal === true) {
      return kural({
        tur: sureler(politika.vkaINRNormalseGunSartiYok ? 0 : gunSayisi * GUN),
        gerekce: politika.vkaINRNormalseGunSartiYok
          ? 'INR normal aralıkta: VKA kesilmiş ve INR normale dönmüş hastada nöroaksiyel girişim yapılabilir.'
          : 'INR normal aralıkta; kurum politikası gereği ' + ILAC[kayit.ilac].ad + ' için son alımdan ' + gunSayisi + ' gün de beklenir.',
        kaynak: kyn,
        kosullar: ['INR yerel laboratuvarın normal aralığında (ör. 1,1) olmalı.'],
        uyarilar: ['INR <1,5 yalnızca genel anesteziden kaçınılması gereken seçilmiş hastalarda, dikkatli risk-yarar analiziyle kabul edilebilir (R1, 2C).'],
        sonrakiDoz: sonraki
      });
    }
    return kural({
      tur: { tur: 'laboratuvar', test: 'INR yerel laboratuvarın normal aralığında', tahminiSaat: gunSayisi * GUN },
      gerekce: ILAC[kayit.ilac].ad + ' için son alımdan yaklaşık ' + gunSayisi + ' gün sonra INR normale dönmüş olmalıdır.',
      kaynak: kyn,
      kosullar: ['Girişim öncesi INR normal olmalı.'],
      uyarilar: hasta.inrNormal === false ? ['INR normal aralıkta değil.'] : ['INR girilmedi.'],
      sonrakiDoz: sonraki
    });
  }

  function dxa(kayit, hasta) {
    var sonraki = 'Düşük doz: postoperatif VTE profilaksisi kılavuzlarına göre (yaklaşık 8 saat; tmax ≈ 6 saat). Yüksek doz: terapötik antikoagülasyon kılavuzlarına göre (yaklaşık 24 saat). ' + KATETER_NOTU;
    var uyarilar = [];
    if (kayit.doz == null) uyarilar.push('Doz düzeyi girilmedi; yüksek doz kabul edildi.');
    var doz = kayit.doz || 'yuksek';
    var klerens = hasta.kreatininKlerensi;
    if (doz === 'dusuk') {
      if (kayit.ilac === 'apiksaban') {
        return kural({ tur: sureler(36), gerekce: 'Düşük doz apiksaban: son alımdan en az 36 saat sonra.', kaynak: kaynak('Tablo 1, Tablo 3; R4', '1C'), uyarilar: uyarilar, sonrakiDoz: sonraki });
      }
      if (klerens == null) uyarilar.push('Kreatinin klerensi girilmedi; <30 mL/dk kabul edildi.');
      var saat = (klerens == null ? 0 : klerens) < 30 ? 30 : 24;
      return kural({
        tur: sureler(saat),
        gerekce: 'Düşük doz ' + ILAC[kayit.ilac].ad.toLowerCase() + ': son alımdan en az 24 saat sonra; CrCl <30 mL/dk ise en az 30 saat.',
        kaynak: kaynak('Tablo 1, Tablo 3; R4', '1C'), uyarilar: uyarilar, sonrakiDoz: sonraki
      });
    }
    if (klerens == null) uyarilar.push('Kreatinin klerensi girilmedi; <30 mL/dk kabul edildi.');
    if ((klerens == null ? 0 : klerens) < 30) {
      return kural({
        tur: { tur: 'laboratuvar', test: 'DXA düzeyi <30 ng/mL (alternatif: anti-Xa ≤0,1 IU/mL)', tahminiSaat: 72 },
        gerekce: 'Yüksek doz DXA ve CrCl <30 mL/dk: girişim ancak uygun laboratuvar testi normal aralıktaysa yapılabilir.',
        kaynak: kaynak('Tablo 3; R4', '2C'), uyarilar: uyarilar, sonrakiDoz: sonraki
      });
    }
    return kural({ tur: sureler(72), gerekce: 'Yüksek doz DXA: son alımdan en az 72 saat sonra.', kaynak: kaynak('Tablo 1, Tablo 3; R4', '1C'), uyarilar: uyarilar, sonrakiDoz: sonraki });
  }

  function dabigatran(kayit, hasta) {
    var sonraki = 'Düşük doz: postoperatif VTE profilaksisi kılavuzlarına göre. Yüksek doz: terapötik antikoagülasyon kılavuzlarına göre (yaklaşık 24 saat). ' + KATETER_NOTU;
    var uyarilar = [];
    if (kayit.doz == null) uyarilar.push('Doz düzeyi girilmedi; yüksek doz kabul edildi.');
    if ((kayit.doz || 'yuksek') === 'dusuk') {
      return kural({ tur: sureler(48), gerekce: 'Düşük doz dabigatran: son alımdan en az 48 saat sonra.', kaynak: kaynak('Tablo 1, Tablo 3; R4', '1C'), uyarilar: uyarilar, sonrakiDoz: sonraki });
    }
    var klerens = hasta.kreatininKlerensi;
    if (klerens == null) uyarilar.push('Kreatinin klerensi girilmedi; <50 mL/dk kabul edildi.');
    if ((klerens == null ? 0 : klerens) < 50) {
      return kural({
        tur: { tur: 'laboratuvar', test: 'DTI düzeyi <30 ng/mL (alternatif: trombin zamanı yerel normal aralıkta)', tahminiSaat: 72 },
        gerekce: 'Yüksek doz dabigatran ve CrCl <50 mL/dk: girişim ancak uygun laboratuvar testi normal aralıktaysa yapılabilir.',
        kaynak: kaynak('Tablo 3; R4', '2C'), uyarilar: uyarilar, sonrakiDoz: sonraki
      });
    }
    return kural({ tur: sureler(72), gerekce: 'Yüksek doz dabigatran: son alımdan en az 72 saat sonra.', kaynak: kaynak('Tablo 1, Tablo 3; R4', '1C'), uyarilar: uyarilar, sonrakiDoz: sonraki });
  }

  function dmah(kayit, hasta) {
    var uyarilar = [];
    if (kayit.doz == null) uyarilar.push('Doz düzeyi girilmedi; yüksek doz kabul edildi.');
    var klerens = hasta.kreatininKlerensi;
    if (klerens == null) uyarilar.push('Kreatinin klerensi girilmedi; <30 mL/dk kabul edildi.');
    var by = (klerens == null ? 0 : klerens) < 30;
    if ((kayit.doz || 'yuksek') === 'dusuk') {
      return kural({
        tur: sureler(by ? 24 : 12),
        gerekce: 'Düşük doz DMAH: son uygulamadan en az 12 saat sonra; CrCl <30 mL/dk ise aralık iki katına (24 saat) çıkar.',
        kaynak: kaynak('Tablo 3; R7', '1C'), uyarilar: uyarilar,
        sonrakiDoz: 'Postoperatif VTE profilaksisi ya da terapötik antikoagülasyon kılavuzlarına göre (R7). Kateter yerindeyken düşük doz DMAH kullanılabilir.'
      });
    }
    return kural({
      tur: sureler(by ? 48 : 24),
      gerekce: 'Yüksek doz DMAH (>50 IU anti-Xa/kg/gün): son uygulamadan en az 24 saat sonra; CrCl <30 mL/dk ise 48 saat ya da anti-Xa ≤0,1 IU/mL.',
      kaynak: kaynak('Tablo 3; R7', '1C'),
      kosullar: by ? ["CrCl <30 mL/dk'da anti-Xa ≤0,1 IU/mL hedefi özellikle önerilir."] : [],
      uyarilar: uyarilar,
      sonrakiDoz: 'Terapötik antikoagülasyon kılavuzlarına göre (yaklaşık 24 saat). Yüksek doz DMAH ancak kateter çekildikten sonra verilmelidir (R7).'
    });
  }

  function ufh(kayit) {
    var uyarilar = [];
    if (kayit.doz == null) uyarilar.push('Doz düzeyi girilmedi; yüksek doz kabul edildi.');
    if ((kayit.doz || 'yuksek') === 'dusuk') {
      return kural({
        tur: sureler(4), gerekce: 'Düşük doz UFH: son uygulamadan en az 4 saat sonra.', kaynak: kaynak('Tablo 3; R10', '1C'), uyarilar: uyarilar,
        sonrakiDoz: 'Postoperatif VTE profilaksisi ya da terapötik antikoagülasyon kılavuzlarına göre; vasküler cerrahide dikkatli risk-yarar analiziyle 1 saat kabul edilebilir (R10, 2C).'
      });
    }
    if (kayit.yol == null) uyarilar.push('Uygulama yolu girilmedi; subkutan (daha uzun aralık) kabul edildi.');
    var tahmini = kayit.yol === 'intravenoz' ? 6 : 12;
    return kural({
      tur: { tur: 'laboratuvar', test: 'Anti-Xa, aPTT ya da ACT yerel laboratuvarın normal aralığında', tahminiSaat: tahmini },
      gerekce: 'Yüksek doz UFH: laboratuvar değeri normale dönünce; önerilen son uygulama IV için en az 6 saat, SC için en az 12 saat önce.',
      kaynak: kaynak('Tablo 3; R10', '2C'), uyarilar: uyarilar,
      sonrakiDoz: 'Terapötik antikoagülasyon kılavuzlarına göre. Yüksek doz UFH ancak kateter çekildikten sonra verilmelidir (R10).'
    });
  }

  function fondaparinuks(kayit, hasta) {
    var uyarilar = [];
    if (kayit.doz == null) uyarilar.push('Doz düzeyi girilmedi; yüksek doz kabul edildi.');
    var sonraki = 'Postoperatif VTE profilaksisi ya da terapötik antikoagülasyon kılavuzlarına göre (R13).';
    if ((kayit.doz || 'yuksek') === 'dusuk') {
      var klerens = hasta.kreatininKlerensi;
      if (klerens == null) uyarilar.push('Kreatinin klerensi girilmedi; <50 mL/dk kabul edildi.');
      return kural({
        tur: sureler((klerens == null ? 0 : klerens) < 50 ? 72 : 36),
        gerekce: 'Düşük doz fondaparinuks (2,5 mg/gün): son uygulamadan en az 36 saat sonra; CrCl <50 mL/dk ise en az 72 saat.',
        kaynak: kaynak('Tablo 3; R13', '1C'), uyarilar: uyarilar, sonrakiDoz: sonraki
      });
    }
    return kural({
      tur: { tur: 'onerilmez', test: 'Kalibre anti-Xa ≤0,1 IU/mL (yerel normal aralık)', tahminiSaat: 4 * GUN },
      gerekce: 'Yüksek doz fondaparinuks (>2,5 mg/gün) ile nöroaksiyel girişim önerilmez. Kaçınılmazsa kalibre anti-Xa normale dönünce; son dozun yaklaşık 4 gün önce olması önerilir.',
      kaynak: kaynak('Tablo 3; R13', '1C'), uyarilar: uyarilar, sonrakiDoz: sonraki
    });
  }

  function aspirin(kayit, hasta) {
    var uyarilar = [];
    if (kayit.doz == null) uyarilar.push('Doz düzeyi girilmedi; yüksek doz kabul edildi.');
    if ((kayit.doz || 'yuksek') === 'dusuk') {
      return kural({
        tur: sureler(0), gerekce: 'Düşük doz aspirin (<200 mg/gün) nöroaksiyel girişim için kontrendikasyon değildir.',
        kaynak: kaynak('Tablo 3; R16', '1C'),
        kosullar: ['Dikkatli risk-yarar analizi olumlu olmalı.', 'Tek ponksiyonlu spinal anestezi epidurale tercih edilir.'],
        uyarilar: uyarilar, sonrakiDoz: 'Rutin olarak planlanan bir sonraki zamanda.'
      });
    }
    if (hasta.trombositNormal !== true) {
      uyarilar.push(hasta.trombositNormal === false
        ? 'Trombosit sayısı normal değil; 3 günlük alt sınır uygulanamaz.'
        : 'Trombosit sayısı girilmedi; 3 günlük alt sınır yalnızca normal trombosit sayısında geçerlidir.');
    }
    var alt = hasta.trombositNormal === true ? 3 * GUN : 7 * GUN;
    return kural({
      tur: sureler(alt, 7 * GUN),
      gerekce: 'Yüksek doz aspirin (≥200 mg/gün): son alımdan en az 3 gün (normal trombosit sayısında) ile 7 gün sonra.',
      kaynak: kaynak('Tablo 3; R16', '1C'),
      kosullar: ['Gerekirse trombosit fonksiyon testi yerel normal aralıkta olmalı.'],
      uyarilar: uyarilar, sonrakiDoz: 'Bir sonraki yüksek doz girişimden en az 6 saat sonra (R16, 2C).'
    });
  }

  function p2y12(kayit) {
    var alt, ust = null;
    if (kayit.ilac === 'tikagrelor') alt = 5 * GUN;
    else if (kayit.ilac === 'prasugrel') alt = 7 * GUN;
    else { alt = 5 * GUN; ust = 7 * GUN; } // klopidogrel
    return kural({
      tur: sureler(alt, ust),
      gerekce: 'P2Y12 inhibitörlerinde dozdan bağımsız olarak son alımdan en az 5 gün (tikagrelor), 5–7 gün (klopidogrel) ya da 7 gün (prasugrel) sonra.',
      kaynak: kaynak('Tablo 3; R17', '1C'),
      sonrakiDoz: 'Klopidogrel 75 mg beklemeden; prasugrel ve tikagrelor en az 24 saat; klopidogrel 300 mg en az 2 gün sonra (R17, 2C). Kateter yerindeyken bir sonraki doz ancak kateter çekildikten sonra verilmelidir.'
    });
  }

  function yuksekRiskli(kayit, hasta, politika) {
    switch (kayit.ilac) {
      case 'varfarin': case 'asenokumarol': case 'fenprokumon': case 'fluindion': return vka(kayit, hasta, politika);
      case 'rivaroksaban': case 'apiksaban': case 'edoksaban': return dxa(kayit, hasta);
      case 'dabigatran': return dabigatran(kayit, hasta);
      case 'dmah': return dmah(kayit, hasta);
      case 'fraksiyoneHeparin': return ufh(kayit);
      case 'fondaparinuks': return fondaparinuks(kayit, hasta);
      case 'aspirin': return aspirin(kayit, hasta);
      default: return p2y12(kayit); // klopidogrel, prasugrel, tikagrelor
    }
  }

  function kuralBul(kayit, hasta, girisim, politika) {
    return GIRISIM[girisim].yuksek ? yuksekRiskli(kayit, hasta, politika) : yuzeyelBlok(kayit);
  }

  // ---------------------------------------------------------------- Karar motoru
  function politikaBirlestir(p) {
    var o = { vkaINRNormalseGunSartiYok: VARSAYILAN_POLITIKA.vkaINRNormalseGunSartiYok, aralikliSatirlardaAltSinir: VARSAYILAN_POLITIKA.aralikliSatirlardaAltSinir };
    if (p) for (var k in p) if (Object.prototype.hasOwnProperty.call(p, k)) o[k] = p[k];
    return o;
  }

  // kayit: { ilac, doz, yol, sonDoz: Date }; hasta: { kreatininKlerensi, inrNormal, trombositNormal }
  function degerlendirTek(kayit, hasta, girisim, simdi, politika) {
    var p = politikaBirlestir(politika);
    var k = kuralBul(kayit, hasta || {}, girisim, p);
    function zaman(saat) { return saat == null ? null : new Date(kayit.sonDoz.getTime() + saat * 3600000); }
    var durum, enErken = null, ust = null, aralik = null, kosullar = k.kosullar.slice();
    var t = k.tur;
    if (t.tur === 'sure') {
      var etkin = (p.aralikliSatirlardaAltSinir ? null : t.ustSaat);
      if (etkin == null) etkin = t.saat;
      aralik = etkin;
      enErken = zaman(etkin);
      ust = etkin === t.ustSaat ? null : zaman(t.ustSaat);
      durum = (enErken == null || simdi.getTime() >= enErken.getTime()) ? 'evet' : 'hayir';
    } else if (t.tur === 'laboratuvar') {
      aralik = t.tahminiSaat; enErken = zaman(t.tahminiSaat);
      kosullar.unshift('Laboratuvar hedefi: ' + t.test + '.');
      durum = 'laboratuvarGerekli';
    } else {
      aralik = t.tahminiSaat; enErken = zaman(t.tahminiSaat);
      kosullar.unshift('Kaçınılmazsa laboratuvar hedefi: ' + t.test + '.');
      durum = 'onerilmez';
    }
    return {
      kayit: kayit, durum: durum, enErken: enErken, muhafazakarEnErken: ust, aralikSaat: aralik,
      gerekce: k.gerekce, kosullar: kosullar, uyarilar: k.uyarilar, sonrakiDoz: k.sonrakiDoz, kaynak: k.kaynak
    };
  }

  // ESAIC/ESRA 2022 R19: birden çok ilaçta en uzun aralık geçerlidir.
  function degerlendir(kayitlar, hasta, girisim, simdi, politika) {
    var kararlar = kayitlar.map(function (k) { return degerlendirTek(k, hasta, girisim, simdi, politika); });
    var durum = 'evet';
    kararlar.forEach(function (k) { if (DURUM_AGIRLIK[k.durum] > DURUM_AGIRLIK[durum]) durum = k.durum; });
    function enBuyuk(liste) {
      var m = null;
      liste.forEach(function (d) { if (d && (m == null || d.getTime() > m.getTime())) m = d; });
      return m;
    }
    var enErken = enBuyuk(kararlar.map(function (k) { return k.enErken; }));
    var muhafazakar = enBuyuk(kararlar.map(function (k) { return k.muhafazakarEnErken || k.enErken; }));
    var esit = muhafazakar != null && enErken != null && muhafazakar.getTime() === enErken.getTime();
    return {
      girisim: girisim, degerlendirmeZamani: simdi, durum: durum,
      enErken: durum === 'evet' ? null : enErken,
      muhafazakarEnErken: durum === 'evet' ? null : (esit ? null : muhafazakar),
      ilacKararlari: kararlar,
      kombinasyonKaynagi: kayitlar.length > 1 ? kaynak('R19', '1C') : null
    };
  }

  return {
    ESAIC2022: ESAIC2022, COCKCROFT: COCKCROFT, ILAC: ILAC, SINIFLAR: SINIFLAR, GIRISIM: GIRISIM, SIKLIK: SIKLIK,
    DURUM_BASLIK: DURUM_BASLIK, VARSAYILAN_POLITIKA: VARSAYILAN_POLITIKA,
    cockcroftGault: cockcroftGault, siniflandir: siniflandir, onerilenDozlar: onerilenDozlar,
    sikliklar: sikliklar, dozBirimi: dozBirimi, sayi: sayi,
    degerlendirTek: degerlendirTek, degerlendir: degerlendir
  };
});
