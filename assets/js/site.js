(function(){
  var nav=document.querySelector('.nav'),btn=document.querySelector('.menu-btn');
  if(btn){btn.addEventListener('click',function(){var o=nav.getAttribute('data-open')==='true';nav.setAttribute('data-open',!o);btn.setAttribute('aria-expanded',!o)});
    nav.querySelectorAll('ul a').forEach(function(a){a.addEventListener('click',function(){nav.setAttribute('data-open','false');btn.setAttribute('aria-expanded','false')})});}
  var els=document.querySelectorAll('.reveal');
  if('IntersectionObserver' in window){var io=new IntersectionObserver(function(es){es.forEach(function(e){if(e.isIntersecting){e.target.classList.add('in');io.unobserve(e.target)}})},{rootMargin:'0px 0px -8% 0px'});els.forEach(function(el){io.observe(el)})}
  else els.forEach(function(el){el.classList.add('in')});
  var y=document.getElementById('yil');if(y)y.textContent=new Date().getFullYear();
})();
