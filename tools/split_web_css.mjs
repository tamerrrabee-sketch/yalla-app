// Phase 3 step 7 (D-001): split the legacy stylesheet (web/src/styles/app.css, extracted from index.html)
// into design tokens + ordered CSS layers, with an identical cascade.
//
//   stdin : the legacy CSS text
//   stdout: JSON {files: {"tokens.css": "...", "base.css": "...", ...}, order: [...]}
//
// tokens.css  every custom-property declaration (--name: value) of a top-level rule, in original order.
//             Hoisting them to the front cannot change any value: no other rule declares a custom
//             property, so the relative order of all custom-property declarations is kept, and ordinary
//             properties never compete with custom properties. Refuses (exit 1) if a custom property is
//             declared inside @media/@supports, or a token rule's selector is not :root / html.<class>.
// base.css, iterations.css, calm.css, lang-sheet.css
//             the remaining rules, cut at the existing section comments, in original order (main.ts imports
//             them in this order, so the bundle concatenates them exactly as before).
import { createRequire } from 'node:module';
const postcss = createRequire(import.meta.url)('../web/node_modules/postcss');

const src = await new Promise((res) => { let s = ''; process.stdin.setEncoding('utf8'); process.stdin.on('data', (c) => (s += c)); process.stdin.on('end', () => res(s)); });
const root = postcss.parse(src);

const fail = (m) => { process.stderr.write('split_web_css: ' + m + '\n'); process.exit(1); };
const isVar = (d) => d.type === 'decl' && d.prop.startsWith('--');

// 1. no custom property inside an at-rule (they could compete with hoisted ones)
root.walkAtRules((a) => a.walkDecls((d) => { if (d.prop.startsWith('--')) fail('custom property inside @' + a.name + ': ' + d.prop); }));

// 2. collect token declarations from top-level rules
const tokenRules = [];
root.each((node) => {
  if (node.type !== 'rule') return;
  const vars = node.nodes.filter(isVar);
  if (!vars.length) return;
  if (!/^(:root|html\.[a-z0-9-]+)$/.test(node.selector)) fail('custom property in unexpected selector ' + node.selector);
  tokenRules.push(postcss.rule({ selector: node.selector, nodes: vars.map((d) => d.clone()) }));
  vars.forEach((d) => d.remove());
  if (!node.nodes.some((n) => n.type === 'decl')) node.remove();
});

// 3. cut the rest at section comments (top-level), keeping order
const CUTS = [
  ['iterations.css', /^-+ v9 visual system -+$/],
  ['calm.css', /^=+ Phase 2 · iteration 40 · calm design layer =+$/],
  ['lang-sheet.css', /^-+ iteration 27: language sheet -+$/],
];
const order = ['tokens.css', 'base.css', ...CUTS.map((c) => c[0])];
const parts = { 'base.css': [] };
let cur = 'base.css';
root.each((node) => {
  if (node.type === 'comment') {
    const hit = CUTS.find(([, re]) => re.test(node.text.trim()));
    if (hit) { if (parts[hit[0]]) fail('section comment twice: ' + hit[0]); cur = hit[0]; parts[cur] = []; }
  }
  parts[cur].push(node);
});
for (const [name] of CUTS) if (!parts[name]) fail('section comment not found for ' + name);

const HEAD = {
  'tokens.css': 'Design tokens: colour, type, spacing, radius, elevation. Light (:root), dark (html.dark), high contrast (html.y-hc). Later blocks override earlier ones (v9 and the Phase 2 calm layer retuned the palette).',
  'base.css': 'Reset, layout and core components (top bar, buttons, cards, chips, inputs, nav, sheet, toast).',
  'iterations.css': 'Screen and component styles added in visual iterations v9-v12 and 6-38.',
  'calm.css': 'Phase 2 calm design layer: type scale, flat surfaces, one-time motion, unified components, booking steps.',
  'lang-sheet.css': 'Language sheet.',
};
const out = {};
const tokRoot = postcss.root({ nodes: tokenRules });
out['tokens.css'] = '/* ' + HEAD['tokens.css'] + ' */\n' + tokRoot.nodes.map((r) => r.selector + '{' + r.nodes.map((d) => d.prop + ':' + d.value + (d.important ? '!important' : '')).join(';') + '}').join('\n') + '\n';
for (const name of order.slice(1)) {
  const r = postcss.root({ nodes: parts[name] });
  r.raws.after = '\n';
  let text = r.toString();
  out[name] = '/* ' + HEAD[name] + ' */\n' + text.replace(/^\n+/, '') + (text.endsWith('\n') ? '' : '\n');
}
process.stdout.write(JSON.stringify({ files: out, order }));
