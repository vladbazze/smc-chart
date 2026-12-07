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
RECENT.append({'id':'zz|l|1','sym':'ETHUSDT','title':'ETH','body':'уровень 3 000 · цена 3 001','t':int(time.time()*1000)})
ctx=b.new_context(viewport={'width':390,'height':820},is_mobile=True,has_touch=True,device_scale_factor=2); ctx.route('**/*',route); pg=ctx.new_page(); pg.on('pageerror',lambda e:print('PAGEERR',e))
pg.goto('file://'+HERE+'/hook.html'); pg.evaluate("localStorage.clear(); localStorage.setItem('smc.tf', JSON.stringify('1h'))"); pg.reload(); pg.wait_for_timeout(1500)
pg.tap('#alertBtn'); pg.wait_for_timeout(200); pg.tap('#alertSteps button[data-k="1"]'); pg.tap('#alertNew button[type=submit]'); pg.wait_for_timeout(500)
print('push note after first alert:', pg.text_content('#alertPushNote')[:90])
pg.tap('#alertClose')
lv=pg.evaluate("__s.drawings.find(d=>d.alert).p1.p"); c=pg.evaluate("__s.bars[__s.bars.length-1].close")
pg.evaluate("Object.defineProperty(document,'hidden',{configurable:true,get:()=>true})")
tick=lambda p: pg.evaluate(f"__apply({{...__s.bars[__s.bars.length-1], close:{p}, high:Math.max(__s.bars[__s.bars.length-1].high,{p})}})")
tick(c); tick(lv*1.001); pg.wait_for_timeout(300)
pg.evaluate("Object.defineProperty(document,'hidden',{configurable:true,get:()=>false})")
print('missed bar', pg.is_visible('#alertMissedBar'), pg.evaluate("[...document.querySelectorAll('#alertMissedList button')].map(b=>b.textContent)"))
pg.screenshot(path='missed_phone.png')
pg.tap('#alertMissedClose'); print('dismissed', pg.is_hidden('#alertMissedBar'))
# server events: first pull only catches up; later ones show
pg.evaluate("localStorage.setItem('smc.alertKey', JSON.stringify('k'.repeat(20)))"); pg.reload(); pg.wait_for_timeout(2500)
print('first pull missed', pg.is_visible('#alertMissedBar'), 'seen set', pg.evaluate("localStorage.getItem('smc.alertSeen')") is not None)
RECENT.append({'id':'yy|l|2','sym':'SOLUSDT','title':'SOL','body':'уровень 150 · цена 150,1','t':int(time.time()*1000)+5})
pg.reload(); pg.wait_for_timeout(2500)
print('later pull missed', pg.is_visible('#alertMissedBar'), pg.evaluate("[...document.querySelectorAll('#alertMissedList button')].map(b=>b.textContent)"))
b.close(); pw.stop()
