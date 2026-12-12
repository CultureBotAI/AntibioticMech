const profile = JSON.parse(document.getElementById('record-content-profile').textContent);
const facets = window.MechContentFacets && window.MechContentFacets.create(profile);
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
document.getElementById('content-unavailable').hidden = Boolean(facets);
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
function contentStrip(vector) {
  if (facets) return facets.strip(vector);
  const fallback = document.createElement('small');
  fallback.textContent = profile.features.map((f, i) => (vector[i] === '-' ? '−' : vector[i]) + f.short).join(' ');
  return fallback.outerHTML;
}
function readIndex(response, column) {
  if (!response.ok) throw new Error('HTTP ' + response.status);
  return response.json().then(rows => {
    if (!Array.isArray(rows) || rows.length !== Number(box.dataset.total) || !rows.every(r =>
      Array.isArray(r) && typeof r[column] === 'string' && r[column].length === profile.features.length &&
      /^[+?/-]+$/.test(r[column]))) throw new Error('Incomplete catalogue index');
    return rows;
  });
}
function retryIndex(status, callback) {
  status.textContent = 'Filter index unavailable. ';
  const retry = document.createElement('button'); retry.type = 'button'; retry.textContent = 'Retry';
  retry.addEventListener('click', callback); status.appendChild(retry);
}
