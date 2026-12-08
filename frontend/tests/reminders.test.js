import { test } from 'node:test';
import assert from 'node:assert/strict';
import { createReminders } from '../src/reminders.js';

function fixture(allowed = async () => true) {
  let next = 0, notices = 0;
  const queue = new Map();
  const reminders = createReminders({ schedule: (fn, ms) => { queue.set(++next, { fn, ms }); return next; },
    cancel: id => queue.delete(id), allowed, notify: () => notices++ });
  return { reminders, queue, count: () => notices };
}
test('un aviso, reemplazo y cero cancela sin esperar', () => {
  const { reminders, queue } = fixture();
  reminders.set(1, 3);
  assert.equal(queue.get(1).ms, 180000);
  reminders.set(1, 5);
  assert.equal(queue.size, 1);
  assert.equal(queue.get(2).ms, 300000);
  reminders.set(1, 0);
  assert.equal(queue.size, 0);
});
test('avisa una vez y no se reprograma', async () => {
  const { reminders, queue, count } = fixture();
  reminders.set(1, 2);
  const fn = queue.get(1).fn;
  queue.delete(1);
  await fn();
  assert.equal(count(), 1);
  assert.equal(queue.size, 0);
});
test('permiso retirado o error de conexión no avisan', async () => {
  for (const allowed of [async () => false, async () => { throw new Error('offline'); }]) {
    const { reminders, queue, count } = fixture(allowed);
    reminders.set(1, 1);
    await queue.get(1).fn();
    assert.equal(count(), 0);
  }
});
test('cerrar cancela todos los perfiles y entradas inválidas se rechazan', () => {
  const { reminders, queue } = fixture();
  reminders.set(1, 1); reminders.set(2, 2);
  for (const value of [-1, 721, 1.5, '5', NaN]) assert.throws(() => reminders.set(1, value));
  reminders.clear();
  assert.equal(queue.size, 0);
});

for (const action of ['cancelar', 'cerrar', 'reemplazar']) {
  test(`${action} durante la consulta de permiso impide el aviso pendiente`, async () => {
    let resolve;
    const { reminders, queue, count } = fixture(() => new Promise(done => { resolve = done; }));
    reminders.set(1, 1);
    const running = queue.get(1).fn();
    if (action === 'cerrar') reminders.clear();
    else reminders.set(1, action === 'cancelar' ? 0 : 2);
    resolve(true);
    await running;
    assert.equal(count(), 0);
    if (action === 'reemplazar') {
      const replacement = queue.get(2).fn();
      resolve(true);
      await replacement;
      assert.equal(count(), 1);
    }
  });
}
