// Security checks from the Phase 7 OWASP review (docs/SECURITY_REVIEW.md, D-024): pinned third-party code with
// integrity hashes, a CSP on the team and provider pages, and CSV export cells that cannot run as formulas.
import { describe, expect, test } from 'vitest';
import { readFileSync } from 'node:fs';
import { resolve } from 'node:path';
// @ts-ignore plain JS module shared with admin.html
import { csvCell } from '../../js/admin-lib.js';

const REPO = resolve(__dirname, '../..');
const read = (p: string) => readFileSync(resolve(REPO, p), 'utf8');
const LEAFLET_JS = 'sha256-20nQCchB9co0qIjJZRGuk2/Z9VM+kNiyxNV1lvTlZBo=';
const LEAFLET_CSS = 'sha256-p4NxAoJBhIIN+hmNHrzRCf9tD/miZyoHS5obTRR9BMY=';

describe('third-party code is pinned', () => {
  test.each(['js/cloud.js', 'js/admin-app.js', 'js/provider-app.js'])('%s imports an exact supabase-js version', f => {
    const urls = read(f).match(/https:\/\/esm\.sh\/@supabase\/supabase-js@[^'"]*/g) || [];
    expect(urls.length).toBeGreaterThan(0);
    for (const u of urls) expect(u).toMatch(/@\d+\.\d+\.\d+$/);
  });
  test('Leaflet on the team page and in the app carries its integrity hash', () => {
    const admin = read('admin.html');
    expect(admin).toContain(`leaflet.js" integrity="${LEAFLET_JS}" crossorigin=""`);
    expect(admin).toContain(`leaflet.css" integrity="${LEAFLET_CSS}" crossorigin=""`);
    const app = read('web/src/legacy/app.js');
    expect(app).toContain(`sc.integrity='${LEAFLET_JS}'`);
    expect(app).toContain(`c.integrity='${LEAFLET_CSS}'`);
  });
});

describe('team and provider pages have a Content-Security-Policy', () => {
  test.each(['admin.html', 'provider.html'])('%s', f => {
    const html = read(f);
    const csp = (html.match(/http-equiv="Content-Security-Policy" content="([^"]+)"/) || [])[1] || '';
    expect(csp).toMatch(/default-src 'self'/);
    expect(csp).toMatch(/object-src 'none'/);
    expect(csp).toMatch(/base-uri 'self'/);
    const script = (csp.match(/script-src ([^;]+)/) || [])[1] || '';
    expect(script).not.toContain("'unsafe-inline'");
    expect(script).not.toContain("'unsafe-eval'");
    expect(html).not.toMatch(/<script>(?!<\/script>)/);          // no inline script blocks
    expect(html).not.toMatch(/\son[a-z]+\s*=\s*["']/i);         // no inline event handlers
    expect(html.indexOf('Content-Security-Policy')).toBeLessThan(html.indexOf('<script'));   // policy before any script
  });
});

describe('no inline <style> elements: style-src-elem has no unsafe-inline (Phase 11)', () => {
  test.each(['index.html', 'admin.html', 'provider.html'])('%s', f => {
    const html = f === 'index.html' ? readFileSync(resolve(__dirname, '..', 'index.html'), 'utf8') : read(f);
    const csp = (html.match(/http-equiv="Content-Security-Policy" content="([^"]+)"/) || [])[1] || '';
    const elem = (csp.match(/style-src-elem ([^;]+)/) || [])[1] || '';
    expect(elem).toContain("'self'");
    expect(elem).not.toContain("'unsafe-inline'");
    expect(csp).toMatch(/style-src-attr 'unsafe-inline'/);
    expect(html).not.toMatch(/<style[\s>]/i);
  });
});

describe('CSV export cells (CSV injection)', () => {
  test('formulas become text', () => {
    expect(csvCell('=HYPERLINK("http://x","y")')).toBe('"\'=HYPERLINK(""http://x"",""y"")"');
    expect(csvCell('+cmd')).toBe('"\'+cmd"');
    expect(csvCell('-2+3')).toBe('"\'-2+3"');
    expect(csvCell('@SUM(A1)')).toBe('"\'@SUM(A1)"');
    expect(csvCell('\t=1')).toBe('"\'\t=1"');
  });
  test('ordinary text and numbers unchanged', () => {
    expect(csvCell('Ahmed "the guide"')).toBe('"Ahmed ""the guide"""');
    expect(csvCell('line1\nline2')).toBe('"line1 line2"');
    expect(csvCell('-50')).toBe('"-50"');
    expect(csvCell('+1,250')).toBe('"+1,250"');
    expect(csvCell('12.5%')).toBe('"12.5%"');
    expect(csvCell(null)).toBe('""');
    expect(csvCell('yes')).toBe('"yes"');
  });
});
