import os, sys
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
ctx=b.new_context(viewport={'width':1360,'height':860}); ctx.route('**/*',route); pg=ctx.new_page(); pg.on('pageerror',lambda e:print('PAGEERR',e))
pg.goto('file://'+HERE+'/hook.html'); pg.evaluate("localStorage.clear(); localStorage.setItem('smc.tf', JSON.stringify('1h')); localStorage.setItem('smc.alertAsked','true')"); pg.reload(); pg.wait_for_timeout(1500)
box=pg.locator('#chart').bounding_box(); X,Y=box['x'],box['y']
last=pg.evaluate("__s.bars[__s.bars.length-1]"); c=last['close']; t=last['time']
yof=lambda p: Y+pg.evaluate(f"__ser.priceToCoordinate({p})")
if not pg.is_visible('#tools button[data-tool="alert"]'): pg.click('#toolsToggle')
# price alert 1% above
pg.click('#tools button[data-tool="alert"]'); pg.mouse.click(X+500, yof(c*1.01)); pg.wait_for_timeout(300)
d=pg.evaluate("__s.drawings.find(d=>d.alert)"); lv=d['p1']['p']
print('alert drawing', d['type'], 'side', d['alert']['legs'], 'badge', pg.text_content('#alertBtnN'))
tick=lambda p: pg.evaluate(f"__apply({{...__s.bars[__s.bars.length-1], close:{p}, high:Math.max(__s.bars[__s.bars.length-1].high,{p})}})")
tick(c); tick(lv*0.999); pg.wait_for_timeout(200)
print('not yet', pg.evaluate("__s.drawings.find(d=>d.alert).alert.legs.l.fired"))
tick(lv*1.0005); pg.wait_for_timeout(400)
print('fired: level gone from chart', not pg.evaluate("__s.drawings.some(d=>d.type==='h')"), '| in «Сработавшие»', pg.evaluate("(JSON.parse(localStorage.getItem('smc.alertLog'))||[]).map(e=>e.lab)"), '| toast', pg.evaluate("document.body.innerText.includes('🔔 BTC')"), '| badge', repr(pg.text_content('#alertBtnN')))
# zone armed inside: waits to leave, then fires on re-entry from above
pg.evaluate(f"(()=>{{const d={{id:'z1',type:'rect',p1:{{t:{t}-36000,p:{c}*0.995}},p2:{{t:{t},p:{c}*1.003}}}}; __s.drawings.push(d); __s.selected='z1'; __s.editFor='z1'; __ui(); }})()")
tick(c); pg.wait_for_timeout(100)
print('zone: no alert button now', pg.is_hidden('#swAlert'))
# list popup
pg.click('#alertBtn'); pg.wait_for_timeout(300)
print('list', pg.evaluate("[...document.querySelectorAll('#alertList .alert-row')].map(r=>r.innerText.replace(/\\n/g,' / '))"))
pg.screenshot(path='alerts_desk.png')
print('server calls (no key yet):', [x[1] for x in srv][:6])
pg.evaluate("localStorage.setItem('smc.alertKey', JSON.stringify('k'.repeat(20)))"); pg.reload(); pg.wait_for_timeout(3500)
paths=[x[1] for x in srv if x[0]=='POST']; al=[x for x in srv if x[1]=='/alerts' and x[0]=='POST']
print('after key: posts', paths[:5], '| alerts sent', len(json.loads(al[-1][2])['alerts']) if al else None)
b.close(); pw.stop()
