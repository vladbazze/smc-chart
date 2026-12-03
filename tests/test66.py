import os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); os.chdir(HERE); sys.path.insert(0, HERE)
import sys
exec(open(os.path.join(HERE,'test65.py')).read().split("with sync_playwright() as pw:")[0])
with sync_playwright() as pw:
    b=pw.chromium.launch(executable_path=os.environ.get('CHROME') or None,args=['--no-sandbox'])
    def route(r):
        u=r.request.url
        if '127.0.0.1' in u: return r.continue_()
        if 'unpkg' in u: return r.fulfill(body=lib,content_type='application/javascript')
        q=parse_qs(urlparse(u).query)
        if 'klines' in u:
            iv=q['interval'][0]
            if iv not in DATA: return r.fulfill(body='[]',content_type='application/json',headers={'access-control-allow-origin':'*'})
            return r.fulfill(body=json.dumps(DATA[iv][-int(q['limit'][0]):]),content_type='application/json',headers={'access-control-allow-origin':'*'})
        return r.fulfill(body='{"openPrice":"60000","serverTime":%d}'%int(time.time()*1000),content_type='application/json',headers={'access-control-allow-origin':'*'})
    for name,(w,h,mob) in {'desk':(1440,860,False),'phone':(390,820,True),'land':(860,390,True)}.items():
        ctx=b.new_context(viewport={'width':w,'height':h},is_mobile=mob,has_touch=mob,device_scale_factor=2 if mob else 1)
        ctx.route('**/*',route)
        pg=ctx.new_page(); pg.on('pageerror',lambda e:print('PAGEERR',e))
        pg.goto('http://127.0.0.1:8765/hook.html'); pg.evaluate("localStorage.clear(); localStorage.setItem('smc.layout', JSON.stringify({kind:'tf',n:3,link:true,panes:[{s:'BTCUSDT',tf:'15m'},{s:'BTCUSDT',tf:'1h'},{s:'BTCUSDT',tf:'4h'}]}))"); pg.reload(); pg.wait_for_timeout(3500)
        pg.screenshot(path=f'lay_{name}.png')
        fr=[f for f in pg.frames if 'pane=' in f.url]
        print(name, [f.evaluate("(()=>{const r=document.getElementById('layoutBtn').getBoundingClientRect();return [Math.round(r.right), innerWidth, Math.round(document.querySelector('header').getBoundingClientRect().height)]})()") for f in fr])
        ctx.close()
    b.close()
srv.shutdown()
