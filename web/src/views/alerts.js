/* Phase 11 (D-037, D-039): team alerts, the in-app inbox and phone notifications.
   Team alerts are written by a named Yalla team member in the dashboard (table team_alerts, migration 20261217_04) and
   read through window.YC.alerts(). Each card says it is from the Yalla team and when it was posted; a copy saved on the
   phone is labelled with the time it was saved, so an old notice is never shown as current.
   The inbox lists: active team alerts, unread team-chat replies (YC.unreadTeam, which does not mark them read) and
   booking updates seen by this phone. Phone notifications use the browser's own notifications and only arrive while
   Yalla is open or running in the background; there is no server push yet (needs a push key, OWNER_TODO). */
import { S, V, esc, ic, render, save, t, topbar, view } from '../legacy/app.js';

const CACHE = 'yalla-alerts-v1', FRESH = 10 * 60 * 1000;
let A = { st: 'idle', rows: [], at: 0, cached: false }, busy = false, unread = 0;

const cairo = iso => { try { return new Date(iso).toLocaleString(S.lang === 'ar' ? 'ar-EG' : undefined, { day: 'numeric', month: 'short', hour: '2-digit', minute: '2-digit', timeZone: 'Africa/Cairo' }); } catch (_) { return ''; } };
const pick = (a, k) => (S.lang === 'ar' && a[k + '_ar']) ? a[k + '_ar'] : a[k + '_en'];
const live = a => !a.ends_at || new Date(a.ends_at) > new Date();
const ORDER = { closure: 0, warning: 1, info: 2 };
const sorted = rows => rows.slice().sort((a, b) => (ORDER[a.level] ?? 3) - (ORDER[b.level] ?? 3) || String(b.posted_at).localeCompare(String(a.posted_at)));

function readCache() {
  try { const c = JSON.parse(localStorage.getItem(CACHE) || 'null'); if (c && Array.isArray(c.rows)) A = { st: 'ok', rows: sorted(c.rows.filter(live)), at: c.at, cached: true }; } catch (_) {}
}
function inbox() { if (!Array.isArray(S.inbox)) S.inbox = []; return S.inbox; }
function addInbox(item) {
  const box = inbox(); if (box.some(x => x.id === item.id)) return false;
  box.unshift({ ...item, at: item.at || new Date().toISOString(), seen: false }); box.length = Math.min(box.length, 60); save(); return true;
}
async function notify(body) {
  try {
    if (!document.hidden || !window.Notification || Notification.permission !== 'granted' || !S.notifyOn) return;
    const reg = navigator.serviceWorker && await navigator.serviceWorker.getRegistration();
    const opts = { body, icon: 'icons/icon-192.png', badge: 'icons/icon-192.png', tag: 'yalla-' + Date.now() };
    if (reg && reg.showNotification) await reg.showNotification('Yalla', opts); else new Notification('Yalla', opts);
  } catch (_) {}
}

export async function loadAlerts(force) {
  const C = window.YC; if (!C || typeof C.alerts !== 'function' || busy) return;
  if (!force && A.st === 'ok' && !A.cached && Date.now() - A.at < FRESH) return;
  if (navigator.onLine === false) return;
  busy = true;
  let r; try { r = await C.alerts(); } catch (_) { r = null; }
  busy = false;
  if (!(r && r.ok)) { if (A.st !== 'ok') A = { ...A, st: 'fail' }; return; }
  A = { st: 'ok', rows: sorted(r.rows), at: Date.now(), cached: false };
  try { localStorage.setItem(CACHE, JSON.stringify({ at: A.at, rows: r.rows })); } catch (_) {}
  let fresh = false;
  for (const a of r.rows) if (addInbox({ id: 'al' + a.id, kind: 'alert', ref: a.id, at: a.posted_at })) { fresh = true; notify(pick(a, 'title')); }
  if (fresh || ['home', 'place', 'inbox'].includes(view.name)) render();
}
async function loadUnread() {
  const C = window.YC; if (!C || typeof C.unreadTeam !== 'function' || !C.user || navigator.onLine === false) return;
  let r; try { r = await C.unreadTeam(); } catch (_) { r = null; }
  if (!(r && r.ok)) return;
  const was = unread; unread = r.n;
  if (r.n > 0 && r.last && addInbox({ id: 'tc' + r.last, kind: 'team', at: r.last })) notify(t('in8TeamN'));
  if (was !== unread && ['home', 'inbox', 'help'].includes(view.name)) render();
}

const LV = { closure: 'x', warning: 'flag', info: 'bell' };
function card(a) {
  return `<article class="al8 al8-${esc(a.level)}" aria-label="${esc(t('al8_' + a.level))}"><div class="al8i">${ic(LV[a.level] || 'bell', 'currentColor', 18)}</div><div class="al8b">
   <div class="al8k xs b">${t('al8_' + a.level)}</div><h3 class="al8t" dir="auto">${esc(pick(a, 'title'))}</h3><p class="small" dir="auto">${esc(pick(a, 'body'))}</p>
   <div class="xs muted">${t('al8By', { when: cairo(a.posted_at) })}${a.ends_at ? ' · ' + t('al8Until', { when: cairo(a.ends_at) }) : ''}</div></div></article>`;
}
function stale() { return A.cached ? `<div class="xs muted" role="note">${t('al8Saved', { when: cairo(new Date(A.at).toISOString()) })}</div>` : ''; }

// Home: up to 3 alerts, closures first.
export function alertsHome() {
  if (A.st === 'idle') { readCache(); setTimeout(() => loadAlerts(), 0); }
  const rows = (A.rows || []).filter(live).slice(0, 3); if (!rows.length) return '';
  return `<section class="al8s" aria-labelledby="al8-h"><h2 class="sr8" id="al8-h">${t('al8T')}</h2>${rows.map(card).join('')}${stale()}</section>`;
}
// Place page: alerts that name this place.
export function alertsPlace(k) {
  if (A.st === 'idle') { readCache(); setTimeout(() => loadAlerts(), 0); }
  const rows = (A.rows || []).filter(a => live(a) && a.place_key === k); if (!rows.length) return '';
  return `<section class="al8s" aria-label="${t('al8T')}">${rows.map(card).join('')}${stale()}</section>`;
}
export function inboxCount() { return inbox().filter(x => !x.seen).length; }
export function inboxBar() {
  const n = inboxCount();
  return `<button class="ask8bar in8bar" data-act="go" data-v="inbox">${ic('bell', 'currentColor', 20)}<span><b>${t('in8T')}</b><span>${n ? t('in8New', { n }) : t('in8None')}</span></span>${n ? `<span class="in8n" aria-hidden="true">${n}</span>` : ''}</button>`;
}

const BK = { accepted: 'bkAccepted', declined: 'bkDeclined', started: 'bkStarted', completed: 'bkDone', cancelled: 'in8BkCancelled' };
function row(x) {
  const when = `<div class="xs muted">${esc(cairo(x.at))}</div>`;
  if (x.kind === 'alert') {
    const a = (A.rows || []).find(r => r.id === x.ref);
    return a ? card(a) : `<div class="in8r muted"><div class="small">${t('in8AlertGone')}</div>${when}</div>`;
  }
  if (x.kind === 'team') return `<button class="in8r list-item" data-act="go" data-v="team">${ic('users', 'currentColor', 20)}<div style="flex:1"><div class="small b">${t('in8TeamN')}</div>${when}</div></button>`;
  if (x.kind === 'booking') return `<button class="in8r list-item" data-act="go" data-v="bookings">${ic('cal', 'currentColor', 20)}<div style="flex:1"><div class="small b" dir="auto">${esc(x.title || '')}</div><div class="small">${t(BK[x.status] || 'in8BkChanged')}</div>${when}</div></button>`;
  return '';
}

export function install_alerts_1() {
  V.inbox = () => {
    const box = inbox();
    setTimeout(() => { loadAlerts(true); loadUnread(); let ch = false; for (const x of box) if (!x.seen) { x.seen = true; ch = true; } if (ch) save(); }, 0);
    const perm = window.Notification ? Notification.permission : 'unsupported';
    const nset = perm === 'unsupported' ? `<div class="xs muted">${t('in8NoSupport')}</div>`
      : perm === 'denied' ? `<div class="xs muted">${t('in8Blocked')}</div>`
      : `<label class="row between in8sw"><span class="small"><b>${t('in8Notify')}</b><br><span class="xs muted">${t('in8NotifyD')}</span></span><input type="checkbox" data-act="in8Notify"${S.notifyOn && perm === 'granted' ? ' checked' : ''} aria-label="${t('in8Notify')}"></label>`;
    return topbar(t('in8T')) + `<main class="stack">
     <section class="card stack" style="gap:8px">${nset}</section>
     ${unread ? `<button class="ask8bar" data-act="go" data-v="team">${ic('users', 'currentColor', 20)}<span><b>${t('in8TeamN')}</b><span>${t('in8Open')}</span></span></button>` : ''}
     ${box.length ? `<div class="stack" style="gap:8px">${box.map(row).join('')}</div>` : `<div class="card small muted">${t('in8Empty')}</div>`}
     ${box.length ? `<button class="linkbtn small" data-act="in8Clear">${t('in8Clear')}</button>` : ''}</main>`;
  };
  document.addEventListener('change', async e => {
    const el = e.target; if (!el || el.dataset.act !== 'in8Notify') return;
    if (el.checked) {
      let p = 'denied'; try { p = await Notification.requestPermission(); } catch (_) {}
      S.notifyOn = p === 'granted'; save(); render();
    } else { S.notifyOn = false; save(); render(); }
  });
  document.addEventListener('click', e => {
    const el = e.target.closest && e.target.closest('[data-act="in8Clear"]'); if (!el) return;
    S.inbox = []; save(); render();
  });
  window.addEventListener('yalla-booking-status', e => {
    const { b, prev } = e.detail || {}; if (!b || b.status === prev || !BK[b.status]) return;
    addInbox({ id: 'bk' + (b.cloudId || b.id) + ':' + b.status, kind: 'booking', status: b.status, title: b.title || '' });
  });
  window.addEventListener('online', () => { loadAlerts(true); loadUnread(); });
  readCache();
  // Every 2 minutes while the app is running (browsers slow this down when it is in the background).
  setInterval(() => { loadAlerts(); loadUnread(); }, 120000);
  setTimeout(() => { loadAlerts(); loadUnread(); }, 4000);
}
export const _alerts = { card, pick, live, BK };
