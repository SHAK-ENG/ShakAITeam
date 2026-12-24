import time,sys
from playwright.sync_api import sync_playwright
url=sys.argv[1]; flags=sys.argv[2:] 
with sync_playwright() as p:
    b=p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist']+flags)
    pg=b.new_page(viewport={'width':1080,'height':1920})
    pg.on('console',lambda m:print('CON',m.text))
    pg.on('pageerror',lambda e:print('ERR',e))
    pg.goto(url); pg.wait_for_function('window.ready===true',timeout=60000)
    print(pg.evaluate("(()=>{const g=document.createElement('canvas').getContext('webgl2');const d=g.getExtension('WEBGL_debug_renderer_info');return g.getParameter(d.UNMASKED_RENDERER_WEBGL)})()"))
    for i in range(4):
        t0=time.time(); pg.evaluate(f'render({i*0.1})'); pg.screenshot(path=f'/tmp/gt{i}.png'); print('frame',round(time.time()-t0,2))
    b.close()
