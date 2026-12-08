import { localApi } from './local-api.js';
// No cookies, storage, analytics, external hosts or automatic mutation retries.
export async function api(path, body) {
  if (import.meta.env.MODE === 'mobile') return localApi(path, body);
  let response;
  try {
    response = await fetch(`http://127.0.0.1:8765/api${path}`, {
      method: body === undefined ? 'GET' : 'POST',
      headers: { 'X-Mi-Rio': 'local', ...(body === undefined ? {} : { 'Content-Type': 'application/json' }) },
      body: body === undefined ? undefined : JSON.stringify(body),
      credentials: 'omit', cache: 'no-store',
      signal: AbortSignal.timeout(15000),
    });
  } catch {
    throw new Error('No pudimos conectar con Mi Río. Comprueba que la API local esté abierta. Antes de repetir un registro, actualiza el día.');
  }
  let result;
  try { result = await response.json(); }
  catch { throw new Error('La API no pudo responder. Actualiza el día antes de repetir una acción.'); }
  if (!response.ok) throw new Error(result.detail || 'No se pudo completar la acción.');
  return result;
}
