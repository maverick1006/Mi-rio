// Avisos de la pestaña: no se guardan ni generan notificaciones del sistema.
export function createReminders({ schedule = setTimeout, cancel = clearTimeout, notify, allowed }) {
  const pending = new Map();
  return {
    set(pid, minutes) {
      if (!Number.isInteger(minutes) || minutes < 0 || minutes > 720) throw new Error('Usa entre 0 y 720 minutos.');
      if (pending.has(pid)) cancel(pending.get(pid).timer);
      pending.delete(pid);
      if (minutes) {
        const entry = {};
        pending.set(pid, entry);
        entry.timer = schedule(async () => {
          try {
            const permitted = await allowed(pid);
            if (pending.get(pid) === entry && permitted) notify();
          } catch { /* Sin permiso verificado, no avisar. */ }
          finally { if (pending.get(pid) === entry) pending.delete(pid); }
        }, minutes * 60000);
      }
    },
    clear() { for (const entry of pending.values()) cancel(entry.timer); pending.clear(); },
  };
}
