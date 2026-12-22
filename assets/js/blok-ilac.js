/* Sinir bloğu ilaç hazırlama: enjektör karışımı hesabı ve arayüzü. Veri tools/blok_ilac.py'den gelir. */
(function(){
  /* Saf hesap. stok ve hedef mg/mL; v = birim başına mL; n = birim sayısı; adj = {d|pml, a} (doz ve ampul derişimi aynı birimde) */
  function hazirla(o){
    var plan=o.v*o.n,la=plan*o.hedef/o.stok,ad=0,doz=0;
    if(o.adj){doz=o.adj.pml?o.adj.pml*plan:o.adj.d;ad=doz/o.adj.a}
    var sf=plan-la-ad,tasma=sf<-1e-9;
    if(sf<1e-9)sf=0;
    var toplam=la+ad+sf,mg=la*o.stok;
    return{la:la,sf:sf,adj:ad,doz:doz,toplam:toplam,birim:toplam/o.n,mg:mg,tasma:tasma};
  }
  /* En yüksek doz: kilo yoksa yalnız mutlak sınır */
  function sinir(la,kg,adrenalin){
    var k=adrenalin&&la.kge||la.kg,m=adrenalin&&la.mxe||la.mx;
    return kg>0&&k?Math.min(k*kg,m):m;
  }
  /* Otomatik seçim: kaynak hacmiyle başlar; doz sınırı aşılırsa önce derişimi, sonra hacmi düşürür */
  function oner(o){
    var cs=o.cs.filter(function(c){return c<=o.c}).sort(function(a,b){return b-a}),i,v;
    for(i=0;i<cs.length;i++)if(o.vd*o.n*cs[i]*10<=o.mx+1e-6)return{v:o.vd,c:cs[i],sigdi:true};
    var c=cs[cs.length-1];
    for(v=o.vd-1;v>=o.vmin;v--)if(v*o.n*c*10<=o.mx+1e-6)return{v:v,c:c,sigdi:true};
    return{v:o.vd,c:o.c,sigdi:false};
  }
  /* Adjuvanın toplam dozu; kgd = doz/kg üst sınırı (klonidin) */
  function doz(a,kg,planMl){
    if(a.pml)return a.pml*planMl;
    return kg>0&&a.kgd?Math.min(a.d,Math.round(a.kgd*kg)):a.d;
  }
  if(typeof module!=='undefined'&&module.exports){module.exports={hazirla:hazirla,sinir:sinir,oner:oner,doz:doz};return}

  var kok=document.getElementById('bi');if(!kok)return;
  var V=JSON.parse(document.getElementById('bi-veri').textContent);
  var en=document.documentElement.lang==='en',T=function(a,b){return en?b:a};
  var f=function(x,d){return x.toLocaleString(en?'en-GB':'tr-TR',{maximumFractionDigits:d==null?1:d})};
  var ml=function(x){return f(x,x<1?2:1)+' mL'};
  var yuzde=function(c){return en?f(c,3)+'%':'%'+f(c,3)};
  var esc=function(s){return String(s).replace(/[&<>"]/g,function(c){return{'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c]})};
  var kilo='',durum={};

  function stok(la,c){var a=V.la[la].st.filter(function(x){return x>=c*10-1e-9});return a[0]}
  function kgSayi(){var k=parseFloat(String(kilo).replace(',','.'));return k>0&&k<400?k:NaN}

  /* Enjektör çizimi (site için çizildi): katmanlar hacimle orantılı */
  function enjektor(r,nEnj,her){
    var kap=her<=5?5:her<=10?10:her<=20?20:50,G=214,x0=92,dolu=G*her/kap,x=x0+G-dolu,o='',i;
    var kat=[['la',r.la],['sf',r.sf],['ad',r.adj]].filter(function(k){return k[1]>0});
    /* çok küçük adjuvan hacmi görünsün diye en az 6 birim genişlik */
    var gen=kat.map(function(k){return Math.max(k[0]==='ad'?6:0,dolu*k[1]/r.toplam)}),fark=gen.reduce(function(a,c){return a+c},0)-dolu;gen[0]-=fark;
    var y=x0+G;
    kat.forEach(function(k,j){y-=gen[j];o+='<rect class="bi-k-'+k[0]+'" x="'+y.toFixed(1)+'" y="24" width="'+gen[j].toFixed(1)+'" height="44"/>'});
    for(i=0;i<=10;i++)o+='<path class="bi-ciz" d="M'+(x0+G-G*i/10)+' 24v'+(i%5?7:12)+'"/>';
    return '<svg class="bi-enj" viewBox="0 0 400 92" role="img" aria-label="'+esc(T(kap+' mL enjektör, '+ml(her)+' dolu',kap+' mL syringe filled to '+ml(her)))+'">'
      +'<path class="bi-pis" d="M'+(x-10).toFixed(1)+' 46H18"/><rect class="bi-bas" x="10" y="26" width="8" height="40" rx="4"/>'
      +o+'<rect class="bi-tip" x="'+(x-10).toFixed(1)+'" y="25" width="10" height="42" rx="2"/>'
      +'<rect class="bi-govde" x="'+(x0-8)+'" y="22" width="'+(G+8)+'" height="48" rx="7"/><path class="bi-govde" d="M'+(x0-8)+' 12v68"/>'
      +'<path class="bi-uc" d="M306 38h12v16h-12z"/><path class="bi-igne" d="M318 46h70"/></svg>'
      +'<p class="bi-enjb">'+(nEnj>1?'<b>'+nEnj+' × </b>':'')+T(kap+' mL’lik enjektör, ',kap+' mL syringe, ')+'<b>'+ml(her)+'</b>'+(nEnj>1?T(' (her biri)',' each'):'')+'</p>';
  }

  function dugme(grup,deger,yazi,secili,ek){return '<button type="button" data-'+grup+'="'+deger+'" aria-pressed="'+secili+'"'+(ek||'')+'>'+yazi+'</button>'}

  /* Geçerli seçim: elle değiştirilmemiş değerler kilo, ilaç ve adjuvana göre otomatik */
  function secim(id){
    var b=V.b[id],s=durum[id],la=V.la[s.la],kg=kgSayi(),mx=sinir(la,kg,s.adj==='adr');
    var ust=b.c[s.la]||V.guc[b.g][s.la],cs=V.der[b.s][s.la];
    if(cs.indexOf(ust)<0)ust=cs[cs.length-1];
    var o=oner({vd:b.vd,vmin:b.v[0],n:s.n,c:ust,cs:cs,mx:mx});
    var v=s.elle.v||o.v,c=s.elle.c||o.c,st=s.elle.st;
    if(!st||st<c*10-1e-9)st=stok(s.la,c);
    var azaldi=!s.elle.v&&!s.elle.c&&o.sigdi&&(o.v!==b.vd||o.c!==ust);
    return{v:v,c:c,st:st,kg:kg,mx:mx,ust:ust,azaldi:azaldi,la:la};
  }

  /* Adımlar: kilo ve lokal anestezik. Bir kez kurulur; yazarken odak kaybolmaz. */
  function kur(d){
    var id=d.dataset.b,b=V.b[id],kutu=d.querySelector('.bi-hesap');
    var s=durum[id]={la:'',adj:'',n:b.nd,elle:{}};
    var h='<div class="bi-giris"><div class="bi-al"><label class="bi-et" for="kg-'+id+'"><span class="bi-no">1</span> '+T('Hasta kilosu','Patient weight')+'</label>'
      +'<div class="bi-kg"><input id="kg-'+id+'" name="kg" type="text" inputmode="decimal" maxlength="5" autocomplete="off"><span>kg</span></div></div>'
      +'<div class="bi-al"><span class="bi-et"><span class="bi-no">2</span> '+T('Lokal anestezik','Local anaesthetic')+'</span><div class="bi-dg">'
      +Object.keys(V.der[b.s]).map(function(k){return dugme('la',k,esc(V.la[k].ad),false)}).join('')+'</div></div>';
    if(b.n>1){var a='';for(var i=1;i<=b.n;i++)a+=dugme('n',i,b.n===2?(i===1?T('Tek taraf','One side'):T('İki taraf','Both sides')):i,i===s.n);
      h+='<div class="bi-al"><span class="bi-et">'+(b.n===2?T('Uygulama','Sides'):T('Kaç ','How many ')+esc(b.birim)+T('?',b.birim==='nerve'||b.birim==='level'||b.birim==='finger'?'s?':'?'))+'</span><div class="bi-dg">'+a+'</div></div>'}
    h+='</div><div class="bi-cevap"></div>';
    kutu.innerHTML=h;
    kutu.addEventListener('click',function(e){
      var t=e.target.closest('button');if(!t)return;var q=t.dataset,anahtar;
      if(q.la){s.la=q.la;s.elle={};anahtar='la'}
      else if(q.n){s.n=+q.n;anahtar='n'}
      else if(q.c){s.elle.c=+q.c;anahtar='c'}
      else if(q.adj!=null){s.adj=s.adj===q.adj?'':q.adj;anahtar='adj'}
      else if(q.oto){s.elle={}}
      else return;
      ciz(d);
      var y=anahtar&&kutu.querySelector('[data-'+anahtar+'="'+q[anahtar]+'"]');if(y)y.focus({preventScroll:true});
    });
    kutu.addEventListener('input',function(e){
      if(e.target.name==='kg'){kilo=e.target.value;sonuc(d)}
      if(e.target.name==='v'){s.elle.v=+e.target.value;sonuc(d,true)}
    });
    kutu.addEventListener('change',function(e){
      if(e.target.name==='st'){s.elle.st=+e.target.value;ciz(d)}
      if(e.target.name==='v')ciz(d);
    });
  }

  function ciz(d){
    var id=d.dataset.b,kutu=d.querySelector('.bi-hesap');
    if(!kutu.firstChild)kur(d);
    var s=durum[id],kg=kutu.querySelector('[name=kg]');
    if(kg.value!==kilo)kg.value=kilo;
    [].forEach.call(kutu.querySelectorAll('.bi-giris button'),function(t){t.setAttribute('aria-pressed',t.dataset.la?t.dataset.la===s.la:+t.dataset.n===s.n)});
    sonuc(d);
  }

  /* Doz, enjektör tarifi, adjuvan listesi. surgu=true: hacim sürgüsü çekilirken ayar kutusu yeniden kurulmaz */
  function sonuc(d,surgu){
    var id=d.dataset.b,b=V.b[id],s=durum[id],kutu=d.querySelector('.bi-cevap');
    /* blok bilgisindeki derişim de seçimi göstersin */
    var sz=d.querySelector('.bi-sizin');sz.hidden=!s.la;
    if(s.la)sz.lastElementChild.textContent=V.la[s.la].ad+' '+yuzde(secim(id).c);
    if(!s.la){kutu.innerHTML='<p class="bi-bekle">'+T('Lokal anesteziği seçin; doz ve adjuvanlar burada çıkacak.','Choose the local anaesthetic to see the dose and adjuvants.')+'</p>';return}
    if(!kutu.querySelector('.bi-doz'))kutu.innerHTML='<div class="bi-doz"><div class="bi-son2" aria-live="polite"></div><div class="bi-ekle"></div></div><details class="bi-ayar"><summary>'+T('Derişim, hacim ve ampulü değiştir','Change concentration, volume and ampoule')+'</summary><div></div></details>';
    var x=secim(id),la=x.la,aj=s.adj?V.adj[s.adj]:null;
    var kopya=function(a,plan){return{d:doz(a,x.kg,plan),a:a.a}};
    var r=hazirla({stok:x.st,hedef:x.c*10,v:x.v,n:s.n,adj:aj?kopya(aj,x.v*s.n):null}),fazla=r.mg>x.mx+1e-6;
    /* taraf başına ayrı enjektör; küçük hacimli çok noktalı bloklarda tek havuz 20 mL'lik enjektörlere bölünür */
    var ayri=b.n===2,nEnj=ayri?s.n*Math.ceil(r.birim/20.99):Math.ceil(r.toplam/20.99),her=r.toplam/nEnj;
    var li='<li><i class="bi-r bi-k-la"></i><b>'+ml(r.la)+'</b> <span>'+esc(la.ad)+' '+yuzde(x.st/10)+'</span></li>';
    if(r.sf>0)li+='<li><i class="bi-r bi-k-sf"></i><b>'+ml(r.sf)+'</b> <span>'+T('Serum fizyolojik','Normal saline')+'</span></li>';
    if(aj)li+='<li><i class="bi-r bi-k-ad"></i><b>'+ml(r.adj)+'</b> <span>'+esc(aj.ad)+' '+f(r.doz,2)+' '+aj.u+' <small>('+esc(aj.amp)+')</small></span></li>';
    var not=[];
    if(aj&&r.adj<1)not.push(T('Adjuvanı 1 mL’lik enjektörle ölçün.','Measure the adjuvant with a 1 mL syringe.'));
    if(r.tasma)not.push(T('Ampul sulandırılmadığı için adjuvan hacmi üstüne eklenir.','The ampoule is undiluted, so the adjuvant adds to the volume.'));
    if(nEnj>1)not.push(T('Karışımı '+nEnj+' enjektöre eşit bölün'+(aj?'; adjuvan dozu toplamdır.':'.'),'Divide equally between '+nEnj+' syringes'+(aj?'; the adjuvant dose is the total.':'.')));
    var taraf=s.n>1?' / '+esc(b.birim)+' × '+s.n:'';
    var h='<p class="bi-et">'+esc(la.ad)+' '+T('dozu','dose')+'</p><p class="bi-sonuc"><b>'+ml(x.v)+'</b><span>'+yuzde(x.c)+taraf+'</span></p>'
      +'<p class="bi-top">'+T('Toplam ','Total ')+'<b>'+f(r.mg,1)+' mg</b>'+(x.kg>0?' · '+f(r.mg/x.kg,1)+' mg/kg':'')+' · '+T('en çok ','max ')+f(x.mx,0)+' mg</p>';
    if(fazla)h+='<p class="bi-uy" role="alert">'+T('Doz sınırı aşılıyor: en çok '+f(x.mx,0)+' mg. Derişimi ya da hacmi azaltın.','Above the dose limit: max '+f(x.mx,0)+' mg. Lower the concentration or volume.')+'</p>';
    else if(x.azaldi)h+='<p class="bi-kisildi">'+T('Doz sınırını aşmamak için '+(x.c!==x.ust?'derişim '+yuzde(x.ust)+' yerine '+yuzde(x.c):'')+(x.v!==b.vd?(x.c!==x.ust?', ':'')+'hacim '+ml(b.vd)+' yerine '+ml(x.v):'')+' yapıldı.',
      'To stay within the limit: '+(x.c!==x.ust?'concentration '+yuzde(x.c)+' instead of '+yuzde(x.ust):'')+(x.v!==b.vd?(x.c!==x.ust?', ':'')+'volume '+ml(x.v)+' instead of '+ml(b.vd):'')+'.')+'</p>';
    if(!(x.kg>0))h+='<p class="bi-kn">'+T('Kiloyu yazın: mg/kg sınırı da hesaplansın.','Enter the weight to apply the mg/kg limit too.')+'</p>';
    h+=enjektor(r,nEnj,her)+'<h3>'+T('Enjektöre çekin','Draw up')+'</h3><ol class="bi-cek">'+li+'</ol>'
      +'<p class="bi-top">'+T('Toplam hacim ','Total volume ')+'<b>'+ml(r.toplam)+'</b></p>'
      +(not.length?'<p class="bi-kn">'+not.join(' ')+'</p>':'');
    kutu.querySelector('.bi-son2').innerHTML=h;

    var e='';
    if(b.adj.length){
      e='<h3>'+T('Eklenebilecek adjuvanlar','Adjuvants you can add')+'</h3><p class="bi-kn">'+T('En çok birini seçin; seçince enjektör tarifine eklenir.','Choose at most one; it is added to the syringe.')+'</p><ul>';
      b.adj.forEach(function(k){
        var a=V.adj[k],t=doz(a,x.kg,x.v*s.n),sec=k===s.adj,hac=hazirla({stok:x.st,hedef:x.c*10,v:x.v,n:s.n,adj:{d:t,a:a.a}}).adj;
        e+='<li'+(sec?' class="bi-secili"':'')+'><button type="button" data-adj="'+k+'" aria-pressed="'+sec+'"><span><b>'+esc(a.ad)+'</b><small>'+esc(a.doz)+'</small></span>'
          +'<span class="bi-mg"><b>'+f(t,2)+' '+a.u+'</b><small>'+ml(hac)+'</small></span></button>'
          +(sec?'<p>'+esc(a.ne)+' '+esc(a.dik)+'</p>':'')+'</li>';
      });
      e+='</ul>';
    }
    kutu.querySelector('.bi-ekle').innerHTML=e;

    if(surgu){var o=kutu.querySelector('.bi-vo');if(o)o.textContent=ml(x.v);return}
    var stoklar=la.st.filter(function(y){return y>=x.c*10-1e-9});
    var g='<div class="bi-al"><span class="bi-et">'+T('Derişim','Concentration')+'</span><div class="bi-dg">'
      +V.der[b.s][s.la].map(function(c){return dugme('c',c,yuzde(c),c===x.c)}).join('')+'</div></div>';
    if(b.v[0]!==b.v[1])g+='<div class="bi-al"><label class="bi-et" for="v-'+id+'">'+T('Hacim','Volume')+' <i>/ '+esc(b.birim)+'</i> <output class="bi-vo">'+ml(x.v)+'</output></label><input id="v-'+id+'" name="v" type="range" min="'+Math.min(b.v[0],x.v)+'" max="'+b.v[1]+'" step="1" value="'+x.v+'"></div>';
    g+='<div class="bi-al"><label class="bi-et" for="st-'+id+'">'+T('Eldeki ampul','Ampoule in hand')+'</label><select id="st-'+id+'" name="st">'
      +stoklar.map(function(y){return '<option value="'+y+'"'+(y===x.st?' selected':'')+'>'+yuzde(y/10)+' ('+f(y)+' mg/mL)</option>'}).join('')+'</select></div>';
    if(s.elle.v||s.elle.c)g+='<div class="bi-dg"><button type="button" data-oto="1">'+T('Otomatik doza dön','Back to automatic dose')+'</button></div>';
    kutu.querySelector('.bi-ayar > div').innerHTML=g;
  }

  var hepsi=[].slice.call(kok.querySelectorAll('.bi-b')),sek=[].slice.call(kok.querySelectorAll('.bi-s')),bol=[].slice.call(kok.querySelectorAll('.bi-g'));
  hepsi.forEach(function(d){d.addEventListener('toggle',function(){
    if(!d.open)return;
    ciz(d);
    hepsi.forEach(function(x){if(x!==d)x.open=false});
    history.replaceState(null,'','#'+d.id);
    requestAnimationFrame(function(){var y=d.getBoundingClientRect().top;if(y<80||y>innerHeight*.6)d.scrollIntoView({behavior:matchMedia('(prefers-reduced-motion:reduce)').matches?'auto':'smooth',block:'start'})});
  })});
  function bolge(g){
    bol.forEach(function(x){x.hidden=x.id!=='bolge-'+g});
    sek.forEach(function(x){if(x.dataset.g===g)x.setAttribute('aria-current','true');else x.removeAttribute('aria-current')});
  }
  sek.forEach(function(a){a.addEventListener('click',function(e){e.preventDefault();bolge(a.dataset.g)})});
  function git(){
    var h=location.hash.slice(1),e=h&&document.getElementById(h);
    if(e&&e.classList.contains('bi-b')){bolge(e.closest('.bi-g').id.slice(6));e.open=true;return true}
    if(e&&/^k\d+$/.test(h)){document.getElementById('bi-kay').open=true;e.scrollIntoView();return true}
    if(e&&e.classList.contains('bi-g')){bolge(h.slice(6));return true}
  }
  kok.classList.add('bi-js');bolge('ust');git();
  window.addEventListener('hashchange',git);
  kok.addEventListener('click',function(e){if(e.target.closest('.cite a'))document.getElementById('bi-kay').open=true});
})();
