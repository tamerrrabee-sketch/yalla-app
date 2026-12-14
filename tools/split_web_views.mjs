// Phase 3 step 5 (D-001): split the screens (views) of the legacy app out of web/src/legacy/app.js into one ES
// module per screen in web/src/views/, mechanically and without changing behaviour.
//
// Input (stdin): app.js as produced by split_web_data.mjs (data imports + one IIFE). Output (stdout): JSON
// {js, views: {name: moduleText}}.
//
// 1. The IIFE wrapper is removed. app.js is an ES module, which already has its own scope and runs in strict mode,
//    so `(function(){ BODY })();` and `BODY` at module top level behave the same (checked: no top-level `return`,
//    `this` or `arguments` in BODY; acorn would reject a top-level return).
// 2. Every top-level statement `V.<name> = <expr>;` becomes a function `install_<name>_<n>()` in
//    web/src/views/<name>.js holding that exact statement, and app.js calls it at the statement's original place.
//    Order of execution is therefore unchanged (later patches that wrap an earlier V.<name> still see it).
// 3. The bindings such a statement reads are exported from app.js (live ES bindings, so `let` values that change
//    later are seen) and imported by the view module. A statement is only moved when it never assigns to an app.js
//    binding (an importer cannot write an imported binding) and does not use `arguments`/`this` at its top level.
//    Data imports (JSON modules) are imported by the view module directly.
// app.js imports the view modules, which import app.js back: a cycle, but the view modules only declare
// functions at evaluation time, so nothing is read before app.js has run up to the call site.
import { parse } from '../web/node_modules/acorn/dist/acorn.mjs';
import { analyze } from '../web/node_modules/eslint-scope/lib/index.js';

const input = await new Promise(r => { let s = ''; process.stdin.setEncoding('utf8'); process.stdin.on('data', d => s += d); process.stdin.on('end', () => r(s)); });
let src = input;

// ---- 1. unwrap the IIFE ----
let ast = parse(src, { ecmaVersion: 2022, sourceType: 'module', ranges: true });
const nonImport = ast.body.filter(s => s.type !== 'ImportDeclaration' && s.type !== 'EmptyStatement');
if (nonImport.length !== 1) throw new Error('expected one IIFE after the imports');
const call = nonImport[0];
const fn = call.expression && call.expression.callee;
if (!fn || fn.type !== 'FunctionExpression' || fn.params.length || call.expression.arguments.length) throw new Error('expected (function(){...})()');
const bodyStart = fn.body.start + 1, bodyEnd = fn.body.end - 1;
src = src.slice(0, call.start) + src.slice(bodyStart, bodyEnd).replace(/^\n/, '') + src.slice(call.end).replace(/^\n?/, '');
// Top-level this/arguments of the function body would change meaning once unwrapped.
ast = parse(src, { ecmaVersion: 2022, sourceType: 'module', ranges: true });
(function walkTop(n, inFn) {
  if (!n || typeof n.type !== 'string') return;
  const isFn = n.type === 'FunctionDeclaration' || n.type === 'FunctionExpression';
  if (!inFn && (n.type === 'ThisExpression' || (n.type === 'Identifier' && n.name === 'arguments'))) throw new Error('top-level this/arguments at ' + n.start);
  for (const k in n) { const v = n[k]; if (k === 'type') continue; if (Array.isArray(v)) v.forEach(c => walkTop(c, inFn || isFn)); else if (v && typeof v.type === 'string') walkTop(v, inFn || isFn); }
})(ast, false);

// ---- 2. scope analysis ----
const sm = analyze(ast, { ecmaVersion: 2022, sourceType: 'module' });
const modScope = sm.scopes.find(s => s.type === 'module');
const vars = modScope.variables; // top-level bindings of app.js (incl. imports)
const importSource = new Map();
for (const s of ast.body) if (s.type === 'ImportDeclaration') for (const sp of s.specifiers) importSource.set(sp.local.name, s.source.value);

function isViewAssign(s) {
  if (s.type !== 'ExpressionStatement') return null;
  const e = s.expression;
  if (e.type !== 'AssignmentExpression' || e.operator !== '=') return null;
  const l = e.left;
  if (l.type !== 'MemberExpression' || l.computed || l.object.type !== 'Identifier' || l.object.name !== 'V' || l.property.type !== 'Identifier') return null;
  return l.property.name;
}

const moved = []; // {stmt, name, n, uses:Set, fnName}
const counts = {};
let refused = 0;
for (const s of ast.body) {
  const name = isViewAssign(s);
  if (!name) continue;
  const uses = new Set();
  let ok = true;
  for (const v of vars) for (const ref of v.references) {
    const id = ref.identifier;
    if (id.start < s.start || id.end > s.end) continue;
    if (ref.isWrite()) ok = false;
    uses.add(v.name);
  }
  if (!ok) { refused++; continue; }
  counts[name] = (counts[name] || 0) + 1;
  moved.push({ stmt: s, name, n: counts[name], uses, fnName: `install_${name}_${counts[name]}` });
}
const allNames = new Set(vars.map(v => v.name));
for (const m of moved) if (allNames.has(m.fnName)) throw new Error('name clash ' + m.fnName);

// ---- 3. write modules ----
const views = {};
const byView = {};
for (const m of moved) (byView[m.name] = byView[m.name] || []).push(m);
const exported = new Set();
for (const [name, list] of Object.entries(byView)) {
  const uses = new Set(); list.forEach(m => m.uses.forEach(u => uses.add(u)));
  const fromApp = [...uses].filter(u => !importSource.has(u)).sort();
  const fromData = [...uses].filter(u => importSource.has(u)).sort();
  fromApp.forEach(u => exported.add(u));
  let t = `/* Screen "${name}": moved out of legacy/app.js by tools/split_web_views.mjs (Phase 3 step 5). Code unchanged; app.js calls each install function at the statement's original place. */\n`;
  for (const d of fromData) t += `import ${d} from '${importSource.get(d).replace(/^\.\.\/data\//, '../data/')}';\n`;
  if (fromApp.length) t += `import { ${fromApp.join(', ')} } from '../legacy/app.js';\n`;
  for (const m of list) t += `export function ${m.fnName}(){\n${src.slice(m.stmt.start, m.stmt.end)}\n}\n`;
  views[name] = t;
}

// ---- 4. lazy screens (Phase 3 step 6) ----
// A screen is loaded on first use (its own chunk) instead of with the first page when all of these hold:
//  - it is not one of the start screens (onboarding, the 4 tabs, tools: shown on first paint / restored as lastView);
//  - it has exactly one install statement, whose value is a function (so installing has no side effect);
//  - `V.<name>` appears nowhere else in app.js (no patch wraps or reads it; computed V[x] lookups only test that a
//    screen exists or dispatch to it, which the stub satisfies).
// app.js then sets V.<name> to a stub at the statement's original place. The stub starts the import, shows the
// page shell with "Loading…", and re-renders once the screen is installed if the user is still on it. All lazy
// chunks are fetched once the user first taps or types (not at start: fetching ~65 chunks during load raised
// Lighthouse Total Blocking Time from ~50 ms to ~450 ms), and sw.js precaches them for offline use.
const EAGER = new Set(['welcome', 'ob1', 'ob2', 'ob3', 'home', 'explore', 'trip', 'help', 'tools']);
const vRefs = {};
(function walk(n) {
  if (!n || typeof n.type !== 'string') return;
  if (n.type === 'MemberExpression' && !n.computed && n.object.type === 'Identifier' && n.object.name === 'V' && n.property.type === 'Identifier') vRefs[n.property.name] = (vRefs[n.property.name] || 0) + 1;
  for (const k in n) { const v = n[k]; if (k === 'type') continue; if (Array.isArray(v)) v.forEach(walk); else if (v && typeof v.type === 'string') walk(v); }
})(ast);
const lazy = new Set(Object.entries(byView).filter(([name, list]) => !EAGER.has(name) && list.length === 1 && vRefs[name] === 1 &&
  ['ArrowFunctionExpression', 'FunctionExpression'].includes(list[0].stmt.expression.right.type)).map(([name]) => name));
for (const n of ['__lazyView', '__lazyAll']) if (allNames.has(n)) throw new Error('name clash ' + n);
for (const name of lazy) views[name] = views[name].replace(' Code unchanged;', ' Code unchanged; loaded on first use (lazy, step 6);');

let js = src;
for (const m of [...moved].sort((a, b) => b.stmt.start - a.stmt.start)) {
  const call = lazy.has(m.name) ? `V.${m.name}=__lazyView('${m.name}',()=>import('../views/${m.name}.js').then(m=>m.${m.fnName}()));` : m.fnName + '();';
  js = js.slice(0, m.stmt.start) + call + js.slice(m.stmt.end);
}
const viewImports = Object.entries(byView).filter(([name]) => !lazy.has(name)).map(([name, list]) => `import { ${list.map(m => m.fnName).join(', ')} } from '../views/${name}.js';\n`).join('');
// imports go after the existing import block
const lastImport = ast.body.filter(s => s.type === 'ImportDeclaration').pop();
const at = lastImport ? js.indexOf('\n', lastImport.end) + 1 : (js.startsWith('/*') ? js.indexOf('\n') + 1 : 0);
js = js.slice(0, at) + viewImports + (lazy.size ? 'const __lazyAll=[];\n' : '') + js.slice(at);
js = js.replace(/\n*$/, '\n') + `export { ${[...exported].sort().join(', ')} };\n`;
js += `// Lazy screens (Phase 3 step 6, generated by tools/split_web_views.mjs). __lazyAll is declared before the first stub.
function __lazyView(name,load){let p=null;const start=()=>p||(p=load().then(()=>{if(view.name===name&&V[name]!==stub)render()},e=>{p=null;throw e}));
 const stub=()=>{start().catch(()=>{});return topbar(t('loading'))+'<main class="stack" aria-busy="true"></main>'};__lazyAll.push(start);return stub}
{let on=false;const all=()=>{if(on)return;on=true;(window.requestIdleCallback||setTimeout)(()=>__lazyAll.forEach(f=>f().catch(()=>{})))};['pointerdown','keydown'].forEach(e=>addEventListener(e,all,{once:true,passive:true,capture:true}))}
`;
process.stderr.write(`split_web_views: ${moved.length} statements moved into ${Object.keys(byView).length} screen modules (${lazy.size} lazy); ${refused} kept (they assign app.js bindings); ${exported.size} bindings exported\n`);
process.stdout.write(JSON.stringify({ js, views }));
