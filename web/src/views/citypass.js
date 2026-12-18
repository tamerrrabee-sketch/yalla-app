/* Phase 13: the private Egypt passport, one stamp for each city the visitor reaches (screen "citypass").
   Ways to get a stamp: "Stamp the city I'm in" (the phone's location is read once and compared with the
   city centres in CITYPASS.json; only the city and the date are kept, never the position), stamping a place
   of that city in "My Egypt passport", or adding it by hand (the stamp then says BY HAND).
   Everything stays on this phone (S.cityStamps). Nothing is sent to Yalla and the cloud backup does not include it.
   The passport is a keepsake and says so: it is not an official document. */
import { CITYPASS, L, PLACES, S, V, dlFile, esc, ic, render, save, t, toast, topbar, view } from '../legacy/app.js';

const R = 6371, rad = x => x * Math.PI / 180;
/** @param {number} a1 @param {number} o1 @param {number} a2 @param {number} o2 */
export const km = (a1, o1, a2, o2) => { const dA = rad(a2 - a1), dO = rad(o2 - o1), h = Math.sin(dA / 2) ** 2 + Math.cos(rad(a1)) * Math.cos(rad(a2)) * Math.sin(dO / 2) ** 2; return 2 * R * Math.asin(Math.sqrt(h)); };
/** The nearest listed city whose radius covers the point, or null. @param {number} lat @param {number} lon */
export const cityAt = (lat, lon) => {
  let best = null, bd = 1e9;
  for (const c of CITYPASS.cities) { const d = km(lat, lon, c.la, c.lo); if (d <= c.r && d < bd) { best = c.k; bd = d; } }
  return best;
};
const C = k => CITYPASS.cities.find(c => c.k === k);
/** @param {any} c */
const nm = c => c.n[S.lang] || c.n.en;
const ddmmyy = ts => { const d = new Date(ts); return `${String(d.getDate()).padStart(2, '0')}.${String(d.getMonth() + 1).padStart(2, '0')}.${d.getFullYear()}`; };
const up = s => (S.lang === 'ar' || S.lang === 'zh') ? s : s.toLocaleUpperCase(S.lang);
const xe = s => esc(String(s));

const MOTIF = {
  dome: 'M6 36H34M10 36V24H30V36M10 24Q20 8 30 24M20 12V6M35 36V12M33.5 12H36.5',
  pyramid: 'M0 36H40M2 36L17 9L32 36M17 9L21 36M27 36L34 24L40 34',
  lighthouse: 'M0 36H40M14 36L17 13H23L26 36ZM15 13H25V8H15ZM20 8V4M5 5L12 9M35 5L28 9',
  columns: 'M4 36H36M6 7H34M4 11H36M9 11V36M17 11V36M23 11V36M31 11V36',
  pylon: 'M0 36H40M3 36L8 9H17L18 36M22 36L23 9H32L37 36M18 19H22',
  sail: 'M7 30H33L29 35H11ZM20 30V3M20 4L33 26H20M1 39Q5 36 9 39T17 39T25 39T33 39T41 39',
  sun: 'M20 4V6M20 22V24M10 14H12M28 14H30M13 7L14.5 8.5M27 7L25.5 8.5M4 36V27H36V36M12 36V31M20 36V31M28 36V31M2 36H38',
  fish: 'M4 20Q16 7 29 20Q16 33 4 20ZM29 20L37 13V27ZM2 37Q6 34 10 37T18 37T26 37T34 37',
  waves: 'M1 13Q5.5 9 10 13T19 13T28 13T37 13M1 21Q5.5 17 10 21T19 21T28 21T37 21M1 29Q5.5 25 10 29T19 29T28 29T37 29',
  mountain: 'M1 36L14 11L21 23L27 15L39 36ZM14 11L17 17L11 19',
  palm: 'M20 36Q18 24 22 12M22 12Q14 6 6 12M22 12Q30 6 37 12M22 12Q15 14 11 22M22 12Q29 14 33 22M4 36H36',
  dunes: 'M0 31Q10 18 20 25T40 21M0 37Q14 29 26 33T40 31',
  wheel: 'M20 7V33M7 20H33M11 11L29 29M29 11L11 29M0 38Q5 35 10 38T20 38T30 38T40 38',
  tablet: 'M8 37V8Q8 4 14 3L26 2Q32 3 32 8V37ZM12 12H28M12 17H26M12 22H28M12 27H24M12 32H27',
  anchor: 'M20 10V36M12 16H28M6 26Q8 36 20 36Q32 36 34 26M6 26L4 29M34 26L36 29',
  ship: 'M4 28H36L32 35H8ZM10 28V20H28V28M14 20V14H20V20M1 39Q5 37 9 39T17 39T25 39T33 39',
};
const CIRC = { dome: '', sun: '<circle cx="20" cy="14" r="5"/>', wheel: '<circle cx="20" cy="20" r="13"/><circle cx="20" cy="20" r="3"/>', anchor: '<circle cx="20" cy="7" r="3"/>', dunes: '<circle cx="31" cy="8" r="3.5"/>', fish: '<circle cx="11" cy="18" r="1.4"/>' };

/** SVG of one city stamp. rec = {d, how} or null for an empty slot. @param {any} c @param {any} rec @param {string} uid */
export function stampSvg(c, rec, uid) {
  const ink = c.ink, top = up(nm(c)), other = S.lang === 'ar' ? c.n.en.toUpperCase() : c.n.ar, hand = rec && rec.how === 'hand';
  const fit = (s, max, len) => s.length > max ? ` textLength="${len}" lengthAdjust="spacingAndGlyphs"` : '';
  const ff = 'font-family="Arial,Helvetica,sans-serif" font-weight="700"';
  const motif = `<g transform="translate(40 ${c.s === 'c' ? 33 : 37})" fill="none" stroke="${ink}" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round"><path d="${MOTIF[c.m]}"/>${CIRC[c.m] || ''}</g>`;
  const date = rec ? `<text x="60" y="${c.s === 'c' ? 85 : c.s === 'e' ? 86 : 89}" text-anchor="middle" ${ff} font-size="10" fill="${ink}" direction="ltr">${ddmmyy(rec.d)}</text>` : '';
  const byhand = hand ? `<text x="60" y="${c.s === 'c' ? 95 : c.s === 'e' ? 95 : 101}" text-anchor="middle" ${ff} font-size="6.5" letter-spacing=".6" fill="${ink}">${xe(t('cpByHand'))}</text>` : '';
  const dash = hand ? ' stroke-dasharray="3 2.5"' : '';
  let frame, labels;
  if (c.s === 'c') {
    frame = `<circle cx="60" cy="60" r="56" fill="none" stroke="${ink}" stroke-width="3"/><circle cx="60" cy="60" r="38" fill="none" stroke="${ink}" stroke-width="1.2"${dash}/>`;
    labels = `<path id="t${uid}" d="M16 60A44 44 0 0 1 104 60" fill="none"/><path id="b${uid}" d="M10 60A50 50 0 0 0 110 60" fill="none"/>
      <text ${ff} font-size="12" fill="${ink}"><textPath href="#t${uid}" startOffset="50%" text-anchor="middle"${fit(top, 15, 128)}>${xe(top)}</textPath></text>
      <text ${ff} font-size="9" fill="${ink}"><textPath href="#b${uid}" startOffset="50%" text-anchor="middle"${fit(other, 18, 120)}>${xe(other)}</textPath></text>`;
  } else {
    const shape = c.s === 'r' ? `<rect x="4" y="12" width="112" height="96" rx="9" fill="none" stroke="${ink}" stroke-width="3"/><rect x="10" y="18" width="100" height="84" rx="5" fill="none" stroke="${ink}" stroke-width="1.2"${dash}/>`
      : c.s === 'o' ? `<polygon points="36,6 84,6 114,36 114,84 84,114 36,114 6,84 6,36" fill="none" stroke="${ink}" stroke-width="3"/><polygon points="39,13 81,13 107,39 107,81 81,107 39,107 13,81 13,39" fill="none" stroke="${ink}" stroke-width="1.2"${dash}/>`
      : `<ellipse cx="60" cy="60" rx="57" ry="47" fill="none" stroke="${ink}" stroke-width="3"/><ellipse cx="60" cy="60" rx="50" ry="40" fill="none" stroke="${ink}" stroke-width="1.2"${dash}/>`;
    frame = shape;
    const w = c.s === 'e' ? 74 : c.s === 'o' ? 68 : 86;
    labels = `<text x="60" y="${c.s === 'r' ? 33 : 37}" text-anchor="middle" ${ff} font-size="11" fill="${ink}"${fit(top, c.s === 'o' ? 9 : 12, w)}>${xe(top)}</text>`
      + (c.s !== 'e' && !hand ? `<text x="60" y="101" text-anchor="middle" ${ff} font-size="8" fill="${ink}"${fit(other, 12, c.s === 'o' ? 52 : 84)}>${xe(other)}</text>` : '');
  }
  return `<svg viewBox="0 0 120 120" xmlns="http://www.w3.org/2000/svg" role="img" aria-label="${xe(nm(c))}${rec ? ' ' + xe(ddmmyy(rec.d)) : ''}">
    <defs><filter id="w${uid}" x="0" y="0" width="100%" height="100%"><feTurbulence type="fractalNoise" baseFrequency=".9" numOctaves="2" seed="${uid.length * 7 + c.k.length}" result="n"/><feColorMatrix in="n" type="matrix" values="0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 -2.4 1.75" result="m"/><feComposite in="SourceGraphic" in2="m" operator="in"/></filter></defs>
    <g filter="url(#w${uid})" opacity=".92">${frame}${labels}${motif}${date}${byhand}</g></svg>`;
}

const stamps = () => (S.cityStamps && typeof S.cityStamps === 'object') ? S.cityStamps : (S.cityStamps = {});
/** Add a stamp; returns true when it is new. @param {string} k @param {string} how */
export function addStamp(k, how) { const st = stamps(); if (!C(k) || st[k]) return false; st[k] = { d: Date.now(), how }; save(); return true; }

function hereStamp() {
  if (!navigator.geolocation) { toast(t('cpNoLoc'), 4000); return; }
  toast(t('cpLocating'), 8000);
  navigator.geolocation.getCurrentPosition(p => {
    const k = cityAt(p.coords.latitude, p.coords.longitude); // the position is used here and then dropped
    if (!k) { toast(t('cpNone'), 4500); return; }
    const c = C(k);
    if (addStamp(k, 'gps')) { view.p.fresh = k; try { navigator.vibrate && navigator.vibrate([20, 40, 30]); } catch (_) { } toast(t('cpGot', { c: nm(c) })); }
    else toast(t('cpAlready', { c: nm(c) }));
    render();
  }, () => toast(t('cpNoLoc'), 4500), { enableHighAccuracy: false, timeout: 12000, maximumAge: 300000 });
}

function sheet(k) {
  const c = C(k), rec = stamps()[k];
  if (!c) return '';
  return `<section class="cp13s" aria-labelledby="cp13s-h"><div class="cp13sv">${stampSvg(c, rec || null, 's' + k)}</div><div class="cp13sb">
    <h2 id="cp13s-h" class="b">${xe(nm(c))}</h2>
    ${rec ? `<div class="small">${t('cpOn', { d: xe(ddmmyy(rec.d)) })}<br><span class="muted">${t('cpHow_' + (rec.how || 'hand'))}</span></div>
      <div class="row wrap" style="gap:8px"><button class="btn sec${view.p.del === k ? ' danger' : ''}" data-act="cpDel" data-id="${k}">${view.p.del === k ? t('cpRemoveQ', { c: xe(nm(c)) }) : t('cpRemove')}</button><button class="btn sec" data-act="cpSel" data-id="">${t('cpClose')}</button></div>`
    : `<div class="small muted">${t('cpHandD')}</div><div class="row wrap" style="gap:8px"><button class="btn" data-act="cpHand" data-id="${k}">${t('cpHand')}</button><button class="btn sec" data-act="cpSel" data-id="">${t('cpClose')}</button></div>`}
  </div></section>`;
}

async function saveImage() {
  const st = stamps(), got = CITYPASS.cities.filter(c => st[c.k]);
  const cols = 3, cell = 320, W = 1080, top = 300, rows = Math.max(1, Math.ceil(got.length / cols)), H = top + rows * cell + 90;
  const cv = document.createElement('canvas'); cv.width = W; cv.height = H; const x = cv.getContext('2d'); if (!x) return;
  x.fillStyle = '#FBF6EC'; x.fillRect(0, 0, W, H);
  x.fillStyle = '#073F3D'; x.fillRect(0, 0, W, 240);
  x.strokeStyle = '#C99A43'; x.lineWidth = 3; x.strokeRect(24, 24, W - 48, 192); x.lineWidth = 1; x.strokeRect(34, 34, W - 68, 172);
  x.fillStyle = '#F5ECD9'; x.textBaseline = 'alphabetic'; x.direction = S.lang === 'ar' ? 'rtl' : 'ltr'; x.textAlign = 'center';
  x.font = '600 56px Arial, sans-serif'; x.fillText(t('cpBook'), W / 2, 120);
  x.font = '400 30px Arial, sans-serif'; x.fillText((S.profile && S.profile.name ? S.profile.name + '  ·  ' : '') + t('cpCount', { n: got.length, m: CITYPASS.cities.length }), W / 2, 172);
  const imgs = await Promise.all(got.map((c, i) => new Promise(res => {
    const im = new Image(); im.onload = () => res(im); im.onerror = () => res(null);
    im.src = 'data:image/svg+xml;charset=utf-8,' + encodeURIComponent(stampSvg(c, st[c.k], 'x' + i));
  })));
  imgs.forEach((im, i) => {
    if (!im) return; const cx = (i % cols) * (W / cols) + W / cols / 2, cy = top + Math.floor(i / cols) * cell + cell / 2 - 20;
    x.save(); x.translate(cx, cy); x.rotate((((i * 37) % 17) - 8) * Math.PI / 180); x.drawImage(im, -130, -130, 260, 260); x.restore();
  });
  x.fillStyle = '#56636A'; x.font = '400 24px Arial, sans-serif'; x.fillText('Yalla · ' + t('cpKeep'), W / 2, H - 40);
  cv.toBlob(b => { if (!b) return; const f = new File([b], 'yalla-passport.png', { type: 'image/png' });
    if (navigator.canShare && navigator.canShare({ files: [f] })) navigator.share({ files: [f], title: 'Yalla' }).catch(() => { });
    else dlFile('yalla-passport.png', 'image/png', b); }, 'image/png');
}

/* Phase 16: fill the whole passport in one go (from the personal link). City stamps are marked BY HAND because
   no location confirmed them; every sight is marked visited; the name goes on the passport if one was given. */
function fillSheet() {
  const nm = view.p.fillName || '';
  return `<section class="cp13s cp16f" aria-labelledby="cp16-h"><div class="cp13sb" style="grid-column:1/-1">
    <h2 id="cp16-h" class="b">${t('cpFillT')}</h2>
    <div class="small">${t('cpFillD', { n: CITYPASS.cities.length })}</div>
    ${nm ? `<div class="small"><b>${t('cpHolder')}:</b> ${xe(nm)}</div>` : ''}
    ${view.p.fillProfile && Object.keys(view.p.fillProfile).length ? `<div class="small">${t('cpFillProf')}</div>` : ''}
    <div class="row wrap" style="gap:8px"><button class="btn" data-act="cpFill">${t('cpFillGo')}</button><button class="btn sec" data-act="cpFillNo">${t('cpClose')}</button></div>
  </div></section>`;
}
function fillAll() {
  const st = stamps(), now = Date.now();
  for (const c of CITYPASS.cities) if (!st[c.k]) st[c.k] = { d: now, how: 'hand' };
  if (!Array.isArray(S.visited)) S.visited = [];
  if (!S.visitedAt || typeof S.visitedAt !== 'object') S.visitedAt = {};
  for (const k of Object.keys(PLACES)) if (PLACES[k].cat === 'sight' && !S.visited.includes(k)) { S.visited.push(k); S.visitedAt[k] = now; }
  S.profile = S.profile || {};
  if (view.p.fillName) S.profile.name = view.p.fillName;
  if (view.p.fillProfile) Object.assign(S.profile, view.p.fillProfile);
  save();
}

let wired = false;
export function install_citypass_1() {
  V.citypass = () => {
    const st = stamps(), all = CITYPASS.cities, n = all.filter(c => st[c.k]).length, sel = view.p.sel, fresh = view.p.fresh; view.p.fresh = '';
    const P = S.profile || {};
    return topbar(t('cpT')) + `<main class="stack cp13">
      <section class="cp13c"><div class="cp13cf">
        <div class="cp13e" aria-hidden="true"><svg viewBox="0 0 48 48" width="46" height="46" fill="none" stroke="currentColor" stroke-width="1.6"><circle cx="24" cy="24" r="21"/><circle cx="24" cy="24" r="16" stroke-dasharray="2 3"/><path d="M14 30H34M17 30L24 15L31 30M24 15V11"/></svg></div>
        <h2 class="cp13t">${t('cpBook')}</h2>
        <dl class="cp13d"><div><dt>${t('cpHolder')}</dt><dd>${xe(P.name || t('profTrav'))}</dd></div><div><dt>${t('cpT')}</dt><dd>${t('cpCount', { n, m: all.length })}</dd></div></dl>
        <p class="cp13p">${ic('lock', 'currentColor', 14)} ${t('cpPrivate')}</p>
      </div></section>
      <button class="btn cp13here" data-act="cpHere">${ic('pin', '#fff', 18)} ${t('cpHere')}</button>
      <div class="xs muted" style="margin-top:-6px">${t('cpHereD')}</div>
      ${view.p.fill ? fillSheet() : ''}
      ${sel ? sheet(sel) : ''}
      ${n ? '' : `<div class="small muted cp13empty">${t('cpEmpty')}</div>`}
      <div class="cp13pg" role="list">${all.map((c, i) => { const rec = st[c.k];
        return `<button role="listitem" class="cp13st${rec ? ' on' : ''}${fresh === c.k ? ' new' : ''}${sel === c.k ? ' sel' : ''}" data-act="cpSel" data-id="${c.k}" style="--rot:${((i * 37) % 17) - 8}deg" aria-label="${xe(nm(c))}: ${rec ? xe(t('cpOn', { d: ddmmyy(rec.d) })) : xe(t('cpNot'))}">
          ${rec ? stampSvg(c, rec, 'g' + i) : `<span class="cp13ph"><span>${xe(nm(c))}</span><small>${t('cpNot')}</small></span>`}</button>`; }).join('')}</div>
      <div class="row wrap" style="gap:8px">${n ? `<button class="btn sec" data-act="cpImg">${ic('share', 'currentColor', 16)} ${t('cpSave')}</button>` : ''}<button class="btn sec" data-act="go" data-v="passport">${t('cpPlaces')}</button></div>
      <div class="xs muted">${t('cpKeep')}</div>
    </main>`;
  };
  if (wired) return; wired = true;
  document.addEventListener('click', e => {
    const el = e.target && /** @type {any} */ (e.target).closest && /** @type {any} */ (e.target).closest('[data-act^="cp"]');
    if (!el || view.name !== 'citypass') return;
    const a = el.dataset.act, k = el.dataset.id || '';
    if (a === 'cpHere') hereStamp();
    else if (a === 'cpSel') { view.p.del = ''; view.p.sel = view.p.sel === k ? '' : k; render(); if (view.p.sel) setTimeout(() => { const s = document.querySelector('.cp13s'); s && s.scrollIntoView({ block: 'nearest', behavior: 'smooth' }); }, 30); }
    else if (a === 'cpHand') { if (addStamp(k, 'hand')) { view.p.fresh = k; toast(t('cpGot', { c: nm(C(k)) })); } view.p.sel = ''; render(); }
    else if (a === 'cpDel') { if (view.p.del !== k) { view.p.del = k; render(); return; } delete stamps()[k]; save(); view.p.sel = ''; view.p.del = ''; toast(t('cpRemoved')); render(); }
    else if (a === 'cpImg') saveImage();
    else if (a === 'cpFill') { fillAll(); view.p.fill = 0; toast(t('cpFilled')); render(); }
    else if (a === 'cpFillNo') { view.p.fill = 0; render(); }
  });
}
