import os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); os.chdir(HERE); sys.path.insert(0, HERE)
import json, time, sys
from urllib.parse import urlparse, parse_qs
from playwright.sync_api import sync_playwright
sys.path.insert(0,'.')
from mkdata import consistent
DATA=consistent()
lib=open('node_modules/lightweight-charts/dist/lightweight-charts.standalone.production.js').read()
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
            return r.fulfill(body=json.dumps(DATA[iv][-int(q['limit'][0]):]),content_type='application/json',headers={'access-control-allow-origin':'*'})
        return r.fulfill(body='{"openPrice":"60000","serverTime":%d}'%int(time.time()*1000),content_type='application/json',headers={'access-control-allow-origin':'*'})
    pg.route('**/*',route)
    pg.goto('file://'+HERE+'/hook.html'); pg.evaluate("localStorage.clear(); localStorage.setItem('smc.symbol', JSON.stringify('BTCUSDT')); localStorage.setItem('smc.theme', JSON.stringify('grey')); localStorage.setItem('smc.fresh', 'false')"); pg.reload(); pg.wait_for_timeout(1800)
    pg.click('#tf button[data-tf="1h"]'); pg.wait_for_timeout(900)
    n=pg.evaluate("__s.bars.length"); pg.evaluate(f"__c.timeScale().setVisibleLogicalRange({{from:{n-60},to:{n+10}}})"); pg.wait_for_timeout(300)
    bars=pg.evaluate("__s.bars.slice(-40)")
    e=bars[20]['close']
    pg.evaluate(f"__s.drawings=[{{id:'z1',type:'rect',p1:{{t:{bars[5]['time']},p:{e*1.01}}},p2:{{t:{bars[35]['time']},p:{e*0.99}}}}},{{id:'p1',type:'short',t1:{bars[22]['time']},t2:{bars[-1]['time']},entry:{e},stop:{e*1.015},target:{e*0.97}}}]")
    pg.wait_for_timeout(600)
    pg.screenshot(path='bg_grid.png')
    print('fvgs', pg.evaluate("(__s.fvgs||[]).length"))
    # background menu
    pg.click('#themeBtn'); pg.wait_for_timeout(200)
    pg.click('#bgMode button[data-m="grad"]'); pg.wait_for_timeout(200)
    pg.click('#bgC1'); pg.click('#bgGrid .swatch[data-color="#131722"]'); pg.click('#bgC2'); pg.click('#bgGrid .swatch[data-color="#0c3299"]')
    pg.click('#gridMode button[data-g="h"]'); pg.wait_for_timeout(500)
    pg.screenshot(path='bg_menu.png')
    print('bg', pg.evaluate("localStorage.getItem('smc.bg')"))
    pg.click('#themeClose'); pg.wait_for_timeout(400); pg.screenshot(path='bg_grad.png')
    # pan: zones follow candles
    box=pg.locator('#chart').bounding_box()
    pg.mouse.move(box['x']+400,box['y']+300); pg.mouse.down(); pg.mouse.move(box['x']+250,box['y']+300,steps=6); pg.mouse.up(); pg.wait_for_timeout(300)
    pg.screenshot(path='bg_pan.png')
    b.close()
