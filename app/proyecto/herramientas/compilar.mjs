import {build} from 'esbuild'
import {readFileSync as read, writeFileSync} from 'node:fs'
import {gzipSync} from 'node:zlib'
const txt=file=>read(file,'utf8').replace(/^\uFEFF/,'')
const {outputFiles}=await build({
  entryPoints:['src/main.js'],bundle:true,format:'iife',platform:'browser',minify:true,
  write:false,target:'es2022',legalComments:'inline'
})
const assets=['paso.bin','centro.glb','paseante.glb','relieve.bin'].map(file=>
  gzipSync(read('modelos/'+file),{level:6}).toString('base64'))
const code='/*\n'+txt('node_modules/three/LICENSE')+'\n*/\nwindow.assets='+JSON.stringify(assets)+';\n'+outputFiles[0].text
const html=txt('src/plantilla.html.in')
  .replace('/*STYLE*/',()=>txt('src/estilo.css'))
  .replace('/*CODE*/',()=>code.replaceAll('</script','<\\/script'))
writeFileSync('../Vilanova.html',html)
console.log('Vilanova.html', (html.length/1e6).toFixed(2), 'MB')
