// Vite build for Yalla (D-001). Output: web/dist, a drop-in replacement for the repository root site.
// Static files the app loads at run time by fixed URL (service worker, config, cloud sync, language packs,
// icons, photos, provider/admin pages) are copied unchanged from the repository root.
import { defineConfig, type Plugin } from 'vite';
import { cpSync, existsSync } from 'node:fs';
import { dirname, resolve } from 'node:path';
import { fileURLToPath } from 'node:url';

const HERE = dirname(fileURLToPath(import.meta.url));

const ROOT = resolve(HERE, '..');
export const STATIC = ['config.js', 'sw.js', 'manifest.webmanifest', 'provider.html', 'admin.html', 'js', 'lang', 'icons', 'photos'];

function copyStatic(): Plugin {
  return {
    name: 'yalla-copy-static',
    apply: 'build',
    closeBundle() {
      for (const f of STATIC) {
        const src = resolve(ROOT, f);
        if (existsSync(src)) cpSync(src, resolve(HERE, 'dist', f), { recursive: true });
      }
    },
  };
}

export default defineConfig({
  base: './',
  publicDir: false,
  plugins: [copyStatic()],
  build: { outDir: 'dist', emptyOutDir: true, target: 'es2020', assetsDir: '.', assetsInlineLimit: 0, sourcemap: false },
  server: { port: 5173, fs: { allow: [ROOT] } },
});
