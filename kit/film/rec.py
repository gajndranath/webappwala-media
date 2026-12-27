import asyncio,sys,subprocess
from playwright.async_api import async_playwright
a,b,o=int(sys.argv[1]),int(sys.argv[2]),sys.argv[3]
async def main():
  async with async_playwright() as p:
    br=await p.chromium.launch(channel='chrome',args=['--allow-file-access-from-files']);g=await br.new_page(viewport={'width':1080,'height':1920});await g.goto('file://'+__import__('os').getcwd()+'/film.html?n='+sys.argv[4]);await g.evaluate('ready')
    f=subprocess.Popen(f'ffmpeg -v error -y -f image2pipe -framerate 30 -c:v mjpeg -i - -vf noise=alls=5:allf=t,format=yuv420p -c:v libx264 -preset veryfast -crf 17 -color_range tv {o}.tmp.mp4'.split(),stdin=subprocess.PIPE)
    for i in range(a,b):await g.evaluate(f'render({i/30+.001})');f.stdin.write(await g.screenshot(type='jpeg',quality=93))
    f.stdin.close();assert f.wait()==0;subprocess.run(['mv',o+'.tmp.mp4',o])
asyncio.run(main())
