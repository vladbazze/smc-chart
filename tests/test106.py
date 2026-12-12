import os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); os.chdir(HERE); sys.path.insert(0, HERE)
# 106: a position is picked by a double tap only; 🔒 locks a drawing (no drag, chart pans instead); alert sound + loudness play without errors
src=open('test82.py').read().split("    for name,(w,h,mob)")[0].replace("with sync_playwright() as pw:","pw=sync_playwright().start()\nif True:")
exec(src)
for name,(w,h,mob) in {'desk':(1360,860,False),'phone':(390,820,True)}.items():
    ctx=b.new_context(viewport={'width':w,'height':h},is_mobile=mob,has_touch=mob,device_scale_factor=2 if mob else 1); ctx.route('**/*',route); pg=ctx.new_page(); pg.on('pageerror',lambda e:print('PAGEERR',e))
    pg.goto('file://'+HERE+'/hook.html'); pg.evaluate("localStorage.clear(); localStorage.setItem('smc.tf', JSON.stringify('1h'))"); pg.reload(); pg.wait_for_timeout(1500)
    bars=pg.evaluate("__s.bars"); c=bars[-1]['close']; t=bars[-1]['time']
    pg.evaluate(f"__s.drawings.push({{id:'pos',type:'short',t1:{bars[-40]['time']},t2:{t}+36000,entry:{c},stop:{c}*1.03,target:{c}*0.94}}); __s.drawings.push({{id:'lv',type:'h',p1:{{t:{t},p:{c}*0.97}}}}); __ui()")
    pg.wait_for_timeout(200)
    box=pg.locator('#chart').bounding_box(); X,Y=box['x'],box['y']
    px=X+pg.evaluate(f"__c.timeScale().timeToCoordinate({bars[-20]['time']})"); py=Y+pg.evaluate(f"__ser.priceToCoordinate({c}*0.985)")
    tap=(lambda x,y: pg.touchscreen.tap(x,y)) if mob else (lambda x,y: pg.mouse.click(x,y))
    tap(px,py); pg.wait_for_timeout(600)
    print(name,'one tap on position: selected', pg.evaluate("__s.selected"), '· hint', pg.inner_text('#hint')[:40] if pg.is_visible('#hint') else '')
    tap(px,py); pg.wait_for_timeout(120); tap(px,py); pg.wait_for_timeout(400)
    print(' double tap: selected', pg.evaluate("__s.selected"), 'calc open', pg.is_visible('#calc'))
    tap(px,py); pg.wait_for_timeout(120); tap(px,py); pg.wait_for_timeout(400)
    print(' double tap again: calc open', pg.is_visible('#calc'))
    (pg.locator('#calcLock').tap() if mob else pg.click('#calcLock')); pg.wait_for_timeout(200)
    print(' locked', pg.evaluate("__s.drawings.find(d=>d.id==='pos').locked"), 'btn', pg.inner_text('#calcLock'), 'saved', 'locked' in (pg.evaluate("localStorage.getItem('smc.draw.BTCUSDT')") or ''))
    # drag the entry handle of the locked position: nothing moves
    e0=pg.evaluate("__s.drawings.find(d=>d.id==='pos').entry")
    ex=X+pg.evaluate(f"__c.timeScale().timeToCoordinate({bars[-40]['time']})"); ey=Y+pg.evaluate(f"__ser.priceToCoordinate({c})")
    if mob:
        cdp=ctx.new_cdp_session(pg)
        cdp.send('Input.dispatchTouchEvent',{'type':'touchStart','touchPoints':[{'x':ex,'y':ey}]}); pg.wait_for_timeout(500)
        for k in range(1,8): cdp.send('Input.dispatchTouchEvent',{'type':'touchMove','touchPoints':[{'x':ex,'y':ey-k*8}]}); pg.wait_for_timeout(16)
        cdp.send('Input.dispatchTouchEvent',{'type':'touchEnd','touchPoints':[]})
    else:
        pg.mouse.move(ex,ey); pg.mouse.down(); pg.mouse.move(ex,ey-60,steps=6); pg.mouse.up()
    pg.wait_for_timeout(300)
    print(' locked drag: entry same', pg.evaluate("__s.drawings.find(d=>d.id==='pos').entry")==e0)
    pg.screenshot(path=f'lock_{name}.png')
    (pg.locator('#calcLock').tap() if mob else pg.click('#calcLock')); pg.wait_for_timeout(200)
    print(' unlocked', not pg.evaluate("__s.drawings.find(d=>d.id==='pos').locked"))
    # level: one tap still selects; lock from its style bar
    (pg.locator('#calcClose').tap() if mob else pg.click('#calcClose')); pg.wait_for_timeout(200)
    ly=Y+pg.evaluate(f"__ser.priceToCoordinate({c}*0.97)"); lx=X+box['width']*0.3
    tap(lx,ly); pg.wait_for_timeout(120); tap(lx,ly); pg.wait_for_timeout(400)
    print(' level: selected', pg.evaluate("__s.selected"), 'style bar', pg.is_visible('#stylebar'))
    (pg.locator('#swLock').tap() if mob else pg.click('#swLock')); pg.wait_for_timeout(200)
    print(' level locked', pg.evaluate("__s.drawings.find(d=>d.id==='lv').locked"))
    # sound
    pg.evaluate("document.getElementById('alertSound').value"); pg.evaluate("document.getElementById('alertSoundTry').click()"); pg.wait_for_timeout(300)
    print(' sound', pg.evaluate("document.getElementById('alertSound').value"), pg.evaluate("document.getElementById('alertLoud').value"))
    ctx.close()
b.close(); pw.stop()
