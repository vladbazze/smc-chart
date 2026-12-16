import os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); os.chdir(HERE); sys.path.insert(0, HERE)
src=open('test82.py').read().split("    for name,(w,h,mob)")[0].replace("with sync_playwright() as pw:","pw=sync_playwright().start()\nif True:")
exec(src)
for name,(w,h,mob) in {'phone':(390,820,True),'desk':(1360,860,False)}.items():
  for width,label in [(6,'narrow'),(40,'wide')]:
    ctx=b.new_context(viewport={'width':w,'height':h},is_mobile=mob,has_touch=mob,device_scale_factor=2 if mob else 1); ctx.route('**/*',route); pg=ctx.new_page(); pg.on('pageerror',lambda e:print('PAGEERR',e))
    pg.goto('file://'+HERE+'/hook.html'); pg.evaluate("localStorage.clear(); localStorage.setItem('smc.fresh','true'); localStorage.setItem('smc.theme', JSON.stringify('black'))"); pg.reload(); pg.wait_for_timeout(1500)
    pg.evaluate("document.documentElement.classList.add('tg-real')")
    bars=pg.evaluate("__s.bars"); c=bars[-30]['close']
    pg.evaluate(f"__s.drawings.push({{id:'pos',type:'long',t1:{bars[-30]['time']},t2:{bars[-30+width]['time'] if width<30 else bars[-1]['time']},entry:{c},stop:{c}*0.97,target:{c}*1.06}}); __s.selected='pos'; __ui()"); pg.wait_for_timeout(400)
    pg.screenshot(path=f'pos_{name}_{label}.png')
    ctx.close()
b.close(); pw.stop()
