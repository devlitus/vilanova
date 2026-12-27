import {createServer} from 'node:http'
import {readFile} from 'node:fs/promises'
import {fileURLToPath} from 'node:url'

const host='127.0.0.1'
const port=4178
const page=fileURLToPath(new URL('../../Vilanova.html',import.meta.url))
const routes=new Set(['/','/index.html','/Vilanova.html','/proyecto/src/index.html'])
const server=createServer(async (req,res)=>{
  if(!['GET','HEAD'].includes(req.method) || !routes.has(req.url.split('?')[0])){
    res.writeHead(404).end()
    return
  }
  try{
    const html=await readFile(page)
    res.writeHead(200,{'Content-Type':'text/html; charset=utf-8','Content-Length':html.length,
      'Cache-Control':'no-store','X-Content-Type-Options':'nosniff'})
    res.end(req.method==='HEAD'?undefined:html)
  }catch{
    res.writeHead(503,{'Content-Type':'text/plain; charset=utf-8'}).end('No se pudo leer Vilanova.html en la carpeta app.')
  }
})
server.on('error',e=>{
  console.error(e.code==='EADDRINUSE'?'El puerto local 4178 ya está ocupado. Comprueba si el paseo ya está en marcha.':e.message)
  process.exitCode=1
})
server.listen(port,host,()=>console.log('Paseo de Vilanova · http://'+host+':'+port+'/   |   Ctrl+C para terminar'))
