import os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); os.chdir(HERE); sys.path.insert(0, HERE)
# 112: drawing on the indicator panels (RSI): a level, a trend line and a zone live in RSI values, picked and moved there;
# price drawings are not picked on a panel; positions refuse a panel; VZ dots on the oscillator
src=open('test82.py').read().split("    for name,(w,h,mob)")[0].replace("with sync_playwright() as pw:","pw=sync_playwright().start()\nif True:")
exec(src)
for name,(w,h,mob) in {'desk':(1360,860,False),'phone':(390,820,True)}.items():
    ctx=b.new_context(viewport={'width':w,'height':h},is_mobile=mob,has_touch=mob,device_scale_factor=2 if mob else 1); ctx.route('**/*',route); pg=ctx.new_page(); pg.on('pageerror',lambda e:print('PAGEERR',e))
    pg.goto('file://'+HERE+'/hook.html')
    pg.evaluate("localStorage.clear(); localStorage.setItem('smc.tf', JSON.stringify('1h')); localStorage.setItem('smc.ind', JSON.stringify(['rsi','vzo']))")
    pg.reload(); pg.wait_for_timeout(1500)
    box=pg.locator('#chart').bounding_box()
    H=pg.evaluate("document.getElementById('chart').clientHeight - __c.timeScale().height()")
    bands=pg.evaluate("JSON.parse(JSON.stringify(__s.bands))")
    rb=bands['rsi']; top=box['y']+rb['top']*H; hh=rb['h']*H
    Y=lambda f: top+hh*f
    X=lambda f: box['x']+box['width']*f
    tap=(lambda x,y: pg.touchscreen.tap(x,y)) if mob else (lambda x,y: pg.mouse.click(x,y))
    tapT=(lambda x,y: pg.touchscreen.tap(x,y+80)) if mob else (lambda x,y: pg.mouse.click(x,y))   # phone tools aim 80px above the finger
    tool=lambda t: pg.evaluate(f"__s.selected=null; __s.editFor=null; __ui(); document.querySelector('[data-tool=\"{t}\"]').click()")
    last=lambda: pg.evaluate("JSON.parse(JSON.stringify(__s.drawings[__s.drawings.length-1]||null))")
    # level on RSI
    tool('h'); tapT(X(0.4), Y(0.5)); pg.wait_for_timeout(250)
    d=last(); print(name,'level on rsi:', d['band'], round(d['p1']['p'],1))
    # trend on RSI
    tool('trend'); tapT(X(0.6), Y(0.3)); pg.wait_for_timeout(250); tapT(X(0.8), Y(0.7)); pg.wait_for_timeout(250)
    d=last(); print(' trend on rsi:', d['type'], d['band'], round(d['p1']['p'],1), round(d['p2']['p'],1))
    # zone on RSI
    tool('rect'); tapT(X(0.55), Y(0.25)); pg.wait_for_timeout(250); tapT(X(0.7), Y(0.6)); pg.wait_for_timeout(250)
    z=last(); print(' zone on rsi:', z['type'], z['band'], round(z['p1']['p'],1), round(z['p2']['p'],1))
    # a price level, then: a tap on the panel does not pick it
    tool('h'); tapT(X(0.4), box['y']+H*0.3); pg.wait_for_timeout(250)
    pl=last(); print(' price level band:', pl.get('band'))
    pg.evaluate("__s.selected=null; __ui()")
    # pick the rsi level and drag it
    lvl=pg.evaluate("__s.drawings.find(d=>d.type==='h'&&d.band==='rsi').id")
    tap(X(0.15), Y(0.5)); pg.wait_for_timeout(500)
    print(' picked rsi level:', pg.evaluate("__s.selected")==lvl)
    if not mob:
        pg.mouse.move(X(0.15), Y(0.5)); pg.mouse.down(); pg.mouse.move(X(0.15), Y(0.3), steps=6); pg.mouse.up(); pg.wait_for_timeout(200)
        print(' moved to', round(pg.evaluate(f"__s.drawings.find(d=>d.id==='{lvl}').p1.p"),1))
    # alert button hidden for panel levels
    pg.evaluate(f"__s.selected='{lvl}'; __s.editFor='{lvl}'; __ui()"); pg.wait_for_timeout(150)
    print(' alert button hidden:', pg.evaluate("document.getElementById('swAlert').hidden"))
    pg.evaluate("__s.selected=null; __s.editFor=null; __ui()")
    # long position refuses a panel
    n0=pg.evaluate("__s.drawings.length"); tool('long'); tapT(X(0.5), Y(0.5)); pg.wait_for_timeout(250)
    print(' long on panel refused:', pg.evaluate("__s.drawings.length")==n0, '|', pg.evaluate("document.querySelector('#hint').textContent"))
    pg.evaluate("document.querySelector('[data-tool=\"cursor\"]') && document.querySelector('[data-tool=\"cursor\"]').click()")
    # scale the panel: the rsi drawings follow (their value stays)
    pg.screenshot(path=f'band_draw_{name}.png')
    # level label tags: only the price level
    ctx.close()
b.close(); pw.stop()
