// node tools/test-pediatrik-doz.js — pediatrik doz hesabının birim testleri
const a=require('assert'),{hesap,metin,m2,oku}=require('../assets/js/pediatrik-doz.js');
const d=o=>Object.assign({b:'kg',u:'mg',hi:null,mn:null,mx:null,a0:null,a1:null,w0:null,w1:null},o),h=(kg,ay,boy)=>({kg,ay:ay??null,m2:m2(kg,boy||null)});
const t=(x,y)=>{const r=hesap(d(x),y);return r.durum==='tamam'?metin(d(x),r).ana:r.durum};
a.equal(t({lo:2.5,hi:3.5,a0:36,a1:204},h(20,60)),'50–70 mg');
a.equal(t({lo:2.5,hi:3.5,a0:36,a1:204},h(10,12)),'disi');
a.equal(t({lo:10,u:'mcg',mx:1000},h(12)),'120 µg');           // arrest adrenalin
a.equal(t({lo:10,u:'mcg',mx:1000},h(120)),'1 mg');            // üst sınır
a.equal(t({lo:.02,mn:.1,mx:.5},h(3)),'0,1 mg');               // atropin alt sınır
a.equal(t({lo:.02,mn:.1,mx:.5},h(40)),'0,5 mg');
a.equal(t({lo:7.5,w0:0,w1:10},h(10)),'75 mg');                // parasetamol 10 kg sınırı
a.equal(t({lo:15,w0:10,w1:50},h(10)),'disi');
a.equal(t({lo:15,w0:10,w1:50},h(10.5)),'158 mg');
a.equal(t({b:'sabit',lo:150,u:'mcg',a0:6,a1:72},h(12)),'yas'); // sabit doz yaş ister
a.equal(t({b:'sabit',lo:150,u:'mcg',a0:6,a1:72},h(null,24)),'150 µg');
a.equal(t({lo:1,a0:0,a1:1},h(3)),'yas');
a.equal(t({b:'m2',lo:50,hi:100,mx:100},h(12,24,88)),'27,1–54,2 mg');
a.equal(t({lo:1},h(null)),'yok');
a(Math.abs(m2(20,110)-.7817)<.001&&Math.abs(m2(20,null)-87/110)<1e-9);
a.equal(oku('12,5'),12.5);a.equal(oku('1.2.3'),null);a.equal(oku('-3'),null);
a.equal(metin(d({u:'mcg',per:'dk'}),{lo:.24,hi:12}).ek,'0,0144–0,72 mg/sa');
console.log('pediatrik doz: tamam');
