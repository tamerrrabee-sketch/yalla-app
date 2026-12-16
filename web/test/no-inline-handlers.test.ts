// The CSP has no script 'unsafe-inline', so inline on*="" handlers are silently blocked (the 16 Dec "Update now" bug).
import { describe, it, expect } from 'vitest';
import { readFileSync, readdirSync } from 'node:fs';
import { resolve } from 'node:path';
const src = resolve(__dirname, '../src');
const files = ['legacy/app.js', ...readdirSync(resolve(src, 'views')).map(f => 'views/' + f)];
describe('no inline event handlers', () => {
  for (const f of files) it(f, () => {
    expect(readFileSync(resolve(src, f), 'utf8')).not.toMatch(/\son(click|change|input|submit|load|error)=["'`]/i);
  });
});
