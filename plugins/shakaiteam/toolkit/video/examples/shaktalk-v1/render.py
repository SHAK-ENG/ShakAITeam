import sys, os, time
from playwright.sync_api import sync_playwright

HTML = '/home/claude/shaktalk_reel/build/reel.html'
mode = sys.argv[1]  # 'stills' or 'frames'
outdir = sys.argv[2]
os.makedirs(outdir, exist_ok=True)
fps = int(os.environ.get('FPS','30'))

with sync_playwright() as p:
    b = p.chromium.launch(executable_path='/usr/bin/google-chrome',
                          args=['--allow-file-access-from-files', '--font-render-hinting=none', '--force-color-profile=srgb'])
    pg = b.new_page(viewport={'width': 1080, 'height': 1920}, device_scale_factor=1)
    pg.goto('file://' + HTML)
    pg.evaluate("document.fonts.ready")
    # force-load every font face by rendering all text
    for tt in [0.3, 2.9, 3.7, 5.2, 5.5, 6.6, 9.6, 10.8, 11.6, 14.9]:
        pg.evaluate(f"render({tt})")
    pg.evaluate("document.fonts.ready")
    pg.wait_for_timeout(500)
    if mode == 'stills':
        frames = [int(x) for x in sys.argv[3].split(',')]
        for f in frames:
            pg.evaluate(f"render({f/fps})")
            pg.screenshot(path=f'{outdir}/f{f:03d}.png')
    else:
        a, z = int(sys.argv[3]), int(sys.argv[4])
        t0 = time.time()
        for f in range(a, z):
            pg.evaluate(f"render({f/fps})")
            pg.screenshot(path=f'{outdir}/{f:04d}.jpg', type='jpeg', quality=95)
            if f % 50 == 0:
                print(f, round(time.time() - t0, 1), flush=True)
    b.close()
