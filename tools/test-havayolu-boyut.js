// node tools/test-havayolu-boyut.js — tüp, LMA ve bleyd hesabının sınaması (veri, üretilmiş sayfadan okunur)
const a=require('assert'),fs=require('fs'),path=require('path'),{hesap,kateter}=require('../assets/js/havayolu-boyut.js');
const html=fs.readFileSync(path.join(__dirname,'../tup-lma-bleyd-boyutu/index.html'),'utf8');
const V=JSON.parse(html.match(/id="tb-veri">(.*?)<\/script>/s)[1]);
const G=1/30.4375,h=(ay,kg=null,boy=null,cin=null)=>hesap(V,{ay,kg,boy,cin}),no=t=>t.map(r=>r[0]).join('/');
let s;
// eksik bilgi: tahmin yapılmaz
s=h(null);a.equal(s.tup.eksik,'yas');a.equal(s.lma.eksik,'kilo');a.equal(s.bleyd.eksik,'yas');
a.equal(h(6).tup.eksik,'kilo');a.equal(h(null,16).tup.eksik,'yas');a.equal(h(5*G).tup.eksik,'kilo');
// yenidoğan ağırlık tablosu
for(const [kg,id,cm] of [[.5,2.5,5.5],[.8,2.5,6],[1,2.5,6.5],[1.1,3,7],[1.8,3,7.5],[1.9,3.5,8],[2.5,3.5,8.5],[3.2,3.5,9],[4.2,3.5,9]]){
  s=h(1*G,kg);a.equal(s.tup.kafsiz,id,kg);a.equal(s.tup.agiz[0],cm,kg);a.equal(s.tup.burun[0],cm+1);a.equal(s.tup.kafli,kg>=3?3:null);a.equal(s.bleyd.no,'0')}
a.equal(h(1*G,.4).tup.agiz,null);a.equal(h(1*G,5).tup.agiz,null);        // tablo dışı ağırlıkta derinlik yok
a.equal(h(null,2).grup,'yd');a.equal(h(2,2.5).grup,'yd');a.equal(h(28*G,4).grup,'cocuk');
// kaflı çizelge sınırları ve Duracher formülüyle uyum (aşağı yuvarlama)
for(const [ay,id] of [[7.9,3],[8,3.5],[23.9,3.5],[24,4],[48,4.5],[72,5],[96,5.5],[120,6],[144,6.5],[168,7],[191,7]])a.equal(h(ay,20).tup.kafli,id,ay);
for(let y=1;y<16;y++)a.equal(h(y*12).tup.kafli,Math.floor((y/4+3.5)*2)/2,y);
for(const [y,id] of [[1,4],[2,4.5],[3,4.5],[4,5],[5,5],[6,5.5],[7,5.5],[8,null]])a.equal(h(y*12).tup.kafsiz,id,y);
a.deepEqual(h(48).tup.agiz,[14,15]);a.equal(h(48).tup.burun[0],17);a.equal(h(6,7).tup.agiz[0],11.5);
a.equal(h(48,16,102).tup.boyla,14.5);a.equal(h(48,16,104.5).tup.boyla,14.5);a.equal(h(96,25,130).tup.boyla,17.5);a.equal(h(180,60,190).tup.boyla,undefined);
// erişkin
s=h(480,70,175,'e');a.deepEqual(s.tup.e,[7,8]);a.equal(s.tup.boyla,22.5);a.equal(s.clt.fr,41);a.equal(s.clt.cm,29.5);a.equal(s.bleyd.no,'3');
a.equal(h(480,60,160,'k').clt.fr,35);a.equal(h(480,60,165,'k').clt.fr,37);a.equal(h(480,60,170,'e').clt.fr,39);a.equal(h(480,60,165).clt,undefined);a.equal(h(120,30,140,'e').clt,undefined);
// LMA / i-gel: sınırda iki boy da gösterilir, boşluk yoktur
for(const [kg,l,i] of [[1.5,'1',''],[3,'1','1'],[5,'1/1½','1/1,5'],[8,'1½','1,5'],[11,'2','1,5/2'],[16,'2','2'],[25,'2½','2/2,5'],[32,'3','2,5/3'],[55,'4','3/4'],[75,'5','4'],[90,'5','4/5'],[120,'6','5']]){s=h(480,kg);a.equal(no(s.lma.lma),l,kg);a.equal(no(s.lma.igel),i,kg)}
for(let kg=2;kg<=300;kg+=.1){s=h(480,kg).lma;a(s.lma.length&&s.igel.length,kg)}
a.equal(h(480,null,null,'k').lma.cin,'k');a.equal(h(60,18,null,'k').lma.cin,null);
// bleyd
for(const [ay,n] of [[2,'1'],[35,'1'],[36,'2'],[119,'2'],[120,'3'],[191,'3']])a.equal(h(ay,10).bleyd.no,n,ay);
// aspirasyon kateteri
a.deepEqual([kateter(2.5,true).fr,kateter(3,true).fr,kateter(3.5,true).fr],[5,6,6]);a.deepEqual([4,5,6,7,8].map(x=>kateter(x).fr),[6,6,8,10,12]);a.equal(kateter(3).oran,56);
console.log('havayolu boyut: tamam');
