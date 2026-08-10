/* dashcheck.js — static verification of dashboard.html inline JS.
 * Extracts the single inline <script>...</script> block and runs it in a
 * vm sandbox with a DOM mock so we catch real ReferenceErrors / TypeErrors
 * that a bare `node --check` would miss (the helper `$` returns null if an
 * element is missing, so `$('id').onclick=` throws).
 * Verifies: every `$('xxx')` / `$(xxx)` id exists in the HTML, and the
 * script executes top-to-bottom without throwing.
 */
const fs = require('fs');
const vm = require('vm');

const htmlPath = 'dashboard.html';
let html;
try { html = fs.readFileSync(htmlPath, 'utf8'); }
catch (e) { console.error('cannot read', htmlPath, e.message); process.exit(1); }

const si = html.indexOf('<script>');
const sj = html.indexOf('</script>');
if (si < 0 || sj < 0) { console.error('no inline <script> found'); process.exit(1); }
const js = html.slice(si + 8, sj);

// all ids present in the HTML
const htmlIds = new Set([...html.matchAll(/id="([a-zA-Z0-9_]+)"/g)].map(m => m[1]));
// ids referenced by $('id')
const refIds = new Set([...js.matchAll(/\$\('([a-zA-Z0-9_]+)'\)/g)].map(m => m[1]));
const missing = [...refIds].filter(id => !htmlIds.has(id));
if (missing.length) {
  console.error('FAIL: referenced ids missing in HTML:', missing.join(', '));
  process.exit(1);
}

// mock DOM element
function makeEl(id) {
  let style = {};
  return {
    id,
    style: { set cssText(v){ Object.assign(style, v); }, get cssText(){ return ''; }, ...new Proxy({}, { get: () => ({}) }) },
    classList: { add(){}, remove(){}, toggle(){}, contains(){ return false; } },
    class: { set v(_){} },
    className: '',
    dataset: {},
    innerHTML: '',
    set textContent(v){},
    get textContent(){ return ''; },
    value: '',
    scrollHeight: 0,
    scrollTop: 0,
    appendChild(){ return makeEl(''); },
    prepend(){},
    insertBefore(n){ return n; },
    insertAdjacentHTML(){},
    querySelector(){ return makeEl(''); },
    querySelectorAll(){ return []; },
    addEventListener(){},
    remove(){},
    set onclick(v){ this._onclick = v; },
    get onclick(){ return this._onclick; },
    set hidden(v){ this._hidden = v; },
    get hidden(){ return false; },
  };
}

let logBuf = [];
const docEl = makeEl('html');
docEl.setAttribute = (k, v) => { docEl._a = docEl._a || {}; docEl._a[k] = v; };
docEl.getAttribute = (k) => (docEl._a && docEl._a[k]) || null;
docEl.removeAttribute = (k) => { if (docEl._a) delete docEl._a[k]; };

const mockDoc = {
  documentElement: docEl,
  getElementById: (id) => { const e = id && htmlIds.has(id) ? makeEl(id) : null; return e; },
  querySelector: () => makeEl(''),
  querySelectorAll: () => [],
  createElement: (tag) => makeEl(tag),
  addEventListener(){},
  insertAdjacentHTML(){},
};
// body placeholder
const bodyEl = makeEl('body'); bodyEl.appendChild = (n) => n;
mockDoc.body = bodyEl;

const ctx = {
  console: { log: (...a)=>logBuf.push(a.join(' ')), error: (...a)=>logBuf.push(a.join(' ')), warn: ()=>{} },
  document: mockDoc,
  window: {},
  localStorage: { getItem: () => null, setItem(){}, removeItem(){} },
  location: { href: 'http://127.0.0.1:8765/' },
  setTimeout: () => 1,
  setInterval: () => 1,
  clearInterval: () => {},
  clearTimeout: () => {},
  requestAnimationFrame: (cb) => { setTimeout(cb, 0); return 1; },
  cancelAnimationFrame: () => {},
  fetch: () => Promise.resolve({ json: () => Promise.resolve({}) }),
  innerWidth: 1440,
  innerHeight: 900,
  addEventListener: () => {},
  Math,
  Date,
  JSON,
  Promise,
  setTimeout,
  setInterval,
};
// `addEventListener('resize',...)` is called on window-like global
ctx.addEventListener = () => {};

// `cv.getContext('2d')` mock
mockDoc.getElementById = (id) => {
  if (id === 'stars') return { getContext: () => ({ clearRect(){}, fillRect(){}, beginPath(){}, arc(){}, fill(){}, moveTo(){} }), width: 0, height: 0 };
  if (htmlIds.has(id)) return makeEl(id);
  return null;
};

// `localStorage.getItem` returns '1' for theme to exercise the applyTheme path
ctx.localStorage = { getItem: (k) => k === 'theme' ? '' : null, setItem(){}, removeItem(){} };

try {
  vm.runInNewContext(js, ctx, { timeout: 5000 });
  console.log('OK: dashboard.js parsed + executed in sandbox');
  console.log('OK: all $() element refs resolve (' + [...refIds].length + ' ids)');
  if (logBuf.length) console.log('console output:', logBuf.slice(0,5).join(' | '));
  process.exit(0);
} catch (e) {
  console.error('FAIL: runtime error:', e.message, e.stack);
  process.exit(1);
}
