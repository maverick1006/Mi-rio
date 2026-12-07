// Avisos de la pestaña: no se guardan ni generan notificaciones del sistema.
export function createReminders({ schedule = setTimeout, cancel = clearTimeout, notify, allowed }) {
  const pending = new Map();
  return {
    set(pid, minutes) {
      if (!Number.isInteger(minutes) || minutes < 0 || minutes > 720) throw new Error('Usa entre 0 y 720 minutos.');
      if (pending.has(pid)) cancel(pending.get(pid));
      pending.delete(pid);
      if (minutes) pending.set(pid, schedule(async () => {
        pending.delete(pid);
        try { if (await allowed(pid)) notify(); } catch { /* Sin permiso verificado, no avisar. */ }
      }, minutes * 60000));
    },
    clear() { for (const timer of pending.values()) cancel(timer); pending.clear(); },
  };
}
