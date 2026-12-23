// node tools/test-preop-ilac.js — önce python3 tools/build.py
const fs=require('fs'),path=require('path'),assert=require('assert');
const kok=path.join(__dirname,'..'),m=require('../assets/js/preop-ilac.js');
const marka=JSON.parse(fs.readFileSync(path.join(kok,'assets/data/preop-marka.json'),'utf8'));
let say=0;const ok=(k,...a)=>{assert.ok(k,...a);say++};
for(const [dosya,en] of [['preoperatif-ilac-kesme/index.html',0],['en/preoperatif-ilac-kesme/index.html',1]]){
  const h=fs.readFileSync(path.join(kok,dosya),'utf8');
  const kural={};for(const x of h.matchAll(/<article class="pi-r" id="r-([^"]+)">(.*?)<\/article>/gs))kural[x[1]]=x[2];
  const coz=s=>s.replace(/&#x27;/g,"'").replace(/&quot;/g,'"').replace(/&gt;/g,'>').replace(/&lt;/g,'<').replace(/&amp;/g,'&');
  const ilac=[];for(const x of h.matchAll(/<details class="pi-i (\w+)" data-n="(\d+)" data-k="([^"]+)"(?: data-q="([^"]*)")?><summary><h3>(.*?)<\/h3>(?:<i>(.*?)<\/i>)?/g))
    ilac[+x[2]]={d:x[1],k:x[3],ad:coz(x[5]),q:m.sade(coz(x[5])+' | '+(x[6]?coz(x[6]):'')+' | '+(x[4]||''))};
  ok(ilac.length>1300);
  ilac.forEach((i,n)=>{ // her ilacın kuralı var ve rengi kuralla aynı
    ok(i&&kural[i.k],'kural yok '+n);ok(kural[i.k].includes('class="pi-f '+i.d+'"'),i.ad);ok(/href="#k\d+"/.test(kural[i.k]),'kaynaksız '+i.k)});
  for(const [k,v] of Object.entries(kural)){for(const c of v.matchAll(/href="#(k\d+)"/g))ok(h.includes('id="'+c[1]+'"'),k);ok(!/[{}]/.test(v.replace(/data-gun="[^"]*"/,'')),k)
    const g=/data-gun="([^"]*)"/.exec(v);if(g)for(const [,n] of JSON.parse(coz(g[1])))ok(Number.isInteger(n)&&n>0&&n<=90,k)}
  marka.forEach(b=>b.slice(1).forEach(n=>ok(n===-1||ilac[n],b[0])));
  // arama: [soru, beklenen durum]
  const bul=s=>{const r=m.ara(ilac.map(i=>i.q),marka,s);return Object.keys(r.no).map(n=>ilac[n])};
  for(const [s,d,ad] of [['coraspin','devam','aspirin'],['PLAVIX','kes','lopidogrel'],['eliquis','kes','pi'],['jardiance','kes','mpagliflozin'],['coumadin','kes','arfarin'],['parol','devam','aracetamol|arasetamol'],
    ['yasmin','kes','thinyl|tinil'],['lustral','devam','ertralin'],['euthyrox','devam','evot'],['humira','kes','dalimumab'],['ritalin','kes','eti|ethyl'],['İBUPROFEN','kes','buprofen'],['zeytin otu yok',null]]){
    const r=bul(s);if(d===null){ok(r.length===0,s);continue}
    ok(r.some(i=>i.d===d&&new RegExp(ad,'i').test(i.ad)),s+' -> '+r.map(i=>i.ad+':'+i.d).slice(0,5))}
  const yas=bul('yasmin');ok(yas.every(i=>i.d==='kes'),'yasmin yalnız kırmızı');
}
ok(m.ilkGun('2027-03-30',7).toISOString().slice(0,10)==='2027-03-23');ok(m.ilkGun('2027-01-03',5).toISOString().slice(0,10)==='2026-12-29');ok(m.ilkGun('',5)===null);
ok(m.sade('IŞIK İğne')==='isik igne');
console.log(say+' denetim geçti');
