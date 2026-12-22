/* Pediatrik ilaç dozları: satırların data-* değerlerinden (tools/pediatrik_doz.py) hastaya özel dozu hesaplar.
   Hasta bilgisi saklanmaz ve gönderilmez. */
(function(){
  var EN=typeof document!=='undefined'&&document.documentElement.lang.indexOf('en')===0,T=function(a,b){return EN?b:a};
  var BIRIM={mcg:'µg',U:T('Ü','U'),mU:T('mÜ','mU')},PER={dk:T('dk','min'),sa:T('sa','h'),gun:T('gün','day')};

  function oku(s){s=String(s||'').trim().replace(',','.');return /^\d*\.?\d+$|^\d+\.$/.test(s)?parseFloat(s):null}
  function yaz(v){ /* üç anlamlı basamak */
    var s=v>=100?String(Math.round(v)):String(parseFloat(v.toPrecision(3)));
    return EN?s:s.replace('.',',');
  }
  function m2(kg,boy){return !kg?null:boy?Math.sqrt(kg*boy/3600):(4*kg+7)/(kg+90)}
  /* d: satır verisi, h: {kg, ay, m2}; dönüş {durum:'yok'|'disi'|'yas'|'tamam', lo, hi, sinir} */
  function hesap(d,h){
    var yasli=d.a0!=null,kilolu=d.w0!=null;
    if(yasli&&h.ay!=null&&(h.ay<d.a0||h.ay>=d.a1))return{durum:'disi'};
    if(kilolu&&h.kg&&(h.kg<=d.w0||h.kg>d.w1))return{durum:'disi'};
    if(yasli&&h.ay==null)return{durum:'yas'}; /* yaş sınırı olan doz, yaş bilinmeden hesaplanmaz */
    var c=1;
    if(d.b==='kg')c=h.kg;else if(d.b==='m2')c=h.m2;
    if(!c||(kilolu&&!h.kg))return{durum:'yok'};
    var lo=d.lo*c,hi=(d.hi!=null?d.hi:d.lo)*c,sinir='';
    if(d.mx!=null&&hi>d.mx){hi=d.mx;sinir='mx';if(lo>d.mx)lo=d.mx}
    if(d.mn!=null&&lo<d.mn){lo=d.mn;sinir='mn';if(hi<d.mn)hi=d.mn}
    return{durum:'tamam',lo:lo,hi:hi,sinir:sinir};
  }
  function aralik(lo,hi,b){var a=yaz(lo),z=yaz(hi);return (a===z?a:a+'–'+z)+' '+b}
  function metin(d,r){
    if(d.u==='%')return{ana:T('%'+yaz(r.lo),yaz(r.lo)+'%'),ek:''};
    var p=d.per?'/'+PER[d.per]:'',lo=r.lo,hi=r.hi,u=d.u,ek='';
    if(u==='mcg'&&lo>=1000){lo/=1000;hi/=1000;u='mg'}
    else if(u==='mg'&&hi<0.1){lo*=1000;hi*=1000;u='mcg'}
    if(d.per==='dk'&&u==='mcg')ek=aralik(lo*0.06,hi*0.06,'mg/'+PER.sa);
    else if(u==='mcg'&&!d.per&&hi>=10)ek=aralik(lo/1000,hi/1000,'mg');
    else if(d.per==='dk'&&u==='mL')ek=aralik(lo*60,hi*60,'mL/'+PER.sa);
    return{ana:aralik(lo,hi,(BIRIM[u]||u)+p),ek:ek};
  }
  if(typeof module!=='undefined'&&module.exports){module.exports={hesap:hesap,metin:metin,m2:m2,oku:oku,yaz:yaz};return}

  var kok=document.getElementById('pd');if(!kok)return;
  var $=function(i){return document.getElementById(i)},kg=$('pd-kg'),ya=$('pd-yas'),yb=$('pd-yb'),boy=$('pd-boy'),alan=$('pd-m2'),uy=$('pd-uy'),q=$('pd-q'),bos=$('pd-bos');
  var satirlar=[].slice.call(kok.querySelectorAll('.pd-r')).map(function(e){
    var s=e.dataset,n=function(k){return s[k]==null?null:parseFloat(s[k])};
    return{e:e,o:e.querySelector('output'),d:{b:s.b,u:s.u,per:s.per,lo:n('lo'),hi:n('hi'),mn:n('mn'),mx:n('mx'),a0:n('a0'),a1:n('a1'),w0:n('w0'),w1:n('w1')}};
  });
  function alanOku(i,en,cok){ /* boş: null, geçersiz: undefined */
    var v=i.value.trim()===''?null:oku(i.value),hata=i.value.trim()!==''&&(v===null||v<en||v>cok);
    i.setAttribute('aria-invalid',hata?'true':'false');return hata?undefined:v;
  }
  function guncelle(){
    var k=alanOku(kg,0.4,150),carpan=parseFloat(yb.value),y=alanOku(ya,0,216/carpan),b=alanOku(boy,25,220),u=[];
    if(k===undefined)u.push(T('Kilo 0,4–150 kg arasında olmalı.','Weight must be between 0.4 and 150 kg.'));
    if(y===undefined)u.push(T('Yaş 0–18 yıl arasında olmalı.','Age must be between 0 and 18 years.'));
    if(b===undefined)u.push(T('Boy 25–220 cm arasında olmalı.','Height must be between 25 and 220 cm.'));
    var ay=y==null?null:y*carpan;
    if(k&&ay!=null){ /* yalnız yazım hatasını yakalayan kaba denetim */
      var bek=ay<12?3.5+ay*0.55:2*(ay/12)+8;
      if(k>bek*2.8||k<bek*0.45)u.push(T('Kilo ile yaş uyumsuz görünüyor; birimi ve değerleri denetleyin.','Weight and age look inconsistent; check the values and unit.'));
    }
    uy.textContent=u.join(' ');uy.hidden=!u.length;
    /* geçersiz yaş ya da boy varken eski/yanlış sonuç gösterilmez */
    var h=(y===undefined||b===undefined)?{kg:null,ay:null,m2:null}:{kg:k||null,ay:ay,m2:m2(k||null,b)};
    alan.textContent=h.m2?yaz(h.m2):'—';
    satirlar.forEach(function(s){
      var r=hesap(s.d,h),o=s.o;o.textContent='';
      s.e.classList.toggle('disi',r.durum==='disi');s.e.classList.toggle('var',r.durum==='tamam');
      if(r.durum==='tamam'){
        var m=metin(s.d,r),st=document.createElement('b');st.textContent=m.ana;o.appendChild(st);
        if(m.ek){var x=document.createElement('small');x.textContent=m.ek;o.appendChild(x)}
        if(r.sinir){var z=document.createElement('small');z.className='pd-sin';z.textContent=r.sinir==='mx'?T('üst sınır uygulandı','capped at maximum'):T('en düşük doz uygulandı','raised to minimum');o.appendChild(z)}
      }else o.textContent=r.durum==='disi'?T('bu yaş/kilo için değil','not for this age/weight'):r.durum==='yas'?T('yaş girin','enter age'):'—';
    });
  }
  var sade=function(s){return s.toLocaleLowerCase('tr').replace(/ı/g,'i').normalize('NFD').replace(/[\u0300-\u036f]/g,'')};
  var kartlar=[].slice.call(kok.querySelectorAll('.pd-i')).map(function(e){return{e:e,q:sade(e.dataset.q)}});
  function ara(){
    var s=sade(q.value.trim()),n=0,gor=[];
    kartlar.forEach(function(k){var g=!s||k.q.indexOf(s)>-1;k.e.hidden=!g;if(g){n++;gor.push(k.e)}});
    /* en çok iki sonuç kalınca kendiliğinden açılır; aramanın açtığı kartlar arama değişince kapanır */
    kartlar.forEach(function(k){if(k.e._ara){k.e.open=false;k.e._ara=false}});
    if(s&&n<=2)gor.forEach(function(e){if(!e.open){e.open=true;e._ara=true}});
    kok.querySelectorAll('.pd-g').forEach(function(g){g.hidden=!g.querySelector('.pd-i:not([hidden])')});
    bos.hidden=n>0;
  }
  [kg,ya,boy].forEach(function(i){i.addEventListener('input',guncelle)});yb.addEventListener('change',guncelle);
  q.addEventListener('input',ara);$('pd-form').addEventListener('submit',function(e){e.preventDefault()});
  /* kaynak numarasına basınca kapalı kaynak listesi açılır */
  function kaynakAc(){if(/^#k\d+$/.test(location.hash)){$('pd-kay').open=true;var e=$(location.hash.slice(1));if(e)e.scrollIntoView()}}
  kok.addEventListener('click',function(e){var a=e.target.closest('.cite a');if(a)$('pd-kay').open=true});
  window.addEventListener('hashchange',kaynakAc);kaynakAc();
  guncelle();ara();
})();
