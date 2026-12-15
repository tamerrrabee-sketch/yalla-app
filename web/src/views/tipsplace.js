/* Phase 6 step 5a: visitor tips on a place page (table community_tips, migration 12, D-020).
   Only tips the Yalla team approved are shown (list_tips never returns who wrote them). Signed-in visitors with a
   confirmed email can share a tip; it waits for the team's check before anyone else sees it.
   Nothing is shown when there is no cloud here (tips need the database), so the offline app is unchanged.
   window.YC.tipsFor / tipSubmit come from js/cloud.js; the database enforces every rule whatever the app sends. */
import { S, esc, render, t, view } from '../legacy/app.js';

export const TIP_MIN = 10, TIP_MAX = 500;
const LINK = /(https?:\/\/|www\.|[a-z0-9-]+\.(com|net|org|io|me|ly|eg)(\/|\s|$))/i; // same rule as submit_tip()
const ME = 'tp' + (window.__yallaTp = (window.__yallaTp || 0) + 1); // this app instance's controls only (tests start several copies)
const cache = new Map(); // place id -> { st: 'loading' | 'ok' | 'fail', rows }

// 'off' no cloud here, 'guest' not signed in (or guest account), 'confirm' email not confirmed, 'ok'
export function tipsWho() {
  const C = window.YC;
  if (!C || !C.enabled || typeof C.tipsFor !== 'function') return 'off';
  const u = C.user;
  if (!u || u.is_anonymous) return 'guest';
  return u.email_confirmed_at ? 'ok' : 'confirm';
}

// The app's own check before sending (the database checks again): '' when fine, else a text key.
export function tipProblem(body) {
  const b = String(body || '').trim();
  if (b.length < TIP_MIN) return 'ctShort';
  if (b.length > TIP_MAX) return 'ctLong';
  if (LINK.test(b)) return 'ctLinks';
  return '';
}

const CODE_KEY = { too_short: 'ctShort', too_long: 'ctLong', no_links: 'ctLinks', rate_limited: 'ctRate',
  too_many_pending: 'ctPend', sign_in_required: 'ctSign' };
export const tipCodeKey = code => CODE_KEY[code] || 'ctFail';

const LANG_NAME = { en: 'English', ar: 'العربية', fr: 'Français', de: 'Deutsch', ru: 'Русский', zh: '中文' };
export function tipDate(iso) {
  const d = new Date(iso);
  if (isNaN(d)) return '';
  try { return d.toLocaleDateString(S.lang === 'zh' ? 'zh-CN' : S.lang, { day: 'numeric', month: 'short', year: 'numeric', timeZone: 'Africa/Cairo' }); }
  catch (_) { return d.toISOString().slice(0, 10); }
}

async function load(k) {
  cache.set(k, { st: 'loading', rows: [] });
  let r;
  try { r = await window.YC.tipsFor(k); } catch (_) { r = null; }
  cache.set(k, r && r.ok ? { st: 'ok', rows: (r.rows || []).filter(x => x && typeof x.body === 'string') } : { st: 'fail', rows: [] });
  if (view.name === 'place' && view.p && view.p.id === k) render();
}

function list(k) {
  let c = cache.get(k);
  if (!c) { load(k); c = cache.get(k); }
  if (c.st === 'loading') return `<div class="small muted" role="status">${t('ctLoad')}</div>`;
  if (c.st === 'fail') return `<div class="small muted">${t('ctLoadFail')}</div><button class="btn sec" data-act="tipRetry">${t('ctRetry')}</button>`;
  if (!c.rows.length) return `<div class="small muted">${t('ctNone')}</div>`;
  return `<ul class="tip-list">${c.rows.map(r => `<li class="tip"><p lang="${esc(r.lang)}" dir="auto">${esc(r.body)}</p><div class="xs muted">${esc(LANG_NAME[r.lang] || '')} · ${esc(tipDate(r.created_at))}</div></li>`).join('')}</ul>`;
}

function form() {
  const p = view.p, w = tipsWho();
  if (!p.tipOpen) return `<button class="btn sec" data-act="tipOpen">${t('ctAdd')}</button>`
    + (w === 'ok' ? `<button class="btn sec" data-act="go" data-v="mytips">${t('ctMine')}</button>` : '')
    + (p.tipMsg ? `<div class="small" role="status" id="tip-st">${esc(p.tipMsg)}</div>` : '');
  if (w === 'guest') return `<div class="small muted">${t('ctSign')}</div><button class="btn sec" data-act="go" data-v="settings">${t('signIn')}</button>`;
  if (w === 'confirm') return `<div class="small muted">${t('ctConfirm')}</div>`;
  const busy = p.tipBusy ? ' disabled aria-disabled="true"' : '';
  return `<label class="f">${t('ctYour')}<textarea id="tip-body" dir="auto" rows="4" maxlength="${TIP_MAX}" aria-describedby="tip-help tip-st" placeholder="${t('ctPh')}">${esc(p.tipDraft || '')}</textarea></label>
<div class="xs muted" id="tip-help">${t('ctHelp')}</div>
<div class="row" style="gap:8px"><button class="btn" style="flex:1" data-act="tipSend"${busy}>${t('ctSend')}</button><button class="btn sec" style="flex:1" data-act="tipCancel"${busy}>${t('cancel')}</button></div>
<div class="small" role="status" aria-live="polite" id="tip-st">${p.tipBusy ? t('jbBusy') : esc(p.tipMsg || '')}</div>`;
}

/** The "Tips from visitors" card for place k ('' when there is no cloud here). */
export function tipsCard(k) {
  if (tipsWho() === 'off') return '';
  return `<section class="card stack" style="gap:10px" data-tp="${ME}" aria-labelledby="tip-h"><h2 class="b" id="tip-h" style="font-size:inherit;margin:0">${t('ctT')}</h2>
<div class="xs muted">${t('ctAbout')}</div>${list(k)}${form()}</section>`;
}

function focus(sel) { const el = document.querySelector(sel); if (el) el.focus(); }

async function send() {
  const p = view.p, k = p.id, ta = document.getElementById('tip-body');
  const body = (ta ? ta.value : p.tipDraft || '').trim();
  p.tipDraft = ta ? ta.value : p.tipDraft;
  const bad = tipProblem(body);
  if (bad) { p.tipMsg = t(bad); render(); focus('#tip-body'); return; }
  p.tipBusy = true; p.tipMsg = ''; render();
  let r;
  try { r = await window.YC.tipSubmit(body, S.lang, k); } catch (_) { r = null; }
  p.tipBusy = false;
  if (r && r.ok) { p.tipOpen = false; p.tipDraft = ''; p.tipMsg = t('ctThanks'); }
  else p.tipMsg = t(tipCodeKey(r && r.code));
  if (view.p === p && view.name === 'place') { render(); focus(p.tipOpen ? '#tip-body' : '[data-act="tipOpen"]'); }
}

function onClick(e) {
  const el = e.target.closest && e.target.closest('[data-act^="tip"]');
  if (!el || view.name !== 'place' || el.disabled || !el.closest(`[data-tp="${ME}"]`)) return;
  const p = view.p, a = el.dataset.act;
  if (a === 'tipRetry') { cache.delete(p.id); render(); return; }
  if (a === 'tipOpen') { p.tipOpen = true; p.tipMsg = ''; render(); focus(tipsWho() === 'ok' ? '#tip-body' : '#tip-h'); return; }
  if (a === 'tipCancel') { p.tipOpen = false; p.tipMsg = ''; render(); focus('[data-act="tipOpen"]'); return; }
  if (a === 'tipSend' && tipsWho() === 'ok') send();
}
function onInput(e) { if (e.target && e.target.id === 'tip-body' && view.name === 'place' && view.p) view.p.tipDraft = e.target.value.slice(0, TIP_MAX); }

var wired; // var: install can run before this line when the module is first imported from a test (circular import with app.js)
export function install_tipsplace_1() {
  if (wired) return; wired = true;
  document.addEventListener('click', onClick);
  document.addEventListener('input', onInput);
  window.addEventListener('yalla-cloud', () => { if (view.name === 'place' && !(view.p && (view.p.tipBusy || view.p.tipOpen))) render(); });
}
/** test helper: forget loaded tips */
export function _tipsReset() { cache.clear(); }
