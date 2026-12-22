/* Beyin ölümü sayfası: tik sayaçları, apne testi kararı ve kiloya bağlı dozlar (içerik: tools/beyin_olumu.py).
   Ölçüt: AAN/AAP/CNS/SCCM 2023 (solunum yok, pH <7,30, PaCO₂ ≥60 ve bazalden ≥20 mmHg yüksek).
   Hasta bilgisi saklanmaz ve gönderilmez. */
(function(){
  var EN=typeof document!=='undefined'&&document.documentElement.lang.indexOf('en')===0,T=function(a,b){return EN?b:a};
  function oku(s){s=String(s||'').trim().replace(',','.');return /^\d+(\.\d*)?$|^\.\d+$/.test(s)?parseFloat(s):null}
  function yaz(v){var s=v>=100?String(Math.round(v)):String(parseFloat(v.toPrecision(3)));return EN?s:s.replace('.',',')}
  var bazalUygun=function(ph,co){return ph>=7.35&&ph<=7.45&&co>=35&&co<=45};
  /* g: {hazir: tüm ön koşul ve hazırlık tikleri, olay: null|'yok'|'solunum'|'instabil', ph0, co0, ph1, co1}
     dönüş: 'negatif' | 'hazirdegil' | 'bekle' | 'gaz' | 'uyumlu' | 'surdur' | 'yarim'
     Solunum görülmesi her durumda testi bitirir; eksik ön koşulla ya da bozuk bazal gazla "uyumlu" denmez. */
  function karar(g){
    if(g.olay==='solunum')return 'negatif';
    if(!g.hazir||g.ph0==null||g.co0==null||!bazalUygun(g.ph0,g.co0))return g.olay==='instabil'?'yarim':'hazirdegil';
    if(!g.olay)return 'bekle';
    if(g.ph1==null||g.co1==null)return g.olay==='instabil'?'yarim':'gaz';
    if(g.ph1<7.30&&g.co1>=60&&g.co1-g.co0>=20)return 'uyumlu';
    return g.olay==='instabil'?'yarim':'surdur';
  }
  /* h: 'k:lo:hi:mL' (kg başına) ya da 'd:lo:hi:mg/h' (µg/kg/dk → mg/saat) */
  function doz(h,kg){
    var p=h.split(':'),c=p[0]==='d'?kg*0.06:kg,lo=yaz(p[1]*c),hi=p[2]?yaz(p[2]*c):''; /* tek değer = üst sınır */
    return (hi?lo+'–'+hi:'≤ '+lo)+' '+(p[3]==='mg/h'?T('mg/saat','mg/h'):p[3]);
  }
  if(typeof module!=='undefined'&&module.exports){module.exports={karar:karar,doz:doz,oku:oku};return}

  var kok=document.getElementById('bo');if(!kok)return;
  var $=function(i){return document.getElementById(i)},hepsi=function(s,e){return [].slice.call((e||kok).querySelectorAll(s))};
  var apne=$('bo-apne'),sonuc=$('bo-sonuc'),kutular=hepsi('.bo-tik input'),olaylar=hepsi('[name=bo-olay]');
  var METIN={
    hazirdegil:[T('Teste hazır değil','Not ready to test'),T('1 ve 2. adımdaki tüm maddeleri işaretleyin ve uygun bazal kan gazını yazın.','Tick every item in steps 1 and 2 and enter a suitable baseline blood gas.')],
    bekle:[T('Teste başlanabilir','Ready to start'),T('Hastayı ayırıp süreyi başlatın, ardından 4. adımda durumu seçin.','Disconnect, start the timer, then choose what happened in step 4.')],
    gaz:[T('Kan gazını yazın','Enter the blood gas'),T('8–10. dakikada alınan pH ve PaCO₂ değerlerini 5. adıma girin.','Enter the pH and PaCO₂ taken at 8–10 minutes in step 5.')],
    uyumlu:[T('Apne testi beyin ölümüyle uyumlu','Apnoea test consistent with brain death'),T('Hastayı ventilatöre bağlayın. Tanı tek başına bu testle konmaz; muayene, bekleme süresi ve iki hekimin kararı gerekir.','Reconnect the ventilator. The test alone is not the diagnosis; examination, observation interval and the authorised physicians’ decision are required.')],
    surdur:[T('Ölçüt henüz karşılanmadı','Criterion not met yet'),T('Hasta stabilse testi sürdürün ve en geç 2 dakikada bir kan gazı alın. Sürdürülemiyorsa ventilatöre bağlayıp daha uzun süreyle yineleyin.','If stable, continue and repeat the blood gas at least every 2 minutes. If not possible, reconnect and repeat with a longer test.')],
    negatif:[T('Test negatif: solunum var','Negative: breathing present'),T('Beyin ölümü ölçütü karşılanmıyor. Hastayı hemen ventilatöre bağlayın.','Brain death criteria are not met. Reconnect the ventilator immediately.')],
    yarim:[T('Test tamamlanamadı','Test not completed'),T('Kan gazı alıp hastayı hemen ventilatöre bağlayın. Koşulları düzeltip yineleyin ya da destekleyici teste geçin.','Take a blood gas and reconnect the ventilator at once. Optimise and repeat, or go to ancillary testing.')]
  };
  function alan(id,en,cok,uy,ad){
    var i=$(id),bos=i.value.trim()==='',v=bos?null:oku(i.value),hata=!bos&&(v===null||v<en||v>cok);
    i.setAttribute('aria-invalid',hata?'true':'false');
    if(hata)uy.push(ad+' '+yaz(en)+'–'+yaz(cok)+T(' arasında olmalı.',' is the accepted range.'));
    return hata?null:v;
  }
  function goster(id,u){var e=$(id);e.textContent=u.join(' ');e.hidden=!u.length}
  function guncelle(){
    hepsi('.bo-say').forEach(function(s){
      var k=hepsi('[data-grup='+s.dataset.say+'] input'),n=k.filter(function(x){return x.checked}).length;
      s.textContent=n+'/'+k.length;s.classList.toggle('tamam',n===k.length);
    });
    var u0=[],u1=[],g={ph0:alan('bo-ph0',6.5,8,u0,'pH'),co0:alan('bo-co0',10,150,u0,'PaCO₂'),ph1:alan('bo-ph1',6.5,8,u1,'pH'),co1:alan('bo-co1',10,250,u1,'PaCO₂')};
    if(g.ph0!=null&&g.co0!=null&&!bazalUygun(g.ph0,g.co0))u0.push(T('Bazal değerler uygun değil: önce PaCO₂ 35–45 mmHg ve pH 7,35–7,45 sağlanmalı.','Baseline not suitable: first reach PaCO₂ 35–45 mmHg and pH 7.35–7.45.'));
    goster('bo-uy0',u0);goster('bo-uy1',u1);
    g.hazir=hepsi('[data-grup=ao] input,[data-grup=ah] input').every(function(x){return x.checked});
    var o=olaylar.filter(function(x){return x.checked})[0];g.olay=o?o.value:null;
    var d=karar(g),li=[];
    if(d==='uyumlu'||d==='surdur'||(d==='yarim'&&g.hazir&&g.ph1!=null&&g.co1!=null&&g.co0!=null)){
      var f=g.co1-g.co0;
      li=[[g.ph1<7.30,'pH '+(EN?g.ph1.toFixed(2):g.ph1.toFixed(2).replace('.',','))+T(' (gereken <7,30)',' (needs <7.30)')],[g.co1>=60,'PaCO₂ '+yaz(g.co1)+T(' mmHg (gereken ≥60)',' mmHg (needs ≥60)')],[f>=20,T('Bazalden fark ','Change from baseline ')+(f<0?'−':'')+(f===0?'0':yaz(Math.abs(f)))+T(' mmHg (gereken ≥20)',' mmHg (needs ≥20)')]];
    }
    var ek=d==='surdur'&&(g.co1>=60||g.co1-g.co0>=20)?T(' Türkiye ölçütü (≥60 veya ≥20 artış) karşılanıyor; değerlendirme hekimler kurulunundur.',' The Turkish criterion (≥60 or a ≥20 rise) is met; the decision rests with the authorised physicians.'):'';
    if(sonuc.dataset.d!==d||sonuc.dataset.k!==JSON.stringify([li,ek])){
      sonuc.dataset.d=d;sonuc.dataset.k=JSON.stringify([li,ek]);
      sonuc.querySelector('b').textContent=METIN[d][0];sonuc.querySelector('p').textContent=METIN[d][1]+ek;
      var ul=sonuc.querySelector('ul');ul.textContent='';ul.hidden=!li.length;
      li.forEach(function(x){var e=document.createElement('li');e.className=x[0]?'ok':'yok';e.textContent=(x[0]?'✓ ':'✗ ')+x[1];ul.appendChild(e)});
    }
  }

  /* Süre: arka planda da doğru kalması için saatten hesaplanır */
  var bas=0,son=0,is=null,not=$('bo-saatnot'),ilk=not.textContent,asama=0,dugme=$('bo-basla');
  var iki=function(n){return(n<10?'0':'')+n};
  function ciz(){
    var s=bas?Math.floor(((son||Date.now())-bas)/1000):0;$('bo-sure').textContent=iki(Math.floor(s/60))+':'+iki(s%60);
    var a=s>=600?2:s>=480?1:0;
    if(bas&&!son&&a!==asama){asama=a;not.textContent=a===1?T('8. dakika: kan gazını alın.','8 minutes: take the blood gas.'):T('10. dakika: ölçüt karşılanmadıysa ve hasta stabilse 2 dakikada bir kan gazıyla sürdürün.','10 minutes: if the criterion is not met and the patient is stable, continue with a gas every 2 minutes.')}
  }
  function etiket(t){dugme.querySelector('span').textContent=t}
  function sifirSaat(){clearInterval(is);is=null;bas=son=asama=0;not.textContent=ilk;etiket(T('Süreyi başlat','Start timer'));ciz()}
  dugme.addEventListener('click',function(){
    if(bas&&!son){son=Date.now();clearInterval(is);etiket(T('Yeniden başlat','Restart'));not.textContent=T('Süre durduruldu.','Timer stopped.');ciz();return}
    sifirSaat();bas=Date.now();var d=new Date();
    not.textContent=T('Başlangıç ','Started ')+iki(d.getHours())+':'+iki(d.getMinutes())+T('. Kan gazı 8–10. dakikada.','. Blood gas at 8–10 minutes.');
    etiket(T('Durdur','Stop'));is=setInterval(ciz,500);ciz();
  });
  $('bo-sil').addEventListener('click',function(){
    hepsi('input',apne).forEach(function(i){if(i.type==='text')i.value='';else i.checked=false});sifirSaat();guncelle();
  });

  function kilo(){
    var u=[],v=alan('bo-kg',30,250,u,T('Kilo','Weight'));goster('bo-uykg',u);
    hepsi('output[data-h]').forEach(function(o){var m=v?doz(o.dataset.h,v):'';o.textContent=m&&m.charAt(0)!=='≤'?'= '+m:m});
  }
  $('bo-kg').addEventListener('input',kilo);
  apne.addEventListener('input',guncelle);kutular.forEach(function(k){k.addEventListener('change',guncelle)});
  kok.addEventListener('click',function(e){if(e.target.closest('.cite a'))$('bo-kay').open=true});
  if(/^#k\d+$/.test(location.hash)){$('bo-kay').open=true;var h=$(location.hash.slice(1));if(h)h.scrollIntoView()}
  guncelle();kilo();ciz();
})();
