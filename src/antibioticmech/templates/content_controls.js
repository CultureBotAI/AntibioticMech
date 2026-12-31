const profile = {{ content_profile | default(none) | tojson }};
const totals = {{ content_counts | default({}) | tojson }};
const keys = profile ? profile.features.map(feature => feature.key) : [];
const controls = [...document.querySelectorAll('[data-content-filter]')];
const selected = new Map();
const contentParams = new URLSearchParams(location.search);
for (const key of keys) {
  const requested = contentParams.get('content-' + key);
  if (requested) selected.set(key, requested);
}
function readContent() {
  if (!profile || controls.length !== keys.length ||
      !keys.every(key => controls.some(c => c.dataset.contentFilter === key))) return null;
  try {
    const published = JSON.parse(document.getElementById('record-content-profile').textContent);
    if (published.version !== profile.version || published.features.length !== keys.length ||
        !published.features.every((feature, i) => feature.key === keys[i] &&
          feature.short === profile.features[i].short && feature.label === profile.features[i].label)) return null;
    return window.MechContentFacets.create(published);
  }
  catch { return null; }
}
const facets = readContent();
const more = document.getElementById('content-more');
let visibleLimit = 500;
more.addEventListener('click', () => { visibleLimit += 500; apply(); });
for (const event of ['input','change','reset']) {
  form.addEventListener(event, () => { visibleLimit = 500; }, {capture: true});
}
function contentPage(hits) {
  more.hidden = !selected.size || visibleLimit >= hits.length;
  return hits.slice(0, visibleLimit);
}
const states = {present:'Recorded', missing:'Not recorded', unassessed:'Not assessed', inapplicable:'Inapplicable'};
const unavailable = document.getElementById('content-unavailable');
if (unavailable) unavailable.hidden = Boolean(facets);
for (const control of controls) {
  const key = control.dataset.contentFilter;
  const state = selected.get(key);
  if (!facets) for (const option of control.options) {
    if (Object.hasOwn(states, option.value)) option.textContent = states[option.value];
  }
  if (state) {
    if (![...control.options].some(option => option.value === state)) {
      const known = Object.hasOwn(states, state);
      const label = known ? states[state] : 'Unsupported content state';
      const count = facets && known ? totals[key][state] : 'count unavailable';
      const option = new Option(label + ' (' + count + ')', state);
      option.dataset.bookmark = '';
      control.add(option);
    }
    control.value = state;
  }
  control.disabled = !facets;
  control.addEventListener('change', () => {
    if (control.value) selected.set(key, control.value);
    else selected.delete(key);
  });
}
form.addEventListener('reset', () => selected.clear());
function contentUnavailable() {
  return selected.size > 0 && (!facets || [...selected.values()].some(state => !Object.hasOwn(states, state)));
}
function syncContent(url) {
  for (const control of controls) {
    control.querySelectorAll('option[data-bookmark]:not(:checked)').forEach(option => option.remove());
  }
  for (const key of keys) {
    if (selected.has(key)) url.searchParams.set('content-' + key, selected.get(key));
    else url.searchParams.delete('content-' + key);
  }
}
function validVector(vector) {
  return typeof vector === 'string' && vector.length === profile.features.length && !/[^+?/-]/.test(vector);
}
function contentStrip(vector) {
  if (!profile) return '';
  if (!validVector(vector)) return '<small>Content assessment unavailable</small>';
  if (facets) return facets.strip(vector);
  const fallback = document.createElement('small');
  fallback.textContent = profile.features.map((f, i) => (vector[i] === '-' ? '−' : vector[i]) + f.short).join(' ');
  return fallback.outerHTML;
}
function readIndex(response, vectorColumn, requiredColumns) {
  if (!response.ok) throw new Error('HTTP ' + response.status);
  return response.json().then(rows => {
    function validRow(row) {
      if (!Array.isArray(row) || row.length < requiredColumns) return false;
      return !profile || validVector(row[vectorColumn]);
    }
    if (!Array.isArray(rows) || rows.length !== Number(box.dataset.total) || !rows.every(validRow)) {
      throw new Error('Incomplete catalogue index');
    }
    return rows;
  });
}
function retryIndex(status, callback) {
  status.textContent = 'Filter index unavailable. ';
  const retry = document.createElement('button'); retry.type = 'button'; retry.textContent = 'Retry';
  retry.addEventListener('click', callback); status.appendChild(retry);
}
