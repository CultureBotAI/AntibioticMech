const profileElement = document.getElementById('record-content-profile');
const profile = profileElement && JSON.parse(profileElement.textContent);
const facets = profile && window.MechContentFacets && window.MechContentFacets.create(profile);
const controls = [...document.querySelectorAll('[data-content-filter]')];
const more = document.getElementById('content-more');
let visibleLimit = 500;
more.addEventListener('click', () => { visibleLimit += 500; apply(); });
for (const event of ['input','change','reset']) form.addEventListener(event, () => { visibleLimit = 500; });
function contentPage(hits) {
  more.hidden = !controls.some(c => c.value) || visibleLimit >= hits.length;
  return hits.slice(0, visibleLimit);
}
const states = {present:'Recorded', missing:'Not recorded', unassessed:'Not assessed', inapplicable:'Inapplicable'};
const unavailable = document.getElementById('content-unavailable');
if (unavailable) unavailable.hidden = Boolean(facets);
for (const control of controls) {
  const state = new URLSearchParams(location.search).get(control.name);
  if (Object.hasOwn(states, state)) {
    if (![...control.options].some(option => option.value === state)) {
      const option = new Option(states[state] + ' (0)', state);
      option.disabled = true;
      control.add(option);
    }
    control.value = state;
  }
  control.disabled = !facets;
}
function contentSelection() {
  return Object.fromEntries(controls.filter(c => c.value).map(c => [c.dataset.contentFilter, c.value]));
}
function syncContent(url) {
  for (const c of controls) {
    if (c.value) url.searchParams.set(c.name, c.value);
    else url.searchParams.delete(c.name);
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
