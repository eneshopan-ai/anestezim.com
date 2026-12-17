/* anestezim.com — menü, görünürlük animasyonu, araç filtresi ve yan menü takibi */
(function(){
  var nav=document.querySelector('.nav'),btn=document.querySelector('.menu-btn');
  function setOpen(o){if(!nav)return;nav.setAttribute('data-open',o);if(btn)btn.setAttribute('aria-expanded',o)}
  if(btn)btn.addEventListener('click',function(){setOpen(nav.getAttribute('data-open')!=='true')});
  if(nav)nav.querySelectorAll('ul a').forEach(function(a){a.addEventListener('click',function(){setOpen(false)})});
  document.addEventListener('keydown',function(e){if(e.key==='Escape'&&nav&&nav.getAttribute('data-open')==='true'){setOpen(false);btn&&btn.focus()}});

  var els=document.querySelectorAll('.reveal');
  if('IntersectionObserver' in window){var io=new IntersectionObserver(function(es){es.forEach(function(e){if(e.isIntersecting){e.target.classList.add('in');io.unobserve(e.target)}})},{rootMargin:'0px 0px -6% 0px'});els.forEach(function(el){io.observe(el)})}
  else els.forEach(function(el){el.classList.add('in')});
  document.querySelectorAll('[data-year]').forEach(function(y){y.textContent=new Date().getFullYear()});

  /* Araç filtresi (Anestezi / Yoğun Bakım sayfaları) */
  var f=document.querySelector('.filter'),input=f&&f.querySelector('input'),empty=document.querySelector('.empty');
  if(input){
    var norm=function(s){return (s||'').toLocaleLowerCase('tr').normalize('NFD').replace(/[\u0300-\u036f]/g,'').replace(/ı/g,'i')};
    var tools=[].slice.call(document.querySelectorAll('.tool')),groups=[].slice.call(document.querySelectorAll('.group'));
    var run=function(){
      var q=norm(input.value.trim()),shown=0;
      f.classList.toggle('has',!!input.value);
      tools.forEach(function(t){var ok=!q||norm(t.getAttribute('data-q')).indexOf(q)>-1;t.hidden=!ok;if(ok)shown++});
      groups.forEach(function(g){g.hidden=!g.querySelector('.tool:not([hidden])')});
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
  var items=[].slice.call(side.querySelectorAll('ul > li')).filter(function(li){return li.querySelector('.fly')});
  var m=document.createElement('div');m.className='side-fly-m';m.setAttribute('aria-live','polite');side.appendChild(m);
  var narrow=function(){return window.matchMedia('(max-width:960px)').matches||window.matchMedia('(hover:none)').matches};
  var closeAll=function(){items.forEach(function(l){l.classList.remove('open');var a=l.querySelector('a.main');if(a)a.setAttribute('aria-expanded','false')});m.innerHTML='';m.className='side-fly-m'};
  items.forEach(function(li){
    var a=li.querySelector('a.main'),f=li.querySelector('.fly');a.setAttribute('aria-haspopup','true');a.setAttribute('aria-expanded','false');
    a.addEventListener('click',function(e){
      if(!narrow())return;
      var was=li.classList.contains('open');closeAll();e.preventDefault();
      if(!was){li.classList.add('open');a.setAttribute('aria-expanded','true');
        if(window.matchMedia('(max-width:960px)').matches){m.innerHTML=f.outerHTML;m.className='side-fly-m '+(li.className||'').replace(/open/,'').trim()}}
    });
  });
  document.addEventListener('click',function(e){if(!side.contains(e.target))closeAll()});
  document.addEventListener('keydown',function(e){if(e.key==='Escape'){closeAll();if(document.activeElement)document.activeElement.blur()}});
})();
