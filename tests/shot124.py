import os, sys, json
HERE = os.path.dirname(os.path.abspath(__file__)); os.chdir(HERE); sys.path.insert(0, HERE)
# 124: trading sessions / ICT kill zones and the weekday on the time axis
src=open('test82.py').read().split("    for name,(w,h,mob)")[0].replace("with sync_playwright() as pw:","pw=sync_playwright().start()\nif True:")
exec(src)
for name,(w,h,mob),tf,mode,look in [('desk',(1360,860,False),'1h','sess','grey'),('desk_kz',(1360,860,False),'1h','kz','black'),('phone',(390,820,True),'1h','sess','grey'),('desk_4h',(1360,860,False),'4h','sess','std')]:
    ctx=b.new_context(viewport={'width':w,'height':h},is_mobile=mob,has_touch=mob,device_scale_factor=2 if mob else 1); ctx.route('**/*',route); pg=ctx.new_page(); pg.on('pageerror',lambda e:print('PAGEERR',e))
    pg.goto('file://'+HERE+'/hook.html')
    pg.evaluate(f"localStorage.clear(); localStorage.setItem('smc.fresh','true'); localStorage.setItem('smc.theme', JSON.stringify('{look}')); localStorage.setItem('smc.tf', JSON.stringify('{tf}')); localStorage.setItem('smc.sess', JSON.stringify({{on:true, mode:'{mode}'}})); localStorage.setItem('smc.ind', JSON.stringify(['sess']))"); pg.reload(); pg.wait_for_timeout(1800)
    if not mob:
        box=pg.locator('#chart').bounding_box(); pg.mouse.move(box['x']+box['width']*0.5, box['y']+box['height']*0.4); pg.wait_for_timeout(300)
    print(name, 'legend', pg.inner_text('#indLeg')[:60].replace('\n',' | '), '· cross time', pg.evaluate("(()=>{const f=__c.options().localization.timeFormatter; return f(__s.bars[__s.bars.length-1].time)})()"))
    pg.screenshot(path=f'sess_{name}.png')
    if name=='phone': pg.evaluate("__ind('sess')"); pg.wait_for_timeout(400); pg.screenshot(path='sess_settings_phone.png')
    ctx.close()
b.close(); pw.stop()
