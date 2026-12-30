/* Fosfat replasmanı: girilen değerin satırını bulur. Eşikler tablo satırlarındaki data-mg / data-mm'den
   (tools/fosfat.py) okunur; doz burada yazılmaz. Girilen değer saklanmaz ve gönderilmez. */
(function(){
  var KAT=0.323,UST={mg:20,mm:6.5};
  function sayi(t){t=String(t).trim().replace(',','.');return /^\d*\.?\d+$|^\d+\.$/.test(t)?parseFloat(t):NaN}
  /* bant: [{mg,mm,dahil}] sırayla; üst sınırı olmayan son satır. Satır numarası, geçersizse -1 */
  function bul(bant,v,b){
    if(!(v>0)||v>UST[b])return -1;
    for(var i=0;i<bant.length;i++)if(bant[i][b]==null||v<bant[i][b]||(bant[i].dahil&&v===bant[i][b]))return i;
    return -1;
  }
  if(typeof module!=='undefined'){module.exports={bul:bul,sayi:sayi};return}
  var kok=document.getElementById('fs');if(!kok)return;
  var en=document.documentElement.lang.slice(0,2)==='en',p=document.getElementById('fs-p'),b=document.getElementById('fs-b'),
      c=document.getElementById('fs-c'),s=document.getElementById('fs-s'),tr=[].slice.call(kok.querySelectorAll('.fs-t tbody tr'));
  var bant=tr.map(function(r){var d=r.dataset;return d.mg?{mg:+d.mg,mm:+d.mm,dahil:d.dahil==='1'}:{}});
  function yaz(v){var t=String(+v.toFixed(2));return en?t:t.replace('.',',')}
  function ciz(){
    var bos=!p.value.trim(),v=sayi(p.value),i=bos?-1:bul(bant,v,b.value),mg=b.value==='mg';
    tr.forEach(function(r,k){r.classList.toggle('sec',k===i)});
    p.setAttribute('aria-invalid',!bos&&i<0);
    c.textContent=bos?'':i<0?kok.dataset.hata:yaz(v)+(mg?' mg/dL = ':' mmol/L = ')+yaz(mg?v*KAT:v/KAT)+(mg?' mmol/L':' mg/dL');
    s.hidden=i<0;s.textContent='';
    if(i<0)return;
    s.style.setProperty('--b',tr[i].style.getPropertyValue('--b'));
    var h=document.createElement('h2');h.textContent=tr[i].querySelector('th b').textContent.replace('*','');s.appendChild(h);
    tr[i].querySelectorAll('td:not(.fs-yok)').forEach(function(t){
      var d=document.createElement('div');d.className='fs-h';d.innerHTML=t.innerHTML;d.firstElementChild.removeAttribute('aria-hidden');s.appendChild(d)});
  }
  p.addEventListener('input',ciz);b.addEventListener('change',ciz);
  document.getElementById('fs-form').addEventListener('submit',function(e){e.preventDefault();p.blur()});
  ciz();
})();
