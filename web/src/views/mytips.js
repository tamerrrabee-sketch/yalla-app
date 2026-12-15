/* Screen "mytips" (Phase 6 step 5a): the tips this visitor shared, with the team's decision.
   Waiting for the team's check / shown to visitors / not approved (with the team's reason) / hidden by the team (reason).
   The visitor can delete any of their own tips (tap again to confirm). Own rows only: window.YC.myTips reads
   community_tips filtered to this user (RLS allows own rows; D-020), window.YC.tipDelete calls delete_my_tip(). */
import { L, PLACES, esc, render, t, topbar, view, V } from '../legacy/app.js';
import { tipDate, tipsWho } from './tipsplace.js';

const ME = 'mt' + (window.__yallaMt = (window.__yallaMt || 0) + 1);
const ST = { pending: 'ctStPend', approved: 'ctStOk', rejected: 'ctStNo', hidden: 'ctStHid' };

async function load() {
  const p = view.p; p.mtSt = 'loading';
  let r; try { r = await window.YC.myTips(); } catch (_) { r = null; }
  if (r && r.ok) { p.mtSt = 'ok'; p.rows = r.rows || []; } else p.mtSt = 'fail';
  if (view.p === p && view.name === 'mytips') render();
}

function row(r, p) {
  const place = r.place_id && PLACES[r.place_id] ? L(PLACES[r.place_id]) : '';
  const note = (r.status === 'rejected' || r.status === 'hidden') && r.review_note ? `<div class="small">${t('ctWhy')} <span dir="auto">${esc(r.review_note)}</span></div>` : '';
  const ask = p.mtAsk === r.id;
  return `<li class="card stack tip" style="gap:6px"><div class="row between wrap" style="gap:6px"><b class="small">${esc(place || t('ctNoPlace'))}</b><span class="tag tip-${esc(r.status)}">${t(ST[r.status] || 'ctStPend')}</span></div>
<p lang="${esc(r.lang)}" dir="auto">${esc(r.body)}</p><div class="xs muted">${esc(tipDate(r.created_at))}</div>${note}
<button class="btn sec" data-act="mtDel" data-id="${esc(r.id)}"${p.mtBusy ? ' disabled aria-disabled="true"' : ''}>${ask ? t('clrSure') : t('ctDel')}</button></li>`;
}

function body() {
  const w = tipsWho(), p = view.p || (view.p = {});
  if (w === 'off') return `<div class="small muted">${t('ctOff')}</div>`;
  if (w === 'guest') return `<div class="small muted">${t('ctSign')}</div><button class="btn sec" data-act="go" data-v="settings">${t('signIn')}</button>`;
  if (w === 'confirm') return `<div class="small muted">${t('ctConfirm')}</div>`;
  if (!p.mtSt) { load(); }
  const st = `<div class="small" role="status" aria-live="polite" id="mt-st">${esc(p.mtMsg || '')}</div>`;
  if (p.mtSt === 'loading') return `<div class="small muted" role="status">${t('ctLoad')}</div>`;
  if (p.mtSt === 'fail') return `<div class="small muted">${t('ctLoadFail')}</div><button class="btn sec" data-act="mtRetry">${t('ctRetry')}</button>`;
  if (!p.rows.length) return `<div class="small muted">${t('ctMineNone')}</div>${st}`;
  return `<div class="xs muted">${t('ctMineAbout')}</div><ul class="stack tip-list" style="gap:10px">${p.rows.map(r => row(r, p)).join('')}</ul>${st}`;
}

async function del(id) {
  const p = view.p;
  if (p.mtAsk !== id) { p.mtAsk = id; p.mtMsg = ''; render(); focusDel(id); return; }
  p.mtAsk = null; p.mtBusy = true; render();
  let r; try { r = await window.YC.tipDelete(id); } catch (_) { r = null; }
  p.mtBusy = false;
  if (r && r.ok) { p.rows = p.rows.filter(x => x.id !== id); p.mtMsg = t('ctGone'); } else p.mtMsg = t('jbFail');
  if (view.p === p && view.name === 'mytips') { render(); if (!focusDel(id)) { const h = document.querySelector('#app h1, #app [tabindex="-1"]'); if (h) h.focus(); } }
}
function focusDel(id) { const b = document.querySelector(`[data-act="mtDel"][data-id="${id}"]`); if (b) { b.focus(); return true; } return false; }

function onClick(e) {
  const el = e.target.closest && e.target.closest('[data-act="mtDel"],[data-act="mtRetry"]');
  if (!el || view.name !== 'mytips' || el.disabled || tipsWho() !== 'ok' || !el.closest(`[data-mt="${ME}"]`)) return;
  if (el.dataset.act === 'mtRetry') { view.p.mtSt = ''; render(); return; }
  const id = Number(el.dataset.id); if (Number.isFinite(id)) del(id);
}

let wired = false;
export function install_mytips_1() {
  if (!wired) { wired = true; document.addEventListener('click', onClick); window.addEventListener('yalla-cloud', () => { if (view.name === 'mytips' && !(view.p && view.p.mtBusy)) render(); }); }
  V.mytips = () => topbar(t('ctMine')) + `<main class="stack" data-mt="${ME}">${body()}</main>`;
}
