import os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); os.chdir(HERE); sys.path.insert(0, HERE)
# 122: crosshair black on light looks, light on dark ones
src=open('test82.py').read().split("    for name,(w,h,mob)")[0].replace("with sync_playwright() as pw:","pw=sync_playwright().start()\nif True:")
exec(src)
for look,cs in [('grey','light'),('black','light'),('std','light'),('std','dark')]:
    ctx=b.new_context(viewport={'width':1100,'height':700}, color_scheme=cs); ctx.route('**/*',route); pg=ctx.new_page(); pg.on('pageerror',lambda e:print('PAGEERR',e))
    pg.goto('file://'+HERE+'/hook.html'); pg.evaluate(f"localStorage.clear(); localStorage.setItem('smc.fresh','true'); localStorage.setItem('smc.theme', JSON.stringify('{look}'))"); pg.reload(); pg.wait_for_timeout(1500)
    box=pg.locator('#chart').bounding_box()
    pg.mouse.move(box['x']+box['width']*0.45, box['y']+box['height']*0.4); pg.wait_for_timeout(400)
    print(look,cs, pg.evaluate("__c.options().crosshair.vertLine.color"), pg.evaluate("__c.options().crosshair.vertLine.labelBackgroundColor"))
    pg.screenshot(path=f'cross_{look}_{cs}.png', clip={'x':box['x']+box['width']*0.25,'y':box['y']+box['height']*0.2,'width':box['width']*0.75,'height':box['height']*0.45})
    ctx.close()
b.close(); pw.stop()
