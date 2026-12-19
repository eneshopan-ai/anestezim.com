/* anestezim.com — çerez onayı (KVKK / GDPR).
 *
 * İlke: zorunlu olmayan hiçbir çerez veya reklam komut dosyası, kullanıcı açıkça "Kabul et" demeden yüklenmez.
 *  - Zorunlu: sitenin çalışması için tarayıcıda tutulan tercihler (tema, bu onay kaydı, hesaplayıcı ayarları). Her zaman açık.
 *  - Çerezsiz ölçüm: Cloudflare Web Analytics; çerez kullanmaz, onaydan bağımsız çalışır (bilgi amaçlı gösterilir).
 *  - Reklam: Google AdSense. Yalnızca onay verilirse ve <script data-adsense-client="ca-pub-…"> doluysa yüklenir.
 *
 * Kayıt: localStorage "anestezim.consent" = {v, ads, ts}. CONSENT_VERSION artırılırsa herkese yeniden sorulur.
 * Tercih sonradan [data-consent-open] öğeleriyle (altbilgideki "Çerez tercihleri") değiştirilebilir.
 * Google Consent Mode v2 varsayılanları "denied" olarak dataLayer'a yazılır; seçim yapılınca güncellenir.
 *
 * Genel API: window.anestezimConsent.get() / .open() / .onAds(fn) — fn yalnızca reklam onayı varken çalışır. */
(function () {
  'use strict';
  var KEY = 'anestezim.consent';
  var CONSENT_VERSION = 1;
  var me = document.currentScript;
  var ADS_CLIENT = (me && me.getAttribute('data-adsense-client') || '').trim();
  var root = (me && me.getAttribute('data-root')) || '/';
  var adsWaiters = [];
  var adsLoaded = false;

  // Google Consent Mode v2: ileride eklenecek Google etiketleri bu varsayılanlara uyar.
  window.dataLayer = window.dataLayer || [];
  function gtag() { window.dataLayer.push(arguments); }
  gtag('consent', 'default', {
    ad_storage: 'denied', ad_user_data: 'denied', ad_personalization: 'denied',
    analytics_storage: 'denied', functionality_storage: 'granted', security_storage: 'granted',
    wait_for_update: 500
  });

  function read() {
    try {
      var c = JSON.parse(localStorage.getItem(KEY) || 'null');
      return c && c.v === CONSENT_VERSION ? c : null;
    } catch (e) { return null; }
  }
  function write(ads) {
    var revoked = adsLoaded && !ads;
    var c = { v: CONSENT_VERSION, ads: !!ads, ts: new Date().toISOString() };
    try { localStorage.setItem(KEY, JSON.stringify(c)); } catch (e) { /* özel sekme: yalnızca bu oturum */ }
    state = c;
    if (revoked) { location.reload(); return c; } // yüklenmiş reklam kodunu sayfadan kaldırmanın tek güvenli yolu
    apply();
    return c;
  }
  var state = read();

  function apply() {
    var ads = !!(state && state.ads);
    gtag('consent', 'update', {
      ad_storage: ads ? 'granted' : 'denied',
      ad_user_data: ads ? 'granted' : 'denied',
      ad_personalization: ads ? 'granted' : 'denied'
    });
    if (ads) {
      loadAds();
      adsWaiters.splice(0).forEach(function (fn) { try { fn(); } catch (e) { /* yut */ } });
    }
  }

  // Reklam yükleme noktası: AdSense kodu yalnızca burada ve yalnızca onaydan sonra eklenir.
  function loadAds() {
    if (adsLoaded || !ADS_CLIENT) return;
    adsLoaded = true;
    var s = document.createElement('script');
    s.async = true;
    s.src = 'https://pagead2.googlesyndication.com/pagead/js/adsbygoogle.js?client=' + encodeURIComponent(ADS_CLIENT);
    s.crossOrigin = 'anonymous';
    document.head.appendChild(s);
  }

  // ---------------------------------------------------------------- Arayüz
  var banner, dialog, lastFocus;
  function el(html) { var d = document.createElement('div'); d.innerHTML = html.trim(); return d.firstChild; }
  var policy = root + 'gizlilik/';
  // Metinler sayfa diline göre (<html lang="en"> veya data-site-lang="en" ise İngilizce).
  var EN = (document.documentElement.getAttribute('data-site-lang') || document.documentElement.lang) === 'en';
  var T = EN ? {
    notice: 'Cookie notice', yours: 'Your cookie choice',
    body: 'The site stores the preferences it needs to work in your browser and counts visits without cookies. Advertising cookies are used only if you consent; rejecting them does not restrict any feature of the site. Details:',
    policy: 'Privacy and Cookie Policy', reject: 'Reject', prefs: 'Preferences', accept: 'Accept',
    title: 'Cookie preferences', sub: 'You can change your choice at any time from the “Cookie preferences” link at the bottom of the page.',
    ess: 'Essential', essP: 'Information kept in your browser for the site to work, such as theme, language, calculator settings and this preference record. It is not sent to a server.', always: 'Always on',
    meas: 'Cookieless visit measurement', measP: 'Cloudflare Web Analytics measures aggregate page views without cookies; it does not store an identifier that identifies you.', noCookie: 'No cookies',
    ads: 'Advertising cookies', adsP: 'Google AdSense advertisements and the cookies they use. When off, the advertising script is never loaded.', allowAds: 'Allow advertising cookies',
    rejectAll: 'Reject all', save: 'Save choice', acceptAll: 'Accept all'
  } : {
    notice: 'Çerez bildirimi', yours: 'Çerez tercihiniz',
    body: 'Site, çalışması için gerekli tercihleri tarayıcınızda saklar ve ziyaretleri çerez kullanmadan sayar. Reklam çerezleri yalnızca onay verirseniz kullanılır; reddetmeniz sitenin hiçbir özelliğini kısıtlamaz. Ayrıntılar:',
    policy: 'Gizlilik ve Çerez Politikası', reject: 'Reddet', prefs: 'Tercihler', accept: 'Kabul et',
    title: 'Çerez tercihleri', sub: 'Seçiminizi istediğiniz zaman sayfa altındaki “Çerez tercihleri” bağlantısından değiştirebilirsiniz.',
    ess: 'Zorunlu', essP: 'Tema, dil, hesaplayıcı ayarları ve bu tercih kaydı gibi sitenin çalışması için tarayıcınızda tutulan bilgiler. Sunucuya gönderilmez.', always: 'Her zaman açık',
    meas: 'Çerezsiz ziyaret ölçümü', measP: 'Cloudflare Web Analytics, çerez kullanmadan toplu sayfa görüntüleme sayısını ölçer; sizi tanımlayan bir kimlik saklamaz.', noCookie: 'Çerez yok',
    ads: 'Reklam çerezleri', adsP: 'Google AdSense reklamları ve bunların kullandığı çerezler. Kapalıysa reklam komut dosyası hiç yüklenmez.', allowAds: 'Reklam çerezlerine izin ver',
    rejectAll: 'Tümünü reddet', save: 'Seçimi kaydet', acceptAll: 'Tümünü kabul et'
  };

  function showBanner() {
    if (banner) { banner.hidden = false; return; }
    banner = el(
      '<section class="cc-banner" role="region" aria-label="' + T.notice + '">' +
        '<div class="cc-in">' +
          '<div class="cc-tx"><b>' + T.yours + '</b>' +
          '<p>' + T.body + ' <a href="' + policy + '">' + T.policy + '</a>.</p></div>' +
          '<div class="cc-act">' +
            '<button type="button" class="cc-btn" data-cc="reject">' + T.reject + '</button>' +
            '<button type="button" class="cc-btn cc-link" data-cc="prefs">' + T.prefs + '</button>' +
            '<button type="button" class="cc-btn" data-cc="accept">' + T.accept + '</button>' +
          '</div>' +
        '</div>' +
      '</section>');
    banner.addEventListener('click', onAction);
    document.body.appendChild(banner);
  }
  function hideBanner() { if (banner) banner.hidden = true; }

  function openPrefs() {
    lastFocus = document.activeElement;
    if (!dialog) {
      dialog = el(
        '<div class="cc-modal" role="dialog" aria-modal="true" aria-labelledby="cc-h" hidden>' +
          '<div class="cc-card">' +
            '<h2 id="cc-h">' + T.title + '</h2>' +
            '<p class="cc-sub">' + T.sub + '</p>' +
            '<div class="cc-row"><div><b>' + T.ess + '</b><p>' + T.essP + '</p></div><span class="cc-on">' + T.always + '</span></div>' +
            '<div class="cc-row"><div><b>' + T.meas + '</b><p>' + T.measP + '</p></div><span class="cc-on">' + T.noCookie + '</span></div>' +
            '<div class="cc-row"><div><b>' + T.ads + '</b><p>' + T.adsP + '</p></div>' +
              '<label class="cc-sw"><input type="checkbox" id="cc-ads"><span aria-hidden="true"></span><span class="sr-only">' + T.allowAds + '</span></label></div>' +
            '<div class="cc-act">' +
              '<button type="button" class="cc-btn" data-cc="reject">' + T.rejectAll + '</button>' +
              '<button type="button" class="cc-btn" data-cc="save">' + T.save + '</button>' +
              '<button type="button" class="cc-btn" data-cc="accept">' + T.acceptAll + '</button>' +
            '</div>' +
            '<p class="cc-foot"><a href="' + policy + '">' + T.policy + '</a></p>' +
          '</div>' +
        '</div>');
      dialog.addEventListener('click', function (e) { if (e.target === dialog) closePrefs(); else onAction(e); });
      dialog.addEventListener('keydown', function (e) {
        if (e.key === 'Escape') { closePrefs(); return; }
        if (e.key !== 'Tab') return;
        var f = dialog.querySelectorAll('button, input, a[href]');
        var first = f[0], last = f[f.length - 1];
        if (e.shiftKey && document.activeElement === first) { e.preventDefault(); last.focus(); }
        else if (!e.shiftKey && document.activeElement === last) { e.preventDefault(); first.focus(); }
      });
      document.body.appendChild(dialog);
    }
    dialog.querySelector('#cc-ads').checked = !!(state && state.ads);
    dialog.hidden = false;
    document.documentElement.classList.add('cc-lock');
    dialog.querySelector('#cc-ads').focus();
  }
  function closePrefs() {
    if (!dialog || dialog.hidden) return;
    dialog.hidden = true;
    document.documentElement.classList.remove('cc-lock');
    if (!state) showBanner();
    if (lastFocus && lastFocus.focus) lastFocus.focus();
  }

  function onAction(e) {
    var b = e.target.closest('[data-cc]');
    if (!b) return;
    var a = b.getAttribute('data-cc');
    if (a === 'prefs') { openPrefs(); return; }
    if (a === 'accept') write(true);
    else if (a === 'reject') write(false);
    else if (a === 'save') write(dialog.querySelector('#cc-ads').checked);
    hideBanner();
    closePrefs();
  }

  document.addEventListener('click', function (e) {
    var t = e.target.closest && e.target.closest('[data-consent-open]');
    if (t) { e.preventDefault(); openPrefs(); }
  });

  window.anestezimConsent = {
    get: function () { return state ? { ads: state.ads, ts: state.ts } : null; },
    open: openPrefs,
    onAds: function (fn) { if (state && state.ads) fn(); else adsWaiters.push(fn); }
  };

  function init() { if (state) apply(); else showBanner(); }
  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', init); else init();
})();
