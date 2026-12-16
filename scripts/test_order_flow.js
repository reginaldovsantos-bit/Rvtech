const assert = require('node:assert/strict');
const fs = require('node:fs');
const vm = require('node:vm');
const html = fs.readFileSync(process.argv[2] || 'app/src/main/assets/index.html', 'utf8');
const scripts = [...html.matchAll(/<script\b([^>]*)>([\s\S]*?)<\/script>/gi)].filter(x => !/\bsrc\s*=/.test(x[1]) && x[2].trim());
for (let i = 0; i < scripts.length; i++) new vm.Script(scripts[i][2], { filename: `inline-${i + 1}.js` });
console.log(`PASS: sintaxe dos ${scripts.length} scripts JavaScript inline.`);
function extract(name) {
  const token = `function ${name}(`, start = html.indexOf(token);
  assert.notEqual(start, -1, `Function ${name} ausente`);
  const b = html.indexOf('{', start); let depth = 0, quote = null, esc = false;
  for (let i = b; i < html.length; i++) {
    const c = html[i];
    if (quote) { if (esc) esc = false; else if (c === '\\') esc = true; else if (c === quote) quote = null; continue; }
    if (c === "'" || c === '"' || c === '`') { quote = c; continue; }
    if (c === '{') depth++;
    else if (c === '}' && --depth === 0) return html.slice(start, i + 1);
  }
  throw new Error(`Função ${name} sem fechamento`);
}
const alerts = [], elements = [];
const ctx = vm.createContext({
  console, Date, Math, Number, String, JSON, RegExp,
  alert: x => { alerts.push(String(x)); }, confirm: () => true, canEditData: () => true,
  userProfile: { name: 'Técnico Teste' }, cloudUser: null, KEY: 'test', editingStopId: null,
  elements: {}, document: { createElement: () => ({ value: '', type: '', id: '' }), body: { appendChild: e => { elements.push(e); ctx.elements[e.id] = e; } } },
  $: id => ctx.elements[id] || null, localStorage: { setItem() {} },
  rvtecShiftAt: () => 'Turno A',
  rvtecOrderLog: (o, event, detail) => { o.history = o.history || []; o.history.unshift({ at: new Date().toISOString(), event, detail }); },
  rvtecStockMove: (type, p, qty, extra) => { ctx.db.stockMovements = ctx.db.stockMovements || []; ctx.db.stockMovements.push({ type, stockId: p.id, qty, ...extra }); },
  rvtecStockRebuildParts: o => { o.parts = (o.partsNotes || '') + ((o.stockUsage || []).map(u => `${u.qty} × ${u.name}`).join('\n')); },
  save: () => { ctx.saves = (ctx.saves || 0) + 1; },
  rvtecRenderOrders() {}, rvtecRenderApontamentos() {}, renderTechnicalMemory() {}, renderStock() {}, render() {}, tab() {},
  db: { orders: [], stops: [], stock: [], diagnostics: [], technicalMemory: [], stockMovements: [] }, saves: 0
});
for (const n of ['rvtecOrderIsActive','rvtecOrderIsAccepted','rvtecActiveOrdersForMachine','rvtecMachineState','rvtecApLocal','rvtecApParseDate','rvtecApRead','rvtecCloseSimpleOrder','rvtecCloseFromApontamento','finishStop','rvtecCreateOrderFromStop','rvtecStartFromApontamento']) vm.runInContext(extract(n), ctx, { filename: n });
function seed({ stop = true, stock = false } = {}) {
  const start = '2026-12-16T00:00:00.000Z', stopStart = '2026-12-15T23:50:00.000Z', end = '2026-12-16T00:20:00.000Z';
  const part = stock ? { id: 'P1', name: 'Contator', code: 'C1', qty: 4, active: true } : null;
  ctx.db = { orders: [{ id: 'OS1', machine: 8, stopId: stop ? 'S1' : null, status: 'Em atendimento', startedAt: start, serviceStartAt: start, machineStopped: stop, downtimeStartAt: stop ? stopStart : null, technician: 'Técnico Teste', activeApontamentoId: 'AP1', apontamentos: [{ id: 'AP1', status: 'parcial' }], history: [] }], stops: stop ? [{ id: 'S1', machine: 8, orderId: 'OS1', start: stopStart, end: null, status: 'Aberta' }] : [], stock: part ? [part] : [], diagnostics: [], technicalMemory: [], stockMovements: [] };
  ctx.elements = {}; elements.length = 0; ctx.saves = 0;
  return { start, stopStart, end, part };
}
function setSimpleFields(solution = 'Contator substituído', stockId = '', qty = '0') {
  ctx.elements = {
    apSimpleSolution_OS1: { value: solution }, apSimpleParts_OS1: { value: '' }, apSimpleTests_OS1: { value: 'Teste aprovado' },
    apSimpleStock_OS1: { value: stockId }, apSimpleStockQty_OS1: { value: qty }
  };
}

// 1. Apontamentos uses the single advanced close path and synchronizes OS + linked stop.
let d = seed({ stop: true, stock: true }); setSimpleFields('Contator substituído e testado', 'P1', '1');
assert.equal(vm.runInContext("rvtecCloseSimpleOrder('OS1')", ctx), undefined);
let o = ctx.db.orders[0], st = ctx.db.stops[0];
assert.equal(o.status, 'Concluída'); assert.equal(st.status, 'Finalizada'); assert.equal(st.machineReleased, true);
assert.equal(o.downtimeMinutes, Math.max(0, Math.round((new Date(st.end) - new Date(st.start)) / 60000))); assert.equal(o.apontamentos.length, 1); assert.equal(o.apontamentos[0].status, 'concluido');
assert.equal(ctx.db.stock[0].qty, 3); assert.equal(o.stockUsage.length, 1); assert.equal(ctx.db.diagnostics.length, 1); assert.equal(ctx.db.technicalMemory.length, 1);
assert.equal(vm.runInContext('rvtecMachineState(8).key', ctx), 'green'); assert.equal(ctx.saves, 1);
const logCount = o.history.length; vm.runInContext("rvtecCloseSimpleOrder('OS1')", ctx);
assert.equal(ctx.db.stock[0].qty, 3); assert.equal(o.stockUsage.length, 1); assert.equal(o.apontamentos.length, 1); assert.equal(o.history.length, logCount);

// 2. A single unlinked open stop on the same machine is adopted and closed, not left orphaned.
d = seed({ stop: false }); ctx.db.stops.push({ id: 'S2', machine: 8, start: d.stopStart, end: null, status: 'Aberta' });
ctx.db.orders[0].machineStopped = false; setSimpleFields(); vm.runInContext("rvtecCloseSimpleOrder('OS1')", ctx);
assert.equal(ctx.db.orders[0].status, 'Concluída'); assert.equal(ctx.db.orders[0].machineStopped, true);
assert.equal(ctx.db.orders[0].stopId, 'S2'); assert.equal(ctx.db.stops[0].status, 'Finalizada');

// 3. Ambiguous duplicate stops block closure without changing the OS.
d = seed({ stop: true }); ctx.db.stops.push({ id: 'S2', machine: 8, orderId: 'OS1', start: d.stopStart, end: null, status: 'Aberta' });
setSimpleFields(); vm.runInContext("rvtecCloseSimpleOrder('OS1')", ctx);
assert.equal(ctx.db.orders[0].status, 'Em atendimento'); assert.equal(ctx.saves, 0); assert.match(alerts.at(-1), /mais de uma parada/);

// 4. Insufficient stock blocks closure before changing OS or stop.
d = seed({ stop: true, stock: true }); ctx.db.stock[0].qty = 0; setSimpleFields('Troca de contator', 'P1', '1');
vm.runInContext("rvtecCloseSimpleOrder('OS1')", ctx);
assert.equal(ctx.db.orders[0].status, 'Em atendimento'); assert.equal(ctx.db.stops[0].end, null); assert.equal(ctx.saves, 0);

// 5. A stop cannot be released independently while its OS is active.
d = seed({ stop: true }); vm.runInContext("finishStop('S1')", ctx);
assert.equal(ctx.db.stops[0].end, null); assert.match(alerts.at(-1), /Encerre a OS/);

// 6. Creating an OS from a stop reuses the active machine OS instead of duplicating it.
d = seed({ stop: true }); ctx.db.orders[0].stopId = null; ctx.db.stops[0].orderId = null;
vm.runInContext("rvtecCreateOrderFromStop('S1')", ctx);
assert.equal(ctx.db.orders.length, 1); assert.equal(ctx.db.orders[0].stopId, 'S1'); assert.equal(ctx.db.stops[0].orderId, 'OS1');

// 7. Starting an existing OS attaches the only open stop to it.
d = seed({ stop: true }); ctx.db.orders[0].stopId = null; ctx.db.orders[0].startedAt = null; ctx.db.orders[0].serviceStartAt = null; ctx.db.orders[0].status = 'Aberta'; ctx.db.stops[0].orderId = null;
vm.runInContext("rvtecStartFromApontamento('OS1')", ctx);
assert.equal(ctx.db.orders.length, 1); assert.equal(ctx.db.orders[0].stopId, 'S1'); assert.equal(ctx.db.stops[0].orderId, 'OS1');
console.log('PASS: encerramento único, histórico sem repetição, vínculo de parada, bloqueio de liberação indevida, OS sem duplicidade e estoque validado.');