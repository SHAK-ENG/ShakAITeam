#!/usr/bin/env python3
"""Render any HTML page that exposes window.render(t) (seconds) to PNG frames, then encode.
Usage: python3 render_frames.py page.html out.mp4 --dur 15 [--fps 30] [--size 1080x1920] [--serve] [--stills 1.0,5.5]
--serve: serve the page's folder over local http (needed for three.js importmaps).
Chrome flags work headless with WebGL via SwiftShader. Encodes H.264 yuv420p -preset veryfast."""
import sys, os, subprocess, tempfile, threading, http.server, functools, shutil
from playwright.sync_api import sync_playwright
a = sys.argv; page, out = os.path.abspath(a[1]), a[2]
opt = lambda k, d: a[a.index(k)+1] if k in a else d
dur, fps = float(opt('--dur', 15)), int(opt('--fps', 30)); W, H = map(int, opt('--size', '1080x1920').split('x'))
url = 'file://' + page
if '--serve' in a:
    h = functools.partial(http.server.SimpleHTTPRequestHandler, directory=os.path.dirname(page))
    srv = http.server.ThreadingHTTPServer(('127.0.0.1', 0), h); threading.Thread(target=srv.serve_forever, daemon=True).start()
    url = f'http://127.0.0.1:{srv.server_address[1]}/{os.path.basename(page)}'
chrome = shutil.which('google-chrome') or shutil.which('chromium')
args = ['--allow-file-access-from-files','--font-render-hinting=none','--force-color-profile=srgb',
        '--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist']
tmp = tempfile.mkdtemp(prefix='frames_')
with sync_playwright() as p:
    b = p.chromium.launch(executable_path=chrome, args=args) if chrome else p.chromium.launch(args=args)
    pg = b.new_page(viewport={'width': W, 'height': H}); pg.goto(url); pg.evaluate('document.fonts.ready'); pg.wait_for_timeout(600)
    if '--stills' in a:
        for t in opt('--stills', '').split(','):
            pg.evaluate(f'render({float(t)})'); pg.wait_for_timeout(50); pg.screenshot(path=f'{os.path.splitext(out)[0]}_t{t}.png')
        sys.exit()
    n = int(round(dur*fps))
    for f in range(n):
        pg.evaluate(f'render({f/fps})'); pg.screenshot(path=f'{tmp}/f{f:05d}.png')
        if f % 60 == 0: print(f'frame {f}/{n}', flush=True)
subprocess.run(['ffmpeg','-y','-v','error','-framerate',str(fps),'-i',f'{tmp}/f%05d.png','-c:v','libx264','-preset','veryfast',
                '-crf','18','-pix_fmt','yuv420p','-movflags','+faststart',out], check=True)
shutil.rmtree(tmp); print('wrote', out)
