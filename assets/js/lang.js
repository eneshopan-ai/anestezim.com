/* anestezim.com — dil seçimi (TR / EN). Üst menüdeki dil düğmesi ve alt bilgideki dil bağlantıları [data-lang-set]
   taşır: tıklanınca seçim localStorage "lang" anahtarına yazılır. Sayfa başındaki kısa betik, seçilen dilin
   karşılığı olan sayfaya yönlendirir (karşılığı olmayan sayfalar olduğu gibi açılır). Hesaplayıcılarda (#c-...)
   adres işareti korunur, böylece aynı hesaplayıcı diğer dilde açılır. */
(function(){
  document.addEventListener('click',function(e){
    var a=e.target.closest&&e.target.closest('a[data-lang-set]');
    if(!a)return;
    try{localStorage.setItem('lang',a.getAttribute('data-lang-set'))}catch(x){}
    if(/\/asistan\/$/.test(a.pathname)&&location.hash&&/\/asistan\/$/.test(location.pathname))a.hash=location.hash;
  });
})();
