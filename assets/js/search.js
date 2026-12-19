/* anestezim.com — site içi arama paleti (Mac'te ⌘K, Windows/Linux'ta Ctrl K, ayrıca "/").
   Veriyi assets/data/araclar.json dosyasından okur; script etiketi data-root ile site köküne göreli yolu verir. */
(function(){
  var me=document.currentScript,root=(me&&me.getAttribute('data-root'))||'';
  /* Dil: <html lang="en"> sayfalarında İngilizce dizin (data-index) ve arayüz metinleri kullanılır. */
  var idx=(me&&me.getAttribute('data-index'))||root+'assets/data/araclar.json';
  var EN=(document.documentElement.getAttribute('data-site-lang')||document.documentElement.lang)==='en';
  var T=EN?{dlg:'Site search',ph:'Search drugs, scores, guidelines or calculators…',ar:'Search',nav:'navigate',op:'open',cl:'close',ld:'Loading…',qa:'Quick access',none:function(q){return 'No results for “'+q+'”. Try a different drug name, score or abbreviation.'}}
         :{dlg:'Site içi arama',ph:'İlaç, skor, kılavuz veya hesaplayıcı ara…',ar:'Ara',nav:'gezin',op:'aç',cl:'kapat',ld:'Yükleniyor…',qa:'Hızlı erişim',none:function(q){return '“'+q+'” için sonuç yok. Farklı bir ilaç adı, skor veya kısaltma deneyin.'}};
  var data=null,items=[],sel=0,lastFocus=null;
  var norm=function(s){return (s||'').toLocaleLowerCase('tr').normalize('NFD').replace(/[\u0300-\u036f]/g,'').replace(/ı/g,'i')};
  var esc=function(s){return String(s).replace(/[&<>"]/g,function(c){return {'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c]})};
  /* Platform: Mac/iOS'ta Command (⌘), diğerlerinde Ctrl. Dokunmatik cihazlarda kısayol ipucu gösterilmez. */
  var plat=((navigator.userAgentData&&navigator.userAgentData.platform)||navigator.platform||navigator.userAgent||'');
  var mac=/mac|iphone|ipad|ipod/i.test(plat);
  var touch=window.matchMedia&&window.matchMedia('(hover:none),(pointer:coarse)').matches;
  document.querySelectorAll('kbd[data-kbd]').forEach(function(k){
    k.textContent=mac?'⌘K':'Ctrl K';k.setAttribute('aria-label',mac?'Command K':'Control K');k.hidden=!!touch;
  });
  var el=document.createElement('div');
  el.className='palette';el.setAttribute('role','dialog');el.setAttribute('aria-modal','true');el.setAttribute('aria-label',T.dlg);
  el.innerHTML='<div class="pal"><div class="pal-in"><svg class="ic" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round"><circle cx="11" cy="11" r="8"/><path d="m21 21-4.3-4.3"/></svg>'+
    '<input type="search" placeholder="'+T.ph+'" aria-label="'+T.ar+'" aria-controls="pal-list" autocomplete="off" spellcheck="false"><button type="button" data-close>Esc</button></div>'+
    '<ul class="pal-list" id="pal-list" role="listbox"></ul>'+
    '<div class="pal-foot"><span><kbd>↑</kbd><kbd>↓</kbd>'+T.nav+'</span><span><kbd>↵</kbd>'+T.op+'</span><span><kbd>Esc</kbd>'+T.cl+'</span></div></div>';
  document.body.appendChild(el);
  var input=el.querySelector('input'),list=el.querySelector('.pal-list');
  function load(){
    if(data)return Promise.resolve(data);
    return fetch(idx).then(function(r){return r.json()}).then(function(d){data=d;d.items.forEach(function(i){i._q=norm(i.t+' '+i.s+' '+i.k+' '+i.c+' '+i.sec)});return d});
  }
  function render(){
    var q=norm(input.value.trim()),out;
    if(!data){list.innerHTML='<li class="pal-empty">'+T.ld+'</li>';return}
    if(!q){out=data.items.filter(function(i){return i.featured});list.innerHTML='<li class="pal-head" role="presentation">'+T.qa+'</li>'}
    else{var w=q.split(/\s+/);out=data.items.filter(function(i){return w.every(function(x){return i._q.indexOf(x)>-1})});list.innerHTML=''}
    items=out.slice(0,40);sel=0;
    if(!items.length){list.innerHTML='<li class="pal-empty">'+T.none(esc(input.value))+'</li>';return}
    list.innerHTML+=items.map(function(i,n){return '<li><a role="option" id="po-'+n+'" href="'+(i.u.charAt(0)==='/'?i.u:root+i.u)+'" style="--c:'+i.col+';--cs:'+i.soft+'"'+(n===0?' aria-selected="true"':'')+'><span class="ti">'+i.ic+'</span><span><b>'+esc(i.t)+'</b><small>'+esc(i.s)+'</small></span><em>'+esc(i.sec)+'</em></a></li>'}).join('');
    input.setAttribute('aria-activedescendant','po-0');
  }
  function move(d){var a=list.querySelectorAll('a[role=option]');if(!a.length)return;a[sel].removeAttribute('aria-selected');sel=(sel+d+a.length)%a.length;a[sel].setAttribute('aria-selected','true');a[sel].scrollIntoView({block:'nearest'});input.setAttribute('aria-activedescendant','po-'+sel)}
  function open(){lastFocus=document.activeElement;el.classList.add('open');document.documentElement.style.overflow='hidden';input.value='';render();load().then(render);setTimeout(function(){input.focus()},10)}
  function close(){el.classList.remove('open');document.documentElement.style.overflow='';if(lastFocus&&lastFocus.focus)lastFocus.focus()}
  input.addEventListener('input',render);
  input.addEventListener('keydown',function(e){
    if(e.key==='ArrowDown'){e.preventDefault();move(1)}else if(e.key==='ArrowUp'){e.preventDefault();move(-1)}
    else if(e.key==='Enter'){var a=list.querySelectorAll('a[role=option]')[sel];if(a){e.preventDefault();close();location.href=a.href}}
    else if(e.key==='Tab'){e.preventDefault()}
  });
  el.addEventListener('click',function(e){if(e.target===el||e.target.closest('[data-close]'))close();var a=e.target.closest('a[role=option]');if(a)close()});
  document.addEventListener('keydown',function(e){
    var t=e.target,typing=t&&(t.tagName==='INPUT'||t.tagName==='TEXTAREA'||t.isContentEditable);
    if((e.key==='k'||e.key==='K')&&(mac?e.metaKey&&!e.ctrlKey:e.ctrlKey&&!e.metaKey)&&!e.altKey){e.preventDefault();el.classList.contains('open')?close():open()}
    else if(e.key==='/'&&!typing&&!el.classList.contains('open')){e.preventDefault();open()}
    else if(e.key==='Escape'&&el.classList.contains('open')){close()}
  });
  document.querySelectorAll('[data-search-open]').forEach(function(b){b.addEventListener('click',open)});
})();
