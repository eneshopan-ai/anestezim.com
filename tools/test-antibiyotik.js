// node tools/test-antibiyotik.js
const a=require('assert'),m=require('../assets/js/ybu-antibiyotik.js');
const y=(x,z,t)=>a(Math.abs(x-z)<(t||0.1),x+' ≠ '+z);
y(m.cg(60,72,1,'e'),80);            // (140-60)*72/72
y(m.cg(60,72,1,'k'),68);
y(m.ckdepi(50,0.9,'e'),104.0,0.6);
y(m.ckdepi(50,0.7,'k'),105.3,0.6);
const w=m.agirliklar(70,175,'e');y(w.ibw,70.46);
a.equal(m.crclAgirlik(w,'oto').tur,'tbw');
a.equal(m.crclAgirlik(m.agirliklar(80,175,'e'),'oto').tur,'ibw');
const o=m.agirliklar(120,170,'e');a.equal(m.crclAgirlik(o,'oto').tur,'adj');y(o.adj,o.ibw+0.4*(120-o.ibw));
a.equal(m.crclAgirlik(m.agirliklar(120,null,'e'),'oto').tur,'tbw');
y(m.efluent(1500,500,100),2.1,1e-9);a.equal(m.efluent(0,0,0),null);
const b=[[50,null,'A'],[30,50,'B'],[0,30,'C']].map(x=>[x[0],x[1],x[2]]);
a.equal(m.bant(b,50)[2],'A');a.equal(m.bant(b,49)[2],'B');a.equal(m.bant(b,0)[2],'C');a.equal(m.bant(b,null),null);
a.deepEqual(m.kiloDoz('15–20 mg/kg q12h',80),[{lo:1200,hi:1600,gun:false}]);
a.deepEqual(m.kiloDoz('2.5 mg/kg q24h',80),[{lo:200,hi:null,gun:false}]);
a.equal(m.kiloDoz('7.5–10 mg/kg q12h veya 15–20 mg/kg q24h',80).length,2);
a.equal(m.kiloDoz('8–12 mg/kg/gün, q6–12h',80)[0].gun,true);
a.deepEqual(m.kiloDoz('2 g q8h',80),[]);
a.equal(m.oku('72,5'),72.5);a.equal(m.oku('-1'),null);
a.deepEqual([m.akisSutun(0.5),m.akisSutun(1.5),m.akisSutun(3.4),m.akisSutun(9)],[1,2,3,4]);

/* gerçek veriyle: tools/antibiyotik_veri.py */
const cp=require('child_process');
const veri=JSON.parse(cp.execFileSync('python3',['-c',"import json,sys;sys.path.insert(0,'tools');import antibiyotik_veri as v;print(json.dumps(v.ILAC))"],{cwd:__dirname+'/..',maxBuffer:1e8}));
const tr=x=>Array.isArray(x)&&x.length===2&&x.every(s=>typeof s==='string')?x[0]:Array.isArray(x)?x.map(tr):x&&typeof x==='object'?Object.fromEntries(Object.entries(x).map(([k,v])=>[k,k==='rows'||k==='hd'?v&&v.map(r=>Array.isArray(r)?r.map(tr):r):tr(v)])):x;
const bul=id=>{const d=veri.find(x=>x.id===id);return d};
const doz=(id,h,src)=>{const r=m.secim(bul(id),h).find(r=>r.src===src);return r.satirlar.map(s=>Array.isArray(s[1])?s[1][0]:s[1])};
const h=o=>Object.assign({rrt:'yok',crcl:null,egfr:null,efl:null,qd:null,mod:'CVVHDF'},o);
a.deepEqual(doz('cefepime',h({crcl:80}),'vumc'),['2 g q8h']);
a.deepEqual(doz('cefepime',h({crcl:49.6}),'vumc'),['2 g q8h']);   // 50'ye yuvarlanır
a.deepEqual(doz('cefepime',h({crcl:49}),'vumc'),['1 g q8h']);
a.deepEqual(doz('cefepime',h({crcl:9}),'vumc'),['1 g q24h']);
a.deepEqual(doz('cefepime',h({rrt:'crrt',efl:2}),'nw'),['1 g q8h (TDM)','1 g q8h (TDM)']);
a.deepEqual(doz('meropenem',h({rrt:'crrt',efl:1}),'nw'),['500 mg q8h']);
a.deepEqual(doz('cefiderocol',h({rrt:'crrt',efl:2}),'f_fdc'),['1.5 g q12h']);
a.deepEqual(doz('cefiderocol',h({rrt:'crrt',efl:3}),'f_fdc'),['2 g q12h']);
a.deepEqual(doz('cefiderocol',h({rrt:'crrt',efl:4.1}),'f_fdc'),['2 g q8h']);
a(!m.secim(bul('meropenem'),h({rrt:'crrt',efl:2,mod:'CVVHDF'})).some(r=>r.src==='nmc'));  // CVVHD tablosu yalnız CVVHD'de
a.deepEqual(doz('meropenem',h({rrt:'crrt',efl:2,qd:2,mod:'CVVHD'}),'nmc'),['500 mg q6h','2 g q8h']);
a.deepEqual(doz('linezolid',h({}),'vumc'),['600 mg q12h']);       // ayar gerektirmeyen ilaç CrCl'siz gösterilir
a.equal(m.secim(bul('cefepime'),h({}))[0].bilgi[0],'crclGir');
for(const d of veri)for(const c of[0,4,5,9,10,14,15,16,29,30,31,49,50,51,59,60,89,90,120,130,150,151,250])
  for(const r of m.secim(d,h({crcl:c,egfr:c})))a(r.satirlar.length===d.crcl.find(k=>k.src===r.src).rows.length,d.id+' '+c);
for(const d of veri)for(const e of[0.5,1,2,3,4,6])for(const mod of['CVVH','CVVHD','CVVHDF'])
  for(const r of m.secim(d,h({rrt:'crrt',efl:e,qd:e,mod})))a(r.satirlar.length&&r.satirlar.every(s=>s[1]),d.id+' '+r.src);
a.deepEqual(doz('amikacin',h({crcl:20}),'nmr'),['5 mg/kg q24h veya 10 mg/kg q48h; düzeye göre']);
a(doz('vancomycin',h({crcl:10}),'nmr')[0].indexOf('q12h')<0);   // düşük CrCl'de sabit q12h gösterilmez
a(doz('gentamicin',h({crcl:20}),'nmr')[0].indexOf('q24h')<0);
// Türkçe sayfada q8h, ×1, → gibi kısaltma kalmamalı
const metin=JSON.parse(cp.execFileSync('python3',['-c',"import json,sys;sys.path.insert(0,'tools');import antibiyotik as a,antibiyotik_veri as v;t=lambda x:[a.acik(x[0])] if isinstance(x,tuple) and len(x)==2 and all(isinstance(i,str) for i in x) else [a.acik(x)] if isinstance(x,str) else sum((t(i) for k,i in x.items() if k in ('rows','hd','yuk','not_','crcl','crrt')),[]) if isinstance(x,dict) else sum(map(t,x),[]) if isinstance(x,(list,tuple)) else [];print(json.dumps(t(v.ILAC)))"],{cwd:__dirname+'/..',maxBuffer:1e8}));
a.deepEqual(metin.filter(s=>/q\d|×|→|\bHD\b|\(TDM\)/.test(s)),[]);
a(metin.includes('4.5 g, 8 saatte bir'));
console.log('antibiyotik motoru: tamam ('+veri.length+' ilaç)');
