/* YBÜ protein ve amino asit seçimi: seçilen durumları birleştirir. Kurallar ve metinler tools/protein_secimi.py'den gelir (#ms-veri).
   Hasta verisi saklanmaz ve gönderilmez. */
(function(){
  var root=document.getElementById('ps'),veri=document.getElementById('ms-veri');if(!root||!veri)return;
  var V=JSON.parse(veri.textContent),T=V.t;
  var kutular=[].slice.call(root.querySelectorAll('.ms-chip input')),sonuc=document.getElementById('ms-sonuc'),temizle=document.getElementById('ms-temizle');
  var bos=sonuc.innerHTML,bar=document.getElementById('ms-bar'),gorunur=false,secili=false;

  function karar(sec){
    var s={};sec.forEach(function(x){s[x]=true});
    var sira=V.oncelik.filter(function(k){return s[k]}),ana=sira[0],dur=!!s.sok;
    var iv=[],en=[],yasak=[],uy=[];
    var ekle=function(a,b){b.forEach(function(k){if(a.indexOf(k)<0)a.push(k)})};
    sira.forEach(function(k){ekle(iv,V.d[k].iv);ekle(en,V.d[k].en);ekle(yasak,V.d[k].yasak)});
    /* hastalığa özgü ya da konsantre solüsyon seçildiyse standart solüsyon öne geçmez */
    if((iv.indexOf('renal')>-1||iv.indexOf('yogun')>-1)&&!s.he)iv=iv.filter(function(k){return k!=='std'});
    if(dur){iv=[];en=[]}
    if(s.pn)en=[];
    if(s.alf){iv=[];en=[]}
    if(!s.yanik&&!s.travma&&yasak.indexOf('glnen')<0)yasak.push('glnen');
    if(yasak.indexOf('glnen')>-1)en=en.filter(function(k){return k!=='glnen'});
    if(s.sepsis)en=en.filter(function(k){return k!=='arj'});
    if(s.pankreatit)en=en.filter(function(k){return k!=='arj'});
    if(['sok','sepsis','abh','rrt','karaciger','he','alf','pankreatit'].some(function(k){return s[k]}))en=en.filter(function(k){return k!=='sase'});
    if(s.abh&&s.rrt)uy.push('abh_rrt');
    if(s.abh&&!s.rrt&&(s.yanik||s.obezite||s.travma))uy.push('abh_yuksek');
    if(s.kalp&&(s.abh||s.rrt||s.karaciger||s.he||s.alf))uy.push('kalp_abh');
    if((s.abh||s.rrt||s.elektrolit)&&(s.karaciger||s.he||s.alf))uy.push('ren_he');
    if(iv.indexOf('renal')>-1)uy.push('eaa');
    if(en.indexOf('glnen')>-1&&(s.abh||s.rrt||s.karaciger||s.he||s.sepsis))uy.push('gln_organ');
    return {dur:dur,ana:ana,sira:sira,iv:iv,en:en,yasak:yasak,uyarilar:uy,pn:!!s.pn};
  }
  window.ProteinSecimi={karar:karar};

  var el=function(t,c,x){var e=document.createElement(t);if(c)e.className=c;if(x!=null)e.textContent=x;return e};
  function liste(b,baslik,siniflar){
    if(!siniflar.length)return;
    b.appendChild(el('p','ms-et ms-yol',baslik));
    siniflar.forEach(function(k){
      b.appendChild(el('p','ms-sinif',V.sinif[k]));
      var u=el('ul','ms-ur');V.marka[k].forEach(function(x){u.appendChild(el('li',null,x))});b.appendChild(u);
    });
  }
  function yaz(){
    var sec=kutular.filter(function(k){return k.checked}).map(function(k){return k.value}),var_=sec.length>0;
    temizle.hidden=!var_;
    root.querySelectorAll('.ms-grup').forEach(function(g){
      var n=g.querySelectorAll('input:checked').length,r=g.querySelector('.ms-say');r.hidden=!n;r.textContent=n+' '+T.sayi;
    });
    root.querySelectorAll('.ms-kart').forEach(function(k){k.hidden=var_&&sec.indexOf(k.getAttribute('data-id'))<0});
    root.querySelectorAll('.ms-kartlar').forEach(function(g){
      var gor=!!g.querySelector('.ms-kart:not([hidden])');g.hidden=!gor;
      root.querySelector('.ms-gh[data-g="'+g.getAttribute('data-g')+'"]').hidden=!gor;
    });
    secili=var_;
    if(!var_){sonuc.innerHTML=bos;barYaz();return}
    var r=karar(sec),a=V.d[r.ana];sonuc.textContent='';
    if(r.dur){var h=el('div','ms-durdur');h.appendChild(el('b',null,T.dur));h.appendChild(el('span',null,T.dur2));sonuc.appendChild(h)}
    var b=el('div','ms-o');
    if(!r.dur){
      b.appendChild(el('p','ms-et',T.ilk));
      b.appendChild(el('p','ms-ana ms-hedef',a.hedef));
      b.appendChild(el('p','ms-birim',a.birim));
      b.appendChild(el('p','ms-not',T.neden+': '+a.ad));
      var diger=r.sira.slice(1).filter(function(k){return V.d[k].hedef!==a.hedef});
      if(diger.length)b.appendChild(el('p','ms-not',T.diger+': '+diger.map(function(k){return V.d[k].ad+' '+V.d[k].hedef}).join('; ')));
    }
    liste(b,T.en,r.en);
    liste(b,r.pn?T.ivpn:T.iv,r.iv);
    if(r.iv.length||r.en.length){var t=el('a','ms-tab',T.tablo);t.href='#urunler';b.appendChild(t)}
    sonuc.appendChild(b);
    if(r.yasak.length){
      var y=el('div','ms-uy ms-yasak');y.appendChild(el('b',null,T.yok));var u=el('ul');
      r.yasak.forEach(function(k){u.appendChild(el('li',null,V.yasak[k]))});y.appendChild(u);sonuc.appendChild(y);
    }
    if(r.uyarilar.length){
      var d=el('div','ms-uy');d.appendChild(el('b',null,T.dikkat));var w=el('ul');
      r.uyarilar.forEach(function(k){w.appendChild(el('li',null,T[k]))});d.appendChild(w);sonuc.appendChild(d);
    }
    bar.querySelector('small').textContent=r.dur?T.dur2:T.ilk;
    bar.querySelector('b').textContent=r.dur?T.dur:a.hedef+' · '+a.birim.split(/[,;(]/)[0];
    bar.classList.toggle('dur',r.dur);barYaz();
  }
  /* Telefonda sonuç ekranın altında kalırken hedef alt şeritte görünür */
  function barYaz(){bar.hidden=!secili||gorunur}
  if(window.IntersectionObserver)new IntersectionObserver(function(g){
    var e=g[g.length-1];gorunur=e.isIntersecting||e.boundingClientRect.top<0;barYaz();
  },{rootMargin:'0px 0px -90px 0px'}).observe(sonuc);else gorunur=true;
  kutular.forEach(function(k){k.addEventListener('change',yaz)});
  temizle.addEventListener('click',function(){kutular.forEach(function(k){k.checked=false});yaz();kutular[0].focus()});
  yaz();
})();
