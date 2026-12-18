// Yalla service worker: the app opens instantly and works offline.
const VERSION = 'yalla-v83';
const SHELL = ['./', 'index.html', 'alarm-D86W1YEZ.js', 'areas-19b3cbXI.js', 'arrival-zQfdcA6a.js', 'ask-B19SHCkx.js', 'bargain-_UVDgyf4.js', 'bookings-M9HQkF4E.js', 'care-CWshcuPN.js', 'careReq-CfwpYfQA.js', 'cash-Blk03t8-.js', 'checkout-BkVfvT00.js', 'city-U0rl6ICn.js', 'citypass-D5485R6R.js', 'compare-DAA-e9cv.js', 'confirmed-BqztsA5x.js', 'daymap-Bf-9rfDe.js', 'days-D_dsVlVi.js', 'distance-L6Q-atIA.js', 'eat-DBhe1M44.js', 'ecard-Cp5VpTS1.js', 'embassy-DDdg33yj.js', 'excards-BBWTZ-wz.js', 'fakecall-DoBLPUU4.js', 'favs-D3qHaRIl.js', 'guide-hIoNRTQH.js', 'guides-BCcEhN3I.js', 'herofx-D7HKVHW2.js', 'holidays-C5OOz9Mr.js', 'hotelloc-DVv_AXw_.js', 'index-Csp-w3sM.js', 'index-mjwbG_Ay.css', 'join-e9C2Qivv.js', 'journal-Dy5uNN8h.js', 'keys-NzuTAZhl.js', 'medplan-_zdm8zOk.js', 'meds-BCfB937P.js', 'metro-DcPI8W7E.js', 'move-usADthja.js', 'mydata-l19WoB80.js', 'mytips-DLtzwWZv.js', 'nearby-CLJomre_.js', 'numbers-CmtqEuBn.js', 'phrases-BMIwlfph.js', 'pins-D1fCB5Ar.js', 'planner-Dpnp51Ch.js', 'planqr-DzPA-nZB.js', 'plans-Dktm-zLx.js', 'points-D1EP79Gn.js', 'price-C2Usd5U7.js', 'privacy-BaQSqVWz.js', 'qibla-uijl_90s.js', 'quiz-Bx7noCTx.js', 'rate-CI-0o-k4.js', 'rates-zp2taao-.js', 'receipt-CB_6PGOV.js', 'report-FR60FPlW.js', 'ride-dh7ytpSD.js', 'saferide-_IM8ETjL.js', 'search-D7_-sTfC.js', 'settings-DwJ1Dz2E.js', 'shopping-DWxOfU8N.js', 'signs-FhffenUB.js', 'split-bwa1Z-dn.js', 'stats-zLwpZ3ms.js', 'stay-VFNp6nNQ.js', 'story-CyPhwoGD.js', 'team-DDrDHXax.js', 'terms-CrkpfoQR.js', 'timeconv-hO4M6gS9.js', 'timer-H0G35baq.js', 'transit-CtQTU_27.js', 'tripprint-Cr77nAC3.js', 'trips-R8S0VDdy.js', 'units-D3YFkRc1.js', 'visa-CQiYTGsw.js', 'water-DF-qNyT2.js', 'whatsnew-CB2vWrhp.js', 'config.js', 'js/cloud.js', 'manifest.webmanifest',
  'icons/logo.webp', 'icons/logo.png', 'icons/mark.png', 'icons/icon-192.png', 'icons/icon-512.png', 'icons/maskable-512.png', 'icons/icon-180.png', 'icons/icon-32.png',
  ...['pyramids','gem','khan','azhar','coptic','tahrir','felucca','citadel','karnak','luxortemple','kings','hatshepsut','philae','abusimbel','nubia','bibalex','qaitbay','alexmuseum','saqqara','rasmohammed','bluehole','stcatherine'].map(k => `photos/${k}-t.webp`),
  ...['pyramids','karnak','abusimbel','philae'].map(k => `photos/${k}.webp`)];
// Libraries and fonts from these hosts are cached after first use; live data (Supabase, rates, weather, map tiles) is not.
const CDN = ['esm.sh', 'unpkg.com', 'fonts.googleapis.com', 'fonts.gstatic.com'];

self.addEventListener('install', e => {
  e.waitUntil(caches.open(VERSION).then(c => c.addAll(SHELL)).then(() => self.skipWaiting()));
});
self.addEventListener('activate', e => {
  e.waitUntil(caches.keys().then(keys => Promise.all(keys.filter(k => k !== VERSION).map(k => caches.delete(k)))).then(() => self.clients.claim()));
});
self.addEventListener('fetch', e => {
  const req = e.request;
  if (req.method !== 'GET') return;
  const url = new URL(req.url);
  const same = url.origin === self.location.origin;
  if (!same && !CDN.includes(url.hostname)) return; // network only
  // The app's own files: always fresh when online (so updates show at once), from the cache when offline.
  if (req.mode === 'navigate') {
    e.respondWith(fetch(req).then(r => { const copy = r.clone(); caches.open(VERSION).then(c => c.put('index.html', copy)); return r; })
      .catch(() => caches.match('index.html')));
    return;
  }
  // Photos and icons never change once published: serve them from the cache first.
  if (same && /\/(photos|icons)\//.test(url.pathname)) {
    e.respondWith(caches.match(req).then(hit => hit || fetch(req).then(r => { if (r.ok) { const copy = r.clone(); caches.open(VERSION).then(c => c.put(req, copy)); } return r; })));
    return;
  }
  if (same) {
    e.respondWith(fetch(req, { cache: 'no-cache' }).then(r => { if (r.ok) { const copy = r.clone(); caches.open(VERSION).then(c => c.put(req, copy)); } return r; })
      .catch(() => caches.match(req, { ignoreSearch: true })));
    return;
  }
  // Libraries and fonts: cache first, refreshed in the background.
  e.respondWith(caches.match(req).then(hit => {
    const net = fetch(req).then(r => { if (r.ok || r.type === 'opaque') { const copy = r.clone(); caches.open(VERSION).then(c => c.put(req, copy)); } return r; }).catch(() => hit);
    return hit || net;
  }));
});
