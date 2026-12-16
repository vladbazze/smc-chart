import os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); os.chdir(HERE); sys.path.insert(0, HERE)
# 113: the drawing settings card is a compact TradingView-like card (title, actions, labelled rows, no row wider than the card);
# a channel has six handles: both ends of both lines and each line's middle
src=open('test82.py').read().split("    for name,(w,h,mob)")[0].replace("with sync_playwright() as pw:","pw=sync_playwright().start()\nif True:")
exec(src)
for name,(w,h,mob) in {'desk':(1360,860,False),'phone':(390,820,True)}.items():
    ctx=b.new_context(viewport={'width':w,'height':h},is_mobile=mob,has_touch=mob); ctx.route('**/*',route); pg=ctx.new_page(); pg.on('pageerror',lambda e:print('PAGEERR',e))
    pg.goto('file://'+HERE+'/hook.html'); pg.evaluate("localStorage.clear(); localStorage.setItem('smc.fresh','true')"); pg.reload(); pg.wait_for_timeout(1300)
    bars=pg.evaluate("__s.bars")
    t1,t2=bars[-60]['time'],bars[-20]['time']; p1,p2=bars[-60]['low'],bars[-20]['low']; off=(bars[-60]['high']-bars[-60]['low'])*3
    pg.evaluate(f"__s.drawings=[{{id:'c',type:'channel',p1:{{t:{t1},p:{p1}}},p2:{{t:{t2},p:{p2}}},off:{off}}}]; __s.selected='c'; __s.editFor='c'; __ui()"); pg.wait_for_timeout(250)
    card=pg.evaluate("""(()=>{const b=document.getElementById('stylebar').getBoundingClientRect();
      const rows=[...document.querySelectorAll('#stylebar .sb-row')].filter(r=>!r.hidden).map(r=>r.id);
      const over=[...document.querySelectorAll('#stylebar *')].filter(e=>e.offsetParent&&e.getBoundingClientRect().right>b.right+1).map(e=>e.id||e.className).slice(0,3);
      return {w:Math.round(b.width), title:document.getElementById('sbTitle').textContent, rows, over}})()""")
    print(name,'card', card)
    pg.evaluate("__s.editFor=null; __ui()"); pg.wait_for_timeout(100)
    H=pg.evaluate("""(()=>{const d=__s.drawings[0], c=document.getElementById('chart').getBoundingClientRect(), ts=__c.timeScale();
      const X=t=>c.left+ts.timeToCoordinate(t), Y=p=>c.top+__ser.priceToCoordinate(p);
      return {q1:[X(d.p1.t),Y(d.p1.p+d.off)], bmid:[(X(d.p1.t)+X(d.p2.t))/2,(Y(d.p1.p)+Y(d.p2.p))/2]}})()""")
    def drag(a,dy):
        x,y=a
        if mob:
            cdp=ctx.new_cdp_session(pg)
            ev=lambda t,yy: cdp.send('Input.dispatchTouchEvent',{'type':t,'touchPoints':[] if t=='touchEnd' else [{'x':x,'y':yy}]})
            ev('touchStart',y)
            for k in range(1,9): ev('touchMove',y+dy*k/8); pg.wait_for_timeout(25)
            ev('touchEnd',y+dy)
        else:
            pg.mouse.move(x,y); pg.mouse.down(); pg.mouse.move(x,y+dy,steps=8); pg.mouse.up()
        pg.wait_for_timeout(200)
    before=pg.evaluate("JSON.stringify(__s.drawings[0])")
    drag(H['q1'],-40)
    d1=pg.evaluate("__s.drawings[0]")
    print(' upper-left end: p1 moved up', d1['p1']['p']>p1, '| p2 kept', abs(d1['p2']['p']-p2)<1e-6, '| width kept', abs(d1['off']-off)<1e-6)
    pg.evaluate(f"__s.drawings[0]=JSON.parse('{before}'); __s.selected='c'; __ui()"); pg.wait_for_timeout(100)
    drag(H['bmid'],30)
    d2=pg.evaluate("__s.drawings[0]")
    print(' base middle: base moved down', d2['p1']['p']<p1 and d2['p2']['p']<p2, '| upper line kept', abs((d2['p1']['p']+d2['off'])-(p1+off))<1e-6)
    ctx.close()
b.close(); pw.stop()
