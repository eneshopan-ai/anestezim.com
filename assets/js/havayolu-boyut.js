/* Tüp, LMA ve bleyd boyutu. Sınırlar sayfadaki #tb-veri JSON'undan (tools/havayolu_boyut.py) okunur.
   Hasta bilgisi saklanmaz ve gönderilmez. */
(function(){
  var ERISKIN=192,YD=28/30.4375; /* ay */
  function alt(t,v){for(var i=0;i<t.length;i++)if(v<t[i][0])return t[i];return null}
  function yarim(v){return Math.floor(v*2+1e-9)/2}
  function kiloya(t,kg){return t.filter(function(r){return kg>=r[1]&&kg<=r[2]})}
  /* lümenin %70'i (yenidoğan) ya da %50'si: en büyük kateter; hiçbiri sığmıyorsa en küçüğü ve kapladığı oran */
  function kateter(id,yd){
    var ust=id*3*(yd?.7:.5),u=[5,6,8,10,12,14].filter(function(f){return f<=ust+1e-9});
    return u.length?{fr:u[u.length-1]}:{fr:5,oran:Math.round(500/(id*3))};
  }
  /* h: {ay, kg, boy, cin} (bilinmeyen null) */
  function hesap(V,h){
    var ay=h.ay,kg=h.kg,boy=h.boy,cin=h.cin||null,s={};
    var yd=(ay!=null&&ay<YD)||((ay==null||ay<12)&&kg!=null&&kg<3),er=ay!=null&&ay>=ERISKIN;
    s.grup=yd?'yd':ay==null?null:er?'eriskin':'cocuk';
    /* tüp */
    if(!s.grup)s.tup={eksik:'yas'};
    else if(yd||ay<12){
      if(kg==null)s.tup={eksik:'kilo'};
      else if(yd){
        var r=alt(V.yd,kg);
        s.tup={kafsiz:r?r[1]:3.5,kafli:kg>=3?V.kafli[0][1]:null,agiz:r&&kg>=.5?[r[2],r[2]]:null};
        if(s.tup.agiz)s.tup.burun=[r[2]+1,r[2]+1];
      }else s.tup={kafli:alt(V.kafli,ay)[1],kafsiz:3.5,agiz:[kg/2+8,kg/2+8],burun:[kg/2+9,kg/2+9]};
    }else if(!er){
      var y=ay/12;
      s.tup={kafli:alt(V.kafli,ay)[1],kafsiz:y<8?yarim(y/4+4):null,agiz:[y/2+12,y/2+13],burun:[y/2+15,y/2+15]};
    }else s.tup={eriskin:true,k:[6,7],e:[7,8],agizK:21,agizE:23,cin:cin,boyla:boy?boy/7-2.5:null};
    if(s.grup==='cocuk'&&boy&&boy>=43&&!s.tup.eksik){var b=V.boy.filter(function(x){return boy<x[0]+1})[0];if(b)s.tup.boyla=b[1]}
    if(!s.tup.eksik){
      var id=er?(cin==='e'?7:6):s.tup.kafli||s.tup.kafsiz;
      s.tup.kateter=kateter(id,yd);s.tup.kateterId=id;
    }
    /* LMA */
    if(kg!=null)s.lma={lma:kiloya(V.lma,kg),igel:kiloya(V.igel,kg),cin:er?cin:null};
    else s.lma=er&&cin?{cin:cin,lma:[],igel:[]}:{eksik:'kilo'};
    /* bleyd */
    s.bleyd=!s.grup?{eksik:'yas'}:yd?{no:'0'}:er?{no:'3',eriskin:true}:{no:String(alt(V.bleyd,ay)[1]),kucuk:ay<36};
    /* çift lümenli tüp */
    if(er&&boy&&cin){var c=V.clt[cin];s.clt={fr:boy<=c[0]?c[1]:c[2],cm:12+boy/10}}
    return s;
  }
  if(typeof module!=='undefined'&&module.exports){module.exports={hesap:hesap,kateter:kateter};return}

  var kok=document.getElementById('tb');if(!kok)return;
  var EN=document.documentElement.lang.indexOf('en')===0,T=function(a,b){return EN?b:a},$=function(i){return document.getElementById(i)};
  var V=JSON.parse($('tb-veri').textContent),yas=$('tb-yas'),yb=$('tb-yb'),kgI=$('tb-kg'),boyI=$('tb-boy'),cinI=$('tb-cin'),uy=$('tb-uy');
  function sayi(v,b){var s=b==null?String(parseFloat(v.toFixed(1))):v.toFixed(b);return EN?s:s.replace('.',',')}
  function mm(v){return sayi(v,1)}
  function no(s){return EN?s.replace(',','.'):s}
  function kay(){return '<sup class="cite">'+[].map.call(arguments,function(k){return '<a href="#k'+V.ref[k]+'">'+V.ref[k]+'</a>'}).join(',')+'</sup>'}
  function aralik(a){var x=sayi(a[0]),y=sayi(a[1]);return x===y?x:x+'–'+y}
  function buyuk(xs){return '<div class="tb-n">'+xs.map(function(x){return '<p><b>'+x[0]+'</b><span>'+x[1]+'</span></p>'}).join('')+'</div>'}
  function satirlar(xs){return '<dl>'+xs.filter(Boolean).map(function(x){return '<div><dt>'+x[0]+'</dt><dd>'+x[1]+'</dd></div>'}).join('')+'</dl>'}
  function not(s){return '<p class="tb-not">'+s+'</p>'}
  function bekle(e){return '<p class="tb-bos">'+(e==='kilo'?T('Kilo girin','Enter weight'):T('Yaş girin','Enter age'))+'</p>'}

  function tup(t,g){
    if(t.eksik)return bekle(t.eksik);
    var h='',st=[],k=t.kateter;
    if(t.eriskin){
      var K=[mm(t.k[0])+'–'+mm(t.k[1]),T('mm, kadın','mm, female')],R=[mm(t.e[0])+'–'+mm(t.e[1]),T('mm, erkek','mm, male')];
      h=buyuk(t.cin==='k'?[K]:t.cin==='e'?[R]:[K,R]);
      st.push([T('Ağızdan derinlik','Oral depth'),(t.cin?(t.cin==='k'?21:23)+' cm':T('kadın 21, erkek 23 cm','female 21, male 23 cm'))+kay('evron')]);
      if(t.boyla)st.push([T('Boya göre derinlik','Depth by height'),sayi(t.boyla)+' cm'+kay('varshney')]);
    }else{
      var n=[];
      if(t.kafli)n.push([mm(t.kafli),T('mm, kaflı','mm, cuffed')]);
      if(t.kafsiz)n.push([mm(t.kafsiz),T('mm, kafsız','mm, uncuffed')]);
      h=buyuk(n);
      if(t.agiz)st.push([T('Ağızdan derinlik','Oral depth'),aralik(t.agiz)+' cm'+(g==='yd'?kay('msdyd'):t.agiz[0]===t.agiz[1]?kay('lau'):kay('ebenebe','lau'))]);
      if(t.boyla)st.push([T('Boya göre derinlik','Depth by height'),sayi(t.boyla)+' cm'+kay('ebenebe')]);
      if(t.burun)st.push([T('Burundan derinlik','Nasal depth'),aralik(t.burun)+' cm'+(g==='yd'?kay('safer'):kay('lau'))]);
    }
    st.push([T('Aspirasyon kateteri','Suction catheter'),(k.oran?k.fr+' Fr'+T(' (lümenin %'+k.oran+'’i)',' ('+k.oran+'% of lumen)'):T('en çok '+k.fr+' Fr','max '+k.fr+' Fr'))+T(' · '+mm(t.kateterId)+' tüp için',' · for '+mm(t.kateterId)+' tube')+kay('aarc')]);
    h+=satirlar(st);
    if(t.eriskin)h+=not(T('Elektif cerrahi içindir; küçük tüpte boğaz ağrısı daha azdır.','For elective surgery; smaller tubes cause less sore throat.')+kay('bauer','karmali')+' '+T('Yoğun sekresyon ya da hava akımı kısıtlılığında büyük boyu seçin.','Prefer the larger size with heavy secretions or airflow limitation.')+kay('karmali'));
    else if(g==='yd')h+=not(t.kafli?T('Kaflı tüp 3 kg’dan sonra kullanılabilir.','Cuffed tubes can be used above 3 kg.')+kay('esaic','microcuff'):T('3 kg altında kafsız tüp.','Uncuffed tube below 3 kg.')+kay('msdyd','esaic'));
    else h+=not(T('Kaflı boy Microcuff çizelgesine göredir; başka markada kutudaki çizelgeye bakın.','Cuffed size follows the Microcuff chart; check the pack for other brands.')+kay('microcuff'));
    return h;
  }
  function lma(l){
    if(l.eksik)return bekle(l.eksik);
    var veya=T(' veya ',' or ');
    if(!l.lma.length&&!l.igel.length)return buyuk([[l.cin==='k'?'4':'5',T('no, cinsiyete göre','size, by sex')]])+not(T('Kilo girince üreticinin ağırlık çizelgesi de gösterilir.','Enter weight to see the manufacturer’s chart too.')+kay('kihara','smida'));
    var ad=function(t){return t.map(function(r){return no(r[0])}).join(veya)};
    var n=[[ad(l.lma),'LMA']];n.push(l.igel.length?[ad(l.igel),'i-gel']:['—',T('i-gel: 2 kg altında yok','i-gel: none below 2 kg')]);
    var ett=l.igel.filter(function(r){return r[4]}),hac=function(j){return l.lma.filter(function(r){return r[j]}).map(function(r){return (l.lma.length>1?T('No ','Size ')+r[0]+': ':'')+r[j]+' mL'}).join(', ')};
    return buyuk(n)+satirlar([
      [T('LMA Classic, en çok hava','LMA Classic, max air'),hac(3)+kay('lma')],
      hac(4)&&[T('LMA Supreme, en çok hava','LMA Supreme, max air'),hac(4)+kay('lma')],
      ett.length&&[T('i-gel içinden en çok tüp','Max tube through i-gel'),ett.map(function(r){return (l.igel.length>1?T('No ','Size ')+no(r[0])+': ':'')+mm(r[4])+' mm'}).join(', ')+kay('igel')],
      l.cin&&[T('Cinsiyete göre','By sex'),T('No ','Size ')+(l.cin==='k'?4:5)+kay('kihara','smida')]
    ])+not(T('Kaf basıncı en çok 60 cmH₂O.','Cuff pressure at most 60 cmH₂O.')+kay('lma'));
  }
  function bleyd(b,g){
    if(b.eksik)return bekle(b.eksik);
    if(b.eriskin)return buyuk([['3','Macintosh']])+not(T('Yedekte 4 numara. Yoğun bakım çalışmalarında 3 numaranın ilk deneme başarısı daha yüksekti.','Keep size 4 as backup. In critical care studies size 3 had higher first-pass success.')+kay('godet','landefeld'));
    if(g==='yd')return buyuk([['0',T('Miller (düz)','Miller (straight)')]])+not(T('00 ve 1 numara da hazır olsun.','Keep sizes 00 and 1 ready.')+kay('nrp')+' '+T('Miller 0, Macintosh 0’dan iyi görüntü verir.','Miller 0 gives a better view than Macintosh 0.')+kay('saracoglu'));
    return buyuk([[b.no,T('Miller ya da Macintosh','Miller or Macintosh')]])+not(b.kucuk?T('Küçük çocukta düz bleyd tercih edilir','A straight blade is preferred in small children')+kay('msdped')+T('; 1–24 ayda iki bleyd benzer görüntü verdi.','; at 1–24 months both gave similar views.')+kay('varghese'):T('Yaş tablosuna göre. Uzun ya da kısa çocukta komşu boyu da hazır tutun.','From an age table. Keep the adjacent size ready for tall or short children.')+kay('msdped'));
  }
  function oku(i,en,cok){ /* boş: null, geçersiz: undefined */
    var s=i.value.trim().replace(',','.'),v=s===''?null:/^\d*\.?\d+$|^\d+\.$/.test(s)?parseFloat(s):NaN,hata=v!==null&&!(v>=en&&v<=cok);
    i.setAttribute('aria-invalid',hata?'true':'false');return hata?undefined:v;
  }
  function yazKart(i,h){var e=$('tb-'+i).querySelector('.tb-s');if(e._h!==h){e._h=h;e.innerHTML=h}}
  function guncelle(){
    var c=parseFloat(yb.value)||1/30.4375,y=oku(yas,0,Math.floor(1320/c)),k=oku(kgI,.4,300),b=oku(boyI,25,220),u=[];
    if(y===undefined)u.push(T('Yaş 0–110 yıl arasında olmalı.','Age must be between 0 and 110 years.'));
    if(k===undefined)u.push(T('Kilo 0,4–300 kg arasında olmalı.','Weight must be between 0.4 and 300 kg.'));
    if(b===undefined)u.push(T('Boy 25–220 cm arasında olmalı.','Height must be between 25 and 220 cm.'));
    var ay=y==null?null:y*c;
    if(k&&ay!=null&&ay<192){ /* yalnız yazım hatasını yakalayan kaba denetim */
      var bek=ay<12?3.5+ay*0.55:2*(ay/12)+8;
      if(k>bek*2.8||(ay>=1&&k<bek*0.45))u.push(T('Kilo ile yaş uyumsuz görünüyor; birimi ve değerleri denetleyin.','Weight and age look inconsistent; check the values and unit.'));
    }
    uy.textContent=u.join(' ');uy.hidden=!u.length;
    /* geçersiz alan varken sonuç gösterilmez */
    var gecersiz=y===undefined||k===undefined||b===undefined,s=hesap(V,gecersiz?{ay:null,kg:null,boy:null}:{ay:ay,kg:k,boy:b,cin:cinI.value});
    yazKart('tup',tup(s.tup,s.grup));yazKart('lma',lma(s.lma));yazKart('bleyd',bleyd(s.bleyd,s.grup));
    $('tb-clt').hidden=!s.clt;
    if(s.clt)yazKart('clt',buyuk([[String(s.clt.fr),'Fr'],[sayi(s.clt.cm),T('cm derinlik','cm depth')]])+not(T('Boy ve cinsiyete göre başlangıç seçimi; tablo sık sık büyük gösterir.','Starting choice by height and sex; the table often overestimates.')+kay('shah','ideris')+' '+T('Yerini bronkoskopla doğrulayın.','Confirm with a bronchoscope.')+kay('brodsky')));
  }
  [yas,kgI,boyI].forEach(function(i){i.addEventListener('input',guncelle)});[yb,cinI].forEach(function(i){i.addEventListener('change',guncelle)});
  $('tb-form').addEventListener('submit',function(e){e.preventDefault()});
  /* kaynak numarasına ya da bölüm bağlantısına basınca kapalı bölüm açılır */
  function ac(){
    var e=location.hash.length>1&&$(location.hash.slice(1));if(!e||!kok.contains(e))return;
    var d=e.closest('details');if(d&&!d.open){d.open=true;e.scrollIntoView()}
  }
  kok.addEventListener('click',function(e){if(e.target.closest('.cite a'))$('tb-kay').open=true});
  window.addEventListener('hashchange',ac);guncelle();ac();
})();
