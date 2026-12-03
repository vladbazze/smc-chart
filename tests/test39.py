import os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); os.chdir(HERE); sys.path.insert(0, HERE)
import json, time, sys
from urllib.parse import urlparse, parse_qs
from playwright.sync_api import sync_playwright
sys.path.insert(0,'.')
from mkdata import consistent
DATA=consistent()
lib=open('node_modules/lightweight-charts/dist/lightweight-charts.standalone.production.js').read()
socks=[]
mobile=len(sys.argv)>1
with sync_playwright() as pw:
    b=pw.chromium.launch(executable_path=os.environ.get('CHROME') or None,args=['--no-sandbox'])
    if mobile: pg=b.new_context(viewport={'width':390,'height':820},has_touch=True,is_mobile=True,device_scale_factor=2).new_page()
    else: pg=b.new_page(viewport={'width':1360,'height':860})
    pg.on('pageerror',lambda e:print('PAGEERR',e))
    pg.on('console',lambda m: print('CONSOLE',m.text) if m.type=='error' else None)
    def route(r):
        u=r.request.url
        if u.startswith('file'): return r.continue_()
        if 'unpkg' in u: return r.fulfill(body=lib,content_type='application/javascript')
        q=parse_qs(urlparse(u).query)
        if 'klines' in u:
            iv=q['interval'][0]
            if iv not in DATA: return r.fulfill(body='[]',content_type='application/json',headers={'access-control-allow-origin':'*'})
            d=DATA[iv]
            if 'endTime' in q: d=[k for k in d if k[0]<=int(q['endTime'][0])]
            return r.fulfill(body=json.dumps(d[-int(q['limit'][0]):]),content_type='application/json',headers={'access-control-allow-origin':'*'})
        return r.fulfill(body='{"openPrice":"60000","serverTime":%d}'%int(time.time()*1000),content_type='application/json',headers={'access-control-allow-origin':'*'})
    pg.route('**/*',route)
    pg.route_web_socket(lambda u: True, lambda ws: socks.append(ws))
    pg.goto('file://'+HERE+'/hook.html'); pg.evaluate("localStorage.clear()"); pg.reload(); pg.wait_for_timeout(1500)
    pg.click('#tf button[data-tf="1h"]'); pg.wait_for_timeout(800)
    box=pg.locator('#chart').bounding_box(); X,Y,W,H=box['x'],box['y'],box['width'],box['height']
    acc=lambda k: pg.evaluate(f"JSON.parse(localStorage.getItem('{k}')||'null')")
    # ---- replay
    pg.click('#simToggle'); pg.wait_for_timeout(200)
    pg.click('#simMode button[data-m="replay"]'); pg.click('#rpPick'); pg.wait_for_timeout(100)
    box=pg.locator('#chart').bounding_box(); X,Y,W,H=box['x'],box['y'],box['width'],box['height']
    pg.mouse.click(X+W*0.35,Y+H*0.3); pg.wait_for_timeout(600)
    n0=pg.evaluate("__s.bars.length"); print('replay bars', n0, 'bar visible', not pg.locator('#rpBar').is_hidden())
    pg.click('#simSide button[data-s="1"]'); pg.wait_for_timeout(200)
    print('place btn:', pg.inner_text('#simPlace'), '| sum:', pg.inner_text('#simSum').replace('\n',' / '))
    pg.screenshot(path='sim_draft.png')
    pg.click('#simPlace'); pg.wait_for_timeout(200)
    r=acc('smc.replay'); t=r['trades'][0]; print('opened', t['status'], t['side'], round(t['entry'],1), 'stop', t['stop'], 'take', t['take'], 'qty', round(t['qty'],4))
    # drag stop line closer
    ys=pg.evaluate(f"__ser.priceToCoordinate({t['stop']})"); ye=pg.evaluate(f"__ser.priceToCoordinate({t['entry']})")
    pg.mouse.move(X+W*0.5, Y+ys); pg.mouse.down(); pg.mouse.move(X+W*0.5, Y+(ys+ye)/2, steps=5); pg.mouse.up(); pg.wait_for_timeout(200)
    t2=acc('smc.replay')['trades'][0]; print('stop dragged', t['stop'], '->', t2['stop'], 'range unchanged?')
    for i in range(80):
        pg.click('#rpNext')
        if not acc('smc.replay')['trades']: break
    r=acc('smc.replay'); print('after steps', i+1, 'open', len(r['trades']), 'hist', [(h['reason'], round(h['r'],2), round(h['pnl'],2)) for h in r['hist']], 'bal', round(r['balance'],2))
    pg.screenshot(path='sim_replay.png')
    # play fast
    pg.click('#rpSpeed'); pg.click('#rpSpeed'); pg.click('#rpPlay'); pg.wait_for_timeout(1500); pg.click('#rpPlay')
    print('bars after play', pg.evaluate("__s.bars.length"))
    # tf switch during replay
    clock_bar=pg.evaluate("__s.bars[__s.bars.length-1].time")
    pg.click('#tf button[data-tf="4h"]'); pg.wait_for_timeout(900)
    print('4h replay last', pg.evaluate("__s.bars[__s.bars.length-1].time")<=clock_bar, 'bar visible', not pg.locator('#rpBar').is_hidden(), pg.inner_text('#rpDate'))
    pg.click('#tf button[data-tf="1h"]'); pg.wait_for_timeout(900)
    pg.click('#rpExit'); pg.wait_for_timeout(900)
    print('exit: bars', pg.evaluate("__s.bars.length"), 'bar hidden', pg.locator('#rpBar').is_hidden())
    # ---- live paper
    pg.click('#simMode button[data-m="live"]'); pg.wait_for_timeout(200)
    live=[w for w in socks if 'kline_1h' in w.url][-1]
    last=DATA['1h'][-1]; px=float(last[4])
    def tick(p):
        k={'t':last[0],'o':last[1],'h':max(float(last[2]),p),'l':min(float(last[3]),p),'c':p,'v':'10','n':5,'V':'6'}
        live.send(json.dumps({'k':k})); pg.wait_for_timeout(120)
    tick(px)
    pg.click('#simSide button[data-s="1"]'); pg.wait_for_timeout(150)
    pg.click('#simPlace'); pg.wait_for_timeout(150)
    p=acc('smc.paper'); t=p['trades'][0]; print('live open', t['status'], t['entry'], t['take'])
    # limit short above
    pg.click('#simSide button[data-s="-1"]'); pg.click('#simType button[data-t="limit"]'); pg.wait_for_timeout(100)
    pg.fill('#simEntry', str(round(px*1.004,1))); pg.fill('#simStop', str(round(px*1.01,1))); pg.fill('#simTake', str(round(px*0.99,1)))
    pg.click('#simPlace'); pg.wait_for_timeout(150)
    print('orders', [(x['status'],x['side']) for x in acc('smc.paper')['trades']])
    for p_ in [px*1.002, px*1.005, t['take']+1]: tick(p_)
    p=acc('smc.paper'); print('live after ticks: open', [(x['status'],x['side']) for x in p['trades']], 'hist', [(h['reason'],round(h['r'],2)) for h in p['hist']], 'bal', round(p['balance'],2))
    pg.wait_for_timeout(300)
    pg.screenshot(path='sim_live.png')
    pg.click('#themeBtn'); pg.wait_for_timeout(200); pg.screenshot(path='theme_pop.png'); pg.click('#themeSeg button[data-theme="grey"]'); pg.click('#themeClose')
    b.close()
