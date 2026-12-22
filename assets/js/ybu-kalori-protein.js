/* YBÜ kalori-protein hesaplama aracı.
   Formüller kullanıcının kendi hesaplama aracıyla birebir aynıdır:
   - Satır: kalori = kcal/birim × miktar, protein = g/birim × miktar; toplam = satırların toplamı
   - İdeal ağırlık (Devine): erkek 50, kadın 45,5 kg + 2,3 kg × (boy inç − 60), 60 inç altı 0
   - Düzeltilmiş ağırlık: ideal + 0,33 × (mevcut − ideal); mevcut ≤ ideal ise mevcut
   - Hedef: seçilen ağırlık × kg başına değer
   - Protein dışı kalori / azot: (kalori − 4 × protein) ÷ (protein ÷ 6,25)
   Hasta verisi saklanmaz ve gönderilmez. */
(function(){
  var root=document.getElementById('kp');if(!root)return;
  var $=function(i){return document.getElementById(i)};
  var all=function(s){return [].slice.call(document.querySelectorAll(s))};
  var num=function(v){v=String(v==null?'':v).replace(/\s/g,'');if(v.indexOf(',')>-1)v=v.replace(/\./g,'').replace(',','.');var n=parseFloat(v);return isFinite(n)?n:NaN};
  var f=function(n,d){return n.toLocaleString('tr-TR',{minimumFractionDigits:0,maximumFractionDigits:d})};
  var kcal=function(n){return f(Math.round(n),0)};
  var inp=function(n){return n>0?String(+n.toFixed(3)).replace('.',','):''};
  var cins='male',temel='actual';
  var NOT={actual:'Hastanın ölçülen vücut ağırlığı.',ideal:'Devine formülü ile boydan hesaplanır.',adjusted:'İdeal ağırlık + fazla ağırlığın üçte biri.'};

  function ibw(boy){var over=Math.max(0,boy/2.54-60);return (cins==='male'?50:45.5)+2.3*over}
  function abw(kilo,i){return kilo>i?i+0.33*(kilo-i):kilo}
  function bmiLabel(b){return b<18.5?'Zayıf':b<25?'Normal':b<30?'Fazla kilolu':b<35?'Obez (sınıf I)':b<40?'Obez (sınıf II)':'Obez (sınıf III)'}

  function satir(li){
    var m=num(li.querySelector('input').value);m=m>0?m:0;
    var kc=+li.getAttribute('data-kcal')*m,pr=+li.getAttribute('data-prot')*m;
    li.classList.toggle('on',m>0);
    li.querySelector('[data-kc]').textContent=m>0?kcal(kc)+' kcal':'—';
    li.querySelector('[data-pr]').textContent=m>0?f(pr,1)+' g protein':'';
    return {kc:kc,pr:pr,m:m};
  }

  function hedefMetin(top,hedef,birim,d){
    if(!(hedef>0))return ['Hedef için ağırlık'+(temel==='actual'?'':' ve boy')+' girin',''];
    var kalan=hedef-top;
    return ['Hedef '+f(hedef,d)+' '+birim+' · %'+f(Math.round(top/hedef*100),0),
            kalan>=0?'Kalan '+f(kalan,d)+' '+birim:'Hedef '+f(-kalan,d)+' '+birim+' aşıldı'];
  }

  function run(){
    var kc=0,pr=0,n=0;
    all('.kp-row').forEach(function(li){var r=satir(li);kc+=r.kc;pr+=r.pr;if(r.m>0)n++});
    var dk=num($('kp-d-kc').value),dp=num($('kp-d-pr').value),dm=num($('kp-d-m').value);
    if(dm>0&&(dk>0||dp>0)){
      var a=(dk>0?dk:0)*dm,b=(dp>0?dp:0)*dm;kc+=a;pr+=b;n++;
      $('kp-d-s').textContent='Diğer ürün: '+kcal(a)+' kcal · '+f(b,1)+' g protein';
    }else $('kp-d-s').textContent='';
    $('kp-say').textContent=n?n+' ürün':'';

    var kilo=num($('kp-kilo').value),boy=num($('kp-boy').value);
    var i=boy>0?ibw(boy):NaN,ad=(kilo>0&&boy>0)?abw(kilo,i):NaN;
    $('kp-ibw').textContent=boy>0?f(i,1)+' kg':'—';
    $('kp-abw').textContent=isFinite(ad)?f(ad,1)+' kg':'—';
    var bmi=(kilo>0&&boy>0)?kilo/Math.pow(boy/100,2):NaN;
    $('kp-bmi').textContent=isFinite(bmi)?f(bmi,1)+' · '+bmiLabel(bmi):'—';
    var w=temel==='actual'?(kilo>0?kilo:NaN):temel==='ideal'?i:ad;

    var kckg=+$('kp-kckg').value,prkg=+$('kp-prkg').value;
    $('kp-kckg-v').textContent=f(kckg,1)+' kcal/kg';
    $('kp-prkg-v').textContent=f(prkg,1)+' g/kg';
    $('kp-temel-not').textContent=NOT[temel]+(isFinite(w)?' Hedef ağırlığı: '+f(w,1)+' kg.':'');

    var hk=w*kckg,hp=w*prkg;
    $('kp-kc').textContent=kcal(kc)+' kcal';$('kp-pr').textContent=f(pr,1)+' g';
    $('kp-alt-kc').textContent=kcal(kc)+' kcal';$('kp-alt-pr').textContent=f(pr,1)+' g';
    var mk=hedefMetin(kc,hk,'kcal',0),mp=hedefMetin(pr,hp,'g',1);
    $('kp-kc-h').textContent=mk[0];$('kp-kc-k').textContent=mk[1];
    $('kp-pr-h').textContent=mp[0];$('kp-pr-k').textContent=mp[1];
    bar('kp-kc',kc,hk);bar('kp-pr',pr,hp);

    var N=pr/6.25,npc=Math.max(0,kc-pr*4);
    $('kp-npc').textContent=pr>0?'Protein dışı kalori / azot oranı: '+kcal(npc/N)+' : 1':'';
  }
  function bar(id,v,h){
    var r=h>0?v/h:0,el=$(id+'-bar');
    el.style.width=Math.min(100,r*100)+'%';
    el.parentNode.parentNode.classList.toggle('asim',h>0&&v>h);
  }

  all('.kp-row').forEach(function(li){
    var input=li.querySelector('input'),step=+li.getAttribute('data-step');
    var set=function(v){input.value=inp(Math.max(0,v));run()};
    li.querySelector('[data-arti]').addEventListener('click',function(){var m=num(input.value);set((m>0?m:0)+step)});
    li.querySelector('[data-eksi]').addEventListener('click',function(){var m=num(input.value);set((m>0?m:0)-step)});
  });
  var ara=$('kp-ara'),kucuk=function(x){return x.toLocaleLowerCase('tr-TR').replace(/ı/g,'i')};
  ara.addEventListener('input',function(){
    var q=kucuk(ara.value.trim()),n=0;
    all('.kp-row').forEach(function(li){li.hidden=!!q&&kucuk(li.querySelector('.kp-ad').textContent).indexOf(q)<0;if(!li.hidden)n++});
    all('.kp-grup ul').forEach(function(u){u.parentNode.hidden=!u.querySelector('.kp-row:not([hidden])')});
    $('kp-yok').hidden=n>0;
  });
  root.addEventListener('input',run);
  all('[data-cins]').forEach(function(b){b.addEventListener('click',function(){cins=b.getAttribute('data-cins');
    all('[data-cins]').forEach(function(x){x.setAttribute('aria-pressed',x===b?'true':'false')});run()})});
  all('[data-temel]').forEach(function(b){b.addEventListener('click',function(){temel=b.getAttribute('data-temel');
    all('[data-temel]').forEach(function(x){x.setAttribute('aria-pressed',x===b?'true':'false')});run()})});
  all('[data-kp-sifirla]').forEach(function(b){b.addEventListener('click',function(){
    all('.kp-row input').forEach(function(x){x.value=''});['kp-d-kc','kp-d-pr','kp-d-m'].forEach(function(i){$(i).value=''});run()})});

  /* Telefonda: özet kartı ekranda değilken altta küçük toplam çubuğu */
  var alt=$('kp-alt'),ozet=document.querySelector('.kp-ozet');
  if('IntersectionObserver' in window&&alt&&ozet){
    var gor=false,icinde=false;
    var upd=function(){var g=icinde&&!gor;alt.classList.toggle('show',g);alt.inert=!g};
    new IntersectionObserver(function(e){gor=e[0].isIntersecting;upd()}).observe(ozet);
    new IntersectionObserver(function(e){icinde=e[0].isIntersecting;upd()}).observe(root.querySelector('.kp-col'));
  }
  run();
})();
