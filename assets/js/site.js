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
  var side=[].slice.call(document.querySelectorAll('.side .sub a'));
  if(side.length&&'IntersectionObserver' in window){
    var map={};side.forEach(function(a){map[a.getAttribute('href').slice(1)]=a});
    var so=new IntersectionObserver(function(es){es.forEach(function(e){if(e.isIntersecting){side.forEach(function(a){a.classList.remove('on')});var a=map[e.target.id];if(a)a.classList.add('on')}})},{rootMargin:'-20% 0px -70% 0px'});
    document.querySelectorAll('.group').forEach(function(g){so.observe(g)});
  }
})();
/* Sol liste: üzerine gelince masaüstünde, dokunulunca/tıklanınca mobilde alt başlıklar */
(function(){
  var side=document.querySelector('.side');if(!side)return;
  var ul=side.querySelector('ul');if(!ul)return;
  var all=[].slice.call(ul.children);
  if(all.length%2===1)all[all.length-1].classList.add('lone');
  var items=all.filter(function(li){return li.querySelector('.fly')});
  var mob=function(){return window.matchMedia('(max-width:960px)').matches};
  var narrow=function(){return mob()||window.matchMedia('(hover:none)').matches};
  var closeAll=function(){
    items.forEach(function(l){l.classList.remove('open');var a=l.querySelector('a.main');if(a)a.setAttribute('aria-expanded','false')});
    [].slice.call(ul.querySelectorAll('.fly-row')).forEach(function(r){r.remove()});
  };
  items.forEach(function(li){
    var a=li.querySelector('a.main'),f=li.querySelector('.fly');a.setAttribute('aria-haspopup','true');a.setAttribute('aria-expanded','false');
    a.addEventListener('click',function(e){
      if(!narrow())return;
      var was=li.classList.contains('open');closeAll();e.preventDefault();
      if(was)return;
      li.classList.add('open');a.setAttribute('aria-expanded','true');
      if(mob()){
        /* Panel, dokunulan kartın satırının hemen altında, tam genişlikte açılır */
        var kids=[].slice.call(ul.children),i=kids.indexOf(li),end=kids[Math.min(i%2===0?i+1:i,kids.length-1)];
        var row=document.createElement('li');row.className='fly-row '+(li.className||'').replace(/\b(open|lone)\b/g,'').trim();
        row.innerHTML=f.outerHTML;row.firstChild.removeAttribute('style');end.parentNode.insertBefore(row,end.nextSibling);
        row.scrollIntoView({block:'nearest',behavior:'smooth'});
      }
    });
  });
  /* Masaüstü: alt kısımdaki başlıkların paneli ekranın altından taşmasın, yukarı hizalansın */
  var place=function(li){
    var f=li.querySelector(':scope > .fly');if(!f||mob())return;
    f.style.top='';f.style.maxHeight='';
    /* Görünür alan: pencere ile paneli kırpan üst öğenin (ör. overflow:hidden hero) kesişimi */
    var lo=80,hi=window.innerHeight-16,p=li.parentElement;
    for(;p&&p!==document.body;p=p.parentElement){var o=getComputedStyle(p).overflow;if(o!=='visible'){var pr=p.getBoundingClientRect();lo=Math.max(lo,pr.top+8);hi=Math.min(hi,pr.bottom-8);break}}
    var r=li.getBoundingClientRect(),h=f.scrollHeight,top=-8,over=r.top+top+h-hi;
    if(over>0)top-=Math.min(over,Math.max(0,r.top+top-lo));
    f.style.top=top+'px';f.style.maxHeight=Math.max(160,hi-(r.top+top))+'px';
  };
  /* Masaüstü fare: panel gecikmeli kapanır; imleç çapraz giderken başka başlığın üzerinden geçse de
     panel hemen değişmez, panele ulaşılırsa zamanlayıcı iptal edilir */
  var cur=null,tm=0;
  var show=function(li){if(cur&&cur!==li)cur.classList.remove('hov');cur=li;li.classList.add('hov');requestAnimationFrame(function(){place(li)})};
  var hide=function(){if(cur)cur.classList.remove('hov');cur=null};
  items.forEach(function(li){
    li.addEventListener('mouseenter',function(){
      if(narrow())return;clearTimeout(tm);
      if(cur===li)return;
      if(cur)tm=setTimeout(function(){show(li)},200);else show(li);
    });
    li.addEventListener('mouseleave',function(){
      if(narrow())return;clearTimeout(tm);
      tm=setTimeout(hide,250);
    });
    li.addEventListener('focusin',function(){requestAnimationFrame(function(){place(li)})});
  });
  document.addEventListener('click',function(e){if(!side.contains(e.target))closeAll()});
  document.addEventListener('keydown',function(e){if(e.key==='Escape'){closeAll();clearTimeout(tm);hide();if(document.activeElement)document.activeElement.blur()}});
})();
