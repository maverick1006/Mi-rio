import {useState} from 'react';
import {api} from './api.js';

const enc=new TextEncoder();
const dec=new TextDecoder();
async function keyFor(phrase,salt) {
  const raw=await crypto.subtle.importKey('raw',enc.encode(phrase),'PBKDF2',false,['deriveKey']);
  return crypto.subtle.deriveKey({name:'PBKDF2',salt,iterations:600000,hash:'SHA-256'},raw,
    {name:'AES-GCM',length:256},false,['encrypt','decrypt']);
}

export default function FamilyExchange(){
  const [prepared,setPrepared]=useState(null);
  const [snapshot,setSnapshot]=useState(null);
  const [message,setMessage]=useState('');
  const [busy,setBusy]=useState(false);
  async function submit(event){
    event.preventDefault();
    const form=event.currentTarget;
    const phrase=form.elements.secret.value;
    const file=form.elements.file.files[0];
    const importing=event.nativeEvent.submitter.value==='import';
    form.elements.secret.value='';
    setBusy(true);
    try{
      const local=await api('/tutor/resumen',{clave:phrase});
      if(importing){
        if(!file || file.size>2_000_000) throw Error();
        const bytes=new Uint8Array(await file.arrayBuffer());
        if(dec.decode(bytes.slice(0,4))!=='MR01') throw Error();
        const key=await keyFor(phrase,bytes.slice(4,20));
        const plain=await crypto.subtle.decrypt({name:'AES-GCM',iv:bytes.slice(20,32)},key,bytes.slice(32));
        const incoming=JSON.parse(dec.decode(plain));
        if(!Array.isArray(incoming) || !incoming.every(p=>typeof p.nombre==='string' && Array.isArray(p.semana) && p.semana.length===7 && p.semana.every(d=>typeof d.fecha==='string' && typeof d.resumen==='string'))) throw Error();
        setSnapshot(incoming);
        setMessage('Resumen recibido. Puedes consultarlo mientras esta vista esté abierta.');
      }else{
        const summary=local.perfiles.filter(p=>p.perfil.activo).map(p=>({nombre:p.perfil.nombre,semana:p.semana.map(({fecha,resumen})=>({fecha,resumen}))}));
        const salt=crypto.getRandomValues(new Uint8Array(16));
        const iv=crypto.getRandomValues(new Uint8Array(12));
        const cipher=await crypto.subtle.encrypt({name:'AES-GCM',iv},await keyFor(phrase,salt),enc.encode(JSON.stringify(summary)));
        const shared=new File(['MR01',salt,iv,cipher],'resumen.mirio',{type:'application/octet-stream'});
        setPrepared(shared);
        const url=URL.createObjectURL(shared);
        const link=document.createElement('a'); link.href=url; link.download='resumen.mirio'; link.click();
        setTimeout(()=>URL.revokeObjectURL(url),60000);
        setMessage('Resumen preparado. Elige con quién compartir el archivo.');
      }
    }catch{setMessage('Revisa la frase, el archivo y la compatibilidad del dispositivo.');}
    finally{setBusy(false);}
  }
  return <details><summary>Compartir resumen familiar</summary><p>Intercambio opcional de los últimos siete días mediante archivo cifrado. Ambos tutores deben usar la misma frase. Recibir el archivo reemplaza la copia consultada y conserva los registros de cada equipo.</p>
    <form onSubmit={submit}><label className="field">Frase del tutor<input type="password" name="secret" required autoComplete="off"/></label>
    <button className="secondary" disabled={busy} value="export">Guardar resumen cifrado</button>
    <label className="field">Archivo recibido<input type="file" name="file" accept=".mirio"/></label>
    <button className="secondary" disabled={busy} value="import">Leer resumen recibido</button></form>
    <p role="status">{message}</p>{prepared && navigator.canShare?.({files:[prepared]}) && <button className="secondary" onClick={async()=>{try{await navigator.share({files:[prepared]});}catch{setMessage("Se cerró el selector de destino.");}}}>Elegir destino del archivo</button>}{snapshot?.map((p,i)=><section key={i}><h3>{p.nombre}</h3><ul>{p.semana.map(d=><li key={d.fecha}>{d.fecha} · {d.resumen}</li>)}</ul></section>)}</details>;
}
