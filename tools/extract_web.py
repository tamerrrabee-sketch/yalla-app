# FROZEN (D-015, Phase 4): web/ is the source of the app now. Do not add patches here; edit web/src instead.
"""Phase 3 step 2 (D-001): extract the single-file app (index.html, produced by the legacy string-patch
build tools/build_index.py + enhance_v*.py) into the Vite + TypeScript source tree in web/.

  python3 tools/extract_web.py          # (re)writes web/index.html, web/src/styles/app.css, web/src/legacy/app.js
  python3 tools/extract_web.py --check  # exits 1 if web/ no longer matches index.html

The extraction is mechanical: the inline <style> becomes app.css (imported by src/main.ts), the inline app
<script> becomes src/legacy/app.js (imported by src/main.ts), and the page shell keeps every other tag
unchanged. Step 4 then moves the large pure data literals (translation tables, places, photo credits, ...)
out of app.js into JSON modules in web/src/data/ with tools/split_web_data.mjs (needs `npm ci` in web/ for
acorn). Step 5 removes the IIFE wrapper and moves each screen (`V.<name> = ...` statement) into its own ES
module in web/src/views/ with tools/split_web_views.mjs (eslint-scope finds the bindings each screen reads; they
are exported from app.js). Step 7 splits the inline <style> into web/src/styles/tokens.css (every custom property,
hoisted in order) and ordered layers base/iterations/calm/lang-sheet.css with tools/split_web_css.mjs (postcss).
Later Phase 3 steps split app.js further; once web/ is the source of truth this script and the legacy
build are retired.
"""
import json, pathlib, re, subprocess, sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
WEB = ROOT / 'web'

def extract():
    s = (ROOT / 'index.html').read_text(encoding='utf-8')
    styles = re.findall(r'<style>\n(.*?)</style>\n', s, re.S)
    assert len(styles) == 1, 'expected exactly one inline <style>'
    css = styles[0]
    scripts = re.findall(r'<script>\n(.*?)</script>\n', s, re.S)
    assert len(scripts) == 1, 'expected exactly one inline app <script>'
    js = scripts[0]
    shell = s.replace('<style>\n' + css + '</style>\n', '', 1)
    shell = shell.replace('<script>\n' + js + '</script>\n', '<script type="module" src="/src/main.ts"></script>\n', 1)
    # cloud.js stays a plain file next to the page (behaviour unchanged); Vite must not bundle it.
    assert '<script type="module" src="js/cloud.js"></script>' in shell
    shell = shell.replace('<script type="module" src="js/cloud.js"></script>',
                          '<script type="module" src="js/cloud.js" vite-ignore></script>', 1)
    assert '<script src="config.js"></script>' in shell
    shell = shell.replace('<script src="config.js"></script>', '<script src="config.js" vite-ignore></script>', 1)
    # Step 10 (C16): no inline script in the Vite page, so the CSP drops script-src 'unsafe-inline'. The only inline
    # script left in the shell was the async web-font switch (onload="this.media='all'"); src/fonts.ts does it now.
    font_onload = ' media="print" onload="this.media=\'all\'">'
    assert shell.count(font_onload) == 1, 'expected one async font link'
    shell = shell.replace(font_onload, ' media="print" data-async-font>', 1)
    csp_script = "script-src 'self' 'unsafe-inline' "
    assert shell.count(csp_script) == 1, 'expected script-src with unsafe-inline in the CSP'
    shell = shell.replace(csp_script, "script-src 'self' ", 1)
    assert 'onload=' not in shell and 'onerror=' not in shell and 'onclick=' not in shell
    assert len(re.findall(r'<script(?![^>]*\bsrc=)[^>]*>', shell)) == 0, 'inline <script> left in the Vite page'
    header = ('/* Extracted from index.html by tools/extract_web.py (Phase 3, D-001). '
              'Legacy app code, unchanged except: data literals in src/data/, screens in src/views/. */\n')
    out = subprocess.run(['node', str(ROOT / 'tools' / 'split_web_data.mjs')], input=header + js,
                         capture_output=True, text=True, encoding='utf-8', check=True)
    split = json.loads(out.stdout)
    # Step 5: one ES module per screen (views) in web/src/views/.
    out = subprocess.run(['node', str(ROOT / 'tools' / 'split_web_views.mjs')], input=split['js'],
                         capture_output=True, text=True, encoding='utf-8', check=True)
    vsplit = json.loads(out.stdout)
    split['js'] = vsplit['js']
    # Step 7: design tokens + ordered CSS layers in web/src/styles/ (imported in this order by src/main.ts).
    out = subprocess.run(['node', str(ROOT / 'tools' / 'split_web_css.mjs')], input=css,
                         capture_output=True, text=True, encoding='utf-8', check=True)
    csplit = json.loads(out.stdout)
    assert csplit['order'] == CSS_ORDER, csplit['order']
    files = {
        WEB / 'index.html': shell,
        WEB / 'src' / 'legacy' / 'app.js': split['js'],
    }
    for name, text in csplit['files'].items():
        files[WEB / 'src' / 'styles' / name] = text
    for name, text in split['files'].items():
        files[WEB / 'src' / 'data' / (name + '.json')] = text + '\n'
    for name, text in vsplit['views'].items():
        files[WEB / 'src' / 'views' / (name + '.js')] = text
    return files

GENERATED = [('data', '*.json'), ('views', '*.js'), ('styles', '*.css')]
CSS_ORDER = ['tokens.css', 'base.css', 'iterations.css', 'calm.css', 'lang-sheet.css']

def main():
    files = extract()
    if '--check' in sys.argv:
        bad = [str(p.relative_to(ROOT)) for p, c in files.items() if not p.exists() or p.read_text(encoding='utf-8') != c]
        for d, pat in GENERATED:
            d = WEB / 'src' / d
            bad += [str(p.relative_to(ROOT)) for p in d.glob(pat) if p not in files] if d.exists() else []
        if bad:
            print('web/ is out of date with index.html:', ', '.join(bad)); return 1
        print('web/ matches index.html'); return 0
    for d, pat in GENERATED:
        d = WEB / 'src' / d
        if d.exists():
            for p in d.glob(pat):
                if p not in files: p.unlink()
    for p, c in files.items():
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(c, encoding='utf-8')
        print('wrote', p.relative_to(ROOT), len(c), 'chars')
    return 0

if __name__ == '__main__':
    sys.exit(main())
