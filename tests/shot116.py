import os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); os.chdir(HERE); sys.path.insert(0, HERE)
src=open('test82.py').read().split("    for name,(w,h,mob)")[0].replace("with sync_playwright() as pw:","pw=sync_playwright().start()\nif True:")
exec(src)
for name,(w,h,mob,theme,scheme) in {'desk_black':(1440,860,False,'black','light'),'phone_black':(390,820,True,'black','light'),'desk_stddark':(1440,860,False,'std','dark')}.items():
    ctx=b.new_context(viewport={'width':w,'height':h},is_mobile=mob,has_touch=mob,device_scale_factor=2 if mob else 1,color_scheme=scheme); ctx.route('**/*',route); pg=ctx.new_page(); pg.on('pageerror',lambda e:print('PAGEERR',e))
    pg.goto('file://'+HERE+'/hook.html'); pg.evaluate(f"localStorage.clear(); localStorage.setItem('smc.theme', JSON.stringify('{theme}')); localStorage.setItem('smc.ind', JSON.stringify(['vol','rsi']))"); pg.reload(); pg.wait_for_timeout(1500)
    pg.evaluate("document.documentElement.classList.add('tg-real')"); pg.wait_for_timeout(200)
    print(name, pg.evaluate("getComputedStyle(document.body).backgroundColor"), pg.evaluate("getComputedStyle(document.documentElement).getPropertyValue('--bull')"))
    pg.screenshot(path=f'black_{name}.png')
    if name=='desk_black':
        pg.click('#themeBtn'); pg.wait_for_timeout(300); r=pg.evaluate("(r=>[r.x,r.y,r.width,r.height])(document.getElementById('themePop').getBoundingClientRect())")
        pg.screenshot(path='black_menu.png', clip={'x':r[0],'y':r[1],'width':r[2],'height':min(r[3],420)})
    ctx.close()
b.close(); pw.stop()
