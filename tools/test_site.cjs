/* DOM-contract tests for the static page. Run with Node.js 18+; no packages. */
const assert = require('node:assert/strict');
const fs = require('node:fs');
const path = require('node:path');
const vm = require('node:vm');
const source = fs.readFileSync(path.join(__dirname, '../docs/app.js'), 'utf8');
const html = fs.readFileSync(path.join(__dirname, '../docs/index.html'), 'utf8');
const resultsSource = fs.readFileSync(path.join(__dirname, '../docs/results-data.js'), 'utf8');
const ids = [...html.matchAll(/\bid="([^"]+)"/g)].map(match => match[1]);
assert.equal(new Set(ids).size, ids.length, 'HTML IDs must be unique');
for (const match of source.matchAll(/getElementById\('([^']+)'\)/g)) {
  assert.ok(ids.includes(match[1]), `Missing interaction target: ${match[1]}`);
}
for (const match of html.matchAll(/href="#([^"\s]+)"/g)) {
  assert.ok(ids.includes(match[1]), `Missing section: ${match[1]}`);
}

function setup(hostname = 'localhost', pathname = '/', clipboardAvailable = true) {
  const elements = new Map();
  const selections = [];
  let copied = null;
  function element(id) {
    if (!elements.has(id)) elements.set(id, {
      value: id === 'compare-range' ? '50' : id === 'risk-range' ? '25' : '',
      textContent: id === 'commands' ? '  python -m endosta demo --output outputs/demo  ' : '',
      style: { setProperty(key, value) { this[key] = value; } },
      attributes: {}, setAttribute(key, value) { this.attributes[key] = value; },
      handlers: {}, addEventListener(event, fn) { this.handlers[event] = fn; }
    });
    return elements.get(id);
  }
  const caseButtons = Array.from({length:6}, (_, index) => Object.assign(element(`case-button-${index}`), {dataset:{case:String(index)}}));
  const methodButtons = ['endosta','telea','ns','lama'].map(method => Object.assign(element(`method-button-${method}`), {dataset:{method}}));
  class LoadedImage { set src(value) { this.url=value; this.onload(); } }
  const context = {
    Image: LoadedImage,
    document: {
      getElementById: element,
      querySelectorAll: selector => selector === '[data-case]' ? caseButtons : methodButtons,
      querySelector: () => element('paired-gallery'),
      createRange: () => ({ selectNodeContents(target) { selections.push(target); } })
    },
    navigator: clipboardAvailable ? { clipboard: { async writeText(text) { copied = text; } } } : {},
    window: { getSelection: () => ({ removeAllRanges() {}, addRange() {} }) },
    location: { hostname, pathname }
  };
  vm.runInNewContext(resultsSource, context);
  vm.runInNewContext(source, context);
  return { element, selections, caseButtons, methodButtons, results:context.window.ENDOSTA_RESULTS, copied: () => copied };
}

(async () => {
  const site = setup();
  for (const value of ['0', '50', '100']) {
    site.element('compare-range').value = value;
    site.element('compare-range').handlers.input();
    assert.equal(site.element('comparison').style['--split'], `${value}%`);
    assert.equal(site.element('compare-value').value, `${value}%`);
  }
  for (const [risk, kernel] of [[0,3],[17,3],[18,5],[34,5],[35,7],[100,7]]) {
    site.element('risk-range').value = String(risk);
    site.element('risk-range').handlers.input();
    assert.equal(site.element('kernel-value').textContent, `${kernel} × ${kernel}`);
  }
  await site.element('copy-command').handlers.click();
  assert.equal(site.copied(), 'python -m endosta demo --output outputs/demo');
  assert.match(site.element('copy-status').textContent, /copied/);
  const fallback = setup('localhost', '/', false);
  await fallback.element('copy-command').handlers.click();
  assert.equal(fallback.selections.length, 1);
  assert.match(fallback.element('copy-status').textContent, /selected/);
  const pages = setup('example-owner.github.io', '/endo-sta-portfolio/');
  assert.equal(pages.element('repo-link').href, 'https://github.com/example-owner/endo-sta-portfolio');
  assert.equal(site.element('repo-link').href, undefined);
  for (let index=0;index<6;index++) {
    await site.caseButtons[index].handlers.click();
    for (const button of site.methodButtons) {
      await button.handlers.click();
      const item=site.results.cases[index];
      assert.equal(site.element('paired-input').src,item.input);
      assert.equal(site.element('paired-output').src,item.methods[button.dataset.method]);
      assert.equal(site.element('paired-reference').src,item.reference);
      assert.match(site.element('case-status').textContent,new RegExp(item.archive_id));
      assert.equal(site.element('paired-gallery').attributes['aria-busy'],'false');
    }
  }
  console.log('Site interaction contracts: PASS (sliders, copy, Pages URL, all 24 case/method combinations)');
})().catch(error => { console.error(error); process.exitCode = 1; });
