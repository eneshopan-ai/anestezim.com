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
  if(typeof module!=='undefined'&&module.exports){module.exports={hazirla:hazirla,sinir:sinir};return}

  var kok=document.getElementById('bi');if(!kok)return;
  var V=JSON.parse(document.getElementById('bi-veri').textContent);
  var en=document.documentElement.lang==='en',T=function(a,b){return en?b:a};
  var f=function(x,d){return x.toLocaleString(en?'en-GB':'tr-TR',{maximumFractionDigits:d==null?1:d})};
  var ml=function(x){return f(x,x<1?2:1)+' mL'};
  var yuzde=function(c){return en?f(c,3)+'%':'%'+f(c,3)};
  var esc=function(s){return String(s).replace(/[&<>"]/g,function(c){return{'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c]})};
  var kilo='',durum={};

  function basla(id){
    var b=V.b[id],la=Object.keys(V.der[b.s])[0],s={la:la,v:b.vd,n:b.nd,adj:''};
    s.c=b.c[la]||V.guc[b.g][la];s.st=stok(la,s.c);return s;
  }
  function stok(la,c){var a=V.la[la].st.filter(function(x){return x>=c*10-1e-9});return a[0]}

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

  function ciz(d){
    var id=d.dataset.b,b=V.b[id],s=durum[id]||(durum[id]=basla(id)),kutu=d.querySelector('.bi-hesap');
    var der=V.der[b.s],stoklar=V.la[s.la].st.filter(function(x){return x>=s.c*10-1e-9});
    if(!kutu.firstChild){
      kutu.innerHTML='<div class="bi-sec"></div><div class="bi-son2" aria-live="polite"></div>';
      kutu.addEventListener('click',function(e){
        var t=e.target.closest('button');if(!t)return;var q=t.dataset;
        if(q.la){s.la=q.la;s.c=b.c[s.la]||V.guc[b.g][s.la];if(der[s.la].indexOf(s.c)<0)s.c=der[s.la][der[s.la].length-1];s.st=stok(s.la,s.c)}
        else if(q.c){s.c=+q.c;if(s.st<s.c*10-1e-9)s.st=stok(s.la,s.c)}
        else if(q.n)s.n=+q.n;
        else if(q.adj!=null)s.adj=q.adj;
        else if(q.diger)s.diger=!s.diger;
        else return;
        var anahtar=['la','c','n','adj','diger'].filter(function(k){return q[k]!=null})[0],deger=q[anahtar];
        ciz(d);
        var y=kutu.querySelector('[data-'+anahtar+'="'+deger+'"]');if(y)y.focus({preventScroll:true});
      });
      kutu.addEventListener('input',function(e){
        if(e.target.name==='v'){s.v=+e.target.value;kutu.querySelector('.bi-vo').textContent=ml(s.v);sonuc(d)}
        if(e.target.name==='kg'){kilo=e.target.value;sonuc(d)}
      });
      kutu.addEventListener('change',function(e){if(e.target.name==='st'){s.st=+e.target.value;sonuc(d)}});
    }
    var h='<div class="bi-al"><span class="bi-et">'+T('Lokal anestezik','Local anaesthetic')+'</span><div class="bi-dg">'
      +Object.keys(der).map(function(k){return dugme('la',k,esc(V.la[k].ad),k===s.la)}).join('')+'</div></div>'
      +'<div class="bi-al"><span class="bi-et">'+T('Hedef derişim','Target concentration')+'</span><div class="bi-dg">'
      +der[s.la].map(function(c){return dugme('c',c,yuzde(c),c===s.c)}).join('')+'</div></div>';
    if(b.v[0]!==b.v[1])h+='<div class="bi-al"><label class="bi-et" for="v-'+id+'">'+T('Hacim','Volume')+' <i>/ '+esc(b.birim)+'</i> <output class="bi-vo">'+ml(s.v)+'</output></label><input id="v-'+id+'" name="v" type="range" min="'+b.v[0]+'" max="'+b.v[1]+'" step="1" value="'+s.v+'"></div>';
    if(b.n>1){var a='';for(var i=1;i<=b.n;i++)a+=dugme('n',i,b.n===2?(i===1?T('Tek taraf','One side'):T('İki taraf','Both sides')):i,i===s.n);
      h+='<div class="bi-al"><span class="bi-et">'+(b.n===2?T('Uygulama','Sides'):T('Kaç ','How many ')+esc(b.birim)+T('?',b.birim==='nerve'||b.birim==='level'||b.birim==='finger'?'s?':'?'))+'</span><div class="bi-dg">'+a+'</div></div>'}
    if(b.adj.length){
      var ana=b.adj.filter(function(k){return V.adj[k].ana}),dig=b.adj.filter(function(k){return !V.adj[k].ana});
      if(dig.indexOf(s.adj)>-1)s.diger=true;
      h+='<div class="bi-al"><span class="bi-et">'+T('Adjuvan','Adjuvant')+'</span><div class="bi-dg bi-adj">'+dugme('adj','',T('Yok','None'),!s.adj)
        +ana.concat(s.diger?dig:[]).map(function(k){return dugme('adj',k,esc(V.adj[k].ad),k===s.adj)}).join('')
        +(dig.length?'<button type="button" class="bi-dig" data-diger="1" aria-expanded="'+!!s.diger+'">'+(s.diger?T('Daha az','Fewer'):T('Diğerleri','More'))+'</button>':'')+'</div></div>';
    }
    h+='<div class="bi-iki"><div class="bi-al"><label class="bi-et" for="st-'+id+'">'+T('Eldeki ampul','Ampoule in hand')+'</label><select id="st-'+id+'" name="st">'
      +stoklar.map(function(x){return '<option value="'+x+'"'+(x===s.st?' selected':'')+'>'+yuzde(x/10)+' ('+f(x)+' mg/mL)</option>'}).join('')+'</select></div>'
      +'<div class="bi-al"><label class="bi-et" for="kg-'+id+'">'+T('Kilo (isteğe bağlı)','Weight (optional)')+'</label><input id="kg-'+id+'" name="kg" type="text" inputmode="decimal" maxlength="5" placeholder="kg" autocomplete="off" value="'+esc(kilo)+'"></div></div>';
    kutu.firstChild.innerHTML=h;sonuc(d);
  }

  function sonuc(d){
    var id=d.dataset.b,b=V.b[id],s=durum[id],la=V.la[s.la],aj=s.adj?V.adj[s.adj]:null;
    var r=hazirla({stok:s.st,hedef:s.c*10,v:s.v,n:s.n,adj:aj});
    var kg=parseFloat(String(kilo).replace(',','.')),mx=sinir(la,kg,s.adj==='adr'),fazla=r.mg>mx+1e-6;
    /* taraf başına ayrı enjektör; küçük hacimli çok noktalı bloklarda tek havuz 20 mL'lik enjektörlere bölünür */
    var ayri=b.n===2,nEnj=ayri?s.n*Math.ceil(r.birim/20.99):Math.ceil(r.toplam/20.99),her=r.toplam/nEnj;
    var li='<li><i class="bi-r bi-k-la"></i><b>'+ml(r.la)+'</b> <span>'+esc(la.ad)+' '+yuzde(s.st/10)+'</span></li>';
    if(r.sf>0)li+='<li><i class="bi-r bi-k-sf"></i><b>'+ml(r.sf)+'</b> <span>'+T('Serum fizyolojik','Normal saline')+'</span></li>';
    if(aj)li+='<li><i class="bi-r bi-k-ad"></i><b>'+ml(r.adj)+'</b> <span>'+esc(aj.ad)+' '+f(r.doz,2)+' '+aj.u+' <small>('+esc(aj.amp)+')</small></span></li>';
    var not=[];
    if(aj&&r.adj<1)not.push(T('Adjuvanı 1 mL’lik enjektörle ölçün.','Measure the adjuvant with a 1 mL syringe.'));
    if(r.tasma)not.push(T('Ampul sulandırılmadığı için adjuvan hacmi üstüne eklenir.','The ampoule is undiluted, so the adjuvant adds to the volume.'));
    if(nEnj>1)not.push(T('Karışımı '+nEnj+' enjektöre eşit bölün'+(aj?'; adjuvan dozu toplamdır.':'.'),'Divide equally between '+nEnj+' syringes'+(aj?'; the adjuvant dose is the total.':'.')));
    var h=enjektor(r,nEnj,her)+'<h3>'+T('Çekilecek miktarlar','Draw up')+'</h3><ol class="bi-cek">'+li+'</ol>'
      +'<p class="bi-top">'+T('Toplam ','Total ')+'<b>'+ml(r.toplam)+'</b> · <b>'+f(r.mg,1)+' mg</b> '+esc(la.ad.toLocaleLowerCase(en?'en':'tr'))+(kg>0?' · '+f(r.mg/kg,1)+' mg/kg':'')+'</p>'
      +(fazla?'<p class="bi-uy" role="alert">'+T('Doz sınırı aşılıyor: en çok '+f(mx,0)+' mg. Derişimi ya da hacmi azaltın.','Above the dose limit: max '+f(mx,0)+' mg. Lower the concentration or volume.')+'</p>'
        :'<p class="bi-ok">'+T('Sınırın içinde: en çok ','Within the limit: max ')+f(mx,0)+' mg'+(kg>0?'':T(' (kilo girilirse mg/kg sınırı da denetlenir)',' (enter weight to check the mg/kg limit too)'))+'</p>')
      +(not.length?'<p class="bi-kn">'+not.join(' ')+'</p>':'')
      +(aj?'<div class="bi-ab"><b>'+esc(aj.ad)+': '+esc(aj.doz)+'</b> '+esc(aj.ne)+' '+esc(aj.dik)+'</div>':'');
    d.querySelector('.bi-son2').innerHTML=h;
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
