import os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); os.chdir(HERE); sys.path.insert(0, HERE)
# 101: many walls close together stay readable: one caption per cluster (the biggest), no column of plates, gone walls without text.
src = open('test99.py').read().split("    for name, (w, h, mob)")[0].replace("with sync_playwright() as pw:", "pw = sync_playwright().start()\nif True:")
exec(src)
for name, (w, h, mob) in {'desk': (1360, 860, False), 'phone': (390, 820, True)}.items():
    ctx = b.new_context(viewport={'width': w, 'height': h}, is_mobile=mob, has_touch=mob, device_scale_factor=2 if mob else 1)
    ctx.route('**/*', route); pg = ctx.new_page(); pg.on('pageerror', lambda e: print('PAGEERR', e))
    pg.goto('file://' + HERE + '/hook.html'); pg.evaluate("localStorage.clear(); localStorage.setItem('smc.tf', JSON.stringify('1h')); localStorage.setItem('smc.walls', JSON.stringify({on:true,k:5,range:3,n:8})); localStorage.setItem('smc.ind', JSON.stringify(['walls']))"); pg.reload(); pg.wait_for_timeout(1500)
    PX[0] = pg.evaluate("__s.bars[__s.bars.length-1].close")
    pg.wait_for_timeout(3000)
    # 16 walls within ±1.5 %, several only 0.05 % apart, plus 8 pulled ones — like the busy screenshot
    pg.evaluate("""(() => { const px = __s.bars[__s.bars.length-1].close, now = Date.now();
      const offs = [-1.4,-1.1,-0.9,-0.85,-0.6,-0.55,-0.5,-0.3,-0.25,0.2,0.25,0.3,0.5,0.55,0.9,1.3];
      __walls.list = offs.map((o, i) => ({ side: o < 0 ? 'bid' : 'ask', p: px * (1 + o / 100), usd: 2e6 + ((i * 7919) % 17) * 1e6, by: { okx: 1, cb: 1, binf: 1 }, first: now - (i % 2 ? 20 : 1) * 60e3 }));
      __walls.gone = [-1.2,-0.7,-0.4,-0.1,0.1,0.4,0.7,1.1].map(o => ({ side: o < 0 ? 'bid' : 'ask', p: px * (1 + o / 100), usd: 5e6, filled: false, at: now }));
      __walls.sym = __s.symbol; })()""")
    pg.wait_for_timeout(250)
    pg.screenshot(path=f'walls_busy_{name}.png')
    ctx.close()
b.close(); pw.stop()
