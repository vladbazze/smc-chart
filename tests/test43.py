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
with sync_playwright() as pw:
    b=pw.chromium.launch(executable_path=os.environ.get('CHROME') or None,args=['--no-sandbox'])
    pg=b.new_page(viewport={'width':1360,'height':860})
    pg.on('pageerror',lambda e:print('PAGEERR',e))
    def route(r):
        u=r.request.url
        if u.startswith('file'): return r.continue_()
        if 'unpkg' in u: return r.fulfill(body=lib,content_type='application/javascript')
        q=parse_qs(urlparse(u).query)
        if 'klines' in u:
            iv=q['interval'][0]
            if iv not in DATA: return r.fulfill(body='[]',content_type='application/json',headers={'access-control-allow-origin':'*'})
            d=DATA[iv][-int(q['limit'][0]):]
            return r.fulfill(body=json.dumps(d),content_type='application/json',headers={'access-control-allow-origin':'*'})
        return r.fulfill(body='{"openPrice":"60000","serverTime":%d}'%int(time.time()*1000),content_type='application/json',headers={'access-control-allow-origin':'*'})
    pg.route('**/*',route)
    pg.route_web_socket(lambda u: True, lambda ws: socks.append(ws))
    pg.goto('file://'+HERE+'/hook.html'); pg.evaluate("localStorage.clear()"); pg.reload(); pg.wait_for_timeout(1500)
    pg.click('#tf button[data-tf="1h"]'); pg.wait_for_timeout(800)
    pg.click('#simToggle'); pg.click('#simMode button[data-m="live"]')
    live=[w for w in socks if 'kline_1h' in w.url][-1]; last=DATA['1h'][-1]; px=float(last[4])
    def tick(p):
        live.send(json.dumps({'k':{'t':last[0],'o':last[1],'h':max(float(last[2]),p),'l':min(float(last[3]),p),'c':p,'v':'10','n':5,'V':'6'}})); pg.wait_for_timeout(120)
    tick(px)
    acc=lambda: json.loads(pg.evaluate("localStorage.getItem('smc.paper')") or '{}')
    # $ mode, no stop
    pg.click('#simSizeMode button[data-m="usd"]'); pg.fill('#simRisk','5000')
    pg.click('#simSide button[data-s="1"]'); pg.fill('#simStop',''); pg.fill('#simTake','')
    print('label', pg.inner_text('#simSizeL'), '| sum', pg.inner_text('#simSum').replace('\n',' / '), '| btn', pg.inner_text('#simPlace'), pg.is_enabled('#simPlace'))
    pg.click('#simPlace'); t=acc()['trades'][0]; print('usd trade qty', round(t['qty'],5), 'notional', round(t['qty']*t['entry']), 'stop', t['stop'], 'risk', t['riskUsd'])
    pg.click('#simOpen .btn'); pg.wait_for_timeout(100); print('hist r', acc()['hist'][0]['r'], 'stats', pg.inner_text('#simStats'))
    # coins mode with stop
    pg.click('#simSizeMode button[data-m="qty"]'); pg.fill('#simRisk','0.25')
    pg.click('#simSide button[data-s="-1"]')
    print('label', pg.inner_text('#simSizeL'), '| sum', pg.inner_text('#simSum').replace('\n',' / '))
    pg.click('#simPlace'); t=acc()['trades'][0]; print('qty trade', t['qty'], 'risk', round(t['riskUsd'],2))
    # risk mode without stop → error
    pg.click('#simSizeMode button[data-m="risk"]'); pg.click('#simSide button[data-s="1"]'); pg.fill('#simStop','')
    print('risk no stop:', pg.inner_text('#simSum'), pg.is_enabled('#simPlace'))
    pg.screenshot(path='size.png')
    b.close()
