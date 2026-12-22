/* CRRT: endikasyona göre filtre, mod ve başlangıç reçetesi. Metinler, ürünler ve iletiler tools/crrt.py'den gelir (#ms-veri).
   hesap() DOM'dan bağımsızdır; test: node tools/test-crrt.js. Hasta verisi saklanmaz ve gönderilmez. */
(function(){
  /* "72,5" ve "72.5" kabul edilir; tanınmayan yazım null */
  function oku(s){s=String(s==null?'':s).trim().replace(',','.');return /^\d+(\.\d+)?$/.test(s)?parseFloat(s):null}
  var yuk10=function(v){return Math.round(v/10)*10};

  function agirlik(g){
    var r={w:g.kg,tur:'g',bki:null,bilgi:null};
    if(!g.kg)return r;
    var ideal=null,duz=null;
    if(g.boy){
      r.bki=g.kg/Math.pow(g.boy/100,2);
      if(g.cins){ /* Devine; 152,4 cm altında taban değerin altına inmez */
        ideal=(g.cins==='e'?50:45.5)+0.9055*Math.max(0,g.boy-152.4);
        duz=ideal+0.4*(g.kg-ideal);
      }
    }
    var ist=g.agr||(r.bki>=30?'d':'g');
    if(ist==='g')return r;
    if(ideal===null){r.bilgi='boygir';return r}
    r.w=ist==='i'?ideal:duz;r.tur=ist;
    if(!g.agr)r.bilgi='obez';
    return r;
  }

  /* mL/saat akımlar. Regiocit (18 mmol/L) ön dilüsyon replasmanıdır ve doza dahildir;
     derişik sitratın küçük hacmi doza katılmaz ama filtre yüküne ve FF'ye girer. */
  function akim(a,qb){
    var E=a.doz*a.w,kal=E-a.nuf,cit=a.ak==='sit'?a.cit*qb*60/a.coz:0,reg=a.ak==='sit'&&a.coz<30;
    var r={qb:qb,efl:E,cit:cit,reg:reg,qd:0,pre:0,post:0,tasma:false,negatif:kal<=0};
    if(kal<0)kal=0;
    var rep=a.mod==='CVVH'?kal:a.mod==='CVVHDF'?kal/2:0;
    if(reg){
      if(cit>kal){r.tasma=true;r.efl=cit+a.nuf;kal=cit}
      r.post=Math.max(0,Math.max(rep,a.mod==='CVVH'?kal:0)-cit);
      r.qd=Math.max(0,kal-cit-r.post);
    }else{
      r.pre=rep*a.pre/100;r.post=rep-r.pre;r.qd=kal-rep;
    }
    var on=r.pre+cit,qp=qb*60*(1-a.hct/100),k=qb*60/(qb*60+on);
    r.ff=100*(on+r.post+a.nuf)/(qp+on);
    r.etkin=(r.qd+on+r.post+a.nuf)*k/a.w;
    r.oran=r.qd?qb*60/r.qd:null;
    return r;
  }

  function hesap(g){
    var s=g.s||{},u=[],ekle=function(k){u.push({k:k,v:[].slice.call(arguments,1)})};
    var sic=!!(s.k||s.asidoz||s.amonyak||s.li||s.met||s.eg||g.k>6.5);
    var risk=!!(s.karaciger||s.amonyak||s.met||g.lak>=3.4);
    var ak=g.ak||(s.ahep?'yok':(s.karaciger||s.amonyak)&&s.kanama?'yok':'sit');
    var coz=g.coz?+g.coz:g.cihaz==='prisma'?18:136,reg=ak==='sit'&&coz<30;
    var mod=g.mod||(reg||s.rabdo?'CVVHDF':'CVVHD');
    if(reg&&mod==='CVVHD'){mod='CVVHDF';ekle('regdf')}
    var doz=g.doz||25,nuf=g.nuf||0,ag=agirlik(g);
    var r={mod:mod,ak:ak,coz:coz,doz:doz,nuf:nuf,risk:risk,ag:ag,a:null,hctYok:!g.hct,
      ica:risk?'0.35–0.40':'0.25–0.35',cit:ak==='sit'?(g.cit||(risk?2.5:3)):0};

    if(s.hit&&ak==='hep')ekle('hithep');else if(s.hit)ekle('hit');
    if(s.hipovol&&nuf>0)ekle('hipovol');
    if(g.k>6.5)ekle('kacil');
    if(s.li||s.met||s.eg)ekle('zehir');
    if(s.acei)ekle('aceian');
    if(ak==='sit'&&risk)ekle('sitrisk');
    else if(ak==='sit'&&s.sok&&g.lak==null)ekle('laktat');
    if(s.sepsis)ekle('sepsis');
    if(s.kib)ekle('kib');
    if(doz>25)ekle(sic?'gecici':'yuksek');
    if(g.po4!=null&&g.po4<2.5)ekle('fosfat');

    if(g.kg){
      if(ag.bilgi==='obez')ekle('obez',ag.bki);
      else if(ag.bilgi==='boygir'||(!ag.bki||(ag.bki>=30&&!g.cins))&&g.kg>=100&&!g.agr)ekle('boygir');
      var a={mod:mod,ak:ak,coz:coz,cit:r.cit,doz:doz,w:ag.w,nuf:nuf,hct:g.hct||30,pre:g.pre!=null?g.pre:mod==='CVVH'&&ak!=='sit'?50:0};
      var qb=g.qb||(mod==='CVVH'&&!reg?200:ak==='sit'?100:150),f=akim(a,qb);
      /* kan akımı girilmediyse FF ≤%25 ve Qb ≥2,5×Qd olana dek en çok 300 mL/dk'ya yükseltilir */
      while(!g.qb&&qb<300&&!f.negatif&&(f.ff>25||(f.oran!==null&&f.oran<2.5))){
        var y=akim(a,qb+10);if(y.tasma)break;qb+=10;f=y;
      }
      r.a=f;r.nufkg=nuf/g.kg;r.sure=24*20/f.etkin;
      if(f.negatif)ekle('ufdoz');
      if(f.tasma)ekle('citfazla',f.cit);
      if(f.ff>25)ekle('ff',f.ff);
      if(f.oran!==null&&f.oran<2.5)ekle('oran',f.oran);
      if(f.etkin<20)ekle('dusuk',f.etkin);
      if(nuf>0&&r.nufkg>1.75)ekle('nufyuk',r.nufkg);
      if(nuf>0&&s.sok&&!s.hipovol)ekle('nufsok');
      if(s.yuk&&!nuf&&!s.hipovol)ekle('nufoner',yuk10(g.kg),yuk10(1.75*g.kg));
      if(g.na!=null){ /* tek kompartmanlı karışım, sıvı Na+K = 140 */
        var tbw=(g.cins==='e'?0.6:0.5)*ag.w,pay=1-Math.exp(-f.etkin*ag.w/1000*24/tbw),fark=(140-g.na)*pay;
        r.na24=g.na+fark;
        if(g.na<135&&fark>8){ekle('hiponat',fark,Math.round(g.na+4/pay),Math.round(g.na+6/pay));if(ak==='sit')ekle('hiponasit')}
        else if(g.na>145&&fark<-8)ekle('hipernat',-fark);
      }
    }
    r.siviK=(s.k||g.k>6)?'k02':g.k!=null&&g.k<=4.5?'k4':'k2';
    r.fos=g.po4==null?null:g.po4<=4.5;
    r.uyari=u;
    return r;
  }

  /* cihaza, kiloya, kan akımına ve ACE inhibitörüne uyan setler */
  function filtreler(liste,g,qb){
    return liste.filter(function(f){
      return f.c===g.cihaz&&(f.w===0||f.w>=30)&&(!g.kg||g.kg>f.w)&&(!qb||(qb>=f.a&&qb<=f.b))&&!(f.an&&g.s.acei);
    });
  }

  if(typeof module!=='undefined'&&module.exports){module.exports={oku:oku,agirlik:agirlik,akim:akim,hesap:hesap,filtreler:filtreler};return}

  var kok=document.getElementById('cr'),veri=document.getElementById('ms-veri');if(!kok||!veri)return;
  var V=JSON.parse(veri.textContent),T=V.t,en=document.documentElement.lang==='en';
  var $=function(id){return document.getElementById(id)};
  var kutular=[].slice.call(kok.querySelectorAll('.ms-chip input')),sonuc=$('ms-sonuc'),bar=$('ms-bar'),temizle=$('ms-temizle'),rx=$('recete'),liste=$('cr-liste'),hata=$('cr-hata');
  var alanlar={kg:[30,300],boy:[120,230],hct:[10,65],na:[90,200],k:[1,12],po4:[0.1,25],lak:[0,40],nuf:[0,1000],doz:[10,60],qb:[50,450],cit:[1.5,6],pre:[0,100]};
  var secimler=['cins','cihaz','mod','ak','coz','agr'],gorunur=false,hazir=false,metin='';
  var el=function(t,c,x){var e=document.createElement(t);if(c)e.className=c;if(x!=null)e.textContent=x;return e};
  function sayi(v,b){return v.toLocaleString(en?'en-GB':'tr-TR',{maximumFractionDigits:b==null?1:b})}
  var onda=function(s){return en?s:s.replace(/\./g,',')};
  /* ileti metinleri üretici dosyadaki güvenilir HTML'dir; yerlerine yalnız sayı girer */
  function ileti(x){return V.m[x.k][1].replace(/%([1-3])(?!\d)/g,function(t,n){return x.v[n-1]==null?t:(x.k==='ff'&&!en?'%':'')+sayi(x.v[n-1])+(x.k==='ff'&&en?'%':'')})}
  var duz=function(h){var d=el('div');d.innerHTML=h.replace(/<sup[\s\S]*?<\/sup>/g,'');return d.textContent};

  function girdi(){
    var g={s:{}},h=[];
    kutular.forEach(function(k){if(k.checked)g.s[k.value]=true});
    Object.keys(alanlar).forEach(function(k){
      var i=$('cr-'+k),v=oku(i.value),bos=i.value.trim()==='',yanlis=!bos&&(v===null||v<alanlar[k][0]||v>alanlar[k][1]);
      i.setAttribute('aria-invalid',yanlis?'true':'false');
      g[k]=bos||yanlis?null:v;if(yanlis)h.push(T.h[k]);
    });
    secimler.forEach(function(k){g[k]=$('cr-'+k).value});
    return{g:g,h:h};
  }

  function yaz(){
    var o=girdi(),g=o.g,sec=Object.keys(g.s),r=hesap(g),f=o.h.length?null:r.a;
    var dolu=sec.length>0||Object.keys(alanlar).some(function(k){return $('cr-'+k).value.trim()!==''})||['cins','mod','ak','coz','agr'].some(function(k){return $('cr-'+k).value!==''});
    hata.textContent=o.h.join(' ');hata.hidden=!o.h.length;temizle.hidden=!dolu;
    kok.querySelectorAll('.ms-grup').forEach(function(q){var n=q.querySelectorAll('input:checked').length,e=q.querySelector('.ms-say');if(e){e.hidden=!n;e.textContent=n+' '+T.sayi}});
    var kart=[].slice.call(kok.querySelectorAll('.cr-d'));
    kart.forEach(function(k){
      var var_=g.s[k.getAttribute('data-id')];k.hidden=sec.length>0&&!var_;
      if(var_&&!k._oto){k.open=true;k._oto=true}else if(!var_&&k._oto){k.open=false;k._oto=false}
    });

    /* sonuç paneli */
    sonuc.textContent='';
    var tehlike=r.uyari.filter(function(x){return V.m[x.k][0]==='d'}),uyari=r.uyari.filter(function(x){return V.m[x.k][0]==='u'});
    var akad=T[r.ak]+(r.ak==='sit'?' · '+(r.coz<30?T.reg:T.tsc):''),aknot=r.ak==='sit'?T.aksit.replace('%1',onda(r.ica)):r.ak==='hep'?T.akhep:g.s.ahep?T.akahep:'';
    var uygun=filtreler(V.f,g,f?f.qb:null);
    var b=el('div','ms-o');
    b.appendChild(el('p','ms-et',T.mod+' · '+T.doz));
    b.appendChild(el('p','ms-ana',r.mod));
    b.appendChild(el('p','cr-doz',sayi(r.doz)+' '+T.kgsa+(f?' = '+sayi(yuk10(f.efl),0)+' '+T.saat:'')));
    if(f){
      var q=el('div','cr-kut');
      [[T.qb,sayi(f.qb,0),T.dk],[T.qd,sayi(yuk10(f.qd),0),T.saat],[T.nuf,sayi(r.nuf,0),T.saat],[T.ff,(en?'':'%')+sayi(f.ff,0)+(en?'%':''),'']].forEach(function(x){
        var k=el('div');k.appendChild(el('small',null,x[0]));k.appendChild(el('b',null,x[1]));if(x[2])k.appendChild(el('i',null,x[2]));q.appendChild(k)});
      b.appendChild(q);
    }else if(!g.kg)b.appendChild(el('p','ms-not',T.kilo));
    b.appendChild(el('p','ms-et ms-yol',T.filtre));
    b.appendChild(el('p','ms-sinif',T.std));
    if(uygun.length){var l=el('ul','ms-ur');uygun.forEach(function(x){l.appendChild(el('li',null,x.ad))});b.appendChild(l)}
    b.appendChild(el('p','ms-et ms-yol',T.ak));
    b.appendChild(el('p','ms-sinif',akad));
    if(aknot)b.appendChild(el('p','ms-not',aknot));
    sonuc.appendChild(b);
    [[tehlike,T.dur,' ms-yasak'],[uyari,T.dikkat,'']].forEach(function(x){
      if(!x[0].length)return;
      var d=el('div','ms-uy'+x[2]);d.appendChild(el('b',null,x[1]));var z=el('ul');
      x[0].forEach(function(m){var li=el('li');li.innerHTML=ileti(m);z.appendChild(li)});d.appendChild(z);sonuc.appendChild(d);
    });

    /* reçete */
    rx.hidden=!f;metin='';liste.textContent='';
    if(f){
      var sat=[],ek=function(ad,deger,not){sat.push([ad,deger,not||''])};
      if(sec.length)ek(T.endikasyon,sec.map(function(k){return V.ad[k]}).join(', '));
      ek(T.agirlik,sayi(r.ag.w)+' kg',T.ag[r.ag.tur]);
      ek(T.mod,r.mod);
      ek(T.filtre,uygun.length?uygun.map(function(x){return x.ad}).join(' / '):T.std,uygun.length?T.std:'');
      ek(T.qb,sayi(f.qb,0)+' '+T.dk);
      if(f.qd>=5)ek(T.qd,sayi(yuk10(f.qd),0)+' '+T.saat);
      if(f.pre>=5)ek(T.pre,sayi(yuk10(f.pre),0)+' '+T.saat);
      if(f.post>=5)ek(T.post,sayi(yuk10(f.post),0)+' '+T.saat);
      if(r.ak==='sit'){
        ek(f.reg?T.reg:T.tsc,sayi(yuk10(f.cit),0)+' '+T.saat,sayi(r.cit)+' mmol/L; '+(f.reg?T.regn:T.tscn));
      }
      ek(T.nuf,sayi(r.nuf,0)+' '+T.saat,sayi(r.nufkg,2)+' '+T.kgsa);
      ek(T.eff,sayi(yuk10(f.efl),0)+' '+T.saat,sayi(f.efl/r.ag.w)+' '+T.kgsa);
      ek(T.etkin,sayi(f.etkin)+' '+T.kgsa,r.sure<=24?T.sure+': '+sayi(Math.ceil(r.sure),0)+' '+T.gun:'');
      ek(T.ff,(en?'':'%')+sayi(f.ff)+(en?'%':''),r.hctYok?T.varsay:'Hct '+(en?'':'%')+sayi(g.hct)+(en?'%':''));
      ek(T.ak,akad,aknot);
      if(r.ak==='sit')ek(T.ca,T.can);
      ek(T.cozelti,[T.bik].concat(r.ak==='sit'?[T.cayok]:[],[T[r.siviK]],r.fos===null?[]:[r.fos?T.fos:T.fosyok]).join('; '));
      ek(T.kat,T.katn);
      ek(T.izlem,T.izl+(r.ak==='sit'?'; '+T.izs:''));
      ek(T.degis,T.degisn);
      sat.forEach(function(x){
        var d=el('div',x[1].length>48?'cr-uz':null);d.appendChild(el('dt',null,x[0]));var v=el('dd');v.appendChild(el('b',null,x[1]));if(x[2])v.appendChild(el('small',null,x[2]));d.appendChild(v);liste.appendChild(d)});
      var not=tehlike.concat(uyari).map(function(m){return duz(ileti(m))});
      if(not.length){
        var n=el('div','cr-not');n.appendChild(el('dt',null,T.notlar));var dd=el('dd'),ul=el('ul');not.forEach(function(x){ul.appendChild(el('li',null,x))});dd.appendChild(ul);n.appendChild(dd);liste.appendChild(n);
      }
      metin=[T.baslik].concat(sat.map(function(x){return x[0]+': '+x[1]+(x[2]?' ('+x[2]+')':'')}),not.length?[T.notlar+':'].concat(not.map(function(x){return '- '+x})):[],[T.altbilgi]).join('\n');
    }
    bar.querySelector('small').textContent=r.mod+' · '+T[r.ak];
    bar.querySelector('b').textContent=f?sayi(yuk10(f.efl),0)+' '+T.saat+' · Qb '+sayi(f.qb,0):sayi(r.doz)+' '+T.kgsa;
    bar.classList.toggle('dur',tehlike.length>0);hazir=dolu;barYaz();
  }
  /* Telefonda sonuç ekranın altında kalırken özet alt şeritte görünür */
  function barYaz(){bar.hidden=!hazir||gorunur}
  function konum(){var g=sonuc.getBoundingClientRect().top<window.innerHeight-90;if(g!==gorunur){gorunur=g;barYaz()}}
  window.addEventListener('scroll',konum,{passive:true});window.addEventListener('resize',konum);

  kutular.forEach(function(k){k.addEventListener('change',yaz)});
  Object.keys(alanlar).forEach(function(k){$('cr-'+k).addEventListener('input',yaz)});
  secimler.forEach(function(k){$('cr-'+k).addEventListener('change',yaz)});
  $('cr-form').addEventListener('submit',function(e){e.preventDefault()});
  temizle.addEventListener('click',function(){
    kutular.forEach(function(k){k.checked=false});Object.keys(alanlar).forEach(function(k){$('cr-'+k).value=''});
    secimler.forEach(function(k){if(k!=='cihaz')$('cr-'+k).value=''});yaz();kutular[0].focus();
  });
  $('cr-kopya').addEventListener('click',function(){
    var y=this.querySelector('span'),es=y.textContent,son=function(t){y.textContent=t;setTimeout(function(){y.textContent=es},1600)};
    if(navigator.clipboard)navigator.clipboard.writeText(metin).then(function(){son(T.kop)},function(){son(T.kopyok)});else son(T.kopyok);
  });
  $('cr-yazdir').addEventListener('click',function(){window.print()});
  /* bağlantı kapalı bir bölümü ya da kaynağı gösteriyorsa bölüm açılır */
  function ac(){
    var h=location.hash.slice(1),e=h&&document.getElementById(h),d=e&&e.closest('details');
    if(d&&kok.contains(d)){d.open=true;e.scrollIntoView()}
  }
  kok.addEventListener('click',function(e){if(e.target.closest('.cite a'))$('kaynaklar').open=true});
  window.addEventListener('hashchange',ac);yaz();konum();ac();
})();
