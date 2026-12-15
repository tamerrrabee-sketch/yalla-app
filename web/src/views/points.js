/* Screen "points" (Phase 6 step 6a): the visitor's loyalty points (table loyalty_ledger, migration 10, D-018).
   Points are written only by the database: 1 point per full EGP 10 of the server price when a booking with a real
   (non-sample) provider is completed, plus team corrections with a reason. The app only reads: window.YC.myPoints
   (js/cloud.js) calls my_loyalty() and reads the visitor's own ledger rows (RLS: own rows only).
   Points have no value yet and cannot be exchanged for anything; the screen says so and promises nothing else.
   Nothing is shown without the cloud (points live in the database), so the offline app is unchanged. */
import { S, esc, render, t, topbar, view, V } from '../legacy/app.js';
import { tipDate } from './tipsplace.js';

const ME = 'lp' + (window.__yallaLp = (window.__yallaLp || 0) + 1); // this app instance's controls only

// 'off' no cloud here, 'wait' not connected yet, 'guest' guest account (points kept on this account), 'ok'
export function pointsWho() {
  const C = window.YC;
  if (!C || !C.enabled || typeof C.myPoints !== 'function') return 'off';
  const u = C.user;
  if (!u) return 'wait';
  return u.is_anonymous ? 'guest' : 'ok';
}

export function fmtNum(n) {
  const v = Math.trunc(Number(n) || 0);
  try { return v.toLocaleString(S.lang === 'zh' ? 'zh-CN' : S.lang); } catch (_) { return String(v); }
}
// "+12" / "−5" with the language's digits; the sign is kept left-to-right in Arabic.
export function signed(n) { const v = Math.trunc(Number(n) || 0); return (v > 0 ? '+' : v < 0 ? '−' : '') + fmtNum(Math.abs(v)); }

async function load() {
  const p = view.p; p.lpSt = 'loading'; p.lpFor = window.YC.user ? window.YC.user.id : null;
  let r; try { r = await window.YC.myPoints(); } catch (_) { r = null; }
  if (r && r.ok) { p.lpSt = 'ok'; p.sum = r.sum || { balance: 0, earned: 0 }; p.rows = (r.rows || []).filter(x => x && Number.isFinite(Number(x.points))); }
  else p.lpSt = 'fail';
  if (view.p === p && view.name === 'points') render();
}

function bookingTitle(id) {
  if (!id) return '';
  const b = (S.bookings || []).find(x => x && x.cloudId === id);
  return b && b.title ? b.title : '';
}

function row(r) {
  const adj = r.reason === 'team_adjust';
  const what = adj ? t('lylAdj') : t('lylBk');
  const sub = adj ? (r.note ? `<div class="small">${t('ctWhy')} <span dir="auto">${esc(r.note)}</span></div>` : '')
    : (bookingTitle(r.booking_id) ? `<div class="small" dir="auto">${esc(bookingTitle(r.booking_id))}</div>` : '');
  return `<li class="card lp-row"><div class="row between" style="gap:8px"><b class="small">${what}</b><b class="lp-pts ltr" dir="ltr">${signed(r.points)}</b></div>${sub}<div class="xs muted">${esc(tipDate(r.created_at))}</div></li>`;
}

const rules = () => `<div class="card stack" style="gap:6px"><b class="small">${t('lylHowT')}</b><div class="small">${t('lylAbout')}</div><div class="small">${t('lylNoValue')}</div></div>`;

function body() {
  const w = pointsWho(), p = view.p || (view.p = {});
  if (w === 'off') return `<div class="small muted">${t('lylOff')}</div>${rules()}`;
  if (w === 'wait') return `<div class="small muted" role="status">${t('lylLoad')}</div>${rules()}`;
  if (!p.lpSt) load();
  if (p.lpSt === 'loading' || !p.lpSt) return `<div class="small muted" role="status">${t('lylLoad')}</div>${rules()}`;
  if (p.lpSt === 'fail') return `<div class="small muted">${t('lylLoadFail')}</div><button class="btn sec" data-act="lpRetry">${t('ctRetry')}</button>${rules()}`;
  const guest = w === 'guest' ? `<div class="small muted">${t('lylGuest')}</div><button class="btn sec" data-act="go" data-v="settings">${t('signIn')}</button>` : '';
  const head = `<div class="card stack lp-bal" style="gap:4px"><div class="small muted">${t('lylBal')}</div><div class="lp-big"><span class="ltr" dir="ltr">${fmtNum(p.sum.balance)}</span></div><div class="xs muted">${t('lylFromBk', { n: fmtNum(p.sum.earned) })}</div></div>`;
  const hist = p.rows.length ? `<h2 class="small b lp-h">${t('lylHist')}</h2><ul class="stack lp-list" style="gap:10px">${p.rows.map(row).join('')}</ul>` : `<div class="small muted">${t('lylNone')}</div>`;
  return head + guest + hist + rules();
}

function onClick(e) {
  const el = e.target.closest && e.target.closest('[data-act="lpRetry"]');
  if (!el || view.name !== 'points' || !el.closest(`[data-lp="${ME}"]`)) return;
  view.p.lpSt = ''; render();
}

let wired = false;
export function install_points_1() {
  if (!wired) {
    wired = true; document.addEventListener('click', onClick);
    // signing in or out changes whose points these are: read again
    window.addEventListener('yalla-cloud', () => {
      if (view.name !== 'points' || !document.querySelector(`[data-lp="${ME}"]`)) return; // this app instance's screen only
      const u = window.YC && window.YC.user, id = u ? u.id : null;
      if (view.p && view.p.lpSt && view.p.lpSt !== 'loading' && view.p.lpFor !== id) view.p.lpSt = '';
      render();
    });
  }
  V.points = () => topbar(t('lylT')) + `<main class="stack" data-lp="${ME}">${body()}</main>`;
}
