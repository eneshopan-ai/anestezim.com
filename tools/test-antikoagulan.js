// Swift birim testlerinin (rejyonel/AntikoagulanMotoru/Tests) JavaScript karşılığı: node tools/test-antikoagulan.js
const A = require('../assets/js/antikoagulan.js');
const assert = require('assert');
let n = 0; const t = (ad, f) => { f(); n++; };
const sonDoz = new Date(1800000000 * 1000);
const sonra = (s) => new Date(sonDoz.getTime() + s * 3600000);
const normal = { kreatininKlerensi: 90, inrNormal: null, trombositNormal: true };
const karar = (ilac, doz, o = {}) => A.degerlendirTek({ ilac, doz: doz || null, yol: o.yol || null, sonDoz }, o.hasta || normal, o.girisim || 'spinal', sonra(o.gecen));
const eq = (a, b) => assert.strictEqual(a && a.getTime ? a.getTime() : a, b && b.getTime ? b.getTime() : b);
const dz = (ilac, mg, siklik = 'gunde1', o = {}) => A.siniflandir({ ilac, tekDoz: mg, siklik, kilo: o.kilo, yol: o.yol, profilaksi: o.profilaksi });

t('DOAK Tablo1', () => {
  eq(dz('rivaroksaban', 10).duzey, 'dusuk'); eq(dz('rivaroksaban', 2.5, 'gunde2').duzey, 'dusuk'); eq(dz('rivaroksaban', 15, 'gunde2').duzey, 'yuksek');
  eq(dz('apiksaban', 5, 'gunde2').duzey, 'yuksek'); eq(dz('edoksaban', 30).duzey, 'yuksek'); eq(dz('dabigatran', 220).duzey, 'dusuk');
  eq(dz('dabigatran', 150).duzey, 'dusuk'); eq(dz('dabigatran', 150, 'gunde2').duzey, 'yuksek'); eq(dz('dabigatran', 110, 'gunde2').duzey, 'yuksek');
});
t('belirsiz', () => {
  const a = dz('apiksaban', 2.5, 'gunde2'); eq(a.duzey, 'yuksek'); assert(a.belirsiz);
  eq(dz('apiksaban', 2.5, 'gunde2', { profilaksi: true }).duzey, 'dusuk'); assert(dz('rivaroksaban', 20).belirsiz); assert(dz('rivaroksaban', 15).belirsiz);
  assert(!dz('apiksaban', 5, 'gunde2').belirsiz);
  const k = dz('apiksaban', 7.5, 'gunde2'); eq(k.duzey, 'yuksek'); assert(k.uyarilar.length);
});
t('DMAH/UFH/fonda/aspirin sınıflama', () => {
  eq(dz('dmah', 40).duzey, 'dusuk'); eq(dz('dmah', 40, 'gunde2', { kilo: 160 }).duzey, 'dusuk'); eq(dz('dmah', 60, 'gunde2', { kilo: 60 }).duzey, 'yuksek'); eq(dz('dmah', 60).duzey, 'yuksek');
  eq(dz('fraksiyoneHeparin', 5000, 'gunde3', { kilo: 80 }).duzey, 'dusuk'); eq(dz('fraksiyoneHeparin', 5000, 'gunde3', { kilo: 70 }).duzey, 'yuksek');
  eq(dz('fraksiyoneHeparin', 1000, 'infuzyon', { kilo: 80 }).duzey, 'yuksek'); eq(dz('fraksiyoneHeparin', 5000, 'gunde2').duzey, 'yuksek');
  eq(dz('fondaparinuks', 2.5).duzey, 'dusuk'); eq(dz('fondaparinuks', 7.5).duzey, 'yuksek'); eq(dz('aspirin', 100).duzey, 'dusuk'); eq(dz('aspirin', 300).duzey, 'yuksek');
  eq(dz('klopidogrel', 75), null);
});
t('Cockcroft-Gault', () => {
  assert(Math.abs(A.cockcroftGault(60, 72, 1.0, 'erkek') - 80) < 1e-3); assert(Math.abs(A.cockcroftGault(60, 72, 1.0, 'kadin') - 68) < 1e-3);
  eq(A.cockcroftGault(60, null, 1.0, 'erkek'), null); eq(A.cockcroftGault(60, 72, 0, 'erkek'), null);
});
t('DXA', () => {
  eq(karar('rivaroksaban', 'dusuk', { gecen: 23 }).durum, 'hayir'); const k = karar('rivaroksaban', 'dusuk', { gecen: 24 }); eq(k.durum, 'evet'); eq(k.aralikSaat, 24);
  const e = karar('edoksaban', 'dusuk', { hasta: { kreatininKlerensi: 25 }, gecen: 26 }); eq(e.durum, 'hayir'); eq(e.enErken, sonra(30));
  eq(karar('apiksaban', 'dusuk', { gecen: 35 }).durum, 'hayir'); eq(karar('apiksaban', 'dusuk', { gecen: 36 }).durum, 'evet');
  const y = karar('apiksaban', 'yuksek', { gecen: 48 }); eq(y.durum, 'hayir'); eq(y.enErken, sonra(72));
  eq(karar('rivaroksaban', 'yuksek', { hasta: { kreatininKlerensi: 20 }, gecen: 100 }).durum, 'laboratuvarGerekli');
});
t('Dabigatran', () => {
  eq(karar('dabigatran', 'dusuk', { gecen: 47 }).durum, 'hayir'); eq(karar('dabigatran', 'dusuk', { gecen: 48 }).durum, 'evet');
  eq(karar('dabigatran', 'yuksek', { hasta: { kreatininKlerensi: 45 }, gecen: 96 }).durum, 'laboratuvarGerekli'); eq(karar('dabigatran', 'yuksek', { gecen: 72 }).durum, 'evet');
});
t('Heparinler', () => {
  eq(karar('dmah', 'dusuk', { gecen: 12 }).durum, 'evet'); eq(karar('dmah', 'dusuk', { hasta: { kreatininKlerensi: 20 }, gecen: 12 }).enErken, sonra(24));
  eq(karar('dmah', 'yuksek', { gecen: 23 }).durum, 'hayir'); eq(karar('dmah', 'yuksek', { hasta: { kreatininKlerensi: 20 }, gecen: 24 }).enErken, sonra(48));
  eq(karar('fraksiyoneHeparin', 'dusuk', { gecen: 4 }).durum, 'evet');
  const iv = karar('fraksiyoneHeparin', 'yuksek', { yol: 'intravenoz', gecen: 2 }); eq(iv.durum, 'laboratuvarGerekli'); eq(iv.enErken, sonra(6));
  eq(karar('fraksiyoneHeparin', 'yuksek', { yol: 'subkutan', gecen: 2 }).enErken, sonra(12));
  eq(karar('fondaparinuks', 'dusuk', { gecen: 36 }).durum, 'evet'); eq(karar('fondaparinuks', 'dusuk', { hasta: { kreatininKlerensi: 40 }, gecen: 36 }).enErken, sonra(72));
  eq(karar('fondaparinuks', 'yuksek', { gecen: 200 }).durum, 'onerilmez');
});
t('VKA', () => {
  const k = karar('varfarin', null, { gecen: 24 }); eq(k.durum, 'laboratuvarGerekli'); eq(k.enErken, sonra(120));
  eq(karar('fenprokumon', null, { gecen: 0 }).enErken, sonra(168)); eq(karar('asenokumarol', null, { gecen: 0 }).enErken, sonra(72));
  eq(karar('varfarin', null, { hasta: { kreatininKlerensi: 90, inrNormal: true }, gecen: 120 }).durum, 'evet');
});
t('Antiagregan', () => {
  eq(karar('aspirin', 'dusuk', { gecen: 0 }).durum, 'evet'); const y = karar('aspirin', 'yuksek', { gecen: 48 });
  eq(y.durum, 'hayir'); eq(y.enErken, sonra(72)); eq(y.muhafazakarEnErken, sonra(168));
  eq(karar('aspirin', 'yuksek', { hasta: { kreatininKlerensi: 90 }, gecen: 0 }).enErken, sonra(168));
  eq(karar('tikagrelor', null, { gecen: 120 }).durum, 'evet'); eq(karar('prasugrel', null, { gecen: 144 }).durum, 'hayir');
  const c = karar('klopidogrel', null, { gecen: 0 }); eq(c.enErken, sonra(120)); eq(c.muhafazakarEnErken, sonra(168));
});
t('Girişim türü', () => {
  eq(karar('apiksaban', 'yuksek', { girisim: 'derinBlok', gecen: 48 }).durum, 'hayir'); eq(karar('apiksaban', 'yuksek', { girisim: 'kateterCekme', gecen: 48 }).durum, 'hayir');
  Object.keys(A.ILAC).forEach((i) => eq(karar(i, 'yuksek', { girisim: 'yuzeyelBlok', gecen: 0 }).durum, 'evet'));
});
t('Eksik veri', () => {
  const k = karar('rivaroksaban', 'dusuk', { hasta: {}, gecen: 24 }); eq(k.durum, 'hayir'); eq(k.enErken, sonra(30)); assert(k.uyarilar.length);
  eq(karar('apiksaban', null, { gecen: 40 }).enErken, sonra(72));
});
t('Kombinasyon', () => {
  const g = A.degerlendir([{ ilac: 'aspirin', doz: 'dusuk', sonDoz }, { ilac: 'klopidogrel', sonDoz }, { ilac: 'dmah', doz: 'dusuk', sonDoz }], normal, 'epidural', sonra(24));
  eq(g.durum, 'hayir'); eq(g.enErken, sonra(120)); eq(g.muhafazakarEnErken, sonra(168)); assert(g.kombinasyonKaynagi);
  const e = A.degerlendir([{ ilac: 'aspirin', doz: 'dusuk', sonDoz }], normal, 'spinal', sonDoz); eq(e.durum, 'evet'); eq(e.enErken, null);
});
t('Politika', () => {
  const c = A.degerlendirTek({ ilac: 'klopidogrel', sonDoz }, {}, 'spinal', sonDoz, { aralikliSatirlardaAltSinir: false });
  eq(c.enErken, sonra(168)); eq(c.muhafazakarEnErken, null);
  const v = A.degerlendirTek({ ilac: 'varfarin', sonDoz }, { inrNormal: true }, 'spinal', sonra(72), { vkaINRNormalseGunSartiYok: false });
  eq(v.durum, 'hayir'); eq(v.enErken, sonra(120));
});
console.log(n + ' test grubu geçti');
