/* Phase 10: Yalla's own visitor ratings on a place page (table place_ratings, migration 20261217_02, D-035).
   The score appears only once 3+ people with a confirmed account have rated (the database enforces it); before that
   the card says so. One rating per account per place; it can be changed or removed. Never shows who rated.
   Nothing is shown when there is no cloud here, so the offline app is unchanged. */
import { esc, ic, render, t, view } from '../legacy/app.js';
import { tipsWho } from './tipsplace.js';

const ME = 'rt' + (window.__yallaRt = (window.__yallaRt || 0) + 1);
const sum = new Map(), mine = new Map(); // place -> {st, n, avg} / {st, stars}

async function load(k) {
  sum.set(k, { st: 'loading' });
  let r; try { r = await window.YC.ratingSummary(k); } catch (_) { r = null; }
  sum.set(k, r && r.ok ? { st: 'ok', n: r.n, avg: r.avg } : { st: 'fail' });
  if (tipsWho() === 'ok') { let m; try { m = await window.YC.myRating(k); } catch (_) { m = null; } mine.set(k, m && m.ok ? { st: 'ok', stars: m.stars } : { st: 'fail' }); }
  if (view.name === 'place' && view.p && view.p.id === k) render();
}
const starsRow = (v, size = 18) => `<span class="rt8s" aria-hidden="true">${[1, 2, 3, 4, 5].map(i => `<span class="${v >= i - 0.25 ? 'on' : v >= i - 0.75 ? 'half' : ''}">${ic('star', 'currentColor', size)}</span>`).join('')}</span>`;

export function ratingsCard(k) {
  const w = tipsWho(); if (w === 'off' || typeof (window.YC || {}).ratingSummary !== 'function') return '';
  let s = sum.get(k); if (!s) { load(k); s = sum.get(k); }
  const p = view.p || {}, my = (mine.get(k) || {}).stars || 0;
  const head = s.st === 'loading' ? `<div class="small muted" role="status">${t('rt8Load')}</div>`
    : s.st === 'fail' ? `<div class="small muted">${t('rt8Fail')}</div>`
    : s.n ? `<div class="rt8sum">${starsRow(s.avg, 20)}<b class="ltr">${s.avg.toFixed(1)}</b><span class="small muted">${t('rt8N', { n: s.n })}</span></div>`
    : `<div class="small muted">${t('rt8None')}</div>`;
  const mineUi = w === 'ok'
    ? `<div class="rt8me" role="group" aria-label="${t('rt8Your')}"><span class="small b">${t('rt8Your')}</span><span class="rt8pick">${[1, 2, 3, 4, 5].map(i => `<button class="rt8b${my >= i ? ' on' : ''}" data-act="rtSet" data-s="${i}" aria-pressed="${my === i}" aria-label="${t('rt8Stars', { n: i })}"${p.rtBusy ? ' disabled' : ''}>${ic('star', 'currentColor', 24)}</button>`).join('')}</span>${my ? `<button class="linkbtn small" data-act="rtSet" data-s="0">${t('rt8Remove')}</button>` : ''}</div>`
    : w === 'confirm' ? `<div class="small muted">${t('ctConfirm')}</div>`
    : `<div class="small muted">${t('rt8Sign')}</div><button class="btn sec" data-act="go" data-v="settings">${t('signIn')}</button>`;
  return `<section class="card stack rt8" style="gap:10px" data-rt="${ME}" aria-labelledby="rt8-h"><h2 class="b" id="rt8-h" style="font-size:inherit;margin:0">${ic('star', 'currentColor', 18)} ${t('rt8T')}</h2>
${head}<div class="xs muted">${t('rt8About')}</div>${mineUi}<div class="small" role="status" aria-live="polite">${esc(p.rtMsg || '')}</div></section>`;
}

async function set(k, stars) {
  const p = view.p; p.rtBusy = true; p.rtMsg = ''; render();
  let r; try { r = await window.YC.rate(k, stars); } catch (_) { r = null; }
  p.rtBusy = false;
  p.rtMsg = r && r.ok ? t(stars ? 'rt8Saved' : 'rt8Removed') : t(r && r.code === 'rate_limited' ? 'rt8Rate' : r && r.code === 'sign_in_required' ? 'rt8Sign' : 'rt8SaveFail');
  if (r && r.ok) { mine.set(k, { st: 'ok', stars }); sum.delete(k); }
  if (view.p === p && view.name === 'place') render();
}
var wired;
export function install_ratingsplace_1() {
  if (wired) return; wired = true;
  document.addEventListener('click', e => {
    const el = e.target.closest && e.target.closest('[data-act="rtSet"]');
    if (!el || view.name !== 'place' || el.disabled || !el.closest(`[data-rt="${ME}"]`)) return;
    if (tipsWho() === 'ok') set(view.p.id, +el.dataset.s || 0);
  });
  window.addEventListener('yalla-cloud', () => { mine.clear(); });
}
export function _ratingsReset() { sum.clear(); mine.clear(); }
