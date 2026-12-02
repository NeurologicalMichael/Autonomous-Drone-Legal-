const fs = require('node:fs/promises');
const path = require('node:path');
const { chromium } = require('C:/Users/micha/.cache/codex-runtimes/codex-primary-runtime/dependencies/node/node_modules/playwright');
(async()=>{
  const browser = await chromium.launch({headless:true,executablePath:'C:/Program Files/Google/Chrome/Application/chrome.exe'});
  const page = await browser.newPage();
  const errors=[];
  page.on('pageerror',error=>errors.push(error.message));
  const report=[];
  for(const width of [736,320]){
    for(const colorScheme of ['light','dark']){
      await page.setViewportSize({width,height:1100});
      await page.emulateMedia({colorScheme});
      await page.goto('file:///'+path.resolve(__dirname,'pcb-preview.html').replaceAll('\\','/'));
      const frame=page.frameLocator('iframe');
      await frame.locator('#drone-board-canvas').waitFor();
      if(width===736&&colorScheme==='light'){
        const choices=await frame.locator('#drone-part-select option').evaluateAll(items=>items.map(e=>e.value));
        for(const choice of choices){await frame.locator('#drone-part-select').selectOption(choice);const text=await frame.locator('#drone-part-detail').innerText();if(!text||text.includes('undefined'))throw Error('Missing component explanation: '+choice)}
      }
      await frame.locator('#drone-part-select').selectOption('C4');
      const detail=await frame.locator('#drone-part-detail').innerText();
      const bounds=await frame.locator('#drone-revb-study').evaluate(e=>({width:e.clientWidth,scrollWidth:e.scrollWidth,canvasHeight:e.querySelector('canvas').clientHeight}));
      if(!detail.startsWith('C4 · 100 nF')||bounds.scrollWidth>bounds.width)throw Error('PCB interaction or horizontal overflow at '+width);
      await page.screenshot({path:path.resolve(__dirname,`pcb-map-${width}-${colorScheme}.png`),fullPage:true});
      report.push({width,colorScheme,bounds,selection:'C4',detail});
    }
  }
  if(errors.length)throw Error(errors.join('\n'));
  await browser.close();
  console.log(JSON.stringify(report));
})().catch(error=>{console.error(error);process.exit(1)});
