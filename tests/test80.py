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
    for name,(w,h,mob) in {'desk':(1440,860,False),'phone':(390,820,True)}.items():
        ctx=b.new_context(viewport={'width':w,'height':h},is_mobile=mob,has_touch=mob,device_scale_factor=2 if mob else 1)
        ctx.route('**/*',route)
        pg=ctx.new_page(); pg.on('pageerror',lambda e:print('PAGEERR',e))
        pg.goto('http://127.0.0.1:8765/hook.html'); pg.evaluate("localStorage.clear(); localStorage.setItem('smc.symbol', JSON.stringify('BTCUSDT')); localStorage.setItem('smc.tf', JSON.stringify('1h'))"); pg.reload(); pg.wait_for_timeout(1200)
        if name=='phone':
            pg.screenshot(path='sheet_phone.png', clip={'x':0,'y':0,'width':390,'height':260})
        if name=='phone': pg.click('#moreBtn')   # on a phone «Графики» lives under «Ещё»
        pg.click('#layoutBtn'); pg.click('#layoutSeg button[data-lay="tf2"]'); pg.wait_for_timeout(3500)
        fr=[f for f in pg.frames if 'pane=' in f.url]
        print(name, [f.evaluate("__s.tf+' '+document.querySelector('#sheetSeg [aria-pressed=true]').textContent") for f in fr])
        fr[1].evaluate("__s.drawings.push({id:'x',type:'h',p1:{t:__s.bars[__s.bars.length-5].time,p:__s.bars[__s.bars.length-1].close}}); localStorage.setItem('smc.draw.BTCUSDT@intra', JSON.stringify(__s.drawings))"); pg.wait_for_timeout(400)
        print(' pane0 drawings', fr[0].evaluate("__s.drawings.length"), 'pane1', fr[1].evaluate("__s.drawings.length"))
        pg.screenshot(path=f'tf2_{name}.png')
        ctx.close()
    b.close()
srv.shutdown()
