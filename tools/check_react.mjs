import fs from 'fs';
import { transformSync } from 'esbuild';
import { JSDOM } from 'jsdom';
const dom = new JSDOM('<!doctype html><div id="root"></div>', { url: 'http://localhost/' });
Object.assign(globalThis, { window: dom.window, document: dom.window.document, HTMLElement: dom.window.HTMLElement, Node: dom.window.Node });
globalThis.IS_REACT_ACT_ENVIRONMENT = true;
const React = await import('react');
const { renderToString } = await import('react-dom/server');
const { createRoot } = await import('react-dom/client');
const { act } = React;
const lessons = JSON.parse(fs.readFileSync('lessons.json', 'utf8'));
fs.mkdirSync('tmp', { recursive: true });
let fail = 0;
async function load(id, code) {
  const out = transformSync(code, { loader: 'jsx', jsx: 'automatic', format: 'esm' }).code;
  const f = `./tmp/l${id}.mjs`; fs.writeFileSync(f, out);
  return (await import(f + '?' + Date.now())).default;
}
async function mount(App, props = {}) {
  const el = document.createElement('div'); document.body.append(el);
  const root = createRoot(el);
  await act(async () => root.render(React.createElement(App, props)));
  return { el, root };
}
const logs = []; const origLog = console.log;
for (const l of lessons) {
  if (!l.play && l.id === 5) continue;
  let App;
  try { App = await load(l.id, l.code); } catch (e) { origLog('COMPILE FAIL', l.id, e.message); fail++; continue; }
  const t = l.test;
  try {
    if (t.html !== undefined) {
      const html = renderToString(React.createElement(App)).replace(/^(<link rel="preload"[^>]*>)+/, '');
      if (html !== t.html) { origLog('HTML MISMATCH', l.id, '\n got:', html, '\nwant:', t.html); fail++; }
    } else { renderToString(React.createElement(App)); }
    if (t.clickText) {
      for (const [sel, want] of t.clickText) {
        const { el } = await mount(App);
        await act(async () => el.querySelector(sel).click());
        if (!el.textContent.includes(want)) { origLog('CLICK MISMATCH', l.id, el.textContent, 'want', want); fail++; }
      }
    }
    if (t.clicks) {
      for (const [sel, want] of t.clicks) {
        const { el } = await mount(App);
        logs.length = 0; console.log = (...a) => logs.push(a.join(' '));
        await act(async () => el.querySelector(sel).click());
        console.log = origLog;
        if (JSON.stringify(logs) !== JSON.stringify(want)) { origLog('LOG MISMATCH', l.id, logs, want); fail++; }
      }
    }
    if (t.effectLog) {
      logs.length = 0; console.log = (...a) => logs.push(a.join(' '));
      const { el } = await mount(App);
      await act(async () => el.querySelector('button').click());
      console.log = origLog;
      if (JSON.stringify(logs) !== JSON.stringify(t.effectLog)) { origLog('EFFECT MISMATCH', l.id, logs, t.effectLog); fail++; }
    }
  } catch (e) { console.log = origLog; origLog('RUNTIME FAIL', l.id, e.message); fail++; }
}
origLog('checked', lessons.length, 'fail', fail);
