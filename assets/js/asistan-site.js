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
  var last='anesthesia',lastCalc=null;
  function has(list,id){return !!(list&&list.some(function(e){return e.calcId===id}))}
  function esc(t){return String(t).replace(/[&<>"']/g,function(c){return {'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]})}
  function section(h){
    var AA=window.AA||{};
    if(h.indexOf('c-')===0){
      var id=h.slice(2),a=has(AA.ANESTHESIA_CATALOG,id),i=has(AA.ICU_CATALOG,id);
      return a&&i?last:i?'icu':a?'anesthesia':last;
    }
    return last;
  }
  function update(route,title){
    var h=route||'',k=section(h);last=k;
    var S=SEC[k],t=document.getElementById('sx-title'),c=document.getElementById('sx-crumb');
    var crumb='<a href="'+S[1]+'">'+S[0]+'</a>';
    if(h.indexOf('c-')===0&&title)lastCalc={route:h,title:title};
    // Bilgi / ilaç kaynakları sayfasında üst basamak, gelinen hesaplayıcıdır.
    if((h.indexOf('info-')===0||h.indexOf('ref-')===0)&&lastCalc)crumb+='<span aria-hidden="true">›</span><a href="'+location.pathname+'#'+esc(lastCalc.route)+'">'+esc(lastCalc.title)+'</a>';
    if(title)crumb+='<span aria-hidden="true">›</span><span aria-current="page">'+esc(title)+'</span>';
    if(t)t.textContent=title||S[0];
    if(c)c.innerHTML=crumb;
    document.title=(title?title+' — ':'')+(EN?'Calculators':'Hesaplayıcılar')+' — Anestezim';
    document.body.setAttribute('data-sx-sec',k);
  }
  document.addEventListener('aa:screen',function(e){update(e.detail.route,e.detail.title)});
  var AA=window.AA;if(AA&&AA.App&&AA.App.screen)update(AA.App.current(),AA.App.screen.title);
  var y=document.getElementById('sx-yil');if(y)y.textContent=new Date().getFullYear();
})();
