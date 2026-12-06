import os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); os.chdir(HERE); sys.path.insert(0, HERE)
src=open('test82.py').read().split("    for name,(w,h,mob)")[0].replace("with sync_playwright() as pw:","pw=sync_playwright().start()\nif True:")
exec(src)
for name,(w,h,mob) in {'desk':(1360,860,False),'phone':(390,820,True)}.items():
    ctx=b.new_context(viewport={'width':w,'height':h},is_mobile=mob,has_touch=mob,device_scale_factor=2 if mob else 1); ctx.route('**/*',route); pg=ctx.new_page(); pg.on('pageerror',lambda e:print('PAGEERR',e))
    pg.goto('file://'+HERE+'/hook.html'); pg.evaluate("localStorage.clear(); localStorage.setItem('smc.tf', JSON.stringify('1h')); localStorage.setItem('smc.alertAsked','true')"); pg.reload(); pg.wait_for_timeout(1500)
    box=pg.locator('#chart').bounding_box(); X,Y=box['x'],box['y']; W=pg.evaluate("__c.timeScale().width()")
    y=Y+200
    if mob: pg.touchscreen.tap(X+W+25, y)
    else: pg.mouse.move(X+W-60, y); pg.mouse.move(X+W-12, y); pg.wait_for_timeout(200); pg.screenshot(path='plus_desk.png', clip={'x':X+W-200,'y':y-60,'width':260,'height':120}); pg.mouse.click(X+W-12, y)
    pg.wait_for_timeout(300)
    print(name, 'menu', pg.is_visible('#pxMenu'), pg.evaluate("[...document.querySelectorAll('#pxMenu button')].map(b=>b.textContent)"))
    if mob: pg.screenshot(path='plus_phone.png')
    pg.click('#pxMenu button:first-child'); pg.wait_for_timeout(300)
    d=pg.evaluate("__s.drawings[__s.drawings.length-1]"); print(' made', d['type'], 'alert', bool(d.get('alert')), 'n', len(pg.evaluate("__s.drawings")), 'menu hidden', pg.is_hidden('#pxMenu'))
    # style bar: rect has no alert button, h has
    last=pg.evaluate("__s.bars[__s.bars.length-1]"); c=last['close']; t=last['time']
    pg.evaluate(f"__s.drawings.push({{id:'r',type:'rect',p1:{{t:{t}-36000,p:{c}*0.99}},p2:{{t:{t},p:{c}*1.01}},text:'FVG'}}); __s.selected='r'; __s.editFor='r'; __ui()"); pg.wait_for_timeout(100)
    print(' rect alert button visible', pg.is_visible('#swAlert'), '| text colour button', pg.is_visible('#swTextCol'))
    pg.click('#swTextCol'); pg.wait_for_timeout(100); pg.click('#swTextPal .swatch[data-color="#f23645"]'); pg.wait_for_timeout(100)
    print(' text colour', pg.evaluate("__s.drawings.find(d=>d.id==='r').textColor"), 'saved', 'f23645' in pg.evaluate("localStorage.getItem('smc.draw.BTCUSDT')"))
    pg.click('#swTextPal .tc-auto'); pg.wait_for_timeout(100); print(' auto ->', pg.evaluate("__s.drawings.find(d=>d.id==='r').textColor"))
    pg.evaluate(f"__s.selected='{d['id']}'; __s.editFor='{d['id']}'; __ui()"); pg.wait_for_timeout(100); print(' level alert button visible', pg.is_visible('#swAlert'))
    if mob: pg.screenshot(path='tcol_phone.png', clip={'x':0,'y':0,'width':390,'height':480})
    ctx.close()
b.close(); pw.stop()
