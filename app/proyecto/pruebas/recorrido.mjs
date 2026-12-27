import {testPage} from './vista.mjs'
await testPage(async (page,shot)=>{
  await page.keyboard.press('l')
  await page.waitForTimeout(2600)
  await shot('tarde')
  await page.keyboard.press('l')
  for(let i=2;i<=6;i++){
    await page.keyboard.press(String(i))
    await page.waitForTimeout(900)
    await shot('plaza'+i)
  }
  await page.keyboard.press('1')
  await page.keyboard.press('m')
  await page.click('#navigate')
  await page.waitForTimeout(1100)
  await shot('ruta')
},{viewport:{width:980,height:590}})
await testPage(async (page,shot)=>{
  await shot('movil')
  await page.tap('#openMap')
  await page.waitForTimeout(300)
  await shot('movilMapa')
},{viewport:{width:390,height:844},hasTouch:true,isMobile:true})
