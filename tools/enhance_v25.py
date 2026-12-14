# Phase 3 (before merge): WCAG 2.5.3 "label in name" (axe label-content-name-mismatch).
# A button's accessible name must contain its visible text, so speech-input users can say what they see.
def rep1_25(old, new):
    assert s.count(old) == 1, 'expected exactly one: ' + old[:80]
    rep(old, new)
# language button shows "EN"/"ع…": name becomes "Language: EN"
rep1_25("""aria-label="${t('language')}">${ic('globe','currentColor',16)} ${LSHORT[S.lang]||'EN'}""",
        """aria-label="${t('language')}: ${LSHORT[S.lang]||'EN'}">${ic('globe','currentColor',16)} ${LSHORT[S.lang]||'EN'}""")
# SOS button shows "SOS": name starts with it in every language ("SOS, Hold for SOS" / "SOS، اضغط مطولًا للطوارئ")
rep1_25("""id="sos" aria-label="${t('sosHold')}">""",
        """id="sos" aria-label="SOS${S.lang==='ar'?'،':','} ${t('sosHold')}">""")
# trip suggestion cards show place + area: drop the narrower aria-label so the name is the visible text
rep1_25("""class="sgi" data-act="place" data-id="${k}" aria-label="${esc(L(p))}">""",
        """class="sgi" data-act="place" data-id="${k}">""")
# The SOS halo inherited the 76x76 size of the unrelated progress-ring class (.ring), so it sat off-centre on the
# round phone button and showed as a stray circle behind the wide SOS button in the desktop sidebar.
_si = s.rindex('</style>')
s = s[:_si] + """
.sos-fab .ring{width:auto;height:auto;border-radius:inherit;pointer-events:none}
""" + s[_si:]
