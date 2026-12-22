/* YBÜ mama seçimi: seçilen durumlara göre kartları süzer ve ürün sınıfı özetini yazar.
   Metinler ve ürün adları tools/mama_secimi.py'den gelir (#ms-veri). Hasta verisi saklanmaz ve gönderilmez. */
(function(){
  var root=document.getElementById('ms'),veri=document.getElementById('ms-veri');if(!root||!veri)return;
  var V=JSON.parse(veri.textContent),T=V.t,LIFSIZ=V.lifsiz;
  var kutular=[].slice.call(root.querySelectorAll('.ms-chip input')),sonuc=document.getElementById('ms-sonuc'),temizle=document.getElementById('ms-temizle');
  var bos=sonuc.innerHTML;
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
    root.querySelectorAll('.ms-kart').forEach(function(k){k.hidden=var_&&sec.indexOf(k.getAttribute('data-id'))<0});
    root.querySelectorAll('.ms-kartlar').forEach(function(g){
      var gor=!!g.querySelector('.ms-kart:not([hidden])');g.hidden=!gor;
      root.querySelector('.ms-gh[data-g="'+g.getAttribute('data-g')+'"]').hidden=!gor;
    });
    if(!var_){sonuc.innerHTML=bos;return}
    var r=karar(sec),iskemi=sec.indexOf('iskemi')>-1;sonuc.textContent='';
    if(r.dur)sonuc.appendChild(el('p','ms-durdur',T.dur));
    r.oneriler.forEach(function(o,i){
      var b=el('div','ms-o'+(i?' ms-o2':''));
      b.appendChild(el('p','ms-et',i?T.diger:T.ilk));
      b.appendChild(el('p','ms-ana',o.siniflar.map(function(k){return V.sinif[k]}).join(' / ')));
      var n=o.nedenler.filter(Boolean).map(function(k){return V.ad[k]});
      if(n.length)b.appendChild(el('p','small',T.icin+': '+n.join(', ')));
      o.siniflar.forEach(function(k){
        var p=el('p','small ms-ur');p.appendChild(el('b',null,V.sinif[k]+': '));
        p.appendChild(document.createTextNode(iskemi?LIFSIZ[k]:V.urun[k]));b.appendChild(p);
      });
      sonuc.appendChild(b);
    });
    if(r.uyarilar.length){
      var d=el('div','ms-uy');d.appendChild(el('b',null,T.dikkat));var u=el('ul');
      r.uyarilar.forEach(function(k){u.appendChild(el('li',null,T[k]))});d.appendChild(u);sonuc.appendChild(d);
    }
  }
  kutular.forEach(function(k){k.addEventListener('change',yaz)});
  temizle.addEventListener('click',function(){kutular.forEach(function(k){k.checked=false});yaz();kutular[0].focus()});
  yaz();
})();
