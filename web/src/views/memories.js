/* Phase 11 (D-039): back up passport stamps (S.visited) and saved places (S.favs) to the visitor's account, so a new
   phone can get them back. Confirmed (non-guest) accounts only; the database checks it too (save_my_memories).
   Restoring adds what is missing on this phone and never removes anything here. The journal has its own backup. */
import { PLACES, S, esc, render, save, t, view } from '../legacy/app.js';

const KEY = /^[a-z0-9_-]{1,60}$/;
const clean = a => [...new Set((Array.isArray(a) ? a : []).filter(k => typeof k === 'string' && KEY.test(k)))].slice(0, 200);

function who() {
  const C = window.YC;
  if (!C || !C.enabled || typeof C.memPush !== 'function') return 'off';
  const u = C.user;
  if (!u || u.is_anonymous) return 'guest';
  return u.email_confirmed_at ? 'ok' : 'confirm';
}
// Add places from the account that this phone does not have; only places the app knows.
export function mergeMemories(state, row) {
  let n = 0;
  for (const [k, list] of [['visited', row && row.visited], ['favs', row && row.favs]]) {
    if (!Array.isArray(state[k])) state[k] = [];
    for (const id of clean(list)) if (PLACES[id] && !state[k].includes(id)) { state[k].push(id); n++; }
  }
  return n;
}

export function memCard() {
  const w = who(), p = view.p || {};
  const head = `<div class="b">${t('mb8T')}</div><div class="small muted">${t('mb8D')}</div>`;
  if (w === 'off') return '';
  if (w === 'guest') return `<div class="card stack" style="gap:8px">${head}<button class="btn sec" data-act="go" data-v="settings">${t('signIn')}</button></div>`;
  if (w === 'confirm') return `<div class="card stack" style="gap:6px">${head}<div class="small muted">${t('jbConfirm')}</div></div>`;
  const busy = p.mbBusy ? ' disabled aria-disabled="true"' : '';
  return `<div class="card stack" style="gap:10px">${head}
<div class="row" style="gap:8px"><button class="btn sec" style="flex:1" data-act="mbUp"${busy}>${t('mb8Up')}</button><button class="btn sec" style="flex:1" data-act="mbDown"${busy}>${t('mb8Down')}</button></div>
<div class="small" role="status" aria-live="polite">${p.mbBusy ? t('jbBusy') : esc(p.mbMsg || '')}</div></div>`;
}

async function act(kind) {
  const p = view.p, C = window.YC, here = view.name; p.mbBusy = true; p.mbMsg = ''; render();
  let msg;
  try {
    if (kind === 'mbUp') {
      const v = clean(S.visited), f = clean(S.favs);
      if (!v.length && !f.length) msg = t('mb8Empty');
      else { const r = await C.memPush(v, f); msg = r && r.ok ? t('mb8Done', { a: v.length, b: f.length }) : t(r && r.code === 'rate_limited' ? 'mb8Wait' : 'jbFail'); }
    } else {
      const r = await C.memPull();
      if (!r || !r.ok) msg = t('jbFail');
      else if (!r.row) msg = t('jbNone');
      else { const n = mergeMemories(S, r.row); save(); msg = t('mb8Rest', { n }); }
    }
  } catch (_) { msg = t('jbFail'); }
  p.mbBusy = false; p.mbMsg = msg;
  if (view.name === here && view.p === p) render();
}
let installed = false;
export function install_memories_1() {
  if (installed) return; installed = true;
  document.addEventListener('click', e => {
    const el = e.target.closest && e.target.closest('[data-act="mbUp"],[data-act="mbDown"]');
    if (!el || el.disabled || !['passport', 'favs'].includes(view.name)) return;
    act(el.dataset.act);
  });
}
