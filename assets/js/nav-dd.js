/* Üst menü açılır başlıkları (assets/css/nav-dd.css). Masaüstünde fare ile CSS :hover yeterlidir ve başlığa
   tıklamak bölüm sayfasını açar; dokunmatik ekranda ve daraltılmış (mobil) menüde ilk dokunuş paneli açar/kapatır. */
(function(){
  var lis=[].slice.call(document.querySelectorAll('.ndd'));if(!lis.length)return;
  var collapsed=function(){var b=document.querySelector('.menu-btn,.sx-burger');return !!b&&getComputedStyle(b).display!=='none'};
  var touch=function(){return window.matchMedia('(hover:none)').matches};
  var set=function(li,o){li.classList.toggle('open',o);li.querySelector('.ndd-t').setAttribute('aria-expanded',String(o))};
  var closeAll=function(ex){lis.forEach(function(l){if(l!==ex)set(l,false)})};
  lis.forEach(function(li){
    var a=li.querySelector('.ndd-t');
    a.addEventListener('click',function(e){
      if(!collapsed()&&!touch())return;
      e.preventDefault();var o=!li.classList.contains('open');closeAll(li);set(li,o);
    });
    li.addEventListener('mouseenter',function(){if(!collapsed()&&!touch())a.setAttribute('aria-expanded','true')});
    li.addEventListener('mouseleave',function(){if(!collapsed()&&!touch())a.setAttribute('aria-expanded','false')});
  });
  document.addEventListener('click',function(e){if(!e.target.closest||!e.target.closest('.ndd'))closeAll()});
  document.addEventListener('keydown',function(e){if(e.key==='Escape')closeAll()});
})();
