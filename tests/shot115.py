import os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); os.chdir(HERE); sys.path.insert(0, HERE)
src=open('test82.py').read().split("    for name,(w,h,mob)")[0].replace("with sync_playwright() as pw:","pw=sync_playwright().start()\nif True:")
exec(src)
for name,(w,h,mob) in {'desk':(1440,860,False),'lap':(1100,700,False),'phone':(390,820,True),'land':(860,390,True)}.items():
    ctx=b.new_context(viewport={'width':w,'height':h},is_mobile=mob,has_touch=mob,device_scale_factor=2 if mob else 1); ctx.route('**/*',route); pg=ctx.new_page(); pg.on('pageerror',lambda e:print('PAGEERR',e))
    pg.goto('file://'+HERE+'/hook.html'); pg.evaluate("localStorage.clear(); localStorage.setItem('smc.theme', JSON.stringify('grey')); localStorage.setItem('smc.ind', JSON.stringify(['vol','rsi']))"); pg.reload(); pg.wait_for_timeout(1500)
    pg.evaluate("document.documentElement.classList.add('tg-real')"); pg.wait_for_timeout(300)
    pg.screenshot(path=f'shell_{name}.png')
    if name=='phone':
        pg.tap('#toolsToggle'); pg.wait_for_timeout(300); pg.screenshot(path='shell_phone_tools.png')
        pg.tap('#moreBtn'); pg.wait_for_timeout(300); pg.screenshot(path='shell_phone_more.png')
        print('more items visible', pg.evaluate("[...document.querySelectorAll('.hdr-btns .more-item')].filter(b=>b.offsetParent).map(b=>b.id)"))
    if name=='desk':
        pg.evaluate("document.querySelector('.tg-main[data-group=\"lines\"]').dispatchEvent(new MouseEvent('contextmenu',{bubbles:true,cancelable:true}))"); pg.wait_for_timeout(200)
        pg.screenshot(path='shell_desk_fly.png', clip={'x':0,'y':0,'width':500,'height':400})
        print('ruler standalone', pg.evaluate("!!document.querySelector('#tools > button[data-tool=\"ruler\"]')"))
    ctx.close()
b.close(); pw.stop()
