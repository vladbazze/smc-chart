import os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); os.chdir(HERE); sys.path.insert(0, HERE)
src=open('test82.py').read().split("    for name,(w,h,mob)")[0].replace("with sync_playwright() as pw:","pw=sync_playwright().start()\nif True:")
exec(src)
ctx=b.new_context(viewport={'width':1360,'height':860}); ctx.route('**/*',route); pg=ctx.new_page(); pg.on('pageerror',lambda e:print('PAGEERR',e))
pg.goto('file://'+HERE+'/hook.html'); pg.evaluate("localStorage.clear(); localStorage.setItem('smc.tf', JSON.stringify('1h'))"); pg.reload(); pg.wait_for_timeout(1500)
last=pg.evaluate("__s.bars[__s.bars.length-1]"); c=last['close']; t=last['time']
pg.evaluate(f"__s.drawings.push({{id:'w',type:'h',p1:{{t:{t},p:{c}*0.97}},style:{{color:'#ffffff',width:1,dash:'solid'}}}},{{id:'y',type:'h',p1:{{t:{t},p:{c}*0.95}},style:{{color:'#ffeb3b',width:1,dash:'solid'}}}},{{id:'b',type:'h',p1:{{t:{t},p:{c}*0.93}},style:{{color:'#2962ff',width:1,dash:'solid'}}}})")
pg.wait_for_timeout(500)
box=pg.locator('#chart').bounding_box(); W=pg.evaluate("__c.timeScale().width()")
y0=box['y']+pg.evaluate(f"__ser.priceToCoordinate({c}*0.97)")-20; y1=box['y']+pg.evaluate(f"__ser.priceToCoordinate({c}*0.93)")+20
pg.screenshot(path='tags_ink.png', clip={'x':box['x']+W-120,'y':y0,'width':200,'height':y1-y0})
b.close(); pw.stop()
