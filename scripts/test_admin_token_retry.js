const fs = require('node:fs');
const vm = require('node:vm');
const assert = require('node:assert/strict');
const source = fs.readFileSync('src/main/resources/web/assets/legacy.js', 'utf8');
const start = source.indexOf('    async function api(path, data) {');
const end = source.indexOf('    async function action(button, fn) {', start);
assert(start >= 0 && end > start, 'actual api function must exist');
const apiSource = source.slice(start, end);
function setup({renewed = 'new', rootOk = true, concurrent = false} = {}) {
  const calls = [];
  let context;
  const fetch = async (url, options) => {
    calls.push({url, method: options?.method ?? 'GET', token: options?.headers?.['X-Lan-Token']});
    if (url === '/') return {ok: rootOk, text: async () => '<html></html>'};
    if (concurrent && calls.length === 1) vm.runInContext('TOKEN="new"', context);
    const ok = options.headers['X-Lan-Token'] === 'new';
    return {ok, status: ok ? 200 : 403, json: async () => ok ? {frames: 1} : {error: 'forbidden'}};
  };
  class Parser { parseFromString() { return {querySelector: () => renewed ? {content: renewed} : null}; } }
  context = vm.createContext({fetch, DOMParser: Parser, URLSearchParams});
  vm.runInContext('let TOKEN="old";\n' + apiSource + '\nglobalThis.callApi=api;globalThis.getToken=()=>TOKEN;', context);
  return {context, calls};
}
(async () => {
  let t=setup(); assert.equal((await t.context.callApi('replay/frames?id=test')).frames,1); assert.deepEqual(t.calls.map(x=>x.url),['/api/replay/frames?id=test','/','/api/replay/frames?id=test']); assert.equal(t.context.getToken(),'new');
  t=setup({concurrent:true}); assert.equal((await t.context.callApi('replay')).frames,1); assert.deepEqual(t.calls.map(x=>x.url),['/api/replay','/api/replay']);
  t=setup(); await assert.rejects(t.context.callApi('settings',{x:'1'}),/forbidden/); assert.equal(t.calls.length,1); assert.equal(t.calls[0].method,'POST');
  t=setup({renewed:'old'}); await assert.rejects(t.context.callApi('replay'),/forbidden/); assert.deepEqual(t.calls.map(x=>x.url),['/api/replay','/']);
  t=setup({rootOk:false}); await assert.rejects(t.context.callApi('replay'),/forbidden/); assert.equal(t.calls.length,2);
  console.log('PASS: GET renews once; concurrent renewal is used; POST is not retried; unchanged or unavailable token stays denied (5 cases).');
})().catch(e=>{console.error(e);process.exitCode=1;});
