/* Jan 2027: Yalla community, step 2 — questions and answers on a place page (table qa_posts, migration 20270102_02).
   Only posts the Yalla team approved are shown to others, and the author appears only as a badge label ("Yalla team",
   "Licensed guide") or "Visitor". A signed-in visitor with a confirmed email can ask or answer; the post waits for the
   team unless the account has a badge. Nothing is shown when there is no cloud here (the offline app is unchanged).
   The database enforces every rule (length, links, rate limits, who may approve) whatever the app sends. */
import { S, esc, t, render, view } from '../legacy/app.js';
import { tipsWho, tipDate } from './tipsplace.js';

export const QA_MIN = 10, QA_MAX = 800;
const LINK = /(https?:\/\/|www\.|[a-z0-9-]+\.(com|net|org|io|me|ly|eg)(\/|\s|$))/i; // same rule as submit_qa()
const ME = 'qa' + (window.__yallaQa = (window.__yallaQa || 0) + 1);
const cache = new Map(); // place id -> { st, rows, mine }

export function qaProblem(body) {
  const b = String(body || '').trim();
  if (b.length < QA_MIN) return 'qa9Err_too_short';
  if (LINK.test(b)) return 'qa9Err_no_links';
  return '';
}
const codeKey = c => ({ too_short: 'qa9Err_too_short', no_links: 'qa9Err_no_links', rate_limited: 'qa9Err_rate_limited', too_many_pending: 'qa9Err_rate_limited', sign_in_required: 'qa9SignIn' }[c] || 'qa9Err_error');

async function load(k) {
  cache.set(k, { st: 'loading', rows: [], mine: [] });
  let r, m;
  try { [r, m] = await Promise.all([window.YC.qaFor(k), window.YC.qaMine ? window.YC.qaMine(k) : { ok: true, rows: [] }]); } catch (_) { r = null; }
  cache.set(k, r && r.ok ? { st: 'ok', rows: (r.rows || []).filter(x => x && typeof x.body === 'string'), mine: (m && m.ok && m.rows) || [] } : { st: 'fail', rows: [], mine: [] });
  if (view.name === 'place' && view.p && view.p.id === k) render();
}

const who = r => r.badge ? `<span class="qa9b ${r.badge === 'yalla_team' ? 'team' : 'guide'}">${esc(r.badge_label || '')}</span>` : `<span class="qa9v">${t('qa9Visitor')}</span>`;
const post = r => `<div class="qa9meta">${who(r)}<span class="xs muted">${esc(tipDate(r.created_at))}</span></div><p lang="${esc(r.lang)}" dir="auto">${esc(r.body)}</p>`;

function list(k) {
  let c = cache.get(k);
  if (!c) { load(k); c = cache.get(k); }
  if (c.st === 'loading') return `<div class="small muted" role="status">${t('ctLoad')}</div>`;
  if (c.st === 'fail') return `<div class="small muted">${t('ctLoadFail')}</div><button class="btn sec" data-act="qaRetry">${t('ctRetry')}</button>`;
  const qs = c.rows.filter(r => !r.parent_id), p = view.p, ok = tipsWho() === 'ok';
  const mine = (c.mine || []).filter(m => m.status !== 'approved');
  const mineHtml = mine.length ? `<div class="qa9mine"><div class="xs b">${t('qa9Mine')}</div>${mine.map(m => `<div class="small"><span dir="auto">${esc(m.body.slice(0, 120))}</span> — <span class="muted">${m.status === 'pending' ? t('qa9Waiting') : esc(t('qa9NotOk', { r: m.review_note || '' }))}</span></div>`).join('')}</div>` : '';
  if (!qs.length) return `<div class="small muted">${t('qa9None')}</div>${mineHtml}`;
  return `<ul class="qa9list">${qs.map(q => `<li class="qa9q">${post(q)}${c.rows.filter(a => a.parent_id === q.id).map(a => `<div class="qa9a">${post(a)}</div>`).join('')}
    ${ok ? (p.qaAns === q.id ? `<label class="f">${t('qa9Answer')}<textarea id="qa-ans" dir="auto" rows="3" maxlength="${QA_MAX}" placeholder="${t('qa9AnswerPh')}">${esc(p.qaDraftA || '')}</textarea></label><div class="row" style="gap:8px"><button class="btn sm" data-act="qaSendA" data-q="${q.id}"${p.qaBusy ? ' disabled' : ''}>${t('qa9Send')}</button><button class="btn sec sm" data-act="qaCancel">${t('cancel')}</button></div>`
      : `<button class="pill" data-act="qaOpenA" data-q="${q.id}">${t('qa9Answer')}</button>`) : ''}</li>`).join('')}</ul>${mineHtml}`;
}

function form() {
  const p = view.p, w = tipsWho();
  const msg = p.qaMsg ? `<div class="small" role="status" aria-live="polite" id="qa-st">${esc(p.qaMsg)}</div>` : '';
  if (w === 'guest' || w === 'confirm') return `<div class="small muted">${t('qa9SignIn')}</div><button class="btn sec" data-act="go" data-v="settings">${t('signIn')}</button>`;
  if (!p.qaOpen) return `<button class="btn sec" data-act="qaOpen">${t('qa9Ask')}</button>${msg}`;
  return `<label class="f">${t('qa9Ask')}<textarea id="qa-body" dir="auto" rows="3" maxlength="${QA_MAX}" placeholder="${t('qa9AskPh')}">${esc(p.qaDraft || '')}</textarea></label>
<div class="row" style="gap:8px"><button class="btn" style="flex:1" data-act="qaSend"${p.qaBusy ? ' disabled aria-disabled="true"' : ''}>${t('qa9Send')}</button><button class="btn sec" style="flex:1" data-act="qaCancel">${t('cancel')}</button></div>${msg}`;
}

/** "Questions from visitors" for place k ('' when there is no cloud here). */
export function qaCard(k) {
  if (tipsWho() === 'off' || typeof (window.YC && window.YC.qaFor) !== 'function') return '';
  return `<section class="card stack qa9" style="gap:10px" data-qa="${ME}" aria-labelledby="qa-h"><h2 class="b" id="qa-h" style="font-size:inherit;margin:0">${t('qa9T')}</h2>
<div class="xs muted">${t('qa9D')}</div>${list(k)}${form()}</section>`;
}

const focus = sel => { const el = document.querySelector(sel); if (el) el.focus(); };
async function send(parent) {
  const p = view.p, k = p.id, ta = document.getElementById(parent ? 'qa-ans' : 'qa-body');
  const body = (ta ? ta.value : '').trim(), bad = qaProblem(body);
  if (bad) { p.qaMsg = t(bad); render(); focus(parent ? '#qa-ans' : '#qa-body'); return; }
  p.qaBusy = true; render();
  let r; try { r = await window.YC.qaSubmit(k, body, S.lang, parent || null); } catch (_) { r = null; }
  p.qaBusy = false;
  if (r && r.ok) { p.qaOpen = false; p.qaAns = null; p.qaDraft = ''; p.qaDraftA = ''; p.qaMsg = t(r.pending ? 'qa9Sent' : 'qa9Published'); cache.delete(k); }
  else p.qaMsg = t(codeKey(r && r.code));
  if (view.p === p && view.name === 'place') render();
}

function onClick(e) {
  const el = e.target.closest && e.target.closest('[data-act^="qa"]');
  if (!el || view.name !== 'place' || el.disabled || !el.closest(`[data-qa="${ME}"]`)) return;
  const p = view.p, a = el.dataset.act;
  if (a === 'qaRetry') { cache.delete(p.id); render(); return; }
  if (a === 'qaOpen') { p.qaOpen = true; p.qaAns = null; p.qaMsg = ''; render(); focus('#qa-body'); return; }
  if (a === 'qaOpenA') { p.qaAns = Number(el.dataset.q); p.qaOpen = false; p.qaMsg = ''; render(); focus('#qa-ans'); return; }
  if (a === 'qaCancel') { p.qaOpen = false; p.qaAns = null; p.qaMsg = ''; render(); return; }
  if (a === 'qaSend' && tipsWho() === 'ok') send(null);
  if (a === 'qaSendA' && tipsWho() === 'ok') send(Number(el.dataset.q));
}
function onInput(e) {
  if (view.name !== 'place' || !view.p || !e.target) return;
  if (e.target.id === 'qa-body') view.p.qaDraft = e.target.value.slice(0, QA_MAX);
  if (e.target.id === 'qa-ans') view.p.qaDraftA = e.target.value.slice(0, QA_MAX);
}
var wired;
export function install_qaplace_1() {
  if (wired) return; wired = true;
  document.addEventListener('click', onClick);
  document.addEventListener('input', onInput);
}
export function _qaReset() { cache.clear(); }
