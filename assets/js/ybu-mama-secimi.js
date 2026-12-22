/* YBÜ mama seçimi: seçilen durumlara göre kartları süzer ve ürün sınıfı özetini yazar.
   Metinler ve ürün adları tools/mama_secimi.py'den gelir (#ms-veri). Hasta verisi saklanmaz ve gönderilmez. */
(function(){
  var root=document.getElementById('ms'),veri=document.getElementById('ms-veri');if(!root||!veri)return;
  var V=JSON.parse(veri.textContent),T=V.t,LIFSIZ=V.lifsiz;
  var kutular=[].slice.call(root.querySelectorAll('.ms-chip input')),sonuc=document.getElementById('ms-sonuc'),temizle=document.getElementById('ms-temizle');
  var bos=sonuc.innerHTML,bar=document.getElementById('ms-bar'),gorunur=false,secili=false;
  /* Öncelik: ürün seçimini en çok sınırlayan sorun önce gelir */
  var SIRA=['elektrolit','ishal','silo','sivi','rrt','yanik','cerrahi','travma','yara','obezite','diyabet','he','tbh','karaciger','pankreatit','sepsis','ards','koah','abh','refeeding'];
  var ANA={elektrolit:['renal'],ishal:['lifli','peptid'],silo:['peptid'],sivi:['enerji'],rrt:['protein'],yanik:['protein'],cerrahi:['immun'],travma:['protein','immun'],
    yara:['protein'],obezite:['protein'],diyabet:['standart','lifli','diyabet'],he:['standart','hepatik'],tbh:['standart','immun'],karaciger:['standart']};

  /* seçim -> {dur, oneriler:[{siniflar, nedenler}], uyarilar:[anahtar]} */
  function karar(sec){
    var s={};sec.forEach(function(x){s[x]=true});
    var one=[],uy=[];
    var ekle=function(siniflar,neden){
      if(s.sepsis)siniflar=siniflar.filter(function(k){return k!=='immun'});
      if(s.iskemi)siniflar=siniflar.filter(function(k){return LIFSIZ[k]});
      if(!siniflar.length)siniflar=['standart'];
      var a=siniflar.join(),v=one.filter(function(o){return o.siniflar.join()===a})[0];
      if(v){if(v.nedenler.indexOf(neden)<0)v.nedenler.push(neden)}else one.push({siniflar:siniflar,nedenler:[neden]});
    };
    SIRA.forEach(function(k){
      if(!s[k])return;
      if(k==='diyabet'&&s.elektrolit)return;               /* ürünü elektrolit belirler, glukoz insülinle */
      if(ANA[k])ekle(ANA[k].slice(),k);
    });
    if(!one.length)ekle(['standart','lifli'],null);
    /* özel ürün gerektirmeyen seçimler tek başına sıra oluşturmaz; özetin altında kartları görünür */
    if(s.sepsis&&(s.cerrahi||s.travma||s.tbh))uy.push('immun_sepsis');
    if((s.cerrahi||s.tbh)&&!s.travma&&!s.yanik&&!s.sepsis&&!s.iskemi)uy.push('immun_gln');
    if(s.iskemi)uy.push('iskemi');
    if(s.iskemi&&s.elektrolit)uy.push('elektrolit_lif');
    if(s.diyabet&&s.elektrolit)uy.push('elektrolit_dm');
    if(s.refeeding)uy.push('refeeding');
    if(s.abh&&!s.rrt&&(s.yanik||s.obezite||s.karaciger||s.yara||s.travma))uy.push('abh_protein');
    if(s.yara&&(s.abh||s.rrt||s.karaciger||s.he||s.sepsis||s.sok||s.elektrolit))uy.push('yara_gln');
    if(s.abh&&s.rrt)uy.push('abh_rrt');
    return {dur:!!s.sok,oneriler:one,uyarilar:uy};
  }
  window.MamaSecimi={karar:karar};

  var el=function(t,c,x){var e=document.createElement(t);if(c)e.className=c;if(x!=null)e.textContent=x;return e};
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
    var r=karar(sec),iskemi=sec.indexOf('iskemi')>-1;sonuc.textContent='';
    if(r.dur){var h=el('div','ms-durdur');h.appendChild(el('b',null,T.dur));h.appendChild(el('span',null,T.dur2));sonuc.appendChild(h)}
    r.oneriler.forEach(function(o,i){
      var b=el('div','ms-o'+(i?' ms-o2':''));
      b.appendChild(el('p','ms-et',i?T.diger:r.dur?T.sonra:T.ilk));
      o.siniflar.forEach(function(k,n){
        if(n){var v=el('p','ms-veya');v.appendChild(el('span',null,T.veya));b.appendChild(v)}
        b.appendChild(el('p','ms-ana',V.sinif[k]));
        var u=el('ul','ms-ur');(iskemi?LIFSIZ[k]:V.urun[k]).forEach(function(x){u.appendChild(el('li',null,x))});b.appendChild(u);
      });
      var n=o.nedenler.filter(Boolean).map(function(k){return V.ad[k]});
      if(n.length)b.appendChild(el('p','ms-not',T.icin+': '+n.join(', ')));
      /* tek durum seçiliyse o durumun kart cümlesi de yazılır (sıralama ve koşul burada) */
      if(sec.length===1&&!r.dur)b.appendChild(el('p','ms-not',V.sec[sec[0]]));
      if(!i){var a=el('a','ms-tab',T.tablo);a.href='#s-'+o.siniflar[0];b.appendChild(a)}
      sonuc.appendChild(b);
    });
    bar.querySelector('small').textContent=r.dur?T.once:T.ilk;
    bar.querySelector('b').textContent=r.dur?T.dur:r.oneriler[0].siniflar.map(function(k){return V.sinif[k]}).join(' / ');
    bar.classList.toggle('dur',r.dur);barYaz();
    if(r.uyarilar.length){
      var d=el('div','ms-uy');d.appendChild(el('b',null,T.dikkat));var u=el('ul');
      r.uyarilar.forEach(function(k){u.appendChild(el('li',null,T[k]))});d.appendChild(u);sonuc.appendChild(d);
    }
  }
  /* Telefonda sonuç ekranın altında kalırken öneri alt şeritte görünür */
  function barYaz(){bar.hidden=!secili||gorunur}
  if(window.IntersectionObserver)new IntersectionObserver(function(g){
    var e=g[g.length-1];gorunur=e.isIntersecting||e.boundingClientRect.top<0;barYaz();
  },{rootMargin:'0px 0px -90px 0px'}).observe(sonuc);else gorunur=true;
  kutular.forEach(function(k){k.addEventListener('change',yaz)});
  temizle.addEventListener('click',function(){kutular.forEach(function(k){k.checked=false});yaz();kutular[0].focus()});
  yaz();
})();
