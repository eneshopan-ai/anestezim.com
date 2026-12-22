/* Antibiyotik renal / CRRT doz motoru. Doz verisi tools/antibiyotik.py'den gelir (#ab-veri).
   Hesap işlevleri DOM'dan bağımsızdır; test: node tools/test-antibiyotik.js. Hasta verisi saklanmaz ve gönderilmez. */
(function(){
  function oku(s){s=String(s==null?'':s).trim().replace(',','.');return /^\d+(\.\d+)?$/.test(s)?parseFloat(s):null}

  /* Devine ideal ağırlık; düzeltilmiş = ideal + 0,4 × (gerçek − ideal) */
  function agirliklar(kg,boy,cins){
    var r={tbw:kg,ibw:null,adj:null,bki:null};
    if(kg&&boy){
      r.bki=kg/Math.pow(boy/100,2);
      if(cins){r.ibw=(cins==='e'?50:45.5)+2.3*(boy/2.54-60);if(r.ibw>0)r.adj=r.ibw+0.4*(kg-r.ibw);else r.ibw=null}
    }
    return r;
  }
  /* Cockcroft-Gault (mL/dk) */
  function cg(yas,w,scr,cins){return (140-yas)*w/(72*scr)*(cins==='k'?0.85:1)}
  /* CKD-EPI 2021, ırksız (mL/dk/1,73 m²) */
  function ckdepi(yas,scr,cins){
    var k=cins==='k'?0.7:0.9,a=cins==='k'?-0.241:-0.302;
    return 142*Math.pow(Math.min(scr/k,1),a)*Math.pow(Math.max(scr/k,1),-1.2)*Math.pow(0.9938,yas)*(cins==='k'?1.012:1);
  }
  function bsa(kg,boy){return Math.sqrt(kg*boy/3600)} /* Mosteller */
  /* CrCl ağırlığı (Nebraska kuralı): gerçek < ideal ise gerçek; >%120 ideal ise düzeltilmiş; aksi halde ideal */
  function crclAgirlik(a,secim){
    if(secim==='tbw'||a.ibw==null)return{w:a.tbw,tur:'tbw'};
    if(secim==='ibw')return{w:a.ibw,tur:'ibw'};
    if(secim==='adj')return{w:a.adj,tur:'adj'};
    if(a.tbw<=a.ibw)return{w:a.tbw,tur:'tbw'};
    return a.tbw>1.2*a.ibw?{w:a.adj,tur:'adj'}:{w:a.ibw,tur:'ibw'};
  }
  /* efluent (L/saat) = diyalizat + replasman + net UF (mL/saat) */
  function efluent(qd,qr,uf){var t=(qd||0)+(qr||0)+(uf||0);return t?t/1000:null}

  /* bantlar: [alt, üst|null, metin]; alt dahil, üst hariç */
  function bant(bantlar,v){
    if(v==null||!bantlar)return null;
    for(var i=0;i<bantlar.length;i++){var b=bantlar[i];if(v>=b[0]&&(b[1]==null||v<b[1]))return b}
    return null;
  }
  /* metindeki bütün "a–b mg/kg" ifadelerini mg'a çevirir */
  function kiloDoz(metin,kg){
    var re=/(\d+(?:\.\d+)?)(?:\s*[–-]\s*(\d+(?:\.\d+)?))?\s*mg\/kg(\/(?:gün|day))?/g,m,r=[];
    if(!kg)return r;
    var yuv=function(v){return v>=100?Math.round(v/5)*5:Math.round(v)};
    while((m=re.exec(metin)))r.push({lo:yuv(m[1]*kg),hi:m[2]?yuv(m[2]*kg):null,gun:!!m[3]});
    return r;
  }
  /* Northwestern sütunu: 1, 2, 3, 4+ L/sa (en yakın) */
  function akisSutun(e){return e<1.5?1:e<2.5?2:e<3.5?3:4}
  /* Nebraska sütunu: diyalizat 1, 2, 3–4 L/sa */
  function qdSutun(q){return q<1.5?1:q<2.5?2:3}
  /* FDA sefiderokol efluent tablosu: [üst sınır|null, doz] */
  function eflBant(rows,e){for(var i=0;i<rows.length;i++)if(rows[i][0]==null||e<rows[i][0])return rows[i][1];return null}

  /* Bir ilaç için hastaya uyan satırlar.
     h: {rrt:'yok'|'hd'|'crrt', crcl, egfr, efl, qd, mod} — efl ve qd L/saat.
     Dönüş: [{src, tur, satirlar:[[endikasyon, doz, yükleme]], bilgi:[anahtar]}] */
  function secim(ilac,h){
    var out=[];
    if(h.rrt==='crrt'){
      ilac.crrt.forEach(function(k){
        var r={src:k.src,tur:k.tip,satirlar:[],bilgi:[]};
        if(k.tip==='genel')r.satirlar=k.rows.map(function(x){return[x[0],x[1],null]});
        else if(k.tip==='efl'){if(h.efl==null)r.bilgi.push('eflGir');else r.satirlar=[['',eflBant(k.rows,h.efl),null]]}
        else if(k.tip==='akis'){
          if(h.efl==null)r.bilgi.push('eflGir');
          else{var i=akisSutun(h.efl);r.sutun=i;r.satirlar=k.rows.map(function(x){return[x[0],x[1][i],null]});if(h.efl<0.75||h.efl>4.5)r.bilgi.push('eflDis')}
        }else{
          if(h.mod!=='CVVHD')return;
          if(h.qd==null)r.bilgi.push('qdGir');
          else{var j=qdSutun(h.qd);r.sutun=j;r.satirlar=k.rows.map(function(x){return[x[0],x[2][j],x[1]]});if(h.qd<0.75||h.qd>4.5)r.bilgi.push('eflDis')}
        }
        out.push(r);
      });
      return out;
    }
    ilac.crcl.forEach(function(k){
      var r={src:k.src,tur:'bant',basis:k.basis,satirlar:[],bilgi:[]};
      if(h.rrt==='hd'){
        if(k.hd){r.tur='hd';r.satirlar=k.hd.map(function(x){return[x[0],x[1],null]})}
        else if(k.rows.every(function(x){return x[1].length===1})){r.tur='hd';r.satirlar=k.rows.map(function(x){return[x[0],x[1][0][2],null]});r.bilgi.push('hdAyarsiz')}
        else r.bilgi.push('hdYok');
      }else{
        var v=k.basis==='egfr'?h.egfr:h.crcl;
        /* doz ayarı olmayan tek bantlı ilaç, böbrek değeri girilmeden de gösterilir */
        var duz=k.rows.every(function(x){return x[1].length===1});
        if(v==null&&!duz){r.bilgi.push(k.basis==='egfr'?'egfrGir':'crclGir')}
        else k.rows.forEach(function(x){var b=duz?x[1][0]:bant(x[1],Math.max(0,Math.round(v)));if(b){r.satirlar.push([x[0],b[2],null]);r.bant=[b[0],b[1]]}});
      }
      out.push(r);
    });
    return out;
  }

  var api={oku:oku,agirliklar:agirliklar,cg:cg,ckdepi:ckdepi,bsa:bsa,crclAgirlik:crclAgirlik,efluent:efluent,bant:bant,kiloDoz:kiloDoz,akisSutun:akisSutun,qdSutun:qdSutun,eflBant:eflBant,secim:secim};
  if(typeof module!=='undefined'&&module.exports){module.exports=api;return}

  /* ------------------------------------------------------------ arayüz */
  var kok=document.getElementById('ab'),veri=document.getElementById('ab-veri');if(!kok||!veri)return;
  var V=JSON.parse(veri.textContent),T=V.t,en=document.documentElement.lang.indexOf('en')===0;
  var $=function(i){return document.getElementById(i)};
  var el=function(t,c,x){var e=document.createElement(t);if(c)e.className=c;if(x!=null)e.textContent=x;return e};
  var sayi=function(v,b){return v.toLocaleString(en?'en-GB':'tr-TR',{maximumFractionDigits:b==null?0:b})};
  /* veri metinlerinde ondalık nokta kullanılır; Türkçede virgüle çevrilir (binlik "12.500" korunur) */
  var onda=function(s){return en?s:String(s).replace(/(\d)\.(\d{1,2})(?!\d)/g,'$1,$2')};
  var form=$('ab-form'),son=$('ab-sonuc'),q=$('ab-q'),bos=$('ab-bos'),hata=$('ab-hata');
  var alan={yas:[18,120],kg:[30,300],boy:[120,230],scr:[0.1,25],crcl:[0,300],qd:[0,8000],qr:[0,8000],uf:[0,1000],mlkg:[5,80]};
  var kartlar=[].slice.call(kok.querySelectorAll('.pd-i[data-id]'));
  var ilac={};V.ilac.forEach(function(d){ilac[d.id]=d});

  function oku1(k,yanlis){
    var i=$('ab-'+k),bos1=i.value.trim()==='',v=bos1?null:oku(i.value),al=alan[k];
    if(k==='scr'&&$('ab-birim').value==='umol')al=[9,2200];
    var k1=!bos1&&(v===null||v<al[0]||v>al[1]);
    i.setAttribute('aria-invalid',k1?'true':'false');
    if(k1){yanlis.push(T.h[k]);return null}
    return v;
  }
  var radyo=function(n){var r=form.querySelector('input[name="'+n+'"]:checked');return r?r.value:''};

  function durum(){
    var y=[],yas=oku1('yas',y),kg=oku1('kg',y),boy=oku1('boy',y),scr=oku1('scr',y),elle=oku1('crcl',y),cins=radyo('cins'),rrt=radyo('rrt')||'yok';
    var h={rrt:rrt,crcl:null,egfr:null,efl:null,qd:null,mod:$('ab-mod').value,kg:kg,elle:false};
    var a=agirliklar(kg,boy,cins);h.a=a;
    if(scr!=null&&$('ab-birim').value==='umol')scr=scr/88.4;
    if(yas!=null&&scr!=null&&cins){
      h.egfr=ckdepi(yas,scr,cins);
      if(kg){var w=crclAgirlik(a,$('ab-agr').value);h.w=w;h.crcl=cg(yas,w.w,scr,cins);h.crclTbw=cg(yas,kg,scr,cins)}
    }
    if(elle!=null){h.crcl=elle;h.elle=true}
    if(rrt==='crrt'){
      var qd=oku1('qd',y),qr=oku1('qr',y),uf=oku1('uf',y),mlkg=oku1('mlkg',y);
      h.efl=efluent(qd,qr,uf);
      if(h.efl==null&&mlkg!=null&&kg)h.efl=mlkg*kg/1000;
      if(qd!=null&&qd>0)h.qd=qd/1000;
      else if(h.mod==='CVVHD'&&h.efl!=null)h.qd=h.efl;
    }
    hata.textContent=y.join(' ');hata.hidden=!y.length;
    return h;
  }

  function kutu(k,v,alt){var d=el('div','ab-k');d.appendChild(el('span',null,k));d.appendChild(el('b',null,v));if(alt)d.appendChild(el('small',null,alt));return d}
  function ozet(h){
    son.textContent='';
    var g=el('div','ab-kutular');
    g.appendChild(kutu(T.crcl,h.crcl!=null?sayi(h.crcl)+' mL/'+T.dk:'—',h.elle?T.elle:h.w?sayi(h.w.w,1)+' kg ('+T.ag[h.w.tur]+')':T.crclGerek));
    g.appendChild(kutu('eGFR (CKD-EPI 2021)',h.egfr!=null?sayi(h.egfr):'—','mL/'+T.dk+'/1,73 m²'.replace(',',en?'.':',')));
    g.appendChild(kutu(T.ibw,h.a.ibw!=null?sayi(h.a.ibw,1)+' kg':'—',h.a.ibw!=null?T.adj+': '+sayi(h.a.adj,1)+' kg':T.boyGerek));
    if(h.rrt==='crrt')g.appendChild(kutu(T.efl,h.efl!=null?sayi(h.efl,2)+' L/'+T.sa:'—',h.efl!=null&&h.kg?sayi(h.efl*1000/h.kg,1)+' mL/kg/'+T.sa:T.eflGerek));
    else g.appendChild(kutu(T.bki,h.a.bki!=null?sayi(h.a.bki,1):'—','kg/m²'));
    son.appendChild(g);
    var u=[];
    if(h.rrt==='crrt'){u.push(T.u.ilk,T.u.durdu);if(h.crcl!=null)u.push(T.u.crrtCrcl)}
    else if(h.rrt==='hd')u.push(T.u.hd);
    else if(h.crcl!=null){u.push(T.u.aki);if(h.crcl>=130)u.push(T.u.arc);if(h.crclTbw&&h.w&&h.w.tur!=='tbw'&&!h.elle&&sayi(h.crclTbw)!==sayi(h.crcl))u.push(T.u.tbw.replace('%1',sayi(h.crclTbw)))}
    u.forEach(function(x){son.appendChild(el('p','ab-uy',x))});
  }

  function dozKg(d,h){if(!h.kg)return null;return d.adj&&h.a.ibw!=null&&h.kg>1.2*h.a.ibw?h.a.adj:h.kg}
  function bantAd(b,basis){
    var u=(basis==='egfr'?'eGFR ':'CrCl ');
    if(b[0]===0&&b[1]==null)return T.bagimsiz;
    return b[1]==null?u+'≥'+b[0]:b[0]===0?u+'<'+b[1]:u+b[0]+'–'+(b[1]-1);
  }
  function baslik(r,h){
    var k=V.ref[r.src],s=k.ad;
    if(r.tur==='akis')s+=' · '+(r.sutun===4?'4+':r.sutun)+' L/'+T.sa+' '+T.sutunEfl;
    else if(r.tur==='qd')s+=' · '+(r.sutun===3?'3–4':r.sutun)+' L/'+T.sa+' '+T.sutunQd;
    else if(r.tur==='efl'||r.tur==='genel')s+=' · CRRT';
    else if(r.tur==='hd')s+=' · '+T.hd;
    else if(r.bant&&r.satirlar.length)s+=' · '+bantAd(r.bant,r.basis);
    return s;
  }
  function kartYaz(k,h){
    var d=ilac[k.dataset.id],kut=k.querySelector('.ab-hasta'),tam=k.querySelector('.ab-tam');
    kut.textContent='';
    var hazir=h.rrt!=='yok'||h.crcl!=null||h.egfr!=null;
    kut.hidden=!hazir;
    if(k._hazir!==hazir){tam.open=!hazir;k._hazir=hazir}
    if(!hazir)return;
    var liste=secim(d,h),kg=dozKg(d,h);
    kut.appendChild(el('h4',null,T.buHasta));
    if(!liste.length)kut.appendChild(el('p','ab-yok',h.rrt==='crrt'?T.crrtYok:T.bantYok));
    liste.forEach(function(r){
      var s=el('div','ab-src');s.appendChild(el('p','ab-src-b',baslik(r,h)));
      if(r.satirlar.length){
        var ul=el('ul');
        r.satirlar.forEach(function(x){
          var li=el('li');if(x[0])li.appendChild(el('span','ab-end',x[0]));
          li.appendChild(el('b',null,onda(x[1])));
          kiloDoz(x[1],kg).forEach(function(m){li.appendChild(el('small','ab-mg','≈ '+sayi(m.lo)+(m.hi!=null?'–'+sayi(m.hi):'')+' mg'+(m.gun?'/'+T.gun:'')+' ('+sayi(kg,1)+' kg)'))});
          if(x[2])li.appendChild(el('small','ab-mg',T.yukleme+': '+onda(x[2])));
          ul.appendChild(li);
        });
        s.appendChild(ul);
      }
      r.bilgi.forEach(function(b){s.appendChild(el('p','ab-yok',T.b[b]))});
      kut.appendChild(s);
    });
  }
  function guncelle(){
    var h=durum(),crrt=h.rrt==='crrt';
    $('ab-crrt').hidden=!crrt;
    ozet(h);kartlar.forEach(function(k){kartYaz(k,h)});
  }
  var sade=function(s){return s.toLocaleLowerCase('tr').replace(/ı/g,'i').normalize('NFD').replace(/[\u0300-\u036f]/g,'')};
  var qler=kartlar.map(function(e){return{e:e,q:sade(e.dataset.q)}});
  function ara(){
    var s=sade(q.value.trim()),n=0,gor=[];
    qler.forEach(function(k){var g=!s||k.q.indexOf(s)>-1;k.e.hidden=!g;if(g){n++;gor.push(k.e)}});
    qler.forEach(function(k){if(k.e._ara){k.e.open=false;k.e._ara=false}});
    if(s&&n<=2)gor.forEach(function(e){if(!e.open){e.open=true;e._ara=true}});
    kok.querySelectorAll('.pd-g').forEach(function(g){g.hidden=!g.querySelector('.pd-i:not([hidden])')});
    bos.hidden=n>0;
  }
  form.addEventListener('input',guncelle);form.addEventListener('change',guncelle);
  form.addEventListener('submit',function(e){e.preventDefault()});
  form.addEventListener('reset',function(){setTimeout(guncelle,0)});
  q.addEventListener('input',ara);
  kok.addEventListener('click',function(e){if(e.target.closest('.cite a'))$('ab-kay').open=true});
  function kaynakAc(){if(/^#k\d+$/.test(location.hash)){$('ab-kay').open=true;var e=$(location.hash.slice(1));if(e)e.scrollIntoView()}}
  window.addEventListener('hashchange',kaynakAc);kaynakAc();
  guncelle();ara();
})();
