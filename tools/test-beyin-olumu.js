// node tools/test-beyin-olumu.js — apne testi kararı ve kiloya bağlı dozların birim testleri
const a=require('assert'),{karar,doz,oku}=require('../assets/js/beyin-olumu.js');
const t=o=>karar(Object.assign({hazir:true,olay:'yok',ph0:7.4,co0:40,ph1:7.2,co1:65},o));
a.equal(t({}),'uyumlu');
a.equal(t({co1:60}),'uyumlu');                    // sınır: 60 ve +20
a.equal(t({co1:59.9}),'surdur');
a.equal(t({co0:45,co1:64}),'surdur');             // ≥60 ama artış 19
a.equal(t({co0:35,co1:56}),'surdur');             // artış 21 ama <60
a.equal(t({ph1:7.30}),'surdur');                  // pH <7,30 olmalı
a.equal(t({ph1:null}),'gaz');
a.equal(t({olay:null}),'bekle');
a.equal(t({hazir:false}),'hazirdegil');           // eksik ön koşulla uyumlu denmez
a.equal(t({co0:50,co1:75}),'hazirdegil');         // bazal uygun değil
a.equal(t({ph0:7.30}),'hazirdegil');
a.equal(t({co0:null}),'hazirdegil');
a.equal(t({olay:'solunum'}),'negatif');           // solunum her şeyin önünde
a.equal(t({olay:'solunum',hazir:false}),'negatif');
a.equal(t({olay:'instabil'}),'uyumlu');           // kesilmeden önceki gaz ölçütü karşılıyor
a.equal(t({olay:'instabil',co1:50}),'yarim');
a.equal(t({olay:'instabil',ph1:null,co1:null}),'yarim');
a.equal(t({olay:'instabil',hazir:false}),'yarim');
a.equal(doz('k:20:30:mL',70),'1400–2100 mL');
a.equal(doz('d:10::mg/h',70),'≤ 42 mg/saat');       // 10 µg/kg/dk × 70 kg
a.equal(doz('d:0.04:0.19:mg/h',70),'0,168–0,798 mg/saat');
a.equal(oku('7,25'),7.25);a.equal(oku('7.2.5'),null);a.equal(oku(''),null);
console.log('beyin-olumu: tamam');
