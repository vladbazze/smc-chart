import os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); os.chdir(HERE); sys.path.insert(0, HERE)
src=open('test82.py').read().split("    for name,(w,h,mob)")[0].replace("with sync_playwright() as pw:","pw=sync_playwright().start()\nif True:")
exec(src)
for name,(w,h) in {'phone':(390,820),'land':(860,390)}.items():
    ctx=b.new_context(viewport={'width':w,'height':h},is_mobile=True,has_touch=True,device_scale_factor=2); ctx.route('**/*',route); pg=ctx.new_page(); pg.on('pageerror',lambda e:print('PAGEERR',e))
    pg.goto('file://'+HERE+'/hook.html'); pg.evaluate("localStorage.clear(); localStorage.setItem('smc.theme', JSON.stringify('black'))"); pg.reload(); pg.wait_for_timeout(1500)
    pg.evaluate("document.documentElement.classList.add('tg-real')"); pg.wait_for_timeout(200)
    print(name, 'fold', pg.evaluate("(document.querySelector('.ind-fold')||{}).textContent"), 'rows shown', pg.evaluate("document.querySelectorAll('#indLeg .ind-row').length"))
    pg.screenshot(path=f'leg_{name}.png')
    pg.tap('.ind-fold'); pg.wait_for_timeout(200)
    print(' unfolded rows', pg.evaluate("document.querySelectorAll('#indLeg .ind-row').length"))
    ctx.close()
b.close(); pw.stop()
