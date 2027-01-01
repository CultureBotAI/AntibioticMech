// Exercise the actual map listeners with a small DOM and recorded canvas draws.
const vm = require('node:vm');
const assert = require('node:assert/strict');
const source = require('node:fs').readFileSync(0, 'utf8');

async function openMap({data, width = 640, height = 480, dpr = 1, blocked = false}) {
  const box = {width, height, left: 13, top: 29};
  const points = [];
  const context = {
    clearRect() { points.length = 0; },
    arc(x, y) { points.push({x, y}); },
    setTransform() {}, beginPath() {}, fill() {}, fillRect() {}, stroke() {}
  };
  class Element {
    constructor() {
      this.value = '';
      this.style = {};
      this.dataset = {};
      this.children = [];
      this.handlers = {};
      this.classList = {add() {}};
    }
    getContext() { return context; }
    getBoundingClientRect() { return box; }
    get parentElement() { return this; }
    setAttribute(key, value) { this[key] = value; }
    append(...items) { this.children.push(...items); }
    replaceChildren(...items) { this.children = items; }
    addEventListener(event, fn) { this.handlers[event] = fn; }
    fire(event, payload = {}) { this.handlers[event](payload); }
  }
  const nodes = new Map();
  function get(id) {
    if (!nodes.has(id)) nodes.set(id, new Element());
    return nodes.get(id);
  }
  get('map-color').value = 'class';
  get('seq-color').value = 'group';
  const location = new URL('https://example.org/map.html');
  const history = {replaceState(_state, _unused, url) { location.href = url; }};
  const window = {location, history, devicePixelRatio: dpr};
  const document = {getElementById: get, createElement: () => new Element(), createTextNode: s => s};
  const fetch = async () => {
    if (blocked) throw new Error('blocked');
    return {ok: true, json: async () => data};
  };
  vm.runInNewContext(source, {
    document, window, history, URL, URLSearchParams, fetch,
    ResizeObserver: class { observe() {} }, getComputedStyle: () => ({})
  });
  await new Promise(resolve => setImmediate(resolve));
  return {get, location, points, box};
}

async function sequence() {
  const data = {proteins: [{id: 'P1', label: 'Alpha', records: [], x: 0, y: 0}]};
  for (const blocked of [true, false]) {
    const {get} = await openMap({data, blocked});
    const search = get('seq-search');
    const status = get('seq-status');
    const before = status.textContent;
    search.value = 'no such identifier';
    search.fire('input');
    if (blocked) {
      assert.match(before, /could not be loaded: blocked/);
      assert.equal(status.textContent, before);
      assert.equal(search.disabled, true);
    } else {
      assert.equal(search.disabled, false);
      assert.equal(status.textContent, 'Showing 0 of 1 proteins.');
    }
  }
}

const cases = {sequence};
cases[process.argv[2]]();
