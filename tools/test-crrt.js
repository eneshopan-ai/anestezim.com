/* node tools/test-crrt.js — CRRT hesap ve karar kuralları */
const a=require('assert'),C=require('../assets/js/ybu-crrt.js');
const yak=(x,y,t=0.05)=>a(Math.abs(x-y)<=t,`${x} ≈ ${y} olmalı`);
const h=(o={})=>C.hesap({s:{},cihaz:'multi',...o}),var_=(r,k)=>r.uyari.some(u=>u.k===k);
let r;

a.strictEqual(C.oku('72,5'),72.5);a.strictEqual(C.oku('7 2'),null);a.strictEqual(C.oku('-3'),null);

// 75 kg, varsayılan: CVVHD, sitrat, 25 mL/kg/saat; Qb ≥2,5×Qd koşuluyla
r=h({kg:75});a.strictEqual(r.mod,'CVVHD');a.strictEqual(r.ak,'sit');a.strictEqual(r.a.efl,1875);a.strictEqual(r.a.qd,1875);
a.strictEqual(r.a.qb,100);yak(r.a.cit,3*100*60/136);a(r.a.oran>=2.5&&r.a.ff<5);
r=h({kg:120,boy:190,cins:'e',agr:'g'});a.strictEqual(r.a.qb,130);

// Regiocit ön dilüsyondur, doza dahildir: 3×100×60/18 = 1000 mL/saat
r=h({kg:75,cihaz:'prisma'});a.strictEqual(r.mod,'CVVHDF');yak(r.a.cit,1000);yak(r.a.qd+r.a.post+r.a.cit,1875);
yak(r.a.ff,100*1000/(4200+1000));yak(r.a.etkin,25*6000/7000);yak(r.sure,480/21.4286,0.01);
r=h({kg:75,cihaz:'prisma',mod:'CVVHD'});a(var_(r,'regdf'));
r=h({kg:45,cihaz:'prisma',qb:150});a(r.a.tasma&&var_(r,'citfazla'));

// CVVH son dilüsyon, Hct %30, Qb 150: FF = 1875/6300 = %29,8
r=h({kg:75,mod:'CVVH',ak:'yok',pre:0,qb:150});yak(r.a.ff,29.76);a(var_(r,'ff'));
r=h({kg:75,mod:'CVVH',ak:'yok',pre:0});a(r.a.ff<=25&&r.a.qb>=200);
r=h({kg:75,mod:'CVVH',ak:'yok'});yak(r.a.pre,937.5);yak(r.a.post,937.5);yak(r.a.ff,100*1875/(8400+937.5));

// akım toplamı her mod ve antikoagülanda efluente eşittir
for(const mod of ['CVVH','CVVHD','CVVHDF'])for(const ak of ['sit','hep','yok'])for(const cihaz of ['prisma','multi'])for(const nuf of [0,150]){
  r=h({kg:80,mod,ak,cihaz,nuf});const f=r.a;yak(f.qd+f.pre+f.post+(f.reg?f.cit:0)+nuf,f.efl,0.01);a(!f.tasma);
}

// ağırlık: erkek 175 cm, 130 kg → Devine 70,5; düzeltilmiş 94,3
let g=C.agirlik({kg:130,boy:175,cins:'e'});a.strictEqual(g.tur,'d');yak(g.w,94.28,0.1);
a.strictEqual(C.agirlik({kg:70,boy:175,cins:'e'}).tur,'g');
yak(C.agirlik({kg:130,boy:175,cins:'e',agr:'i'}).w,70.46,0.1);
a(var_(h({kg:130}),'boygir'));a(var_(h({kg:95,boy:160}),'boygir'));a(var_(h({kg:130,boy:175,cins:'e'}),'obez'));

// antikoagülasyon ve HIT
a.strictEqual(h({s:{kanama:1}}).ak,'sit');a.strictEqual(h({s:{ahep:1}}).ak,'yok');a.strictEqual(h({s:{karaciger:1,kanama:1}}).ak,'yok');
a(var_(h({s:{hit:1},ak:'hep'}),'hithep'));a(var_(h({s:{hit:1}}),'hit'));
r=h({lak:3.4});a(r.risk&&r.cit===2.5&&r.ica==='0.35–0.40'&&var_(r,'sitrisk'));a(!h({lak:3.3}).risk);
a(var_(h({s:{sok:1}}),'laktat'));a(!var_(h({s:{sok:1},lak:2}),'laktat'));

// doz ve net UF
a(var_(h({kg:75,doz:35}),'yuksek'));a(var_(h({kg:75,doz:35,s:{k:1}}),'gecici'));a(var_(h({kg:75,doz:18}),'dusuk'));
a(!var_(h({kg:80,nuf:140}),'nufyuk'));a(var_(h({kg:80,nuf:141}),'nufyuk'));
a(var_(h({kg:80,nuf:50,s:{hipovol:1}}),'hipovol'));
r=h({kg:80,s:{yuk:1}}).uyari.find(u=>u.k==='nufoner');a.deepStrictEqual(r.v,[80,140]);
a(var_(h({kg:40,nuf:1000}),'ufdoz'));

// hiponatremi: Chen 2023 denklemi. Na 116→124, TBW 48 L, 24 saat, klirens 200 mL/dk ve 1200 mL/saat ön dilüsyon → ≈135 mmol/L
{const k=12*1.2/(12+1.2),p=1-Math.exp(-k*24/48);yak(116+8/p,135,0.6);}
r=h({kg:80,cins:'e',na:112});let u=r.uyari.find(x=>x.k==='hiponat');a(u&&u.v[0]>8);
{const p=1-Math.exp(-r.a.etkin*80/1000*24/48);a.strictEqual(u.v[1],Math.round(112+4/p));a.strictEqual(u.v[2],Math.round(112+6/p));yak(r.na24,112+28*p);}
a(var_(r,'hiponasit'));a(!var_(h({kg:80,na:132}),'hiponat'));a(var_(h({kg:80,na:170}),'hipernat'));

// çözelti ve filtre
a.strictEqual(h({k:7}).siviK,'k02');a.strictEqual(h({k:4}).siviK,'k4');a.strictEqual(h({}).siviK,'k2');a.strictEqual(h({po4:2}).fos,true);a.strictEqual(h({po4:7}).fos,false);
const F=[{ad:'ST60',c:'prisma',an:true,w:11,a:50,b:180},{ad:'ST150',c:'prisma',an:true,w:30,a:100,b:450},{ad:'HF1400',c:'prisma',an:false,w:30,a:100,b:450},{ad:'AV1000',c:'multi',an:false,w:0,a:200,b:500}];
const fl=(g,q)=>C.filtreler(F,{s:{},...g},q).map(x=>x.ad);
a.deepStrictEqual(fl({cihaz:'prisma',kg:75},120),['ST150','HF1400']);a.deepStrictEqual(fl({cihaz:'prisma',kg:75,s:{acei:1}},120),['HF1400']);
a.deepStrictEqual(fl({cihaz:'multi',kg:75},120),[]);a.deepStrictEqual(fl({cihaz:'diger'},120),[]);
console.log('CRRT testleri geçti');
