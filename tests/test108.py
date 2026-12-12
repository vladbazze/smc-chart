import os, sys
# 108: a fired alert leaves the chart (alert-only level removed, own drawing keeps itself without the bell) and goes to
# «Сработавшие» in the alert list; old fired alerts are swept there at start; ⟳ sets it again, ✕ / «Очистить» drop it.
HERE = os.path.dirname(os.path.abspath(__file__)); os.chdir(HERE); sys.path.insert(0, HERE)
src=open('test82.py').read().split("    for name,(w,h,mob)")[0].replace("with sync_playwright() as pw:","pw=sync_playwright().start()\nif True:")
src=src.replace("    def route(r):\n        u=r.request.url\n","""    def route(r):
        u=r.request.url
        if 'workers.dev' in u:
            body=r.request.post_data
            srv.append((r.request.method, urlparse(u).path, body))
            if r.request.method=='OPTIONS': return r.fulfill(status=204, headers={'access-control-allow-origin':'*','access-control-allow-headers':'content-type, x-key','access-control-allow-methods':'GET, POST, OPTIONS'})
            p=urlparse(u).path
            res={'ok':True}
            if p=='/recent': res={'items':RECENT}
            return r.fulfill(body=json.dumps(res),content_type='application/json',headers={'access-control-allow-origin':'*'})
""")
srv=[]; RECENT=[]
exec(src)

for name,(w,h,mob) in {'desk':(1360,860,False),'phone':(390,820,True)}.items():
    ctx=b.new_context(viewport={'width':w,'height':h},is_mobile=mob,has_touch=mob,device_scale_factor=2 if mob else 1); ctx.route('**/*',route); pg=ctx.new_page(); pg.on('pageerror',lambda e:print('PAGEERR',e))
    pg.goto('file://'+HERE+'/hook.html'); pg.evaluate("localStorage.clear(); localStorage.setItem('smc.tf', JSON.stringify('1h')); localStorage.setItem('smc.alertAsked','true')")
    # an old fired alert-only level on BTC (from before this version) and a fired one on ETH's tab 2
    pg.evaluate("""(()=>{ const now=Date.now();
      localStorage.setItem('smc.draw.BTCUSDT', JSON.stringify([{id:'old',type:'h',p1:{t:1,p:70000},alert:{on:true,at:now-9e5,geo:'x',legs:{l:{side:1,fired:now-6e5}}}}]));
      localStorage.setItem('smc.draw.ETHUSDT@intra', JSON.stringify([{id:'e1',type:'h',p1:{t:1,p:3000},text:'Мой уровень',alert:{on:true,at:now-9e5,geo:'x',legs:{l:{side:1,fired:now-5e5}}}}]));
      localStorage.setItem('smc.draw.BTCUSDT.backup_claude9', JSON.stringify([{id:'bk',type:'h',p1:{t:1,p:1},alert:{on:true,at:1,geo:'x',legs:{l:{side:1}}}}]));
    })()""")
    pg.reload(); pg.wait_for_timeout(2500)
    print(name,'swept: BTC drawings', pg.evaluate("__s.drawings.length"), '· ETH tab2', pg.evaluate("JSON.parse(localStorage.getItem('smc.draw.ETHUSDT@intra')).map(d=>[d.text, !!d.alert])"),
          '· log', pg.evaluate("(JSON.parse(localStorage.getItem('smc.alertLog'))||[]).map(e=>e.title+' '+e.lab+(e.note?' / '+e.note:''))"))
    last=pg.evaluate("__s.bars[__s.bars.length-1]"); c=last['close']; t=last['time']
    # own level with a caption + alert, and an alert-only level, both 1% above
    pg.evaluate(f"""(()=>{{ const L=__s.bars[__s.bars.length-1];
      __s.drawings.push({{id:'own',type:'h',p1:{{t:{t},p:{c}*1.01}},text:'Хай недели'}}); __s.selected='own'; __s.editFor='own'; __ui(); }})()""")
    pg.evaluate("document.getElementById('swAlert').click()"); pg.wait_for_timeout(200)
    pg.evaluate("__s.selected=null; __s.editFor=null; __ui()")
    pg.evaluate("document.getElementById('alertBtn').click()"); pg.wait_for_timeout(200)
    pg.fill('#alertNewPx', str(round(c*1.008,1))); pg.evaluate("document.getElementById('alertNew').requestSubmit()"); pg.wait_for_timeout(300)
    print(' armed: badge', pg.text_content('#alertBtnN'), '· only flag', pg.evaluate("__s.drawings.filter(d=>d.alert).map(d=>d.id+':'+!!d.alert.only)"))
    tick=lambda p: pg.evaluate(f"__apply({{...__s.bars[__s.bars.length-1], close:{p}, high:Math.max(__s.bars[__s.bars.length-1].high,{p})}})")
    tick(c); tick(c*1.012); pg.wait_for_timeout(500)
    print(' fired: drawings', pg.evaluate("__s.drawings.map(d=>d.id+(d.alert?'🔔':'')+(d.text?' '+d.text:''))"), '· badge', repr(pg.text_content('#alertBtnN')))
    rows=pg.evaluate("[...document.querySelectorAll('#alertList .alert-row')].map(r=>r.innerText.split('\\n')[0])")
    print(' list', len(rows), rows)
    pg.screenshot(path=f'alerts_fired_{name}.png')
    # ⟳ the first fired one again, ✕ one, then clear
    n0=pg.evaluate("__s.drawings.filter(d=>d.alert).length")
    pg.evaluate("[...document.querySelectorAll('#alertList .alert-row.done button[title^=\"Поставить\"]')].pop().click()"); pg.wait_for_timeout(200)
    print(' ⟳ again: armed', pg.evaluate("__s.drawings.filter(d=>d.alert).length")-n0)
    k0=len(pg.evaluate("JSON.parse(localStorage.getItem('smc.alertLog'))"))
    pg.evaluate("document.querySelector('#alertList .alert-row.done button[title=\"Убрать из списка\"]').click()"); pg.wait_for_timeout(150)
    print(' ✕: log', k0, '->', len(pg.evaluate("JSON.parse(localStorage.getItem('smc.alertLog'))")))
    pg.evaluate("[...document.querySelectorAll('#alertList .alert-head button')][0].click()"); pg.wait_for_timeout(150)
    print(' Очистить: log', len(pg.evaluate("JSON.parse(localStorage.getItem('smc.alertLog'))")), '· backup listed', pg.evaluate("document.getElementById('alertList').innerText.includes('backup')"))
    ctx.close()
b.close(); pw.stop()
