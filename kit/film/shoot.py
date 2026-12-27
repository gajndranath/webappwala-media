import asyncio,sys
from playwright.async_api import async_playwright
ts=[float(x) for x in sys.argv[1].split(',')]
async def main():
  async with async_playwright() as p:
    b=await p.chromium.launch(channel='chrome',args=['--allow-file-access-from-files']);g=await b.new_page(viewport={'width':1080,'height':1920});g.on('pageerror',lambda e:print('ERR',e))
    await g.goto('file://'+__import__('os').getcwd()+'/film.html?n=2');await g.evaluate('ready')
    for i,t in enumerate(ts):await g.evaluate(f'render({t})');await g.screenshot(path=f't{i:02d}.jpg',type='jpeg',quality=90)
    await b.close()
asyncio.run(main())
