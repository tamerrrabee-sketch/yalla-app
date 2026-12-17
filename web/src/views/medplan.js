/* Phase 11: medical visit planner (screen "medplan").
   For visitors coming to Egypt for treatment. They enter their appointments; Yalla arranges the other days around them:
   rest after a procedure, only short step-free visits on good days, leaving early for appointments (Cairo traffic),
   plus a documents checklist, hospital phrases and links to the medical desk and the team chat.
   Yalla gives no medical advice: the screen says to follow the doctor's advice on rest, and the plan only arranges days.
   Everything stays on this phone (S.medplan). Appointments can be saved to the phone's calendar (.ics, Cairo time). */
import { L, PLACES, S, T3, V, cairoToUtc, dlFile, esc, ic, render, save, t, toast, topbar, view } from '../legacy/app.js';

const MAXA = 8, MAXDAYS = 30, LEAVE_BEFORE = 90;
const GENTLE = ['gem', 'felucca', 'coptic', 'tahrir', 'luxortemple', 'khan'];
const DOCS = ['md8d1', 'md8d2', 'md8d3', 'md8d4', 'md8d5', 'md8d6', 'md8d7', 'md8d8'];
const PHR = ['md8p1', 'md8p2', 'md8p3', 'md8p4', 'md8p5', 'md8p6', 'md8p7', 'md8p8'];
const ymdOk = s => /^\d{4}-\d\d-\d\d$/.test(s || '') && !isNaN(Date.parse(s + 'T00:00:00Z'));
const hmOk = s => /^([01]\d|2[0-3]):[0-5]\d$/.test(s || '');
const addD = (ymd, n) => new Date(Date.parse(ymd + 'T00:00:00Z') + n * 86400000).toISOString().slice(0, 10);
const diffD = (a, b) => Math.round((Date.parse(b + 'T00:00:00Z') - Date.parse(a + 'T00:00:00Z')) / 86400000);
const minus = (hm, m) => { const x = (+hm.slice(0, 2) * 60 + +hm.slice(3) - m + 1440) % 1440; return String(Math.floor(x / 60)).padStart(2, '0') + ':' + String(x % 60).padStart(2, '0'); };

function st() {
  const m = S.medplan && typeof S.medplan === 'object' ? S.medplan : (S.medplan = {});
  if (!Array.isArray(m.appts)) m.appts = [];
  if (!['light', 'rest'].includes(m.mode)) m.mode = 'light';
  if (!m.docs || typeof m.docs !== 'object') m.docs = {};
  return m;
}

/* The plan: one entry per day with items. Pure, for tests.
   opts: { arrive?, days?, appts:[{date,time,what}], mode:'light'|'rest', gentle:[place keys] } */
/** @param {{ arrive?: string, days?: number, appts: Array<{date?: string, time?: string, what?: string}>, mode: string, gentle: string[] }} o */
export function medPlan({ arrive, days, appts, mode, gentle }) {
  const A = (appts || []).filter(a => ymdOk(a.date) && hmOk(a.time)).sort((a, b) => (a.date + a.time).localeCompare(b.date + b.time));
  if (!A.length) return [];
  const first = A[0].date, last = A[A.length - 1].date;
  let start = ymdOk(arrive) ? arrive : addD(first, -1);
  if (diffD(start, first) < 0) start = first;
  const tail = mode === 'rest' ? 3 : 1;
  let end = ymdOk(arrive) && days > 0 ? addD(arrive, days - 1) : addD(last, tail);
  if (diffD(last, end) < 0) end = last;
  const n = Math.min(diffD(start, end) + 1, MAXDAYS);
  const apptDays = new Set(A.map(a => a.date)), restDays = new Set();
  if (mode === 'rest') for (const d of apptDays) { restDays.add(addD(d, 1)); restDays.add(addD(d, 2)); }
  const G = (gentle || []).slice(); let gi = 0;
  const out = [];
  for (let i = 0; i < n; i++) {
    const d = addD(start, i), items = [];
    if (i === 0 && !apptDays.has(d)) items.push({ k: 'arrive' });
    if (apptDays.has(d)) {
      for (const a of A.filter(x => x.date === d)) items.push({ k: 'appt', time: a.time, leave: minus(a.time, LEAVE_BEFORE), what: a.what || '' });
      items.push({ k: 'afterAppt' });
    } else if (restDays.has(d)) items.push({ k: 'rest' });
    else if (i > 0 && i === n - 1 && ymdOk(arrive) && days > 0) items.push({ k: 'leave' });
    else if (i > 0) { const g = G.length ? G[gi++ % G.length] : null; items.push(g ? { k: 'gentle', place: g } : { k: 'free' }); }
    if (i === n - 1 && !items.some(x => x.k === 'leave') && ymdOk(arrive) && days > 0) items.push({ k: 'leave' });
    out.push({ date: d, items });
  }
  return out;
}

/** @param {Array<{date?: string, time?: string, what?: string}>} appts @param {(ymd: string, hm: string) => Date} toUtc @returns {string | null} */
export function medIcs(appts, toUtc) {
  const f = x => x.toISOString().replace(/[-:]/g, '').replace(/\.\d{3}/, ''), e9 = x => String(x || '').replace(/[\\,;]/g, ' ').replace(/\n/g, ' ');
  const L9 = ['BEGIN:VCALENDAR', 'VERSION:2.0', 'PRODID:-//Yalla//Medical visit//EN', 'CALSCALE:GREGORIAN'];
  let n = 0;
  for (const a of appts || []) {
    if (!ymdOk(a.date) || !hmOk(a.time)) continue;
    const s = toUtc(a.date, a.time), en = new Date(s.getTime() + 60 * 60000); n++;
    L9.push('BEGIN:VEVENT', 'UID:med-' + a.date + '-' + a.time.replace(':', '') + '-' + n + '@yalla', 'DTSTAMP:' + f(new Date()), 'DTSTART:' + f(s), 'DTEND:' + f(en),
      'SUMMARY:' + e9(a.what || 'Medical appointment'), 'BEGIN:VALARM', 'TRIGGER:-PT' + (LEAVE_BEFORE + 30) + 'M', 'ACTION:DISPLAY', 'DESCRIPTION:' + e9(a.what || 'Medical appointment'), 'END:VALARM', 'END:VEVENT');
  }
  L9.push('END:VCALENDAR');
  return n ? L9.join('\r\n') : null;
}

const dayName = ymd => { try { return new Date(ymd + 'T12:00:00Z').toLocaleDateString(S.lang === 'ar' ? 'ar-EG' : undefined, { weekday: 'short', day: 'numeric', month: 'short', timeZone: 'UTC' }); } catch (_) { return ymd; } };
function item(x) {
  if (x.k === 'appt') return `<li class="md8i md8appt">${ic('cal', 'currentColor', 16)}<span><b class="ltr">${x.time}</b> ${esc(x.what || t('md8Appt'))}<br><span class="xs">${t('md8Leave', { t: x.leave })}</span></span></li>`;
  if (x.k === 'gentle' && PLACES[x.place]) return `<li class="md8i">${ic('sun', 'currentColor', 16)}<span>${t('md8Gentle')} <button class="linkbtn" data-act="place" data-id="${x.place}">${esc(L(PLACES[x.place]))}</button>${PLACES[x.place].access ? ` <span class="tag">${t('accessible')}</span>` : ''}<br><span class="xs muted">${t('md8GentleD')}</span></span></li>`;
  const key = { arrive: 'md8Arrive', afterAppt: 'md8After', rest: 'md8Rest', leave: 'md8LeaveDay', free: 'md8Free' }[x.k];
  return key ? `<li class="md8i">${ic(x.k === 'rest' || x.k === 'afterAppt' ? 'moon' : x.k === 'leave' ? 'plane' : 'bed', 'currentColor', 16)}<span>${t(key)}</span></li>` : '';
}

export function install_medplan_1() {
  V.medplan = () => {
    const m = st(), p = view.p;
    const city = Object.keys(PLACES).filter(k => GENTLE.includes(k));
    const plan = medPlan({ arrive: S.profile && S.profile.arrive, days: S.profile && +S.profile.days, appts: m.appts, mode: m.mode, gentle: city });
    const rows = m.appts.map((a, i) => `<fieldset class="md8a"><legend class="sr8">${t('md8Appt')} ${i + 1}</legend>
      <label class="xs">${t('md8Date')}<input type="date" data-md="date" data-i="${i}" value="${esc(a.date || '')}"></label>
      <label class="xs">${t('md8Time')}<input type="time" data-md="time" data-i="${i}" value="${esc(a.time || '')}"></label>
      <label class="xs md8w">${t('md8What')}<input type="text" maxlength="60" data-md="what" data-i="${i}" value="${esc(a.what || '')}" placeholder="${t('md8WhatPh')}" dir="auto"></label>
      <button class="linkbtn xs" data-act="mdDel" data-i="${i}" aria-label="${t('remove')} ${i + 1}">${t('remove')}</button></fieldset>`).join('');
    const done = DOCS.filter(k => m.docs[k]).length;
    return topbar(t('md8T')) + `<main class="stack md8">
     <p class="note8" role="note">${ic('shield', 'currentColor', 20)}<span>${t('md8Note')}</span></p>
     <section class="card stack" style="gap:10px" aria-labelledby="md8-a"><h2 class="b" id="md8-a" style="font-size:inherit;margin:0">${t('md8Appts')}</h2>
      ${rows || `<div class="small muted">${t('md8NoAppts')}</div>`}
      ${m.appts.length < MAXA ? `<button class="btn sec" data-act="mdAdd">${ic('plus', 'currentColor', 18)} ${t('md8Add')}</button>` : ''}
      <fieldset class="md8mode"><legend class="small b">${t('md8Kind')}</legend>
       <label class="pill${m.mode === 'light' ? ' on' : ''}"><input type="radio" name="md8m" value="light"${m.mode === 'light' ? ' checked' : ''}> ${t('md8Light')}</label>
       <label class="pill${m.mode === 'rest' ? ' on' : ''}"><input type="radio" name="md8m" value="rest"${m.mode === 'rest' ? ' checked' : ''}> ${t('md8RestMode')}</label></fieldset>
      ${S.profile && S.profile.arrive ? `<div class="xs muted">${t('md8Dates', { a: dayName(S.profile.arrive), n: S.profile.days || '–' })}</div>` : `<div class="xs muted">${t('md8NoDates')} <button class="linkbtn" data-act="go" data-v="ob1">${t('rem9SetDate')}</button></div>`}
      <div class="small" role="status" aria-live="polite">${esc(p.mdMsg || '')}</div></section>
     ${plan.length ? `<section class="stack" style="gap:8px" aria-labelledby="md8-p"><h2 class="b" id="md8-p" style="font-size:inherit;margin:0">${t('md8Plan')}</h2>
      ${plan.map(d => `<div class="card md8d"><div class="small b">${esc(dayName(d.date))}</div><ul class="md8l">${d.items.map(item).join('')}</ul></div>`).join('')}
      <button class="btn sec" data-act="mdIcs">${ic('cal', 'currentColor', 18)} ${t('md8Ics')}</button></section>` : ''}
     <section class="card stack" style="gap:8px" aria-labelledby="md8-d"><h2 class="b" id="md8-d" style="font-size:inherit;margin:0">${t('md8Docs')} <span class="xs muted">${done} / ${DOCS.length}</span></h2>
      ${DOCS.map(k => `<label class="row md8c"><input type="checkbox" data-md="doc" data-k="${k}"${m.docs[k] ? ' checked' : ''}><span class="small">${t(k)}</span></label>`).join('')}</section>
     <section class="card stack" style="gap:8px" aria-labelledby="md8-h"><h2 class="b" id="md8-h" style="font-size:inherit;margin:0">${t('md8Phr')}</h2>
      <div class="xs muted">${t('md8PhrD')}</div>
      ${PHR.map(k => `<div class="md8ph">${S.lang === 'ar' ? '' : `<div class="small">${t(k)}</div>`}<div class="b" dir="rtl" lang="ar">${esc(T3.ar[k] || '')}</div></div>`).join('')}</section>
     <section class="stack" style="gap:8px">
      <button class="ask8bar" data-act="go" data-v="care">${ic('heart', 'currentColor', 20)}<span><b>${t('md8Desk')}</b><span>${t('md8DeskD')}</span></span></button>
      <button class="ask8bar" data-act="go" data-v="team" data-id="medical">${ic('users', 'currentColor', 20)}<span><b>${t('tc8T')}</b><span>${t('md8ChatD')}</span></span></button>
      <a class="ask8bar" href="tel:123">${ic('phone', 'currentColor', 20)}<span><b>${t('md8Amb')}</b><span>${t('md8AmbD')}</span></span></a></section></main>`;
  };
  const upd = el => {
    const m = st(), i = +el.dataset.i, f = el.dataset.md;
    if (f === 'doc') { m.docs[el.dataset.k] = el.checked; save(); render(); return; }
    if (!m.appts[i]) return;
    m.appts[i][f] = f === 'what' ? el.value.slice(0, 60) : el.value; save();
  };
  document.addEventListener('change', e => {
    const el = e.target; if (!el || view.name !== 'medplan') return;
    if (el.name === 'md8m') { st().mode = el.value; save(); render(); return; }
    if (el.dataset && el.dataset.md) { upd(el); if (el.dataset.md !== 'what') render(); }
  });
  document.addEventListener('input', e => { const el = e.target; if (el && view.name === 'medplan' && el.dataset && el.dataset.md === 'what') upd(el); });
  document.addEventListener('click', e => {
    const el = e.target.closest && e.target.closest('[data-act^="md"]'); if (!el || view.name !== 'medplan') return;
    const m = st(), a = el.dataset.act;
    if (a === 'mdAdd' && m.appts.length < MAXA) { const last = m.appts[m.appts.length - 1]; m.appts.push({ date: last ? last.date : (S.profile && S.profile.arrive) || '', time: '10:00', what: '' }); save(); render(); }
    else if (a === 'mdDel') { m.appts.splice(+el.dataset.i, 1); save(); render(); }
    else if (a === 'mdIcs') { const ics = medIcs(m.appts, cairoToUtc); if (!ics) { view.p.mdMsg = t('md8NeedTime'); render(); return; } dlFile('yalla-appointments.ics', 'text/calendar', ics); toast(t('rem9IcsDone')); }
  });
}
