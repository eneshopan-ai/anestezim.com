/* Site çerçevesi: mobil menü ve aktif sekme işareti (uygulama mantığına dokunmaz). */
(function(){
  var nav=document.querySelector('.sx-nav'),btn=document.querySelector('.sx-burger');
  function setOpen(o){nav.setAttribute('data-open',o);btn.setAttribute('aria-expanded',o)}
  if(btn){
    btn.addEventListener('click',function(){setOpen(nav.getAttribute('data-open')!=='true')});
    document.addEventListener('keydown',function(e){if(e.key==='Escape'&&nav.getAttribute('data-open')==='true'){setOpen(false);btn.focus()}});
  }
  var tabs=document.querySelectorAll('.sx-tabs a'),last='home';
  function has(list,id){return !!(list&&list.some(function(e){return e.calcId===id}))}
  function mark(){
    var h=(location.hash||'').replace(/^#/,'')||'home',k='home',AA=window.AA||{};
    if(h==='anesthesia'||h==='icu'||h==='patients'||h==='settings')k=h;
    else if(h.indexOf('p-')===0)k='patients';
    else if(h.indexOf('c-')===0){var id=h.slice(2),a=has(AA.ANESTHESIA_CATALOG,id),i=has(AA.ICU_CATALOG,id);k=a&&i?(last==='icu'?'icu':'anesthesia'):i?'icu':a?'anesthesia':last;}
    else if(h!=='home')k=last;
    last=k;
    var T={anesthesia:['Anesteziyoloji','../anestezi/'],icu:['Yoğun Bakım','../yogun-bakim/']}[k];
    var t=document.getElementById('sx-title'),c=document.getElementById('sx-crumb');
    if(t)t.textContent=T?T[0]:'Anesteziyoloji ve Yoğun Bakım';
    if(c)c.innerHTML=T?'<a href="'+T[1]+'">'+T[0]+'</a><span aria-hidden="true">›</span>Hesaplayıcılar':'Hesaplayıcılar';
    document.querySelectorAll('.sx-menu a[data-sec]').forEach(function(a){if(a.getAttribute('data-sec')===k)a.setAttribute('aria-current','page');else a.removeAttribute('aria-current')});
    document.body.classList.toggle('sx-inner',h!=='home');
    document.body.setAttribute('data-sx-sec',k);
    document.body.setAttribute('data-sx-view',h);
    tabs.forEach(function(a){if(a.getAttribute('data-tab')===k)a.setAttribute('aria-current','page');else a.removeAttribute('aria-current')});
  }
  mark();window.addEventListener('hashchange',mark);
  var y=document.getElementById('sx-yil');if(y)y.textContent=new Date().getFullYear();
})();
