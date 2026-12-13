# Iterations 28-30: choose the day when adding a place, day tabs with dates, celebration on stamps and loaded plans.
def rep1(old, new):
    assert s.count(old) == 1, 'expected exactly one: ' + old[:80]
    rep(old, new)
rep1('data-act="addToTrip" data-id="${k}"', 'data-act="xAddDay" data-id="${k}"')
rep1("""<button class="pill ${i===d?'on':''}" data-act="day" data-d="${i}">${t('day',{n:i+1})}</button>""",
     """<button class="pill dayp ${i===d?'on':''}" data-act="day" data-d="${i}">${t('day',{n:i+1})}${tripDate(i)?`<small class="ltr">${new Date(tripDate(i)+'T12:00').toLocaleDateString(LOCALE[S.lang]||'en-GB',{weekday:'short',day:'numeric'})}</small>`:''}</button>""")
MOD22 = r"""
// ---------------- iterations 28-30 ----------------
function confetti(n=60){if(matchMedia('(prefers-reduced-motion: reduce)').matches||document.documentElement.classList.contains('y-rm'))return;const c=document.createElement('div');c.className='confetti';c.setAttribute('aria-hidden','true');const cols=['#E9B65C','#0A7F8A','#F43F5E','#7C3AED','#22C55E','#3B82F6'];
 for(let i=0;i<n;i++){const p=document.createElement('i');p.style.left=Math.random()*100+'%';p.style.background=cols[i%cols.length];p.style.animationDelay=(Math.random()*.25)+'s';p.style.setProperty('--dx',(Math.random()*160-80)+'px');p.style.setProperty('--r',(Math.random()*720-360)+'deg');c.appendChild(p)}document.body.appendChild(c);setTimeout(()=>c.remove(),1800)}
function addToDay(id,di){const day=S.itin[di]||(S.itin[di]=[]);if(day.find(x=>x.id===id)){toast(t('added',{n:di+1}));return}const last=day.map(x=>x.time).sort().pop();let m=last?(+last.slice(0,2)*60+ +last.slice(3,5)+150):540;m=Math.min(m,21*60);day.push({id,time:String(Math.floor(m/60)).padStart(2,'0')+':'+String(m%60).padStart(2,'0')});day.sort((a,b)=>a.time.localeCompare(b.time));save();toast('✓ '+t('added',{n:di+1}));confetti(30)}
function dayPicker(id){document.querySelectorAll('.overlay.dpk').forEach(x=>x.remove());const o=document.createElement('div');o.className='overlay dpk';o.innerHTML=`<div class="sheet stack" role="dialog" aria-label="${t('pickDay')}"><div class="b" style="font-size:17px">${t('pickDay')}</div>${S.itin.map((d,i)=>{const ids=d.filter(x=>PLACES[x.id]),dt=tripDate(i);return `<button class="dpo" data-act="xAddTo" data-id="${id}" data-d="${i}"><span class="dpn">${i+1}</span><span style="flex:1;min-width:0"><b>${t('day',{n:i+1})}${dt?` · <span class="ltr">${new Date(dt+'T12:00').toLocaleDateString(LOCALE[S.lang]||'en-GB',{weekday:'short',day:'numeric',month:'short'})}</span>`:''}</b><span class="xs muted" style="display:block;white-space:nowrap;overflow:hidden;text-overflow:ellipsis">${ids.length?ids.map(x=>esc(L(PLACES[x.id]))).join(' · '):t('dayFree')}</span></span><span class="dpth">${ids.slice(0,3).map(x=>`<i style="${thumbBg(x.id,PLACES[x.id].color)}"></i>`).join('')}</span></button>`}).join('')}</div>`;o.addEventListener('click',e=>{if(e.target===o)o.remove()});document.body.appendChild(o)}
document.addEventListener('click',e=>{const el=e.target.closest('[data-act]');if(!el)return;const a=el.dataset.act,d=el.dataset;
 if(a==='xAddDay'){if(S.itin.length<=1){addToDay(d.id,0)}else dayPicker(d.id)}
 else if(a==='xAddTo'){addToDay(d.id,+d.d);const o=el.closest('.overlay');if(o)o.remove()}
 else if(a==='xStamp'&&S.visited.includes(d.id))setTimeout(()=>confetti(40),50)
 else if(a==='xSpLoad'||a==='xPlan')setTimeout(()=>{if(view.name==='trip')confetti(70)},80)});
"""
rep("window.addEventListener('offline',()=>toast(t('offline')));\nrender();", MOD22 + "window.addEventListener('offline',()=>toast(t('offline')));\nrender();")
CSS25 = r"""
/* ---------- iterations 28-30 ---------- */
.dpo{display:flex;align-items:center;gap:12px;width:100%;text-align:start;padding:12px;border-radius:18px;border:1px solid var(--line);background:#fff;color:var(--ink)}
.dpo:hover{border-color:var(--teal)}.dpn{width:36px;height:36px;border-radius:12px;display:grid;place-items:center;background:var(--grad);color:#fff;font-weight:800;flex:none}
.dpth{display:flex;flex:none}.dpth i{width:30px;height:30px;border-radius:10px;border:2px solid #fff;margin-inline-start:-10px;background-size:cover!important}
.pill.dayp{height:auto;min-height:36px;padding:6px 14px;display:inline-flex;flex-direction:column;align-items:center;line-height:1.15}.pill.dayp small{font-size:10.5px;font-weight:600;opacity:.8}
.confetti{position:fixed;inset:0;pointer-events:none;z-index:150;overflow:hidden}
.confetti i{position:absolute;top:-12px;width:9px;height:14px;border-radius:2px;animation:cf 1.5s cubic-bezier(.2,.6,.4,1) forwards}
@keyframes cf{0%{transform:translate(0,0) rotate(0);opacity:1}100%{transform:translate(var(--dx),100vh) rotate(var(--r));opacity:.2}}
html.dark .dpo{background:#16242D;border-color:var(--line)}html.dark .dpth i{border-color:#16242D}
"""
_si = s.rindex('</style>')
s = s[:_si] + CSS25 + s[_si:]
CSS26 = r"""
/* ---------- iteration 31: photo banners on tool screens ---------- */
body[data-view=eat] main::before,body[data-view=stay] main::before,body[data-view=move] main::before,body[data-view=price] main::before,body[data-view=packing] main::before,body[data-view=budget] main::before,body[data-view=nearby] main::before,body[data-view=phrases] main::before{content:'';display:block;height:130px;border-radius:24px;margin-bottom:4px;background:linear-gradient(180deg,rgba(4,30,36,0),rgba(4,30,36,.3)),url(photos/khan.webp) center/cover;box-shadow:var(--sh2)}
body[data-view=stay] main::before{background:linear-gradient(180deg,rgba(4,30,36,0),rgba(4,30,36,.3)),url(photos/felucca.webp) center/cover}
body[data-view=move] main::before{background:linear-gradient(180deg,rgba(4,30,36,0),rgba(4,30,36,.3)),url(photos/tahrir.webp) center/cover}
body[data-view=price] main::before{background:linear-gradient(180deg,rgba(4,30,36,0),rgba(4,30,36,.3)),url(photos/azhar.webp) center 70%/cover}
body[data-view=packing] main::before{background:linear-gradient(180deg,rgba(4,30,36,0),rgba(4,30,36,.3)),url(photos/bluehole.webp) center/cover}
body[data-view=budget] main::before{background:linear-gradient(180deg,rgba(4,30,36,0),rgba(4,30,36,.3)),url(photos/gem.webp) center/cover}
body[data-view=nearby] main::before{background:linear-gradient(180deg,rgba(4,30,36,0),rgba(4,30,36,.3)),url(photos/citadel.webp) center/cover}
body[data-view=phrases] main::before{background:linear-gradient(180deg,rgba(4,30,36,0),rgba(4,30,36,.3)),url(photos/coptic.webp) center/cover}
@media(min-width:1024px){body[data-view=eat] main::before,body[data-view=stay] main::before,body[data-view=move] main::before,body[data-view=price] main::before,body[data-view=packing] main::before,body[data-view=budget] main::before,body[data-view=nearby] main::before,body[data-view=phrases] main::before{height:200px}}
/* ---------- iteration 32: food and stay cards ---------- */
body[data-view=eat] .list-item,body[data-view=stay] .list-item{padding:14px;border-radius:22px;gap:14px}
body[data-view=eat] .list-item .thumb,body[data-view=stay] .list-item .thumb{width:64px;height:64px;border-radius:20px;box-shadow:0 8px 18px rgba(0,0,0,.18);background-image:linear-gradient(135deg,rgba(255,255,255,.18),rgba(0,0,0,.18))!important}
body[data-view=eat] .list-item .b,body[data-view=stay] .list-item .b{font-size:16px;font-family:'Space Grotesk','IBM Plex Sans Arabic',sans-serif}
"""
_si = s.rindex('</style>')
s = s[:_si] + CSS26 + s[_si:]
