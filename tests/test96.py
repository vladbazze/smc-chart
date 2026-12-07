import os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); os.chdir(HERE); sys.path.insert(0, HERE)
src=open('test82.py').read().split("    for name,(w,h,mob)")[0].replace("with sync_playwright() as pw:","pw=sync_playwright().start()\nif True:")
exec(src)
for name,(w,h,mob) in {'desk':(1360,860,False),'phone':(390,820,True)}.items():
    ctx=b.new_context(viewport={'width':w,'height':h},is_mobile=mob,has_touch=mob,device_scale_factor=2 if mob else 1); ctx.route('**/*',route); pg=ctx.new_page(); pg.on('pageerror',lambda e:print('PAGEERR',e))
    pg.goto('file://'+HERE+'/hook.html'); pg.evaluate("localStorage.clear(); localStorage.setItem('smc.tf', JSON.stringify('1h'))"); pg.reload(); pg.wait_for_timeout(1500)
    pg.evaluate("document.documentElement.classList.add('tg-real')")
    tap=(lambda sel: pg.tap(sel)) if mob else (lambda sel: pg.click(sel))
    if not pg.is_visible('.tg-main[data-group="fibpat"]'): tap('#toolsToggle')
    print(name, 'groups', pg.evaluate("[...document.querySelectorAll('#tools > button, #tools .tg-main')].map(b=>b.dataset.tool||('['+b.dataset.group+']'))"))
    tap('.tg-main[data-group="fibpat"]'); pg.wait_for_timeout(100); print(' first tap ->', pg.evaluate("__s.tool"), 'fly open', pg.is_visible('.tgroup[data-g="fibpat"] .tg-fly'))
    tap('.tg-main[data-group="fibpat"]'); pg.wait_for_timeout(150); print(' second tap fly open', pg.is_visible('.tgroup[data-g="fibpat"] .tg-fly'), pg.evaluate("[...document.querySelectorAll('.tgroup[data-g=fibpat] .tg-lab')].map(x=>x.textContent)"))
    if mob: pg.screenshot(path='groups_phone.png')
    else: pg.screenshot(path='groups_desk.png', clip={'x':0,'y':80,'width':700,'height':320})
    tap('.tgroup[data-g="fibpat"] button[data-tool="hs"]'); pg.wait_for_timeout(150)
    print(' picked', pg.evaluate("__s.tool"), 'fly closed', pg.is_hidden('.tgroup[data-g="fibpat"] .tg-fly'), 'main shows', pg.get_attribute('.tg-main[data-group="fibpat"]','aria-label'))
    box=pg.locator('#chart').bounding_box(); X,Y=box['x'],box['y']; W=pg.evaluate("__c.timeScale().width()")
    bars=pg.evaluate("__s.bars"); n=len(bars)
    pts=[(n-70,0.5),(n-60,0.35),(n-52,0.55),(n-42,0.2),(n-32,0.55),(n-22,0.38),(n-12,0.6)]
    for i,f in pts:
        x=X+pg.evaluate(f"__c.timeScale().timeToCoordinate({bars[i]['time']})"); y=Y+box['height']*f*0.6
        (pg.touchscreen.tap(x,y) if mob else pg.mouse.click(x,y)); pg.wait_for_timeout(120)
    d=pg.evaluate("__s.drawings.find(d=>d.type==='pattern')"); print(' pattern', d and d['kind'], d and len(d['pts']), 'tool now', pg.evaluate("__s.tool"))
    for kind,k in (('ew',6),('tri',4),('abc',4)):
        pg.evaluate(f"(()=>{{const b=__s.bars; const n=b.length; const pts=[]; for(let i=0;i<{k};i++) pts.push({{t:b[n-60+i*8].time, p:b[n-60+i*8].close*(1+(i%2?0.01:-0.01)*(i+1)/3)}}); __s.drawings.push({{id:'{kind}',type:'pattern',kind:'{kind}',pts}}); }})()")
    pg.evaluate("__s.selected=null; __ui()"); pg.wait_for_timeout(300)
    pg.screenshot(path=f'patterns_{name}.png')
    ctx.close()
b.close(); pw.stop()
