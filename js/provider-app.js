// Provider app (provider.html): requests, services & prices, free times. 6 languages.
import { createClient } from 'https://esm.sh/@supabase/supabase-js@2';
import { LANGS, LANG_NAMES, LOCALES, TZ, makeT, cairoParts, addDays, slotRange, takenBySlot, errKey } from './provider-lib.js';

const cfg = window.YALLA_CONFIG || {};
const sb = cfg.supabaseUrl ? createClient(cfg.supabaseUrl, cfg.supabaseAnonKey, { auth: { persistSession: true, storageKey: 'yalla-provider-auth' } }) : null;
const root = document.getElementById('root');
const store = { get: k => { try { return localStorage.getItem(k); } catch (_) { return null; } }, set: (k, v) => { try { localStorage.setItem(k, v); } catch (_) {} } };
let L = LANGS.includes(store.get('yalla-prov-lang')) ? store.get('yalla-prov-lang') : 'ar';
let t = makeT(L);
const esc = s => String(s ?? '').replace(/[&<>"']/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]));
const num = n => Number(n || 0).toLocaleString(LOCALES[L]);
const when = d => { if (!d) return '—'; const x = new Date(d); return isNaN(x) ? esc(d) : x.toLocaleString(LOCALES[L], { timeZone: TZ, weekday: 'short', day: 'numeric', month: 'short', hour: '2-digit', minute: '2-digit' }); };
const dayName = iso => new Date(iso).toLocaleDateString(LOCALES[L], { timeZone: TZ, weekday: 'long', day: 'numeric', month: 'long' });
const hm = iso => new Date(iso).toLocaleTimeString(LOCALES[L], { timeZone: TZ, hour: '2-digit', minute: '2-digit' });
const egp = n => (L === 'ar' ? 'ج.م ' : 'EGP ') + num(n);
const toast = m => { const x = document.createElement('div'); x.className = 'toast'; x.setAttribute('role', 'status'); x.textContent = m; document.body.appendChild(x); setTimeout(() => x.remove(), 3200); };
let ME = null, BK = [], SV = [], SL = [], sect = 'req', tab = 'new', ch = null, editSvc = null, editSlot = null;

const langSel = document.getElementById('lang');
langSel.innerHTML = LANGS.map(k => `<option value="${k}" lang="${k}">${LANG_NAMES[k]}</option>`).join('');
function setLang() {
  t = makeT(L);
  document.documentElement.lang = L; document.documentElement.dir = L === 'ar' ? 'rtl' : 'ltr';
  langSel.value = L; langSel.setAttribute('aria-label', t('langL'));
  document.getElementById('ttl').textContent = t('ttl'); document.getElementById('out').textContent = t('out');
}
langSel.onchange = () => { L = langSel.value; store.set('yalla-prov-lang', L); setLang(); ME ? render() : login(); };

function captcha() {
  if (!cfg.turnstileSiteKey) return Promise.resolve(undefined);
  return new Promise(res => {
    const go = () => { const box = document.getElementById('cf'); if (!box) return res(undefined); window.turnstile.render(box, { sitekey: cfg.turnstileSiteKey, appearance: 'interaction-only', callback: res, 'error-callback': () => res(undefined) }); };
    if (window.turnstile) return go();
    const s = document.createElement('script'); s.src = 'https://challenges.cloudflare.com/turnstile/v0/api.js?render=explicit'; s.onload = go; s.onerror = () => res(undefined); document.head.appendChild(s);
  });
}

function login(msg = '') {
  ME = null; document.getElementById('out').hidden = true;
  root.innerHTML = `<div class="card" style="margin-top:30px"><h2 style="margin:0 0 6px">${t('signIn')}</h2><div class="muted small">${t('signD')}</div>
  <label>${t('email')}<input id="em" type="email" dir="ltr" autocomplete="username"></label><label>${t('pw')}<input id="pw" type="password" dir="ltr" autocomplete="current-password"></label>
  <div id="cf" style="margin-top:12px"></div><button class="btn" id="go" style="width:100%;margin-top:14px">${t('signIn')}</button>
  <button class="btn sec sm" id="fg" style="margin-top:10px">${t('forgot')}</button><div class="msg" role="alert">${esc(msg)}</div><p class="xs muted">${t('newAcc')}</p></div>`;
  document.getElementById('go').onclick = async () => {
    const b = document.getElementById('go'); b.disabled = true; b.textContent = t('checking');
    const captchaToken = await captcha();
    const { error } = await sb.auth.signInWithPassword({ email: document.getElementById('em').value.trim(), password: document.getElementById('pw').value, options: { captchaToken } });
    if (error) return login(error.message);
    start();
  };
  document.getElementById('fg').onclick = async () => {
    const em = document.getElementById('em').value.trim(); if (!em) { document.getElementById('em').focus(); return; }
    const captchaToken = await captcha();
    await sb.auth.resetPasswordForEmail(em, { redirectTo: location.origin + location.pathname.replace(/[^/]*$/, ''), captchaToken }).catch(() => {});
    login(t('resetSent'));
  };
}

async function loadBookings() {
  const { data } = await sb.from('bookings').select('id,title,subtitle,scheduled_for,total_egp,status,visitor_name,meeting_point,provider_note,created_at,accepted_at,completed_at,slot_id').order('created_at', { ascending: false }).limit(300);
  BK = data || [];
}
async function loadServices() {
  const { data } = await sb.from('provider_services').select('id,title_en,title_ar,duration_min,price_egp,active,sort').eq('provider_id', ME.id).order('sort').order('created_at');
  SV = data || [];
}
async function loadSlots() {
  const { data } = await sb.from('availability_slots').select('id,starts_at,ends_at,capacity,open').eq('provider_id', ME.id).gte('ends_at', new Date().toISOString()).order('starts_at').limit(500);
  SL = data || [];
}
const load = () => Promise.all([loadBookings(), loadServices(), loadSlots()]);

async function start() {
  const { data } = await sb.auth.getSession();
  const u = data.session && data.session.user;
  if (!u || u.is_anonymous) return login();
  const { data: rows } = await sb.rpc('my_provider');
  ME = rows && rows[0];
  const out = document.getElementById('out'); out.hidden = false; out.onclick = async () => { await sb.auth.signOut(); if (ch) sb.removeChannel(ch); ch = null; login(); };
  if (!ME) { root.innerHTML = `<div class="card" style="margin-top:30px"><div class="b">${esc(u.email)}</div><p class="muted">${t('notLinked')}</p></div>`; return; }
  await load(); render();
  ch = sb.channel('prov-' + ME.id).on('postgres_changes', { event: '*', schema: 'public', table: 'bookings', filter: 'provider_id=eq.' + ME.id }, async p => {
    if (p.eventType === 'INSERT') { toast(t('st_confirmed')); try { navigator.vibrate && navigator.vibrate([200, 100, 200]); } catch (_) {} }
    await loadBookings(); if (!busy()) render();
  }).subscribe();
  setInterval(async () => { if (!document.hidden && !busy()) { await load(); render(); } }, 60000);
}
// Do not redraw while the provider is typing in a form.
const busy = () => !!(editSvc || editSlot) && root.contains(document.activeElement) && /INPUT|SELECT|TEXTAREA/.test(document.activeElement.tagName);

const groups = { new: b => b.status === 'confirmed', up: b => b.status === 'accepted', now: b => b.status === 'started', done: b => ['completed', 'declined', 'cancelled', 'reported'].includes(b.status) };
function card(b) {
  const acts = b.status === 'confirmed' ? `<label>${t('note')}<input id="n-${b.id}" maxlength="300" placeholder="${esc(t('notePh'))}"></label><div class="row" style="margin-top:10px"><button class="btn ok" style="flex:1" data-a="accepted" data-id="${b.id}">${t('accept')}</button><button class="btn bad" style="flex:1" data-a="declined" data-id="${b.id}">${t('decline')}</button></div>`
    : b.status === 'accepted' ? `<label>${t('codeAsk')}<input id="c-${b.id}" class="code" inputmode="numeric" maxlength="6" dir="ltr" autocomplete="off"></label><div class="row" style="margin-top:10px"><button class="btn" style="flex:2" data-a="started" data-id="${b.id}">${t('start')}</button><button class="btn bad" style="flex:1" data-a="declined" data-id="${b.id}">${t('decline')}</button></div>`
    : b.status === 'started' ? `<button class="btn ok" style="width:100%;margin-top:10px" data-a="completed" data-id="${b.id}">${t('complete')}</button>` : '';
  return `<div class="card"><div class="row between"><div class="b">${esc(b.title)}</div><span class="tag ${b.status}">${t('st_' + b.status)}</span></div><div class="xs muted" style="margin-top:2px">${esc(b.subtitle || '')}</div>
  <div class="small" style="margin-top:10px;line-height:1.7">${t('when')}: <b>${when(b.scheduled_for)}</b><br>${b.visitor_name ? `${t('visitor')}: <b>${esc(b.visitor_name)}</b><br>` : ''}${b.meeting_point ? `${t('meet')}: <b>${esc(b.meeting_point)}</b><br>` : ''}${t('price')}: <b class="ltr">${egp(b.total_egp)}</b>${b.provider_note ? `<br><span class="xs muted">“${esc(b.provider_note)}”</span>` : ''}</div>${acts}</div>`;
}

function requestsView() {
  const m0 = new Date(); m0.setDate(1); m0.setHours(0, 0, 0, 0);
  const earned = BK.filter(b => b.status === 'completed' && new Date(b.completed_at || b.created_at) >= m0).reduce((a, b) => a + (b.total_egp || 0), 0);
  const list = BK.filter(groups[tab]);
  return `<div class="kpis"><div class="kpi"><div class="n">${num(BK.filter(groups.new).length)}</div><div class="xs muted">${t('kNew')}</div></div><div class="kpi"><div class="n">${num(BK.filter(groups.up).length)}</div><div class="xs muted">${t('kUp')}</div></div><div class="kpi"><div class="n ltr" style="font-size:18px">${egp(earned)}</div><div class="xs muted">${t('kMonth')}</div></div></div>
  <div class="tabs">${['new', 'up', 'now', 'done'].map(k => `<button class="tab ${tab === k ? 'on' : ''}" aria-pressed="${tab === k}" data-tab="${k}">${t('t_' + k)} (${num(BK.filter(groups[k]).length)})</button>`).join('')}</div>
  ${list.length ? list.map(card).join('') : `<div class="empty">${t('none')}</div>`}
  <div class="card" style="margin-top:18px"><div class="b"><span aria-hidden="true">🔔 </span>${t('alertsT')}</div><div class="xs muted" style="margin-top:4px">${t('alertsD')}</div>
  ${ME.ntfy_topic ? `<div class="small" style="margin-top:10px">${t('topic')}: <b class="ltr">${esc(ME.ntfy_topic)}</b></div><div class="row wrap" style="margin-top:10px"><a class="btn sm" style="display:inline-grid;place-items:center;text-decoration:none" href="https://ntfy.sh/${encodeURIComponent(ME.ntfy_topic)}" target="_blank" rel="noopener">${t('openNtfy')}</a><button class="btn sec sm" id="aoff">${t('alertsOff')}</button></div>` : `<button class="btn sm" style="margin-top:10px" id="aon">${t('alertsOn')}</button>`}</div>
  <p class="xs muted">${t('rules')}</p>`;
}

const svcTitle = s => (L === 'ar' && s.title_ar) ? s.title_ar : s.title_en;
function servicesView() {
  const f = editSvc || {};
  const items = SV.map(s => `<div class="item"><div><div class="b">${esc(svcTitle(s))}</div><div class="xs muted"><span class="ltr">${num(s.duration_min)}</span> ${t('min')} · <b class="ltr">${egp(s.price_egp)}</b></div></div>
    <div class="row"><span class="tag ${s.active ? 'completed' : 'cancelled'}">${s.active ? t('shown') : t('notShown')}</span><button class="btn sec sm" data-esvc="${s.id}">${t('edit')}</button></div></div>`).join('');
  return `<div class="card"><p class="small muted" style="margin:0 0 8px">${t('svcIntro')}</p>${SV.length ? items : `<div class="empty">${t('svcNone')}</div>`}</div>
  <form class="card" id="svcf" novalidate><h2 class="b" style="font-size:16px;margin:0">${f.id ? t('svcEdit') : t('svcAdd')}</h2>
    <label>${t('titleEn')}<input id="sv-en" dir="ltr" lang="en" maxlength="120" required value="${esc(f.title_en || '')}" placeholder="${esc(makeT('en')('titlePh'))}"></label>
    <label>${t('titleAr')}<input id="sv-ar" dir="rtl" lang="ar" maxlength="120" value="${esc(f.title_ar || '')}" placeholder="${esc(makeT('ar')('titlePh'))}"></label>
    <div class="grid2"><label>${t('duration')}<input id="sv-min" type="number" inputmode="numeric" min="15" max="1440" step="5" required dir="ltr" value="${esc(f.duration_min ?? 240)}"></label>
    <label>${t('priceEgp')}<input id="sv-egp" type="number" inputmode="numeric" min="1" max="1000000" step="1" required dir="ltr" value="${esc(f.price_egp ?? '')}"></label></div>
    <label class="chk"><input id="sv-on" type="checkbox" ${f.active === false ? '' : 'checked'}>${t('shown')}</label>
    <div class="msg" id="sv-msg" role="alert"></div>
    <div class="row" style="margin-top:12px"><button class="btn" type="submit" style="flex:1">${t('save')}</button>${f.id ? `<button class="btn sec" type="button" id="sv-x">${t('cancel')}</button>` : ''}</div></form>`;
}

function slotsView() {
  const taken = takenBySlot(BK);
  const f = editSlot || {};
  const fp = f.starts_at ? cairoParts(f.starts_at) : { date: addDays(cairoParts(new Date().toISOString()).date, 1), time: '09:00' };
  const tp = f.ends_at ? cairoParts(f.ends_at) : { time: '13:00' };
  const fTaken = f.id ? (taken[f.id] || 0) : 0;
  let last = '', list = '';
  for (const s of SL) {
    const day = cairoParts(s.starts_at).date;
    if (day !== last) { list += `<div class="day">${esc(dayName(s.starts_at))}</div>`; last = day; }
    const n = taken[s.id] || 0;
    list += `<div class="item"><div><div class="b ltr">${hm(s.starts_at)} – ${hm(s.ends_at)}</div><div class="xs muted">${num(n)}/${num(s.capacity)} ${t('booked')}</div></div>
      <div class="row wrap" style="justify-content:flex-end"><span class="tag ${s.open ? 'completed' : 'cancelled'}">${s.open ? t('open') : t('closed')}</span>
      <button class="btn sec sm" data-eslot="${s.id}">${t('edit')}</button><button class="btn sec sm" data-tslot="${s.id}">${s.open ? t('close') : t('reopen')}</button>${n ? '' : `<button class="btn bad sm" data-dslot="${s.id}">${t('del')}</button>`}</div></div>`;
  }
  return `<div class="card"><p class="small muted" style="margin:0 0 8px">${t('slotIntro')}</p>${SL.length ? list : `<div class="empty">${t('slotNone')}</div>`}</div>
  <form class="card" id="slotf" novalidate><h2 class="b" style="font-size:16px;margin:0">${f.id ? t('slotEdit') : t('slotAdd')}</h2>
    ${fTaken ? `<p class="xs muted">${t('keepBooked')}</p>` : ''}
    <div class="grid3"><label>${t('date')}<input id="sl-d" type="date" dir="ltr" required value="${fp.date}" ${fTaken ? 'disabled' : ''}></label>
    <label>${t('from')}<input id="sl-f" type="time" dir="ltr" step="300" required value="${fp.time}" ${fTaken ? 'disabled' : ''}></label>
    <label>${t('to')}<input id="sl-t" type="time" dir="ltr" step="300" required value="${tp.time}" ${fTaken ? 'disabled' : ''}></label></div>
    <div class="grid2"><label>${t('places')}<input id="sl-c" type="number" inputmode="numeric" min="${Math.max(1, fTaken)}" max="50" required dir="ltr" value="${esc(f.capacity ?? 1)}"></label>
    ${f.id ? '' : `<label>${t('repeatN')}<input id="sl-r" type="number" inputmode="numeric" min="1" max="30" dir="ltr" value="1"></label>`}</div>
    ${f.id ? `<label class="chk"><input id="sl-o" type="checkbox" ${f.open === false ? '' : 'checked'}>${t('open')}</label>` : ''}
    <div class="msg" id="sl-msg" role="alert"></div>
    <div class="row" style="margin-top:12px"><button class="btn" type="submit" style="flex:1">${t('save')}</button>${f.id ? `<button class="btn sec" type="button" id="sl-x">${t('cancel')}</button>` : ''}</div></form>`;
}

function render() {
  if (!ME) return;
  const head = `<div class="card"><div class="row between"><div><div class="b" style="font-size:18px">${esc(L === 'ar' ? (ME.name_ar || ME.name) : ME.name)}</div><div class="xs muted">${esc(L === 'ar' ? (ME.service_ar || ME.service_en) : ME.service_en)}</div></div><div style="text-align:end"><div class="b"><span aria-hidden="true">★ </span>${ME.rating ?? '—'} <span class="xs muted">(${num(ME.reviews_count || 0)})</span></div><div class="xs ${ME.active ? '' : 'muted'}">${ME.active ? t('listed') : t('hidden')}${ME.verified ? ' · ' + t('verified') : ''}</div></div></div></div>
  <nav class="sect" aria-label="${esc(t('ttl'))}">${[['req', 's_req'], ['svc', 's_svc'], ['slot', 's_slot']].map(([k, l]) => `<button type="button" data-sect="${k}" aria-pressed="${sect === k}">${t(l)}</button>`).join('')}</nav>`;
  root.innerHTML = head + (sect === 'svc' ? servicesView() : sect === 'slot' ? slotsView() : requestsView());
}

async function saveService(e) {
  e.preventDefault();
  const v = id => document.getElementById(id).value, msg = document.getElementById('sv-msg');
  const en = v('sv-en').trim(), ar = v('sv-ar').trim(), mins = Number(v('sv-min')), price = Number(v('sv-egp'));
  const local = en.length < 2 || en.length > 120 || ar.length > 120 ? 'bad_title' : !Number.isInteger(mins) || mins < 15 || mins > 1440 ? 'bad_duration' : !Number.isInteger(price) || price < 1 || price > 1000000 ? 'bad_price' : null;
  if (local) { msg.textContent = t(errKey(local, 'svc')); return; }
  const btn = e.submitter || document.querySelector('#svcf [type=submit]'); btn.disabled = true;
  const { data, error } = await sb.rpc('provider_save_service', { p_id: editSvc && editSvc.id || null, p_title_en: en, p_title_ar: ar || null, p_duration_min: mins, p_price_egp: price, p_active: document.getElementById('sv-on').checked, p_sort: editSvc ? (editSvc.sort || 0) : SV.length });
  btn.disabled = false;
  if (error || !String(data || '').startsWith('ok')) { msg.textContent = t(errKey(error ? '' : data, 'svc')); return; }
  editSvc = null; toast(t('done')); await loadServices(); render();
}

async function saveSlot(e) {
  e.preventDefault();
  const v = id => (document.getElementById(id) || {}).value, msg = document.getElementById('sl-msg');
  const cap = Number(v('sl-c'));
  if (!Number.isInteger(cap) || cap < 1 || cap > 50) { msg.textContent = t('e_bad_capacity'); return; }
  const btn = e.submitter || document.querySelector('#slotf [type=submit]'); btn.disabled = true;
  if (editSlot) {
    const taken = takenBySlot(BK)[editSlot.id] || 0;
    const r = taken ? { starts_at: editSlot.starts_at, ends_at: editSlot.ends_at } : slotRange(v('sl-d'), v('sl-f'), v('sl-t'));
    if (!r) { btn.disabled = false; msg.textContent = t('e_bad_time'); return; }
    const { data, error } = await sb.rpc('provider_save_slot', { p_id: editSlot.id, p_starts_at: r.starts_at, p_ends_at: r.ends_at, p_capacity: cap, p_open: document.getElementById('sl-o').checked });
    btn.disabled = false;
    if (error || !String(data || '').startsWith('ok')) { msg.textContent = t(errKey(error ? '' : data, 'slot')); return; }
    editSlot = null; toast(t('done'));
  } else {
    const days = Math.min(30, Math.max(1, Math.floor(Number(v('sl-r')) || 1)));
    let ok = 0; const fails = [];
    for (let i = 0; i < days; i++) {
      const r = slotRange(addDays(v('sl-d'), i), v('sl-f'), v('sl-t'));
      if (!r) { fails.push('bad_time'); continue; }
      const { data, error } = await sb.rpc('provider_save_slot', { p_id: null, p_starts_at: r.starts_at, p_ends_at: r.ends_at, p_capacity: cap, p_open: true });
      if (!error && String(data || '').startsWith('ok')) ok++; else fails.push(error ? '' : data);
    }
    btn.disabled = false;
    if (!ok) { msg.textContent = t(errKey(fails[0], 'slot')); return; }
    toast(t('addedN', { n: num(ok) }) + (fails.length ? ' · ' + t('skippedN', { n: num(fails.length) }) + ' — ' + t(errKey(fails[0], 'slot')) : ''));
  }
  await loadSlots(); render();
}

root.addEventListener('submit', e => { if (e.target.id === 'svcf') saveService(e); else if (e.target.id === 'slotf') saveSlot(e); });
root.addEventListener('click', async e => {
  const sc = e.target.closest('[data-sect]'); if (sc) { sect = sc.dataset.sect; editSvc = editSlot = null; render(); return; }
  const tb = e.target.closest('[data-tab]'); if (tb) { tab = tb.dataset.tab; render(); return; }
  const es = e.target.closest('[data-esvc]'); if (es) { editSvc = SV.find(s => s.id === es.dataset.esvc) || null; render(); document.getElementById('sv-en').focus(); return; }
  if (e.target.id === 'sv-x') { editSvc = null; render(); return; }
  if (e.target.id === 'sl-x') { editSlot = null; render(); return; }
  const el = e.target.closest('[data-eslot]'); if (el) { editSlot = SL.find(s => s.id === el.dataset.eslot) || null; render(); document.getElementById('sl-c').focus(); return; }
  const ts = e.target.closest('[data-tslot]');
  if (ts) {
    const s = SL.find(x => x.id === ts.dataset.tslot); if (!s) return; ts.disabled = true;
    const { data, error } = await sb.rpc('provider_save_slot', { p_id: s.id, p_starts_at: s.starts_at, p_ends_at: s.ends_at, p_capacity: s.capacity, p_open: !s.open });
    toast(!error && String(data || '').startsWith('ok') ? t('done') : t(errKey(error ? '' : data, 'slot')));
    await loadSlots(); render(); return;
  }
  const ds = e.target.closest('[data-dslot]');
  if (ds) {
    ds.disabled = true;
    const { data, error } = await sb.rpc('provider_delete_slot', { p_id: ds.dataset.dslot });
    toast(!error && data === 'ok' ? t('done') : t(errKey(error ? '' : data, 'slot')));
    await loadSlots(); render(); return;
  }
  if (e.target.id === 'aon' || e.target.id === 'aoff') {
    const topic = e.target.id === 'aon' ? 'yalla-p-' + [...crypto.getRandomValues(new Uint8Array(10))].map(x => x.toString(16).padStart(2, '0')).join('') : null;
    const { data, error } = await sb.rpc('provider_set_topic', { p_topic: topic });
    if (error || data !== 'ok') return toast((error && error.message) || data);
    ME.ntfy_topic = topic; render(); return;
  }
  const a = e.target.closest('[data-a]'); if (!a) return;
  const id = a.dataset.id, st = a.dataset.a;
  const note = (document.getElementById('n-' + id) || {}).value || null;
  const code = (document.getElementById('c-' + id) || {}).value || null;
  if (st === 'started' && !/^\d{6}$/.test(code || '')) { toast(t('codeAsk')); return; }
  a.disabled = true;
  const { data, error } = await sb.rpc('provider_set_status', { p_booking: id, p_status: st, p_code: code, p_note: note });
  if (error) { toast(error.message); a.disabled = false; return; }
  toast(data === 'ok' ? t('done') : data === 'wrong_code' ? t('wrongCode') : data === 'locked' ? t('locked') : (data === 'expired' || data === 'no_code') ? t('expired') : t('notAllowed'));
  await loadBookings(); render();
});
setLang();
if (!sb) root.innerHTML = '<div class="empty">Cloud is not set up.</div>'; else start();
