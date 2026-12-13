# Iterations 36-38: holiday calendar tiles, flash-card phrase practice, emergency cards.
def rep1(old, new):
    assert s.count(old) == 1, 'expected exactly one: ' + old[:80]
    rep(old, new)
rep1("""${h?`<div class="stack">${h.map(x=>`<div class="card row between small"><span>${esc(S.lang==='ar'?x.localName:x.name)}</span><b>${dshort(new Date(x.date+'T12:00'))}</b></div>`).join('')}</div>`""",
     """${h?`<div class="hols">${(()=>{const td=new Date().toISOString().slice(0,10),nx=(h.find(x=>x.date>=td)||{}).date;return h.map(x=>{const d=new Date(x.date+'T12:00');return `<div class="holc${x.date<td?' past':''}${x.date===nx?' next':''}"><div class="hold"><b>${d.getDate()}</b><span>${d.toLocaleDateString(LOCALE[S.lang]||'en-GB',{month:'short'})}</span></div><div style="flex:1;min-width:0"><div class="b small">${esc(S.lang==='ar'?x.localName:x.name)}</div><div class="xs muted">${d.toLocaleDateString(LOCALE[S.lang]||'en-GB',{weekday:'long'})}</div></div>${x.date===nx?'<span class="holn">●</span>':''}</div>`}).join('')})()}</div>`""")
CSS28 = r"""
/* ---------- iterations 36-38 ---------- */
.hols{display:grid;grid-template-columns:repeat(auto-fill,minmax(260px,1fr));gap:10px}
.holc{display:flex;align-items:center;gap:12px;padding:10px 12px;border-radius:18px;background:#fff;border:1px solid rgba(230,223,210,.8);box-shadow:var(--sh1)}
.hold{width:54px;height:58px;border-radius:14px;overflow:hidden;display:flex;flex-direction:column;align-items:center;justify-content:center;background:var(--grad);color:#fff;flex:none;line-height:1}
.hold b{font-size:22px;font-family:'Space Grotesk',sans-serif}.hold span{font-size:11px;text-transform:uppercase;margin-top:3px;opacity:.9}
.holc.past{background:transparent;box-shadow:none}.holc.past .hold{background:#E5E1D8;color:#4B5560}.holc.past .b{color:var(--muted)}
.holc.next{border:2px solid #C98A2E;box-shadow:0 8px 20px rgba(201,138,46,.25)}.holc.next .hold{background:var(--gold-g);color:#1E1406}
.holn{color:#C98A2E;animation:nowp 1.8s infinite;font-size:14px}
body[data-view=quiz] main>.card{min-height:240px;display:flex;flex-direction:column;align-items:center;justify-content:center;gap:6px;border:none;color:#fff;background:linear-gradient(135deg,#7C3AED,#0A7F8A);box-shadow:var(--sh2);border-radius:28px;animation:qz .45s cubic-bezier(.2,1.2,.4,1)}
body[data-view=quiz] main>.card .muted{color:rgba(255,255,255,.85)}
body[data-view=quiz] main>.card .btn.sec{background:rgba(255,255,255,.18);color:#fff;border-color:rgba(255,255,255,.4)}
@keyframes qz{from{transform:rotateY(-25deg) scale(.96);opacity:.4}to{transform:none;opacity:1}}
body[data-view=excards] .list-item,body[data-view=excards] main>button,body[data-view=excards] .card{border-inline-start:6px solid #DC2626;border-radius:18px}
html.dark .holc{background:#16242D;border-color:var(--line)}html.dark .holc.past{background:transparent}html.dark .holc.past .hold{background:#24343E;color:#C9D4DA}
@media(prefers-reduced-motion:reduce){body[data-view=quiz] main>.card{animation:none}}
"""
_si = s.rindex('</style>')
s = s[:_si] + CSS28 + s[_si:]
