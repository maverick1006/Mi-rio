/* Worker dedicado: Python y SQLite se cargan desde el paquete de la aplicación. */
importScripts('/runtime/pyodide.js');
async function boot() {
  const base = new URL('/runtime/', location.href).href;
  const py = await loadPyodide({indexURL:base});
  await py.loadPackage(['sqlite3','hashlib']);
  py.FS.mkdir('/home/pyodide/mi_rio');
  for (const name of ['__init__','datos','familia','medidas','seguridad','movil']) {
    const response = await fetch(base+name+'.py');
    if (!response.ok) throw Error('No se pudo cargar Python.');
    py.FS.writeFile('/home/pyodide/mi_rio/'+name+'.py', await response.text());
  }
  py.runPython('from mi_rio.datos import ESQUEMA\nfrom mi_rio.movil import ejecutar\nimport sqlite3');
  const storage = await new Promise((resolve,reject) => {
    const req = indexedDB.open('mi-rio-local',1);
    req.onupgradeneeded = () => req.result.createObjectStore('familia');
    req.onsuccess = () => resolve(req.result);
    req.onerror = () => reject(req.error);
  });
  return {py,storage};
}
const ready = boot();
async function run({path,body,fecha}) {
  const {py,storage} = await ready;
  const prev = await new Promise((resolve,reject) => {
    const req = storage.transaction('familia').objectStore('familia').get('actual');
    req.onsuccess = () => resolve(req.result);
    req.onerror = () => reject(req.error);
  });
  const file='/tmp/familia.db';
  py.FS.writeFile(file,prev?.bytes ?? new Uint8Array());
  const call = py.globals.get('ejecutar');
  py.runPython("db=sqlite3.connect('/tmp/familia.db'); db.row_factory=sqlite3.Row; db.executescript(ESQUEMA)");
  const db=py.globals.get('db');
  let result;
  try { result=JSON.parse(call(db,path,JSON.stringify(body ?? {}),fecha)); }
  finally { db.close(); db.destroy(); call.destroy(); }
  if(result.error) throw Error(result.error);
  if(body && path !== '/tutor/resumen') {
    const bytes=py.FS.readFile(file);
    await new Promise((resolve,reject)=>{
      const tx=storage.transaction('familia','readwrite');
      const store=tx.objectStore('familia');
      const req=store.get('actual');
      req.onsuccess=()=>{
        if(req.result?.version !== prev?.version) { tx.abort(); return; }
        store.put({version:(prev?.version ?? 0)+1,bytes},'actual');
      };
      tx.oncomplete=resolve;
      tx.onabort=()=>reject(Error('No se guardó el cambio. Actualiza el día.'));
    });
  }
  return result.value;
}
let queue=Promise.resolve();
onmessage=({data})=>{
  queue=queue.then(async()=>{
    try { postMessage({id:data.id,value:await run(data)}); }
    catch(e) { postMessage({id:data.id,error:e.message}); }
  });
};
