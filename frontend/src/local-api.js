let worker;
let next=0;
const pending=new Map();
export function localApi(path,body) {
  if(!worker){
    worker=new Worker('/mobile-worker.js');
    worker.onmessage=({data})=>{
      const entry=pending.get(data.id);
      pending.delete(data.id);
      if(data.error) entry.reject(Error(data.error)); else entry.resolve(data.value);
    };
    worker.onerror=()=>{
      for(const entry of pending.values()) entry.reject(Error('No se pudo iniciar el almacenamiento local.'));
      pending.clear(); worker.terminate(); worker=undefined;
    };
  }
  const now=new Date();
  const fecha=new Date(now.getTime()-now.getTimezoneOffset()*60000).toISOString().slice(0,10);
  return new Promise((resolve,reject)=>{
    const id=++next;
    pending.set(id,{resolve,reject});
    worker.postMessage({id,path,body,fecha});
  });
}
