// Starts a fresh copy of the app (src/legacy/app.js renders into #app on import) with a given saved state.
// Relative fetches (lang/*.json) are served from the repository root, like the real site; anything else fails (no network).
import { vi } from 'vitest';
import { readFileSync } from 'node:fs';
import { resolve } from 'node:path';

const ROOT = resolve(__dirname, '..', '..');
export const LANGS = ['en', 'ar', 'fr', 'de', 'ru', 'zh'] as const;

function localFetch(url: RequestInfo | URL): Promise<Response> {
  const u = new URL(String(url), 'http://localhost:8765/');
  if (u.host !== 'localhost:8765' || !/^\/lang\/[a-z-]+\.json$/.test(u.pathname)) {
    return Promise.reject(new Error('network disabled in unit tests: ' + u.href));
  }
  try {
    const body = readFileSync(resolve(ROOT, u.pathname.slice(1)), 'utf8');
    return Promise.resolve(new Response(body, { status: 200, headers: { 'content-type': 'application/json' } }));
  } catch {
    return Promise.resolve(new Response('not found', { status: 404 }));
  }
}

export type App = {
  m: Record<string, any>;
  api: { render(): void; state(): any; t(k: string, v?: Record<string, unknown>): string; go(n: string, p?: object): void; setGuides(l: unknown[]): void };
  html(): string;
};

/** Fresh app instance. `state` is merged into a minimal onboarded profile and saved before import. */
export async function boot(state: Record<string, unknown> = {}): Promise<App> {
  vi.resetModules();
  localStorage.clear();
  sessionStorage.setItem('yalla-splash', '1'); // no splash overlay
  document.body.innerHTML = '<div id="app"></div>';
  globalThis.fetch = vi.fn(localFetch) as unknown as typeof fetch;
  localStorage.setItem('yalla-demo-v1', JSON.stringify({
    lang: 'en', langChosen: true, onboarded: true, currency: 'EUR', bookings: [], reports: [], visa: {}, depart: {},
    care: { step: 0, hospital: null }, itin: [],
    profile: { name: '', nationality: 'DE', purpose: 'ancient', who: 'solo', budget: 'mid', access: false, arrive: '', days: 3, interests: ['history'] },
    ...state,
  }));
  const m = await import('../src/legacy/app.js');
  await settle();
  const api = (window as any).YallaApp;
  return { m, api, html: () => document.getElementById('app')!.innerHTML };
}

/** Lets pending promises (language packs, lazily loaded screens) finish. */
export async function settle(rounds = 20): Promise<void> {
  for (let i = 0; i < rounds; i++) await new Promise(r => setTimeout(r, 0));
}
