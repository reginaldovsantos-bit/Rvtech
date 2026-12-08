#!/usr/bin/env node
const fs = require('node:fs');
const vm = require('node:vm');
const assert = require('node:assert/strict');

const htmlPath = process.argv[2];
if (!htmlPath) throw new Error('Informe o caminho do index.html gerado.');
const html = fs.readFileSync(htmlPath, 'utf8');

function extract(name) {
  const start = html.indexOf(`function ${name}(`);
  if (start < 0) throw new Error('Função não encontrada: ' + name);
  const next = html.indexOf('\nfunction ', start + 10);
  return html.slice(start, next < 0 ? undefined : next);
}

function makeContext() {
  const alerts = [];
  const values = {};
  const context = {
    db: { orders: [], stops: [] },
    alerts,
    alert: message => alerts.push(String(message)),
    confirm: () => true,
    save: () => {},
    render: () => {},
    rvtecRenderOrders: () => {},
    rvtecRenderApontamentos: () => {},
    rvtecOrderLog: () => {},
    canEditData: () => true,
    userProfile: { name: 'Técnico de teste' },
    cloudUser: { email: 'teste@rvtec.local' },
    editingStopId: null,
    KEY: 'rvtec-test',
    localStorage: { setItem: () => {} },
    $: id => ({ value: values[id] ?? '' })
  };
  return { context, alerts, values };
}

function loadFunction(name, context) {
  vm.runInNewContext(extract(name), context, { timeout: 1000 });
}

// OS aberta impede liberação manual da parada.
{
  const { context, alerts } = makeContext();
  context.db.stops = [{ id: 1, start: '2026-12-08T10:00:00Z' }];
  context.db.orders = [{ id: 7, stopId: 1, status: 'Em atendimento' }];
  loadFunction('finishStop', context);
  context.finishStop(1);
  assert.equal(context.db.stops[0].end, undefined);
  assert.ok(alerts.some(message => message.includes('OS em aberto')));
}

// OS concluída sem acento permite liberação manual e grava duração.
{
  const { context } = makeContext();
  context.db.stops = [{ id: 1, start: '2026-12-08T10:00:00Z' }];
  context.db.orders = [{ id: 7, stopId: 1, status: 'concluida' }];
  loadFunction('finishStop', context);
  context.finishStop(1);
  assert.ok(context.db.stops[0].end);
  assert.equal(context.db.stops[0].machineReleased, true);
  assert.ok(context.db.orders[0].downtimeMinutes >= 0);
}

// Edição não pode liberar a máquina enquanto a OS estiver aberta.
{
  const { context, alerts, values } = makeContext();
  context.db.stops = [{ id: 1, start: '2026-12-08T10:00:00Z' }];
  context.db.orders = [{ id: 7, stopId: 1, status: 'Aberta' }];
  Object.assign(values, {
    editStartDate: '2026-12-08', editStartTime: '10:00',
    editEndDate: '2026-12-08', editEndTime: '11:00',
    editStopCause: 'Falha', editStopSolution: 'Teste'
  });
  loadFunction('saveStopEdit', context);
  context.saveStopEdit(1);
  assert.equal(context.db.stops[0].end, undefined);
  assert.ok(alerts.some(message => message.includes('OS vinculada')));
}

// Edição reconhece status concluído mesmo sem acento.
{
  const { context, values } = makeContext();
  context.db.stops = [{ id: 1, start: '2026-12-08T10:00:00Z' }];
  context.db.orders = [{ id: 7, stopId: 1, status: 'concluida' }];
  Object.assign(values, {
    editStartDate: '2026-12-08', editStartTime: '10:00',
    editEndDate: '2026-12-08', editEndTime: '11:00',
    editStopCause: 'Falha', editStopSolution: 'Teste'
  });
  loadFunction('saveStopEdit', context);
  context.saveStopEdit(1);
  assert.ok(context.db.stops[0].end);
  assert.equal(context.db.stops[0].machineReleased, true);
}

// Encerramento geral da OS fecha a parada ligada e registra a liberação.
{
  const { context } = makeContext();
  context.db.orders = [{
    id: 7, stopId: 1, status: 'Em atendimento',
    startedAt: '2026-12-08T10:00:00Z', technician: 'Técnico de teste'
  }];
  context.db.stops = [{ id: 1, orderId: 7, start: '2026-12-08T10:00:00Z' }];
  context.$ = id => ({ value: id === 'rvwork7' ? 'Troca de sensor' : id === 'rvdiag7' ? 'Sensor defeituoso' : '' });
  loadFunction('rvtecFinishOrder', context);
  context.rvtecFinishOrder(7);
  assert.equal(context.db.orders[0].status, 'Concluída');
  assert.ok(context.db.stops[0].end);
  assert.equal(context.db.stops[0].machineReleased, true);
  assert.equal(context.db.stops[0].orderId, 7);
}

// Fechamento pelo Apontamento simplificado encerra a parada e mantém a OS no histórico.
{
  const { context, values } = makeContext();
  context.db.orders = [{
    id: 9, stopId: 2, status: 'Em atendimento',
    startedAt: '2026-12-08T10:00:00Z', technician: 'Técnico de teste'
  }];
  context.db.stops = [{
    id: 2, orderId: 9, start: '2026-12-08T10:00:00Z', cause: 'Falha elétrica'
  }];
  Object.assign(values, {
    apSimpleSolution_9: 'Substituído sensor e testado',
    apSimpleParts_9: '', apSimpleTests_9: 'Teste aprovado',
    apSimpleStock_9: '', apSimpleStockQty_9: ''
  });
  loadFunction('rvtecCloseSimpleOrder', context);
  context.rvtecCloseSimpleOrder(9);
  assert.equal(context.db.orders.length, 1);
  assert.equal(context.db.orders[0].status, 'Concluída');
  assert.ok(context.db.stops[0].end);
  assert.equal(context.db.stops[0].machineReleased, true);
  assert.equal(context.db.stops[0].orderId, 9);
  assert.ok(context.db.orders[0].downtimeMinutes >= 0);
}

console.log('PASS: 6 testes funcionais das regras OS/Paradas.');

