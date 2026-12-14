// Browser APIs jsdom lacks, set before src/legacy/app.js is imported (it renders into #app on import).
import { vi } from 'vitest';

document.body.innerHTML = '<div id="app"></div>';
if (!window.matchMedia) {
  window.matchMedia = ((q: string) => ({
    matches: false, media: q, onchange: null,
    addListener() {}, removeListener() {}, addEventListener() {}, removeEventListener() {}, dispatchEvent: () => false,
  })) as unknown as typeof window.matchMedia;
}
// No network in unit tests: the app must work without cloud or weather calls.
globalThis.fetch = vi.fn(() => Promise.reject(new Error('network disabled in unit tests'))) as unknown as typeof fetch;
window.scrollTo = (() => {}) as typeof window.scrollTo;
Element.prototype.scrollIntoView = function () {};
