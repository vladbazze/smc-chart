import os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); os.chdir(HERE); sys.path.insert(0, HERE)
# 102: ✕ closes a drawing's settings card; the drawing stays selected
src=open('test82.py').read().split("    for name,(w,h,mob)")[0].replace("with sync_playwright() as pw:","pw=sync_playwright().start()\nif True:")
exec(src)
for name,(w,h,mob) in {'desk':(1360,860,False),'phone':(390,820,True)}.items():
    ctx=b.new_context(viewport={'width':w,'height':h},is_mobile=mob,has_touch=mob,device_scale_factor=2 if mob else 1); ctx.route('**/*',route); pg=ctx.new_page(); pg.on('pageerror',lambda e:print('PAGEERR',e))
    pg.goto('file://'+HERE+'/hook.html'); pg.evaluate("localStorage.clear(); localStorage.setItem('smc.tf', JSON.stringify('1h'))"); pg.reload(); pg.wait_for_timeout(1500)
    last=pg.evaluate("__s.bars[__s.bars.length-1]"); c=last['close']; t=last['time']
    pg.evaluate(f"__s.drawings.push({{id:'a',type:'h',p1:{{t:{t},p:{c}*1.01}}}}); __s.selected='a'; __s.editFor='a'; __ui()"); pg.wait_for_timeout(150)
    print(name, 'card open', pg.is_visible('#stylebar'), 'close visible', pg.is_visible('#swClose'))
    pg.screenshot(path=f'swclose_{name}.png')
    (pg.locator('#swClose').tap() if mob else pg.click('#swClose')); pg.wait_for_timeout(150)
    print(' after ✕: card', pg.is_visible('#stylebar'), 'still selected', pg.evaluate("__s.selected"), 'drawings', pg.evaluate("__s.drawings.length"))
    ctx.close()
b.close(); pw.stop()
