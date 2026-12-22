// node tools/test-blok-ilac.js — sinir bloğu enjektör hesabı: örnekler + her blokta tüm seçenekler
const a=require('assert'),fs=require('fs'),path=require('path'),{hazirla,sinir,oner,doz}=require('../assets/js/blok-ilac.js');
const y=(x,e)=>a.ok(Math.abs(x-e)<1e-6,`${x} != ${e}`);
let r=hazirla({stok:5,hedef:2.5,v:20,n:1,adj:{d:4,a:4}});y(r.la,10);y(r.adj,1);y(r.sf,9);y(r.mg,50);y(r.toplam,20);
r=hazirla({stok:5,hedef:5,v:20,n:1,adj:{pml:5,a:1000}});y(r.la,20);y(r.adj,.1);y(r.doz,100);y(r.sf,0);y(r.toplam,20.1);a.ok(r.tasma);
r=hazirla({stok:7.5,hedef:5,v:15,n:2});y(r.la,20);y(r.sf,10);y(r.mg,150);y(r.birim,15);a.ok(!r.tasma);
const lido={kg:4.5,mx:300,kge:7,mxe:500},bupi={kg:2,mx:150};
y(sinir(lido,50),225);y(sinir(lido,50,true),350);y(sinir(lido,100,true),500);y(sinir(bupi,50),100);y(sinir(bupi,NaN),150);y(sinir({kg:null,mx:400},70),400);
let q0=oner({vd:25,vmin:20,n:1,c:.5,cs:[.25,.375,.5],mx:100});a.deepStrictEqual(q0,{v:25,c:.375,sigdi:true});
q0=oner({vd:30,vmin:10,n:2,c:.25,cs:[.25],mx:100});a.deepStrictEqual(q0,{v:20,c:.25,sigdi:true});
a.strictEqual(oner({vd:20,vmin:20,n:1,c:.5,cs:[.5],mx:50}).sigdi,false);
y(doz({d:100,kgd:1.5},50),75);y(doz({d:100,kgd:1.5},80),100);y(doz({d:100,kgd:1.5},NaN),100);y(doz({pml:5},50,20),100);
const V=JSON.parse(fs.readFileSync(path.join(__dirname,'../sinir-blogu-ilac-hazirlama/index.html'),'utf8').match(/id="bi-veri">(.*?)<\/script>/s)[1]);
let n=0;
for(const [id,b] of Object.entries(V.b)){
  a.ok(b.v[0]<=b.vd&&b.vd<=b.v[1],id+' hacim');a.ok(b.nd<=b.n,id);
  for(const [la,cs] of Object.entries(V.der[b.s])){
    const c0=b.c[la]||V.guc[b.g][la];
    a.ok(cs.includes(c0)||b.s==='kucuk',`${id} ${la} başlangıç derişimi ${c0}`);
    /* açılıştaki seçim doz sınırını aşmamalı */
    if(cs.includes(c0))a.ok(b.vd*b.nd*c0*10<=V.la[la].mx||la==='lido'||la==='prilo',`${id} ${la} başlangıç dozu sınırı aşıyor`);
    for(const c of cs){const st=V.la[la].st.find(x=>x>=c*10);a.ok(st,`${id} ${la} ${c} ampul yok`);
      for(const k of ['',...b.adj]){const q=hazirla({stok:st,hedef:c*10,v:b.vd,n:b.nd,adj:k?V.adj[k]:null});
        y(q.mg,b.vd*b.nd*c*10);y(q.la+q.sf+q.adj,q.toplam);a.ok(q.sf>=0&&q.toplam>=b.vd*b.nd-1e-6);n++}}
  }
}
/* 40–120 kg: otomatik seçim sınırı aşmamalı ya da sığmadığını bildirmeli */
let sigmayan=0;
for(const [id,b] of Object.entries(V.b))for(const [la,cs] of Object.entries(V.der[b.s]))for(const kg of [40,50,70,120])for(const n of [b.nd,b.n]){
  let ust=b.c[la]||V.guc[b.g][la];if(!cs.includes(ust))ust=cs[cs.length-1];
  const mx=sinir(V.la[la],kg),o=oner({vd:b.vd,vmin:b.v[0],n,c:ust,cs,mx});
  if(o.sigdi)a.ok(o.v*n*o.c*10<=mx+1e-6&&o.v>=b.v[0],`${id} ${la} ${kg}`);else{sigmayan++;if(process.env.LISTE)console.log(id,la,kg,n)}}
console.log('sığmayan otomatik seçim:',sigmayan);
console.log('blok ilaç: tamam,',Object.keys(V.b).length,'blok,',n,'karışım');
