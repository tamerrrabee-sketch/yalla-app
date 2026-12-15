/* Screen "mydata" (Phase 7 step 2b): "Delete my data in the database" (LEGAL_REVIEW L7, D-023).
   The database decides everything (migration 14): my_data_summary() gives counts + what blocks deletion now,
   delete_my_data('DELETE') deletes the caller's own rows, anonymises bookings and closed reports, or refuses.
   window.YC.myDataSummary / deleteMyData (js/cloud.js) call them. The app only shows what the server answered and
   asks the visitor to type DELETE before the button works. Nothing on the phone is changed here. */
import { esc, render, t, topbar, view, V } from '../legacy/app.js';
import { fmtNum } from './points.js';

const ME = 'dd' + (window.__yallaDd = (window.__yallaDd || 0) + 1); // this app instance's controls only
export const WORD = 'DELETE';
// rows shown in the summary, in this order (keys of my_data_summary())
export const COUNTS = [['profile', 'ddC_profile'], ['bookings', 'ddC_bookings'], ['reviews', 'ddC_reviews'], ['reports', 'ddC_reports'],
  ['journal', 'ddC_journal'], ['tips', 'ddC_tips'], ['care_requests', 'ddC_care'], ['sos', 'ddC_sos'], ['points_rows', 'ddC_points']];
export const BLOCKERS = ['open_booking', 'open_report', 'open_sos', 'team_account', 'provider_data'];
const DELETED = ['profile', 'journal', 'tips', 'reviews', 'care_requests', 'sos', 'points_rows'];
const ANON = ['bookings_anonymised', 'reports_anonymised'];

// 'off' no cloud here, 'wait' not connected yet, 'ok' an account (guest or email) exists
export function ddWho() {
  const C = window.YC;
  if (!C || !C.enabled || typeof C.myDataSummary !== 'function' || typeof C.deleteMyData !== 'function') return 'off';
  return C.user ? 'ok' : 'wait';
}
export const wordOk = v => String(v == null ? '' : v).trim() === WORD;
const n = v => Math.max(0, Math.trunc(Number(v) || 0));
export const doneCounts = d => ({ deleted: DELETED.reduce((s, k) => s + n(d && d[k]), 0), kept: ANON.reduce((s, k) => s + n(d && d[k]), 0) });

async function load() {
  const p = view.p; p.ddSt = 'loading'; p.ddFor = window.YC.user ? window.YC.user.id : null;
  let r; try { r = await window.YC.myDataSummary(); } catch (_) { r = null; }
  if (r && r.ok && r.sum) { p.ddSt = 'ok'; p.sum = r.sum; } else p.ddSt = 'fail';
  if (view.p === p && view.name === 'mydata') render();
}

async function del() {
  const p = view.p; const inp = document.getElementById('dd-word');
  if (!inp || !wordOk(inp.value) || p.ddSt !== 'ok') return;
  p.ddSt = 'deleting'; render();
  let r; try { r = await window.YC.deleteMyData(WORD); } catch (_) { r = null; }
  if (r && r.ok) { p.ddSt = 'done'; p.done = r.done || {}; }
  else if (r && r.code === 'refused') { p.ddSt = 'ok'; p.sum = Object.assign({}, p.sum, { blockers: r.blockers || [] }); }
  else if (r && r.code === 'pending') p.ddSt = 'pending';
  else p.ddSt = 'delfail';
  if (view.p === p && view.name === 'mydata') {
    render();
    const f = document.querySelector(`[data-dd="${ME}"] [data-dd-focus]`); if (f) f.focus();
  }
}

const rules = () => `<div class="card stack small" style="gap:8px"><p style="margin:0">${t('ddDel')}</p><p style="margin:0">${t('ddAnon')}</p><p style="margin:0">${t('ddKeep')}</p></div>`;

function summary(s) {
  const rows = COUNTS.filter(([k]) => n(s[k]) > 0);
  if (!rows.length) return `<div class="card small">${t('ddNothing')}</div>`;
  return `<div class="card stack" style="gap:6px"><h2 class="small b" style="margin:0">${t('ddHave')}</h2><ul class="stack dd-list" style="gap:4px;margin:0;padding:0;list-style:none">${
    rows.map(([k, key]) => `<li class="row between small"><span>${t(key)}</span><b class="ltr" dir="ltr">${fmtNum(s[k])}</b></li>`).join('')}</ul></div>`;
}

function blockers(list) {
  const known = list.filter(b => BLOCKERS.includes(b));
  if (!known.length && !list.length) return '';
  return `<div class="card stack dd-block" style="gap:6px" role="status" tabindex="-1" data-dd-focus><b class="small">${t('ddBlockT')}</b><ul class="stack small" style="gap:4px;margin:0;padding-inline-start:18px">${
    (known.length ? known : ['']).map(b => `<li>${b ? t('ddB_' + b) : esc(t('ddDelFail'))}</li>`).join('')}</ul></div>`;
}

function form(st) {
  const busy = st === 'deleting';
  return `<div class="card stack" style="gap:8px"><label class="f" for="dd-word">${t('ddType')}</label>
<input id="dd-word" class="ltr" dir="ltr" autocomplete="off" autocapitalize="characters" spellcheck="false" inputmode="text" ${busy ? 'disabled' : ''}>
<button class="btn dd-btn" data-act="ddDel" disabled aria-disabled="true">${busy ? t('ddWorking') : t('ddBtn')}</button></div>`;
}

function body() {
  const w = ddWho(), p = view.p || (view.p = {});
  const intro = `<div class="small">${t('ddIntro')}</div>`;
  if (w === 'off') return `${intro}<div class="small muted">${t('ddOff')}</div><button class="btn sec" data-act="go" data-v="settings">${t('settings')}</button>`;
  if (w === 'wait') return `${intro}<div class="small muted" role="status">${t('ddLoad')}</div>`;
  if (!p.ddSt) load();
  const st = p.ddSt;
  if (st === 'loading' || !st) return `${intro}<div class="small muted" role="status">${t('ddLoad')}</div>`;
  if (st === 'fail') return `${intro}<div class="small muted" role="status">${t('ddFail')}</div><button class="btn sec" data-act="ddRetry">${t('ctRetry')}</button>`;
  if (st === 'done') {
    const c = doneCounts(p.done);
    return `<div class="card stack dd-done" style="gap:6px" role="status" tabindex="-1" data-dd-focus><b>${t('ddDone')}</b><div class="small">${t('ddDoneN', { n: fmtNum(c.deleted), m: fmtNum(c.kept) })}</div><div class="small muted">${t('ddAgain')}</div></div>${rules()}`;
  }
  const s = p.sum || {};
  const bl = Array.isArray(s.blockers) ? s.blockers : [];
  const msg = st === 'pending' ? `<div class="small" role="status" tabindex="-1" data-dd-focus>${t('ddPending')}</div>`
    : st === 'delfail' ? `<div class="small" role="status" tabindex="-1" data-dd-focus>${t('ddDelFail')}</div>` : '';
  const anything = COUNTS.some(([k]) => n(s[k]) > 0);
  return intro + summary(s) + rules() + msg + (bl.length ? blockers(bl) : anything ? form(st) : '');
}

function onClick(e) {
  const el = e.target.closest && e.target.closest('[data-act="ddRetry"],[data-act="ddDel"]');
  if (!el || view.name !== 'mydata' || !el.closest(`[data-dd="${ME}"]`)) return;
  if (el.dataset.act === 'ddRetry') { view.p.ddSt = ''; render(); return; }
  if (view.p.ddSt === 'pending' || view.p.ddSt === 'delfail') view.p.ddSt = 'ok';
  del();
}
// the button works only once DELETE is typed (checked again on click and by the server)
function onInput(e) {
  if (!e.target || e.target.id !== 'dd-word' || !e.target.closest(`[data-dd="${ME}"]`)) return;
  const b = document.querySelector(`[data-dd="${ME}"] .dd-btn`); if (!b) return;
  const ok = wordOk(e.target.value); b.disabled = !ok; b.setAttribute('aria-disabled', ok ? 'false' : 'true');
}
function onKey(e) {
  if (e.key === 'Enter' && e.target && e.target.id === 'dd-word' && e.target.closest(`[data-dd="${ME}"]`) && wordOk(e.target.value)) { e.preventDefault(); del(); }
}

let wired = false;
export function install_mydata_1() {
  if (!wired) {
    wired = true;
    document.addEventListener('click', onClick); document.addEventListener('input', onInput); document.addEventListener('keydown', onKey);
    // signing in or out changes whose data this is: check again
    window.addEventListener('yalla-cloud', () => {
      if (view.name !== 'mydata' || !document.querySelector(`[data-dd="${ME}"]`)) return;
      const u = window.YC && window.YC.user, id = u ? u.id : null;
      const p = view.p || {};
      if (p.ddSt && p.ddSt !== 'loading' && p.ddSt !== 'deleting' && p.ddFor !== id) { p.ddSt = ''; p.done = null; }
      render();
    });
  }
  V.mydata = () => topbar(t('ddT')) + `<main class="stack" data-dd="${ME}">${body()}</main>`;
}
