/* anestezim.com — menü, görünürlük animasyonu, araç filtresi ve yan menü takibi */
(function(){
  var nav=document.querySelector('.nav'),btn=document.querySelector('.menu-btn');
  function setOpen(o){if(!nav)return;nav.setAttribute('data-open',o);if(btn)btn.setAttribute('aria-expanded',o)}
  if(btn)btn.addEventListener('click',function(){setOpen(nav.getAttribute('data-open')!=='true')});
  if(nav)nav.querySelectorAll('ul a').forEach(function(a){if(a.classList.contains('ndd-t'))return;a.addEventListener('click',function(){setOpen(false)})});
  document.addEventListener('keydown',function(e){if(e.key==='Escape'&&nav&&nav.getAttribute('data-open')==='true'){setOpen(false);btn&&btn.focus()}});

  var els=document.querySelectorAll('.reveal');
  if('IntersectionObserver' in window){var io=new IntersectionObserver(function(es){es.forEach(function(e){if(e.isIntersecting){e.target.classList.add('in');io.unobserve(e.target)}})},{rootMargin:'0px 0px -6% 0px'});els.forEach(function(el){io.observe(el)})}
  else els.forEach(function(el){el.classList.add('in')});
  document.querySelectorAll('[data-year]').forEach(function(y){y.textContent=new Date().getFullYear()});

  /* Tema değiştirici (açık / koyu) */
  var tb=document.querySelector('[data-theme-toggle]');
  if(tb){
    tb.addEventListener('click',function(){
      var dark=document.documentElement.getAttribute('data-theme')==='dark'||(!document.documentElement.hasAttribute('data-theme')&&window.matchMedia('(prefers-color-scheme:dark)').matches);
      var next=dark?'light':'dark';
      document.documentElement.setAttribute('data-theme',next);
      try{localStorage.setItem('theme',next)}catch(e){}
      var m=document.querySelector('meta[name="theme-color"]');
      if(m)m.setAttribute('content',next==='dark'?'#0B111E':'#F8FAFD');
    });
  }
  if('serviceWorker' in navigator&&location.protocol==='https:'){
    navigator.serviceWorker.register('/sw.js').catch(function(){});
  }

  /* Araç ve kılavuz filtresi */
  var f=document.querySelector('.filter'),input=f&&f.querySelector('input'),empty=document.querySelector('.empty');
  if(input){
    var norm=function(s){return (s||'').toLocaleLowerCase('tr').normalize('NFD').replace(/[\u0300-\u036f]/g,'').replace(/ı/g,'i')};
    var tools=[].slice.call(document.querySelectorAll('.tool, .guide')),groups=[].slice.call(document.querySelectorAll('.group, .g-group'));
    var run=function(){
      var q=norm(input.value.trim()),shown=0;
      f.classList.toggle('has',!!input.value);
      tools.forEach(function(t){var ok=!q||norm(t.getAttribute('data-q')).indexOf(q)>-1;t.hidden=!ok;if(ok)shown++});
      groups.forEach(function(g){g.hidden=!g.querySelector('.tool:not([hidden]), .guide:not([hidden])')});
      if(empty){empty.classList.toggle('show',!shown);var s=empty.querySelector('[data-q-echo]');if(s)s.textContent=input.value}
    };
    input.addEventListener('input',run);
    f.querySelector('.clear').addEventListener('click',function(){input.value='';run();input.focus()});
    document.querySelectorAll('[data-clear-filter]').forEach(function(b){b.addEventListener('click',function(){input.value='';run();input.focus()})});
  }
  /* Yan menü: görünen kategoriyi işaretle */
  var side=[].slice.call(document.querySelectorAll('.sec-cats a[href^="#"]'));
  if(side.length&&'IntersectionObserver' in window){
    var map={};side.forEach(function(a){map[a.getAttribute('href').slice(1)]=a});
    var so=new IntersectionObserver(function(es){es.forEach(function(e){if(e.isIntersecting){side.forEach(function(a){a.classList.remove('on')});var a=map[e.target.id];if(a)a.classList.add('on')}})},{rootMargin:'-20% 0px -70% 0px'});
    document.querySelectorAll('.group').forEach(function(g){so.observe(g)});
  }
})();
/* Başlık bandı: masaüstünde fareyle başlığın altında panel; dokunmatik/dar ekranda dokununca dokunulan karonun satırının
   hemen altında tam genişlikte (sonraki karolar aşağı kayar) */
(function(){
  var bar=document.querySelector('.hbar');if(!bar)return;
  var panel=bar.querySelector('.hb-panel'),ul=panel&&panel.parentNode;
  /* paneli dokunulan karonun bulunduğu satırın son karosundan hemen sonraya koy */
  var seat=function(li){
    if(!panel||!ul)return;
    var tiles=[].slice.call(ul.children).filter(function(c){return c.classList.contains('hb')}),top=li.offsetTop,last=li;
    tiles.forEach(function(t){if(Math.abs(t.offsetTop-top)<4)last=t});
    ul.insertBefore(panel,last.nextSibling);
  };
  var items=[].slice.call(bar.querySelectorAll('.hb')).filter(function(li){return li.querySelector(':scope > .fly')});
  var narrow=function(){return window.matchMedia('(max-width:960px),(hover:none)').matches};
  var closeAll=function(){
    items.forEach(function(l){l.classList.remove('open');l.querySelector('.hb-t').setAttribute('aria-expanded','false')});
    if(panel){panel.hidden=true;panel.innerHTML='';panel.className='hb-panel'}
  };
  items.forEach(function(li){
    var a=li.querySelector('.hb-t'),f=li.querySelector(':scope > .fly');a.setAttribute('aria-haspopup','true');a.setAttribute('aria-expanded','false');
    a.addEventListener('click',function(e){
      if(!narrow())return;
      var was=li.classList.contains('open');closeAll();e.preventDefault();
      if(was)return;
      li.classList.add('open');a.setAttribute('aria-expanded','true');
      if(panel){seat(li);panel.innerHTML=f.outerHTML;panel.className='hb-panel'+(li.classList.contains('icu')?' icu':'');panel.hidden=false;
        var fl=panel.firstChild;fl.removeAttribute('style');panel.scrollIntoView({block:'nearest',behavior:'smooth'})}
    });
  });
  /* Masaüstü: panel pencerenin sağından taşmasın, aşağıda yer kalmazsa yüksekliği kısılsın */
  var place=function(li){
    var f=li.querySelector(':scope > .fly');if(!f||narrow())return;
    f.style.left='';f.style.maxHeight='';
    var r=li.getBoundingClientRect(),w=f.offsetWidth,vw=document.documentElement.clientWidth,over=r.left+w-(vw-16);
    if(over>0)f.style.left=(-Math.min(over,r.left-16))+'px';
    f.style.maxHeight=Math.max(200,window.innerHeight-r.bottom-26)+'px';
  };
  /* Gecikmeli kapanış: imleç panele inerken komşu başlığın üzerinden geçse de panel hemen değişmez */
  var cur=null,tm=0;
  var show=function(li){if(cur&&cur!==li)cur.classList.remove('hov');cur=li;li.classList.add('hov');li.querySelector('.hb-t').setAttribute('aria-expanded','true');requestAnimationFrame(function(){place(li)})};
  var hide=function(){if(cur){cur.classList.remove('hov');cur.querySelector('.hb-t').setAttribute('aria-expanded','false')}cur=null};
  items.forEach(function(li){
    li.addEventListener('mouseenter',function(){
      if(narrow())return;clearTimeout(tm);
      if(cur===li)return;
      if(cur)tm=setTimeout(function(){show(li)},180);else show(li);
    });
    li.addEventListener('mouseleave',function(){if(narrow())return;clearTimeout(tm);tm=setTimeout(hide,250)});
    li.addEventListener('focusin',function(){requestAnimationFrame(function(){place(li)})});
  });
  document.addEventListener('click',function(e){if(!bar.contains(e.target))closeAll()});
  document.addEventListener('keydown',function(e){if(e.key==='Escape'){closeAll();clearTimeout(tm);hide();if(bar.contains(document.activeElement))document.activeElement.blur()}});
  window.addEventListener('resize',function(){
    if(!panel||panel.hidden)return;
    if(!narrow()){closeAll();return}
    var o=bar.querySelector('.hb.open');if(o){panel.hidden=true;seat(o);panel.hidden=false}  /* döndürmede satır değişirse */
  });
})();
