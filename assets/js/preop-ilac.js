/* Preoperatif ilaç kesme: arama, süzme, ilaç satırını kural metniyle doldurma ve ameliyat tarihinden takvim günü.
   Kurallar sayfadaki "Kural tablosu"ndan gelir (tools/preop_ilac_veri.py). Girilen tarih saklanmaz ve gönderilmez. */
(function(){
  /* tools/preop_ilac.py sade() ile aynı: küçük harf, aksansız */
  function sade(s){return String(s||'').replace(/İ/g,'i').replace(/I/g,'ı').toLowerCase().replace(/ı/g,'i').normalize('NFD').replace(/[\u0300-\u036f]/g,'').trim()}
  function kelimede(metin,q){var i=metin.indexOf(q);while(i>=0){if(i===0||!/[a-z0-9]/.test(metin[i-1]))return true;i=metin.indexOf(q,i+1)}return false}
  /* adlar: [arama metni]; marka: [[ad, ilaç no...]] (-1: eşlenemeyen etken madde var). Dönüş: {no:{ilaç no: [marka]}, urun:[satır]} */
  function ara(adlar,marka,soru){
    var q=sade(soru),no={},urun=[],kisa=q.length<3;
    if(!q)return null;
    adlar.forEach(function(a,i){if(kisa?kelimede(a,q):a.indexOf(q)>=0)no[i]=[]});
    if(!kisa)(marka||[]).forEach(function(m){
      if(!kelimede(m.s||(m.s=sade(m[0])),q))return;
      urun.push(m);
      for(var j=1;j<m.length;j++)if(m[j]>=0)(no[m[j]]=no[m[j]]||[]).push(m[0]);
    });
    return{no:no,urun:urun};
  }
  /* ilaçsız ilk gün = ameliyat − n gün (UTC ile, yaz saati kaymasın) */
  function ilkGun(tarih,n){
    var m=/^(\d{4})-(\d\d)-(\d\d)$/.exec(tarih||'');if(!m)return null;
    return new Date(Date.UTC(+m[1],m[2]-1,m[3]-n));
  }
  if(typeof module!=='undefined'&&module.exports){module.exports={sade:sade,ara:ara,ilkGun:ilkGun};return}

  var kok=document.getElementById('pi');if(!kok)return;
  var EN=document.documentElement.lang.indexOf('en')===0,T=function(a,b){return EN?b:a},$=function(i){return document.getElementById(i)};
  var q=$('pi-q'),tarih=$('pi-tarih'),bos=$('pi-bos'),say=$('pi-say'),kutu=$('pi-marka'),harf=kok.querySelector('.pi-h');
  var gruplar=[].slice.call(kok.querySelectorAll('.pi-g')),dugme=[].slice.call(kok.querySelectorAll('.pi-sec button'));
  var satir=[],adlar=[],marka=null,durum='',istek=null;
  [].forEach.call(kok.querySelectorAll('.pi-i'),function(e){
    var n=+e.dataset.n,o=e.querySelector('i'),s=e.querySelector('summary');
    satir[n]={e:e,ad:e.querySelector('h3').textContent,s:s};
    adlar[n]=sade(satir[n].ad+' | '+(o?o.textContent:'')+' | '+(e.dataset.q||''));
  });

  function takvim(p){
    var g=JSON.parse(p.dataset.gun),bugun=new Date();bugun=Date.UTC(bugun.getFullYear(),bugun.getMonth(),bugun.getDate());
    p.textContent='';
    g.forEach(function(x){
      var d=ilkGun(tarih.value,x[1]);if(!d)return;
      var b=document.createElement('b'),satirB=document.createElement('span'),et=x[0]?x[0]+': ':'';
      b.textContent=d.toLocaleDateString(EN?'en-GB':'tr-TR',{day:'numeric',month:'long',year:'numeric',weekday:'long',timeZone:'UTC'});
      satirB.append(et+T('','no doses from '),b,T(' gününden itibaren alınmaz.','.')+(d.getTime()<bugun?' '+T('Bu gün geçti: anesteziste danışın.','This day has passed: ask the anaesthetist.'):''));
      p.append(satirB);
    });
    p.hidden=!p.childNodes.length;
  }
  function doldur(e){
    if(!e.open||e.querySelector('.pi-k'))return;
    var r=document.getElementById('r-'+e.dataset.k);if(!r)return;
    e.append(r.querySelector('.pi-k').cloneNode(true));
    var t=e.querySelector('.pi-t');if(t)takvim(t);
  }
  kok.addEventListener('toggle',function(ev){if(ev.target.classList.contains('pi-i'))doldur(ev.target)},true);
  tarih.addEventListener('change',function(){[].forEach.call(kok.querySelectorAll('.pi-i .pi-t'),takvim)});
  kok.addEventListener('click',function(ev){if(ev.target.closest('sup.cite a')){var k=$('pd-kay');if(k)k.open=true}});

  function uygula(){
    var r=ara(adlar,marka,q.value),n=0,tek=null;
    satir.forEach(function(x,i){
      var var_=(!durum||x.e.classList.contains(durum))&&(!r||!!r.no[i]),m=x.s.querySelector('em');
      x.e.hidden=!var_;if(var_){n++;tek=x.e}
      var et=r&&r.no[i]&&r.no[i].length?r.no[i].slice(0,2).join(', ')+(r.no[i].length>2?'…':''):'';
      if(et){if(!m){m=document.createElement('em');x.s.insertBefore(m,x.s.querySelector('b'))}m.textContent=et}else if(m)m.remove();
    });
    gruplar.forEach(function(g){g.hidden=!g.querySelector('.pi-i:not([hidden])')});
    harf.hidden=!!r||!!durum;bos.hidden=n>0;
    kutu.textContent='';
    if(r)r.urun.filter(function(u){return u.length>2}).slice(0,5).forEach(function(u){
      var p=document.createElement('p'),b=document.createElement('b');b.textContent=u[0];
      p.append(b,': '+u.slice(1).filter(function(i){return i>=0}).map(function(i){return satir[i].ad}).join(' + ')+(u.indexOf(-1)>0?T(' ve listede olmayan etken madde',' and an ingredient not listed'):'')+T('. Her birini ayrı kontrol edin.','. Check each one.'));
      kutu.append(p);
    });
    kutu.hidden=!kutu.childNodes.length;
    say.textContent=r||durum?T(n+' ilaç bulundu',n+' drugs found'):'';
    if(r&&n===1&&q.value.trim().length>2)tek.open=true;
  }
  function markaYukle(){
    if(istek)return;
    istek=fetch('/assets/data/preop-marka.json').then(function(x){if(!x.ok)throw 0;return x.json()}).then(function(d){marka=d;if(q.value)uygula()}).catch(function(){istek=null});
  }
  var bekle;
  q.addEventListener('focus',markaYukle);
  q.addEventListener('input',function(){markaYukle();clearTimeout(bekle);bekle=setTimeout(uygula,90)});
  dugme.forEach(function(b){b.addEventListener('click',function(){
    durum=b.dataset.d;dugme.forEach(function(x){x.setAttribute('aria-pressed',x===b?'true':'false')});uygula();
  })});
  if(q.value){markaYukle();uygula()}
})();
