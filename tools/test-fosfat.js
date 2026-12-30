// node tools/test-fosfat.js — fosfat çizelgesinin sınaması (eşik ve dozlar üretilmiş sayfadan okunur)
const a=require('assert'),fs=require('fs'),path=require('path'),{bul,sayi}=require('../assets/js/ybu-fosfat.js');
for(const [d,o] of [['',','],['en/','.']]){
  const html=fs.readFileSync(path.join(__dirname,'..',d,'ybu-fosfat-replasmani/index.html'),'utf8');
  const tr=[...html.matchAll(/<tr role="row" id="fs-(\w+)"([^>]*)>(.*?)<\/tr>/gs)];
  const B=tr.map(m=>{const x=m[2].match(/data-mg="(.*?)" data-mm="(.*?)" data-dahil="(.)"/);return x?{mg:+x[1],mm:+x[2],dahil:x[3]==='1'}:{}});
  const ad=(v,b)=>{const i=bul(B,v,b);return i<0?null:tr[i][1]};
  for(const [v,n] of [[.5,'ciddi'],[.99,'ciddi'],[1,'orta'],[1.99,'orta'],[2,'hafif'],[2.49,'hafif'],[2.5,'normal'],[4.5,'normal'],[4.51,'hafifyuksek'],[5.5,'hafifyuksek'],[5.6,'yuksek'],[20,'yuksek'],[21,null],[0,null],[NaN,null]])a.equal(ad(v,'mg'),n,'mg '+v);
  for(const [v,n] of [[.31,'ciddi'],[.32,'orta'],[.64,'orta'],[.65,'hafif'],[.8,'hafif'],[.81,'normal'],[1.45,'normal'],[1.46,'hafifyuksek'],[1.78,'hafifyuksek'],[1.79,'yuksek'],[7,null]])a.equal(ad(v,'mm'),n,'mm '+v);
  // belgedeki hazırlama ve hız değerleri
  const bek={ciddi:['20 mmol (20 mL)','480 + 20 = 500 mL','41,7 mL/','80 + 20 = 100 mL','8,3 mL/','1,67 mmol/'],orta:['15 mmol (15 mL)','235 + 15 = 250 mL','20,8 mL/','85 + 15 = 100 mL','8,3 mL/','1,25 mmol/'],hafif:['10 mmol (10 mL)','90 + 10 = 100 mL','8,3 mL/','0,83 mmol/']};
  for(const m of tr)if(bek[m[1]])for(const x of bek[m[1]])a(m[3].includes(x.replace(',',o)),m[1]+' '+x);else a(!/\d mL/.test(m[3]),m[1]);
}
a.equal(sayi('1,5'),1.5);a.equal(sayi('0.9'),.9);a(isNaN(sayi('1,5x')));a(isNaN(sayi('')));
console.log('fosfat: tamam');
