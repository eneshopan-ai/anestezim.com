/* anestezim.com — dil seçimi (TR / EN). Üst menüdeki dil düğmesi ve alt bilgideki dil bağlantıları [data-lang-set]
   taşır: tıklanınca seçim localStorage "lang" anahtarına yazılır. Sayfa başındaki kısa betik, seçilen dilin
   karşılığı olan sayfaya yönlendirir (karşılığı olmayan sayfalar olduğu gibi açılır). Hesaplayıcılarda (#c-...)
   adres işareti korunur, böylece aynı hesaplayıcı diğer dilde açılır.

   İngilizce önerisi (2026-12-19): Türkçe bir sayfaya ilk kez gelen ve tarayıcı dili Türkçe olmayan ziyaretçiye,
   sayfanın İngilizcesi varsa üstte kapatılabilir bir şerit gösterilir. Kendiliğinden yönlendirme yapılmaz
   (arama motorları ve paylaşılan bağlantılar için Türkçe adres aynı kalır); botlara gösterilmez.
   "View in English" seçimi kaydeder ve İngilizce sayfayı açar; kapatma yalnızca şeridi bir daha göstermez. */
(function(){
  function store(k,v){try{localStorage.setItem(k,v)}catch(x){}}
  function read(k){try{return localStorage.getItem(k)}catch(x){return null}}
  document.addEventListener('click',function(e){
    var a=e.target.closest&&e.target.closest('a[data-lang-set]');
    if(!a)return;
    store('lang',a.getAttribute('data-lang-set'));
    var base=function(p){return p.replace(/^\/en\//,'/')};if(location.hash&&/\/(asistan|hesaplayici\/[\w-]+)\/$/.test(location.pathname)&&base(a.pathname)===base(location.pathname))a.hash=location.hash;
  });

  // ---- İngilizce önerisi şeridi
  var html=document.documentElement;
  var pageLang=(html.getAttribute('data-site-lang')||html.lang||'tr').slice(0,2);
  var alt=document.querySelector('link[rel="alternate"][hreflang="en"]');
  if(pageLang!=='tr'||!alt||read('lang')||read('langOffer'))return;
  var n=navigator,langs=(n.languages&&n.languages.length?n.languages:[n.language||'']).map(function(l){return String(l).toLowerCase()});
  if(!langs[0]||langs.some(function(l){return l.slice(0,2)==='tr'}))return;
  if(/bot|crawl|spider|slurp|mediapartners|lighthouse|pagespeed|preview|facebookexternalhit|embedly/i.test(n.userAgent||''))return;
  var href;try{href=new URL(alt.href).pathname+location.hash}catch(x){return}

  var css='.lo-bar{position:relative;z-index:70;background:#0B2A30;color:#fff;font:500 14px/1.4 Inter,-apple-system,BlinkMacSystemFont,"Segoe UI",Roboto,sans-serif}'+
    '.lo-in{max-width:1200px;margin:0 auto;padding:9px 20px;display:flex;align-items:center;gap:12px;flex-wrap:wrap}'+
    '.lo-tx{flex:1 1 240px;min-width:0}.lo-tx small{display:block;opacity:.72;font-size:12.5px}'+
    '.lo-go{display:inline-flex;align-items:center;height:34px;padding:0 14px;border-radius:999px;background:#fff;color:#0A1A21;font-weight:700;text-decoration:none;white-space:nowrap}'+
    '.lo-go:hover{background:#DDF7F2}'+
    '.lo-x{height:34px;padding:0 12px;border-radius:999px;border:1px solid rgba(255,255,255,.35);background:transparent;color:#fff;font:inherit;cursor:pointer;white-space:nowrap}'+
    '.lo-x:hover{background:rgba(255,255,255,.1)}.lo-go:focus-visible,.lo-x:focus-visible{outline:2px solid #5EEAD4;outline-offset:2px}'+
    '@media (max-width:480px){.lo-in{padding:8px 14px;gap:8px}.lo-tx{flex-basis:100%}}';
  function show(){
    var st=document.createElement('style');st.textContent=css;document.head.appendChild(st);
    var bar=document.createElement('div');
    bar.className='lo-bar';bar.setAttribute('role','region');bar.setAttribute('aria-label','Language / Dil');bar.lang='en';
    bar.innerHTML='<div class="lo-in"><span class="lo-tx">This page is available in English.<small lang="tr">Bu sayfanın İngilizcesi de var.</small></span>'+
      '<a class="lo-go" hreflang="en" href="'+href.replace(/"/g,'&quot;')+'">View in English</a>'+
      '<button type="button" class="lo-x" lang="tr" aria-label="Türkçe devam et / Continue in Turkish">Türkçe devam et ✕</button></div>';
    bar.querySelector('.lo-go').addEventListener('click',function(){store('lang','en')});
    bar.querySelector('.lo-x').addEventListener('click',function(){store('langOffer','dismissed');bar.remove()});
    document.body.insertBefore(bar,document.body.firstChild);
  }
  if(document.body)show();else document.addEventListener('DOMContentLoaded',show);
})();
