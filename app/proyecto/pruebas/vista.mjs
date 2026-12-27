import {chromium} from 'playwright-core'
import {resolve} from 'node:path'
import {pathToFileURL} from 'node:url'
export async function testPage(test,options={}){
  const browser=await chromium.launch({channel:'chrome',headless:true,args:['--enable-unsafe-swiftshader']})
  try{
    const page=await browser.newPage({viewport:{width:1440,height:900},...options})
    const errors=[]
    page.on('console',m=>{if(m.type()==='error')errors.push(m.text()); if(m.type()!=='log')console.log(m.type(),m.text().slice(-1100))})
    page.on('pageerror',e=>{errors.push(e.message);console.log(e)})
    await page.goto(pathToFileURL(resolve('../Vilanova.html')).href,{waitUntil:'domcontentloaded'})
    await page.locator('#hud').waitFor({state:'visible',timeout:20000})
    const shot=async name=>await page.screenshot({path:'pruebas/capturas/'+name+'.jpg',type:'jpeg',quality:90,timeout:14000})
    await test(page,shot)
    if(errors.length)throw Error(errors.join('\n'))
  }finally{await browser.close()}
}
if(process.argv[1].endsWith('vista.mjs'))await testPage(async (page,shot)=>{
  await shot('vista')
  await page.keyboard.press('m')
  await page.waitForTimeout(500)
  await shot('mapa')
})
