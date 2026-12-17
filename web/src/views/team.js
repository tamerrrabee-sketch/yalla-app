/* Screen "team" (Phase 10, D-036): chat with the Yalla team inside the app (table support_messages, migration
   20261217_03). Guests can write. The team replies from the dashboard when available; there is no 24-hour cover and
   the screen says so, with the emergency numbers. Messages are kept with the visitor's account and removed by
   "Delete my data". Without the cloud connection nothing can be sent and the screen says that instead. */
import { V, esc, ic, render, t, topbar, view } from '../legacy/app.js';

const TOPICS = ['general', 'trip', 'booking', 'medical', 'safety'];
const MAX = 1000;
let state = { st: 'idle', rows: [] }, timer = null;

async function load(quiet) {
  if (!quiet) { state = { ...state, st: 'loading' }; render(); }
  let r; try { r = await window.YC.chatList(); } catch (_) { r = null; }
  state = r && r.ok ? { st: 'ok', rows: r.rows } : { ...state, st: 'fail' };
  if (view.name === 'team') render();
}
const when = iso => { try { return new Date(iso).toLocaleString(undefined, { day: 'numeric', month: 'short', hour: '2-digit', minute: '2-digit', timeZone: 'Africa/Cairo' }); } catch (_) { return ''; } };

export function install_team_1() {
  V.team = () => {
    const C = window.YC, on = !!(C && C.enabled && typeof C.chatSend === 'function'), p = view.p;
    p.topic = p.topic || [p.kind, p.id].find(x => TOPICS.includes(x)) || 'general';
    if (on && state.st === 'idle') setTimeout(() => load(), 0);
    if (on && !timer) timer = setInterval(() => { if (view.name === 'team' && !document.hidden) load(true); else { clearInterval(timer); timer = null; } }, 30000);
    const head = `<p class="note8" role="note">${ic('users', 'currentColor', 20)}<span>${t('tc8D')}</span></p>
     <div class="tc8sos" role="note">${ic('phone', 'currentColor', 18)}<span>${t('tc8Sos')}</span><a href="tel:122" class="pill sos8">122</a><a href="tel:123" class="pill sos8">123</a></div>`;
    if (!on) return topbar(t('tc8T')) + `<main class="stack">${head}<div class="card"><b>${t('tc8Off')}</b><p class="small muted" style="margin:6px 0 0">${t('tc8OffD')}</p></div></main>`;
    const rows = state.rows || [];
    const log = state.st === 'loading' && !rows.length ? `<div class="small muted" role="status">${t('tc8Load')}</div>`
      : state.st === 'fail' && !rows.length ? `<div class="small muted">${t('tc8Fail')}</div><button class="btn sec" data-act="tcReload">${t('ctRetry')}</button>`
      : !rows.length ? `<div class="ask8empty small muted">${t('tc8Empty')}</div>`
      : rows.map(m => `<div class="ask8m ${m.sender === 'visitor' ? 'me' : 'bot'}"><div dir="auto">${esc(m.body)}</div><div class="tc8w">${m.sender === 'team' ? t('tc8Team') + ' · ' : ''}${esc(when(m.created_at))}</div></div>`).join('');
    return topbar(t('tc8T')) + `<main class="stack ask8">${head}
     <div class="ask8log" role="log" aria-live="polite" aria-label="${t('tc8T')}">${log}</div>
     <form class="tc8f" id="tc8-form"><fieldset class="tc8topics"><legend class="small b">${t('tc8About')}</legend>${TOPICS.map(k => `<label class="pill${p.topic === k ? ' on' : ''}"><input type="radio" name="tc8t" value="${k}"${p.topic === k ? ' checked' : ''}> ${t('tc8_' + k)}</label>`).join('')}</fieldset>
      <label class="sr8" for="tc8-q">${t('tc8Ph')}</label>
      <div class="ask8f8"><textarea id="tc8-q" rows="2" maxlength="${MAX}" dir="auto" placeholder="${t('tc8Ph')}">${esc(p.draft || '')}</textarea><button type="submit" class="btn" aria-label="${t('ask8Send')}"${p.busy ? ' disabled' : ''}>${ic('up', 'currentColor', 20)}</button></div>
      <div class="small" role="status" aria-live="polite">${esc(p.msg || '')}</div></form></main>`;
  };
  document.addEventListener('submit', async e => {
    if (!e.target || e.target.id !== 'tc8-form') return; e.preventDefault();
    const p = view.p, ta = document.getElementById('tc8-q'), body = (ta ? ta.value : '').trim();
    if (!body || p.busy) return;
    p.draft = body; p.busy = true; p.msg = t('tc8Sending'); render();
    let r; try { r = await window.YC.chatSend(body, p.topic); } catch (_) { r = null; }
    p.busy = false;
    if (r && r.ok) { p.draft = ''; p.msg = t('tc8Sent'); await load(true); }
    else { p.msg = t(!navigator.onLine ? 'tc8Offline' : r && r.code === 'rate_limited' ? 'tc8Rate' : r && r.code === 'no_links' ? 'tc8Links' : 'tc8NotSent'); render(); }
    const i = document.getElementById('tc8-q'); if (i) i.focus();
  });
  document.addEventListener('change', e => { if (e.target && e.target.name === 'tc8t' && view.name === 'team') { view.p.topic = e.target.value; const ta = document.getElementById('tc8-q'); view.p.draft = ta ? ta.value : view.p.draft; render(); } });
  document.addEventListener('input', e => { if (e.target && e.target.id === 'tc8-q' && view.name === 'team') view.p.draft = e.target.value.slice(0, MAX); });
  document.addEventListener('click', e => { const el = e.target.closest && e.target.closest('[data-act="tcReload"]'); if (el) load(); });
}
