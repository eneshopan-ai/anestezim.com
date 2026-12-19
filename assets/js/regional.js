/* Lokal anestezik doz hesaplayıcı. Mantık eneshopan-ai/claude-i-in (Blok Atlası) Tools.tsx ile aynıdır. */
(function(){
  var $=function(i){return document.getElementById(i)};
  if(!$('pct'))return;
  var sides=1;
  var num=function(el){return parseFloat(String(el.value).replace(',','.'))};
  var en=document.documentElement.lang==='en';
  var fmt=function(n,d){return n.toLocaleString(en?'en-GB':'tr-TR',{maximumFractionDigits:d})};
  var mgPerMl=function(p){return p*10};
  function run(){
    var w=num($('kg')),p=num($('pct')),v=num($('vol')),agent=$('agent').value;
    var ok=w>0&&p>0&&v>0;
    var ml=v*sides,mg=ok?mgPerMl(p)*ml:0;
    $('r-mg').textContent=ok?fmt(mg,1)+' mg':'—';
    $('r-sub').textContent=agent+' · '+(ok?fmt(ml,1)+' mL × '+fmt(mgPerMl(p),2)+' mg/mL':(en?'enter values':'değerleri girin'));
    $('r-kg').textContent=ok?fmt(mg/w,2):'—';
  }
  ['agent','pct','vol','kg'].forEach(function(i){$(i).addEventListener('input',run);$(i).addEventListener('change',run)});
  [].forEach.call(document.querySelectorAll('[data-sides]'),function(b){
    b.addEventListener('click',function(){sides=+b.getAttribute('data-sides');
      [].forEach.call(document.querySelectorAll('[data-sides]'),function(x){x.setAttribute('aria-pressed',x===b?'true':'false')});run()});
  });
  run();
})();
