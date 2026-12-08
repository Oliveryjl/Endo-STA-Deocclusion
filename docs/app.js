/* Local interactions only: no uploads, analytics, cookies or remote inference. */
'use strict';
const comparison = document.getElementById('comparison');
const compareRange = document.getElementById('compare-range');
function setComparison() {
  comparison.style.setProperty('--split', `${compareRange.value}%`);
  document.getElementById('compare-value').value = `${compareRange.value}%`;
}
compareRange.addEventListener('input', setComparison);
setComparison();

const riskRange = document.getElementById('risk-range');
function setRisk() {
  const risk = Number(riskRange.value)/100;
  const kernel = risk < 0.18 ? 3 : risk < 0.35 ? 5 : 7;
  document.getElementById('kernel-value').textContent = `${kernel} × ${kernel}`;
  document.getElementById('risk-value').textContent = `ρ = ${risk.toFixed(2)} · ${kernel===3?'low':kernel===5?'medium':'high'} risk`;
  document.getElementById('mask-expanded').style.boxShadow = `0 0 0 ${kernel+1}px #b6efd1`;
}
riskRange.addEventListener('input', setRisk);
setRisk();

/* Case and method switches always use the same archive sample ID. */
const archive = window.ENDOSTA_RESULTS;
const caseButtons = [...document.querySelectorAll('[data-case]')];
const methodButtons = [...document.querySelectorAll('[data-method]')];
const gallery = document.getElementById('paired-gallery') || document.querySelector('.paired-grid');
const methodNames = { endosta: 'Endo-STA', telea: 'Telea', ns: 'NS', lama: 'LaMa' };
let activeCase = 0;
let activeMethod = 'endosta';
let galleryRequest = 0;
function preloadImage(url) {
  return new Promise((resolve, reject) => {
    const img = new Image();
    img.onload = resolve;
    img.onerror = () => reject(new Error('Image unavailable'));
    img.src = url;
  });
}
async function updateGallery() {
  if (!archive || !archive.cases[activeCase]) return;
  const ticket = ++galleryRequest;
  const item = archive.cases[activeCase];
  const method = activeMethod;
  const status = document.getElementById('case-status');
  gallery.setAttribute('aria-busy', 'true');
  status.textContent = 'Loading matched images…';
  try {
    await Promise.all([item.input, item.methods[method], item.reference].map(preloadImage));
    if (ticket !== galleryRequest) return;
    const input = document.getElementById('paired-input');
    const output = document.getElementById('paired-output');
    const reference = document.getElementById('paired-reference');
    input.src = item.input;
    output.src = item.methods[method];
    reference.src = item.reference;
    input.alt = `${item.label}, ${item.archive_id}, controlled occlusion input`;
    output.alt = `${item.label}, ${item.archive_id}, saved ${methodNames[method]} output`;
    reference.alt = `${item.label}, ${item.archive_id}, matched unoccluded reference`;
    document.getElementById('paired-method-label').textContent = `${methodNames[method]} · archived output`;
    for (const button of caseButtons) button.setAttribute('aria-pressed', String(Number(button.dataset.case) === activeCase));
    for (const button of methodButtons) button.setAttribute('aria-pressed', String(button.dataset.method === method));
    status.textContent = `${item.label} · archive ${item.archive_id} · all three panels share the same sample ID.`;
  } catch {
    if (ticket === galleryRequest) status.textContent = 'Images could not be loaded. The previous matched case is still shown.';
  } finally {
    if (ticket === galleryRequest) gallery.setAttribute('aria-busy', 'false');
  }
}
for (const button of caseButtons) button.addEventListener('click', () => {
  activeCase = Number(button.dataset.case);
  return updateGallery();
});
for (const button of methodButtons) button.addEventListener('click', () => {
  activeMethod = button.dataset.method;
  return updateGallery();
});

document.getElementById('copy-command').addEventListener('click', async () => {
  const text = document.getElementById('commands').textContent.trim();
  const status = document.getElementById('copy-status');
  try {
    if (!navigator.clipboard) throw new Error('Clipboard not available');
    await navigator.clipboard.writeText(text);
    status.textContent = 'Commands copied. Run them from the repository root.';
  } catch {
    const selection = window.getSelection();
    const range = document.createRange();
    range.selectNodeContents(document.getElementById('commands'));
    selection.removeAllRanges(); selection.addRange(range);
    status.textContent = 'Commands selected. Use your browser’s Copy command.';
  }
});

/* On a project GitHub Pages URL, infer the actual owner/repository. No fake URL. */
const repoLink = document.getElementById('repo-link');
if (location.hostname.endsWith('.github.io')) {
  const owner = location.hostname.slice(0,-10);
  const project = location.pathname.split('/').filter(Boolean)[0];
  if (/^[a-z0-9-]+$/i.test(owner) && project && /^[\w.-]+$/.test(project)) {
    repoLink.href = `https://github.com/${owner}/${project}`;
    repoLink.textContent = 'View the repository';
  }
}
