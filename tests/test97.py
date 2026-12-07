import os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); os.chdir(HERE); sys.path.insert(0, HERE)
src=open('test82.py').read().split("    for name,(w,h,mob)")[0].replace("with sync_playwright() as pw:","pw=sync_playwright().start()\nif True:")
exec(src)
ctx=b.new_context(viewport={'width':390,'height':820},is_mobile=True,has_touch=True,device_scale_factor=2); ctx.route('**/*',route); pg=ctx.new_page(); pg.on('pageerror',lambda e:print('PAGEERR',e))
pg.goto('file://'+HERE+'/hook.html'); pg.evaluate("localStorage.clear(); localStorage.setItem('smc.tf', JSON.stringify('1h'))"); pg.reload(); pg.wait_for_timeout(1500)
bars=pg.evaluate("__s.bars"); n=len(bars); c=bars[-1]['close']; t=bars[-1]['time']
# a long position covering the right part; a line and a level inside it (drawn later and earlier)
pg.evaluate(f"__s.drawings.push({{id:'lv',type:'h',p1:{{t:{t},p:{c}*0.995}}}}); __s.drawings.push({{id:'pos',type:'long',t1:{bars[-40]['time']},t2:{t}+36000,entry:{c},stop:{c}*0.97,target:{c}*1.04}}); __s.drawings.push({{id:'ln',type:'trend',p1:{{t:{bars[-35]['time']},p:{c}*1.005}},p2:{{t:{bars[-5]['time']},p:{c}*1.02}}}}); __ui()")
pg.wait_for_timeout(300)
box=pg.locator('#chart').bounding_box(); X,Y=box['x'],box['y']
xy=lambda tt,p:(X+pg.evaluate(f"__c.timeScale().timeToCoordinate({tt})"),Y+pg.evaluate(f"__ser.priceToCoordinate({p})"))
def tap(x,y): pg.touchscreen.tap(x,y); pg.wait_for_timeout(450)
mx=bars[-20]['time']; my=c*1.005+(c*1.02-c*1.005)*15/30
tap(*xy(mx,my)); print('tap on line ->', pg.evaluate("__s.selected"))
tap(*xy(bars[-10]['time'],c*0.995)); print('tap on level ->', pg.evaluate("__s.selected"))
tap(*xy(bars[-25]['time'],c*1.03)); print('tap inside position ->', pg.evaluate("__s.selected"))
tap(*xy(mx,my)); print('position selected, tap on line ->', pg.evaluate("__s.selected"))
b.close(); pw.stop()
