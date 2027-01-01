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
  get('chemical-map').dataset.identifiers = 'ids';
  const fetch = async url => {
    if (url === 'ids') return {ok: true, json: async () =>
      Object.fromEntries(data.records.map(r => [r.identifier, []]))};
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

const data = {records: [
  {identifier:'A', label:'Alpha', x:10, y:0, antimicrobial_class:'FIRST', synonyms:[],
    neighbors:[{identifier:'B', distance:0.5}]},
  {identifier:'B', label:'Beta', x:0, y:10, antimicrobial_class:'SECOND', synonyms:[], neighbors:[]}
]};

async function pointer() {
  for (const dpr of [1, 2]) {
    for (const [width, height] of [[240, 300], [640, 480]]) {
      const {get, points, box, location} = await openMap({width, height, dpr, data});
      const canvas = get('map-canvas');
      assert.equal(points.length, 2);
      const event = {clientX: box.left + points[0].x * dpr * width / canvas.width,
                     clientY: box.top + points[0].y * dpr * height / canvas.height};
      canvas.fire('pointermove', event);
      assert.equal(get('map-tooltip').textContent, 'Alpha · A');
      canvas.fire('click', event);
      assert.equal(location.searchParams.get('id'), 'A');
    }
  }
}

async function neighbors() {
  const {get, location} = await openMap({data});
  const search = get('map-search');
  search.value = 'alpha';
  search.fire('input');
  get('map-results').children[0].children[0].fire('click');
  const list = () => get('map-selection').children.find(e => e.className === 'map-neighbors');
  const oldButton = list().children[0].children[0];
  const filter = get('map-class');
  filter.value = 'FIRST';
  filter.fire('change');
  assert.equal(list().children.length, 0);
  oldButton.fire('click');
  assert.equal(location.searchParams.get('id'), 'A');
  filter.value = '';
  filter.fire('change');
  list().children[0].children[0].fire('click');
  assert.equal(location.searchParams.get('id'), 'B');
}

async function counts() {
  const {get} = await openMap({data});
  const search = get('map-search');
  for (const [value, label] of [
    ['absent', '0 matching compounds; 0 shown.'],
    ['alpha', '1 matching compound; 1 shown.'],
    ['a', '2 matching compounds; 2 shown.']
  ]) {
    search.value = value;
    search.fire('input');
    assert.equal(get('map-search-count').textContent, label);
  }
}

const cases = {sequence, counts, neighbors, pointer};
cases[process.argv[2]]();
