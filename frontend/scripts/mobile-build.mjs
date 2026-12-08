import {copyFile, mkdir, readFile, writeFile} from 'node:fs/promises';
import {createHash} from 'node:crypto';
import {fileURLToPath} from 'node:url';
process.chdir(fileURLToPath(new URL('..',import.meta.url)));
const dest='public/runtime';
await mkdir(dest,{recursive:true});
const src='node_modules/pyodide/';
for(const name of ['pyodide.js','pyodide.asm.js','pyodide.asm.wasm','python_stdlib.zip','pyodide-lock.json'])
  await copyFile(src+name,dest+'/'+name);
const lock=JSON.parse(await readFile(src+'pyodide-lock.json'));
for(const name of ['sqlite3','hashlib','openssl']){
  const {file_name,sha256}=lock.packages[name];
  const path=dest+'/'+file_name;
  const valid=bytes=>createHash('sha256').update(bytes).digest('hex')===sha256;
  if(await readFile(path).then(valid,()=>false)) continue;
  const response=await fetch('https://cdn.jsdelivr.net/pyodide/v'+lock.info.version+'/full/'+file_name);
  if(!response.ok) throw Error('No se pudo preparar '+name+' '+response.status);
  const bytes=Buffer.from(await response.arrayBuffer());
  if(!valid(bytes)) throw Error('Hash incorrecto: '+name);
  await writeFile(path,bytes);
}
for(const name of ['__init__','datos','familia','medidas','seguridad','movil'])
  await copyFile('../src/mi_rio/'+name+'.py',dest+'/'+name+'.py');
