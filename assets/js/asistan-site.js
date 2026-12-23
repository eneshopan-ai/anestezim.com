/* Site çerçevesi: mobil menü, sayfa başlığı ve konum (breadcrumb) satırı (uygulama mantığına dokunmaz).
   Hesaplayıcılar sıradan site sayfaları gibi gösterilir: sekme çubuğu, geri düğmesi ve ekran geçişi yoktur;
   gezinme üst menü, konum satırı ve tarayıcının kendi geri düğmesiyle yapılır. */
(function(){
  var nav=document.querySelector('.sx-nav'),btn=document.querySelector('.sx-burger');
  function setOpen(o){nav.setAttribute('data-open',o);btn.setAttribute('aria-expanded',o)}
  if(btn){
    btn.addEventListener('click',function(){setOpen(nav.getAttribute('data-open')!=='true')});
    document.addEventListener('keydown',function(e){if(e.key==='Escape'&&nav.getAttribute('data-open')==='true'){setOpen(false);btn.focus()}});
  }
  var EN=document.documentElement.getAttribute('data-site-lang')==='en',R=window.AA_SITE_ROOT||'../';
  var SEC=EN?{anesthesia:['Anaesthesiology',R+'anestezi/'],icu:['Intensive Care',R+'yogun-bakim/']}:{anesthesia:['Anesteziyoloji',R+'anestezi/'],icu:['Yoğun Bakım',R+'yogun-bakim/']};
  // Hesaplayıcının kendi sayfası: başlık ve sekme adı sayfada yazılı olanlardır (tools/build.py)
  var OWN=window.AA_ROUTE||'',ownTitle=document.title,h1=document.getElementById('sx-title'),ownName=h1?h1.textContent:'',cr=document.getElementById('sx-crumb'),ownCrumb=cr?cr.innerHTML:'';
  var last='anesthesia',lastCalc=OWN?{route:OWN,title:ownName}:null;
  function has(list,id){return !!(list&&list.some(function(e){return e.calcId===id}))}
  function esc(t){return String(t).replace(/[&<>"']/g,function(c){return {'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]})}
  function section(h){
    var AA=window.AA||{};
    if(OWN&&h===OWN&&ownCrumb)return /\/anestezi\//.test(ownCrumb.split('</a>')[0])?'anesthesia':'icu';
    if(h.indexOf('c-')===0){
      var id=h.slice(2),a=has(AA.ANESTHESIA_CATALOG,id),i=has(AA.ICU_CATALOG,id);
      return a&&i?last:i?'icu':a?'anesthesia':last;
    }
    return last;
  }
  if(OWN)last=section(OWN);
  function update(route,title){
    var h=route||'',k=section(h);last=k;
    var own=!!OWN&&h===OWN;
    if(own)title=ownName;
    // Araç altındaki bilgi bölümü yalnızca aracın kendi ekranında görünür (bilgi ekranında aynı metin yinelenmesin)
    var ci=document.getElementById('calc-info');if(ci)ci.hidden=!own;
    var S=SEC[k],t=document.getElementById('sx-title'),c=document.getElementById('sx-crumb');
    var crumb='<a href="'+S[1]+'">'+S[0]+'</a>';
    if(h.indexOf('c-')===0&&title)lastCalc={route:h,title:title};
    // Bilgi / ilaç kaynakları sayfasında üst basamak, gelinen hesaplayıcıdır.
    if((h.indexOf('info-')===0||h.indexOf('ref-')===0)&&lastCalc)crumb+='<span aria-hidden="true">›</span><a href="'+location.pathname+'#'+esc(lastCalc.route)+'">'+esc(lastCalc.title)+'</a>';
    if(title)crumb+='<span aria-hidden="true">›</span><span aria-current="page">'+esc(title)+'</span>';
    if(t)t.textContent=title||S[0];
    if(c)c.innerHTML=own&&ownCrumb?ownCrumb:crumb; // aracın kendi sayfasında konum satırı sayfada yazılı olandır (tools/build.py)
    document.title=own?ownTitle:(title?title+' — ':'')+(EN?'Calculators':'Hesaplayıcılar')+' — Anestezim';
    document.body.setAttribute('data-sx-sec',k);
  }
  document.addEventListener('aa:screen',function(e){update(e.detail.route,e.detail.title)});
  var AA=window.AA;if(AA&&AA.App&&AA.App.screen)update(AA.App.current(),AA.App.screen.title);
  var y=document.getElementById('sx-yil');if(y)y.textContent=new Date().getFullYear();
})();
