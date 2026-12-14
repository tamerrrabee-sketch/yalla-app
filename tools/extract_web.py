"""Phase 3 step 2 (D-001): extract the single-file app (index.html, produced by the legacy string-patch
build tools/build_index.py + enhance_v*.py) into the Vite + TypeScript source tree in web/.

  python3 tools/extract_web.py          # (re)writes web/index.html, web/src/styles/app.css, web/src/legacy/app.js
  python3 tools/extract_web.py --check  # exits 1 if web/ no longer matches index.html

The extraction is mechanical: the inline <style> becomes app.css (imported by src/main.ts), the inline app
<script> becomes src/legacy/app.js (imported by src/main.ts), and the page shell keeps every other tag
unchanged. Later Phase 3 steps split app.js into typed modules; once web/ is the source of truth this
script and the legacy build are retired.
"""
import pathlib, re, sys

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
    header = ('/* Extracted from index.html by tools/extract_web.py (Phase 3, D-001). '
              'Legacy app code, unchanged; split into modules in later steps. */\n')
    return {
        WEB / 'index.html': shell,
        WEB / 'src' / 'styles' / 'app.css': css,
        WEB / 'src' / 'legacy' / 'app.js': header + js,
    }

def main():
    files = extract()
    if '--check' in sys.argv:
        bad = [str(p.relative_to(ROOT)) for p, c in files.items() if not p.exists() or p.read_text(encoding='utf-8') != c]
        if bad:
            print('web/ is out of date with index.html:', ', '.join(bad)); return 1
        print('web/ matches index.html'); return 0
    for p, c in files.items():
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(c, encoding='utf-8')
        print('wrote', p.relative_to(ROOT), len(c), 'chars')
    return 0

if __name__ == '__main__':
    sys.exit(main())
