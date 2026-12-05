import os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); os.chdir(HERE); sys.path.insert(0, HERE)
exec(open('test82.py').read().split("    for name,(w,h,mob)")[0].replace("with sync_playwright() as pw:","pw=sync_playwright().start()\nif True:"))
for name,(w,h,mob) in {'desk':(1360,860,False),'phone':(390,820,True)}.items():
    ctx=b.new_context(viewport={'width':w,'height':h},is_mobile=mob,has_touch=mob,device_scale_factor=2 if mob else 1)
    ctx.route('**/*',route); pg=ctx.new_page(); pg.on('pageerror',lambda e:print('PAGEERR',e))
    pg.goto('file://'+HERE+'/hook.html'); pg.evaluate("localStorage.clear(); localStorage.setItem('smc.tf', JSON.stringify('1h'))"); pg.reload(); pg.wait_for_timeout(1500)
    pg.click('#coinBtn'); pg.wait_for_timeout(700)
    print(name,'docked', pg.evaluate("document.getElementById('coinPop').classList.contains('dock')"), 'chart w', pg.evaluate("document.getElementById('chart').clientWidth"))
    rows=pg.evaluate("[...document.querySelectorAll('#coinList .coin-row')].map(r=>r.dataset.sym)")
    pg.click(f'#coinList .coin-row[data-sym="{rows[3]}"]'); pg.wait_for_timeout(800)
    print(' picked', pg.evaluate("__s.symbol"), 'list open', pg.is_visible('#coinPop'))
    if name=='desk':
        pg.mouse.click(400,400); pg.wait_for_timeout(200)
        for k in ['ArrowDown','ArrowDown','ArrowUp']:
            pg.keyboard.press(k); pg.wait_for_timeout(500); print(' ',k, pg.evaluate("__s.symbol"), pg.evaluate("document.querySelector('#coinList [aria-selected=true]')?.dataset.sym"))
        pg.wait_for_timeout(800); pg.screenshot(path='dock_desk.png')
        pg.click('#themeBtn') if pg.is_visible('#themeBtn') else None; pg.wait_for_timeout(300); print(' after theme popup still docked', pg.is_visible('#coinPop'))
        pg.reload(); pg.wait_for_timeout(1500); print(' after reload docked', pg.is_visible('#coinPop'), pg.evaluate("document.activeElement.id"))
        pg.click('#coinClose'); pg.wait_for_timeout(300); pg.reload(); pg.wait_for_timeout(1200); print(' closed stays closed', pg.is_visible('#coinPop'), 'chart w', pg.evaluate("document.getElementById('chart').clientWidth"))
    ctx.close()
b.close(); pw.stop()
