import os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); os.chdir(HERE); sys.path.insert(0, HERE)
# 109: a fractal analog shown as candles (bars pattern), «в % как тогда» by default; pinned it can be moved,
# stretched in time (last candle) and scaled / mirrored (farthest extreme)
src=open('test82.py').read().split("    for name,(w,h,mob)")[0].replace("with sync_playwright() as pw:","pw=sync_playwright().start()\nif True:")
exec(src)
for name,(w,h,mob) in {'desk':(1360,860,False),'phone':(390,820,True)}.items():
    ctx=b.new_context(viewport={'width':w,'height':h},is_mobile=mob,has_touch=mob,device_scale_factor=2 if mob else 1); ctx.route('**/*',route); pg=ctx.new_page(); pg.on('pageerror',lambda e:print('PAGEERR',e))
    pg.goto('file://'+HERE+'/hook.html'); pg.evaluate("localStorage.clear(); localStorage.setItem('smc.tf', JSON.stringify('1h'))"); pg.reload(); pg.wait_for_timeout(1500)
    click=(lambda sel: pg.locator(sel).first.tap()) if mob else (lambda sel: pg.locator(sel).first.click())
    pg.evaluate("document.getElementById('frToggle').click()"); pg.wait_for_timeout(200)
    pg.fill('#frN','40'); pg.fill('#frH','25'); click('#frRun'); pg.wait_for_timeout(2500)
    print(name, 'results', pg.locator('.fr-item').count(), '· scale', pg.evaluate("[...document.querySelectorAll('#frScale button')].filter(b=>b.getAttribute('aria-pressed')==='true').map(b=>b.dataset.s)"), '· pin enabled', pg.is_enabled('#frPin'))
    pg.screenshot(path=f'fr_preview_{name}.png')
    click('#frPin'); pg.wait_for_timeout(300)
    d=pg.evaluate("__s.drawings.find(d=>d.type==='barpat')")
    print(' pinned: bars', len(d['bars']), 'anchor', d['a'], 'k', d['k'], 'step', d['step'], 'selected', pg.evaluate("__s.selected")==d['id'])
    click('#frClose'); pg.wait_for_timeout(300)
    box=pg.locator('#chart').bounding_box(); X,Y=box['x'],box['y']
    # bring it into view, select it
    pg.evaluate(f"(()=>{{ const d=__s.drawings.find(d=>d.type==='barpat'); const L=__s.bars.length; __c.timeScale().setVisibleLogicalRange({{from:L-60,to:L+35}}); d.k=0.5; __s.selected=d.id; __ui(); }})()"); pg.wait_for_timeout(300)
    xy=lambda t,p: (X+pg.evaluate(f"(()=>{{const l=(()=>{{const T=__s.bars.map(b=>b.time); const n=T.length; return n-1+({t}-T[n-1])/3600}})(); return __c.timeScale().logicalToCoordinate(Math.floor(l)) + (l-Math.floor(l))*(__c.timeScale().logicalToCoordinate(Math.floor(l)+1)-__c.timeScale().logicalToCoordinate(Math.floor(l)))}})()"), Y+pg.evaluate(f"__ser.priceToCoordinate({p})"))
    import math
    def end_xy(d):
        n=len(d['bars']); t=d['p1']['t']+(n-1-d['a'])*d['step']; p=d['p1']['p']*math.exp(d['k']*d['bars'][-1][3]); return xy(t,p)
    def amp_xy(d):
        best=0; bi=None; bv=None
        for i in range(d['a']+1,len(d['bars'])):
            for v in d['bars'][i][1:3]:
                if abs(v)>best: best=abs(v); bi=i; bv=v
        return xy(d['p1']['t']+(bi-d['a'])*d['step'], d['p1']['p']*math.exp(d['k']*bv))
    def drag(a,b2,hold=False):
        if mob:
            cdp=ctx.new_cdp_session(pg)
            cdp.send('Input.dispatchTouchEvent',{'type':'touchStart','touchPoints':[{'x':a[0],'y':a[1]}]}); pg.wait_for_timeout(500 if hold else 60)
            for k in range(1,9): cdp.send('Input.dispatchTouchEvent',{'type':'touchMove','touchPoints':[{'x':a[0]+(b2[0]-a[0])*k/8,'y':a[1]+(b2[1]-a[1])*k/8}]}); pg.wait_for_timeout(16)
            cdp.send('Input.dispatchTouchEvent',{'type':'touchEnd','touchPoints':[]})
        else:
            pg.mouse.move(*a); pg.mouse.down(); pg.mouse.move(*b2, steps=8); pg.mouse.up()
        pg.wait_for_timeout(300)
        return pg.evaluate("__s.drawings.find(d=>d.type==='barpat')")
    hxy=lambda k: (lambda h:(X+h['x'],Y+h['y']))(pg.evaluate(f"__bph(__s.drawings.find(d=>d.type==='barpat')).find(h=>h.k==='{k}')"))
    span=lambda d: (len(d['bars'])-1)*d['step']
    d0=pg.evaluate("__s.drawings.find(d=>d.type==='barpat')")
    t0=lambda d: d['p1']['t']-d['a']*d['step']
    ex,ey=hxy('bpEnd'); d1=drag((ex,ey),(ex+60,ey))
    print(' right ↔: step', d0['step'], '->', round(d1['step']), '· left edge kept', abs(t0(d1)-t0(d0))<d0['step'], '· k same', d1['k']==d0['k'])
    sx,sy=hxy('bpStart'); d1b=drag((sx,sy),(sx-40,sy))
    tN=lambda d: t0(d)+span(d)
    print(' left ↔: step', d1['step'], '->', round(d1b['step']), '· right edge kept', abs(tN(d1b)-tN(d1))<d1['step'])
    import math
    lo=lambda d: min(d['p1']['p']*math.exp(d['k']*v) for b in d['bars'] for v in b[1:3])
    hi=lambda d: max(d['p1']['p']*math.exp(d['k']*v) for b in d['bars'] for v in b[1:3])
    tx,ty=hxy('bpTop'); d2a=drag((tx,ty),(tx,ty-40))
    print(' top ↕: k', d1b['k'], '->', d2a['k'], '· bottom kept', abs(lo(d2a)-lo(d1b))/lo(d1b)<1e-4, '· top higher', hi(d2a)>hi(d1b))
    bx,by=hxy('bpBot'); d2=drag((bx,by),(bx,by-25))
    print(' bottom ↕: k', d2a['k'], '->', d2['k'], '· top kept', abs(hi(d2)-hi(d2a))/hi(d2a)<1e-4)
    # empty space inside its box does not move it any more
    mid=pg.evaluate("(()=>{const d=__s.drawings.find(d=>d.type==='barpat'); const h=__bph(d); return [ (h[0].x+h[1].x)/2, h[2].y-40 ]})()")
    de=drag((X+mid[0],Y+mid[1]),(X+mid[0]-40,Y+mid[1]+30),hold=True)
    print(' empty space above it: not moved', de['p1']==d2['p1'])
    # move: grab a future candle body
    i=d2['a']+3; t=d2['p1']['t']+3*d2['step']; o,hh,l,c=d2['bars'][i]; mx,my=xy(t, d2['p1']['p']*math.exp(d2['k']*(o+c)/2))
    d3=drag((mx,my),(mx-40,my+30),hold=True)
    print(' move: anchor moved', d3['p1']!=d2['p1'], 'k/step same', d3['k']==d2['k'] and d3['step']==d2['step'])
    pg.evaluate("(()=>{const d=__s.drawings.find(d=>d.type==='barpat'); __s.selected=d.id; __ui();})()"); pg.wait_for_timeout(300); pg.screenshot(path=f'fr_pinned_{name}.png')
    ctx.close()
b.close(); pw.stop()
# «Свой фрактал»: copy a range of candles by two clicks, it lands after the last candle and moves like a found one
pw=sync_playwright().start(); b=pw.chromium.launch(executable_path=os.environ.get('CHROME') or None,args=['--no-sandbox'])
for name,(w,h,mob) in {'desk':(1360,860,False),'phone':(390,820,True)}.items():
    ctx=b.new_context(viewport={'width':w,'height':h},is_mobile=mob,has_touch=mob,device_scale_factor=2 if mob else 1); ctx.route('**/*',route); pg=ctx.new_page(); pg.on('pageerror',lambda e:print('PAGEERR',e))
    pg.goto('file://'+HERE+'/hook.html'); pg.evaluate("localStorage.clear(); localStorage.setItem('smc.tf', JSON.stringify('1h'))"); pg.reload(); pg.wait_for_timeout(1500)
    pg.evaluate("document.getElementById('frToggle').click()"); pg.wait_for_timeout(200)
    pg.evaluate("document.getElementById('frOwn').click()"); pg.wait_for_timeout(200)
    print(name, 'own: tool', pg.evaluate("__s.tool"), '· panel closed', not pg.is_visible('#frRun'))
    box=pg.locator('#chart').bounding_box(); X,Y=box['x'],box['y']
    n=pg.evaluate("__s.bars.length")
    tx=lambda k: X+pg.evaluate(f"__c.timeScale().timeToCoordinate(__s.bars[{n}-{k}].time)")
    y=Y+box['height']*0.3
    for k in (30, 12):
        (pg.touchscreen.tap(tx(k),y) if mob else pg.mouse.click(tx(k),y)); pg.wait_for_timeout(250)
    d=pg.evaluate("__s.drawings.find(d=>d.type==='barpat')")
    last=pg.evaluate("__s.bars[__s.bars.length-1]")
    print(' copied', d and len(d['bars']), 'manual', d and d.get('manual'), 'starts after last candle', d and d['p1']['t']==last['time']+3600, 'at last close', d and abs(d['p1']['p']-last['close'])<1e-6, 'selected', pg.evaluate("__s.selected")==(d and d['id']), 'tool', pg.evaluate("__s.tool"))
    pg.evaluate("(()=>{const L=__s.bars.length; __c.timeScale().setVisibleLogicalRange({from:L-50,to:L+30});})()"); pg.wait_for_timeout(300)
    pg.screenshot(path=f'fr_own_{name}.png')
    ctx.close()
b.close(); pw.stop()
