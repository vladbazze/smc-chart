import os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); os.chdir(HERE); sys.path.insert(0, HERE)
src=open('test82.py').read().split("    for name,(w,h,mob)")[0].replace("with sync_playwright() as pw:","pw=sync_playwright().start()\nif True:")
exec(src)
for name,(w,h,mob) in {'desk':(1360,860,False),'phone':(390,820,True)}.items():
    ctx=b.new_context(viewport={'width':w,'height':h},is_mobile=mob,has_touch=mob,device_scale_factor=2 if mob else 1); ctx.route('**/*',route); pg=ctx.new_page(); pg.on('pageerror',lambda e:print('PAGEERR',e))
    pg.goto('file://'+HERE+'/hook.html'); pg.evaluate("localStorage.clear(); localStorage.setItem('smc.tf', JSON.stringify('1h'))"); pg.reload(); pg.wait_for_timeout(1500)
    last=pg.evaluate("__s.bars[__s.bars.length-1]"); c=last['close']; t=last['time']
    pg.evaluate(f"(()=>{{__s.drawings.push({{id:'a',type:'h',p1:{{t:{t},p:{c}*1.01}}}},{{id:'b',type:'hray',p1:{{t:{t}-36000,p:{c}*0.99}},alert:null}}); }})()")
    for did, target in (('a', '45000'), ('b', '43 210,5')):
        pg.evaluate(f"__s.selected='{did}'; __s.editFor='{did}'; __ui()"); pg.wait_for_timeout(150)
        print(name, did, 'field visible', pg.is_visible('#swPrice'), 'value', pg.input_value('#swPrice'))
        pg.fill('#swPrice', target); pg.press('#swPrice','Enter'); pg.wait_for_timeout(150)
        print('  now', pg.evaluate(f"__s.drawings.find(d=>d.id==='{did}').p1.p"), 'saved', json.loads(pg.evaluate("localStorage.getItem('smc.draw.BTCUSDT')"))[0 if did=='a' else 1]['p1']['p'])
    if mob: pg.screenshot(path='price_field_phone.png', clip={'x':0,'y':0,'width':390,'height':420})
    pg.evaluate("__s.selected='a'; __s.editFor='a'; __ui()"); pg.click('#swAlert'); a0=pg.evaluate("__s.drawings[0].alert.at"); pg.wait_for_timeout(30)
    pg.fill('#swPrice','46000'); pg.press('#swPrice','Enter'); print('  alert re-armed', pg.evaluate("__s.drawings[0].alert.at")!=a0)
    ctx.close()
b.close(); pw.stop()
