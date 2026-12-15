/* Screen "journal". Notes per trip day stay on the phone (S.journal). Phase 6 step 3: signed-in visitors with a confirmed
   email can back the notes up to their account, restore them on another phone, or delete the cloud copy
   (window.YC.journalPush/Pull/Delete in js/cloud.js → table journal_entries; own rows only, enforced by RLS, D-019).
   Restoring never overwrites a note that is different on this phone. */
import { S, V, dshort, esc, ic, render, save, t, topbar, tripDate, view } from '../legacy/app.js';

const MAX_DAY = 199, MAX_LEN = 2000;
const ME = 'j' + (window.__yallaJb = (window.__yallaJb || 0) + 1); // this app instance's buttons only (tests start several copies); no Math.random draw

// who may back up: 'off' no cloud here, 'guest' not signed in (or guest account), 'confirm' email not confirmed, 'ok'
function who() {
  const C = window.YC;
  if (!C || !C.enabled || typeof C.journalPush !== 'function') return 'off';
  const u = C.user;
  if (!u || u.is_anonymous) return 'guest';
  return u.email_confirmed_at ? 'ok' : 'confirm';
}

// non-empty notes on this phone, as the table expects them
function phoneEntries() {
  return Object.keys(S.journal).map(Number)
    .filter(d => Number.isInteger(d) && d >= 0 && d <= MAX_DAY && typeof S.journal[d] === 'string' && S.journal[d].trim())
    .sort((a, b) => a - b).map(d => ({ day: d, body: S.journal[d].slice(0, MAX_LEN) }));
}

// Fill days that are empty on this phone; a day with different text on this phone is kept and counted.
export function mergeRestore(journal, rows) {
  let n = 0, kept = 0;
  for (const r of rows) {
    if (!r || !Number.isInteger(r.day) || r.day < 0 || r.day > MAX_DAY || typeof r.body !== 'string' || !r.body) continue;
    const mine = typeof journal[r.day] === 'string' ? journal[r.day] : '';
    if (!mine.trim()) { journal[r.day] = r.body.slice(0, MAX_LEN); n++; }
    else if (mine !== r.body) kept++;
  }
  return { n, kept };
}

function backupCard() {
  const w = who(), p = view.p || {};
  const head = `<div class="b">${t('jbT')}</div>`;
  if (w === 'off') return `<div class="card stack" style="gap:6px">${head}<div class="small muted">${t('jbOff')}</div></div>`;
  if (w === 'guest') return `<div class="card stack" style="gap:10px">${head}<div class="small muted">${t('jbSign')}</div><button class="btn sec" data-act="go" data-v="settings">${t('signIn')}</button></div>`;
  if (w === 'confirm') return `<div class="card stack" style="gap:6px">${head}<div class="small muted">${t('jbConfirm')}</div></div>`;
  const busy = p.jbBusy ? ' disabled aria-disabled="true"' : '';
  return `<div class="card stack" style="gap:10px" data-jb="${ME}">${head}<div class="small muted">${t('jbPriv')}</div>
<button class="btn sec" data-act="jbUp"${busy}>${t('jbUp')}</button><button class="btn sec" data-act="jbDown"${busy}>${t('jbDown')}</button>
<button class="btn sec" data-act="jbDel"${busy}>${p.jbAsk ? t('clrSure') : t('jbDel')}</button>
<div class="small" role="status" aria-live="polite" id="jb-st">${p.jbBusy ? t('jbBusy') : esc(p.jbMsg || '')}</div></div>`;
}

async function act(kind) {
  const p = view.p, C = window.YC;
  if (kind === 'jbDel' && !p.jbAsk) { p.jbAsk = true; p.jbMsg = ''; render(); return; }
  p.jbAsk = false; p.jbBusy = true; render();
  let msg;
  try {
    if (kind === 'jbUp') {
      const list = phoneEntries();
      if (!list.length) msg = t('jbEmpty');
      else { const r = await C.journalPush(list); msg = r && r.ok ? t('jbDone', { n: r.n }) : t('jbFail'); }
    } else if (kind === 'jbDown') {
      const r = await C.journalPull();
      if (!r || !r.ok) msg = t('jbFail');
      else if (!r.rows.length) msg = t('jbNone');
      else { const m = mergeRestore(S.journal, r.rows); save(); msg = t('jbRest', { n: m.n }) + (m.kept ? ' ' + t('jbKept', { n: m.kept }) : ''); }
    } else {
      const r = await C.journalDelete(); msg = r && r.ok ? t('jbGone') : t('jbFail');
    }
  } catch (_) { msg = t('jbFail'); }
  p.jbBusy = false; p.jbMsg = msg;
  if (view.p === p && view.name === 'journal') {
    render();
    const b = document.querySelector(`[data-act="${kind === 'jbDel' ? 'jbDel' : kind}"]`); if (b) b.focus();
  }
}

function onClick(e) {
  const el = e.target.closest && e.target.closest('[data-act="jbUp"],[data-act="jbDown"],[data-act="jbDel"]');
  if (!el || view.name !== 'journal' || el.disabled || who() !== 'ok' || !el.closest(`[data-jb="${ME}"]`)) return;
  act(el.dataset.act);
}

let wired = false;
export function install_journal_1(){
if (!wired) { wired = true; document.addEventListener('click', onClick); window.addEventListener('yalla-cloud', () => { if (view.name === 'journal' && !(view.p && view.p.jbBusy)) render(); }); }
V.journal=()=>topbar(t('jnT'))+`<main class="stack"><div class="small muted">${t('jnD')}</div>${S.itin.map((_,i)=>{const dt=tripDate(i);return `<label class="f">${t('day',{n:i+1})}${dt?' · '+dshort(new Date(dt+'T12:00')):''}<textarea id="jn-${i}" data-xjn="${i}" rows="4" maxlength="2000" placeholder="${t('jnPh')}">${esc(S.journal[i]||'')}</textarea></label>`}).join('')}<button class="btn sec" data-act="xJnShare">${ic('share','currentColor',16)} ${t('jnShare')}</button>${backupCard()}</main>`;
}
