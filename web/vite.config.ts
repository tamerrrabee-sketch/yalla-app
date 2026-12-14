// Vite build for Yalla (D-001). Output: web/dist, a drop-in replacement for the repository root site.
// Static files the app loads at run time by fixed URL (service worker, config, cloud sync, language packs,
// icons, photos, provider/admin pages) are copied unchanged from the repository root.
import { defineConfig, type Plugin } from 'vite';
import { cpSync, existsSync, readdirSync, readFileSync, writeFileSync } from 'node:fs';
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
      // Offline: the old page had its script and styles inline, so caching index.html was enough. The bundle is now
      // in separate files that the page loads before the service worker is installed, so precache them too.
      const bundle = readdirSync(resolve(HERE, 'dist')).filter(n => /^index-[\w-]+\.(js|css)$/.test(n));
      if (bundle.length < 2) throw new Error('bundle files not found in dist/');
      const sw = resolve(HERE, 'dist', 'sw.js');
      const code = readFileSync(sw, 'utf8');
      const marker = "const SHELL = ['./', 'index.html', ";
      if (!code.includes(marker)) throw new Error('sw.js SHELL marker not found');
      writeFileSync(sw, code.replace(marker, marker + bundle.map(n => `'${n}'`).join(', ') + ', '));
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
