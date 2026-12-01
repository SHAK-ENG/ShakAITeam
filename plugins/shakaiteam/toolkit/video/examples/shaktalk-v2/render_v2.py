# usage: render_v2.py stills OUTDIR f1,f2,... (frames at FPS)   |  render_v2.py frames OUTDIR a z
import sys, os, time
from playwright.sync_api import sync_playwright
URL = 'http://127.0.0.1:8765/build_v2/reel_v2.html'
mode, outdir = sys.argv[1], sys.argv[2]; os.makedirs(outdir, exist_ok=True)
fps = int(os.environ.get('FPS', '60'))
with sync_playwright() as p:
    b = p.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist', '--font-render-hinting=none', '--force-color-profile=srgb'])
    pg = b.new_page(viewport={'width': 1080, 'height': 1920}, device_scale_factor=1)
    pg.on('pageerror', lambda e: print('PAGEERR', e, flush=True))
    pg.on('console', lambda m: print('CON', m.text, flush=True) if m.type in ('error',) else None)
    pg.goto(URL); pg.wait_for_function('window.ready===true', timeout=120000)
    for tt in [0.3, 2.6, 3.2, 4.5, 6.8, 9.6, 12.0, 14.9]: pg.evaluate(f'render({tt})')
    pg.evaluate('document.fonts.ready'); pg.wait_for_timeout(300)
    if mode == 'stills':
        for f in [int(x) for x in sys.argv[3].split(',')]:
            t0 = time.time(); pg.evaluate(f'render({f / fps})'); pg.screenshot(path=f'{outdir}/f{f:04d}.png'); print(f, round(time.time() - t0, 2), flush=True)
    else:
        a, z = int(sys.argv[3]), int(sys.argv[4]); t0 = time.time()
        for f in range(a, z):
            pg.evaluate(f'render({f / fps})'); pg.screenshot(path=f'{outdir}/{f:04d}.jpg', type='jpeg', quality=94)
            if f % 60 == 0: print(f, round(time.time() - t0, 1), flush=True)
    b.close()
