// Phase 3 step 4 (D-001): move the large pure data literals of the legacy app out of web/src/legacy/app.js into
// JSON modules in web/src/data/, mechanically and without changing behaviour.
//
// Input (stdin): the extracted legacy app script (one IIFE). Output (stdout): JSON {js, files: {name: jsonText}}.
// Only literals that are direct parts of a top-level statement of the IIFE body (run exactly once) are moved:
//   const X = <literal>                 ->  const X = data_X                     (+ import data_X from '../data/X.json')
//   Object.assign(A, <literal>)          ->  Object.assign(A, data_A_n)
//   H.splice(0, H.length, ...<literal>)  ->  H.splice(0, H.length, ...data_H_n)
// A literal qualifies when it is built only from strings, numbers, booleans, null, arrays and plain objects (no
// identifiers, calls, templates with expressions, getters, computed or __proto__ keys) and is at least MIN chars.
// Each top-level statement runs once, so one shared object from a JSON module is equivalent to the inline literal.
import { parse } from '../web/node_modules/acorn/dist/acorn.mjs';

const MIN = 1000;
const src = await new Promise(r => { let s = ''; process.stdin.setEncoding('utf8'); process.stdin.on('data', d => s += d); process.stdin.on('end', () => r(s)); });
const ast = parse(src, { ecmaVersion: 2022, sourceType: 'module' });

function value(n) {
  switch (n.type) {
    case 'Literal':
      if (n.regex || typeof n.value === 'bigint') throw 0;
      if (typeof n.value === 'number' && !Number.isFinite(n.value)) throw 0;
      return n.value;
    case 'TemplateLiteral':
      if (n.expressions.length) throw 0;
      return n.quasis[0].value.cooked;
    case 'UnaryExpression':
      if (n.operator === '-' && n.argument.type === 'Literal' && typeof n.argument.value === 'number' && n.argument.value !== 0) return -n.argument.value;
      throw 0;
    case 'ArrayExpression':
      return n.elements.map(e => { if (!e || e.type === 'SpreadElement') throw 0; return value(e); });
    case 'ObjectExpression': {
      const o = {};
      for (const p of n.properties) {
        if (p.type !== 'Property' || p.kind !== 'init' || p.computed || p.method || p.shorthand) throw 0;
        const k = p.key.type === 'Identifier' ? p.key.name : p.key.type === 'Literal' && typeof p.key.value === 'string' ? p.key.value : (() => { throw 0; })();
        if (k === '__proto__') throw 0;
        o[k] = value(p.value); // a repeated key keeps its first position and takes the last value, as in a JS literal
      }
      return o;
    }
    default: throw 0;
  }
}
const pure = n => { try { return { v: value(n) }; } catch (e) { if (e === 0) return null; throw e; } };

// The single top-level statement is the IIFE: (function(){ ... })();
const top = ast.body.filter(s => s.type !== 'EmptyStatement');
if (top.length !== 1 || top[0].type !== 'ExpressionStatement' || top[0].expression.type !== 'CallExpression') throw new Error('expected one IIFE');
const fn = top[0].expression.callee;
if (fn.type !== 'FunctionExpression' || fn.params.length || top[0].expression.arguments.length) throw new Error('expected (function(){...})()');

const edits = []; // {start, end, name}
const files = {};
const used = new Set();
function take(node, name) {
  if (node.end - node.start < MIN) return;
  const r = pure(node);
  if (!r) return;
  let id = 'data_' + name, i = 2;
  while (used.has(id) || src.includes(id)) id = 'data_' + name + '_' + i++;
  used.add(id);
  edits.push({ start: node.start, end: node.end, id });
  files[id.slice(5)] = JSON.stringify(r.v);
}
const counters = {};
for (const s of fn.body.body) {
  if (s.type === 'VariableDeclaration' && s.kind === 'const') {
    for (const d of s.declarations) if (d.id.type === 'Identifier' && d.init) take(d.init, d.id.name);
  } else if (s.type === 'ExpressionStatement' && s.expression.type === 'CallExpression') {
    const c = s.expression, cal = c.callee;
    if (cal.type !== 'MemberExpression' || cal.computed) continue;
    const base = cal.object.type === 'Identifier' ? cal.object.name : null;
    const target = c.arguments[0] && c.arguments[0].type === 'Identifier' ? c.arguments[0].name
      : c.arguments[0] && c.arguments[0].type === 'MemberExpression' && !c.arguments[0].computed && c.arguments[0].object.type === 'Identifier'
        ? c.arguments[0].object.name + '_' + c.arguments[0].property.name : null;
    let name = null;
    if (base === 'Object' && cal.property.name === 'assign' && target) name = target;
    else if (base && cal.property.name === 'splice') name = base;
    if (!name) continue;
    c.arguments.forEach((a, i) => {
      if (i === 0 && base === 'Object') return;
      const node = a.type === 'SpreadElement' ? a.argument : a;
      counters[name] = (counters[name] || 0) + 1;
      take(node, name + '_' + counters[name]);
    });
  }
}

let js = src;
for (const e of edits.sort((a, b) => b.start - a.start)) js = js.slice(0, e.start) + e.id + js.slice(e.end);
const imports = edits.sort((a, b) => a.start - b.start).map(e => `import ${e.id} from '../data/${e.id.slice(5)}.json';\n`).join('');
// Keep the leading comment line first.
const nl = js.indexOf('\n') + 1;
js = js.startsWith('/*') ? js.slice(0, nl) + imports + js.slice(nl) : imports + js;
process.stdout.write(JSON.stringify({ js, files }));
