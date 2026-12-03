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
            d=DATA[iv]
            if 'endTime' in q: d=[k for k in d if k[0]<=int(q['endTime'][0])]
            if 'startTime' in q: d=[k for k in d if k[0]>=int(q['startTime'][0])][:int(q['limit'][0])]
            else: d=d[-int(q['limit'][0]):]
            return r.fulfill(body=json.dumps(d),content_type='application/json',headers={'access-control-allow-origin':'*'})
        return r.fulfill(body='{"openPrice":"60000","serverTime":%d}'%int(time.time()*1000),content_type='application/json',headers={'access-control-allow-origin':'*'})
    pg.route('**/*',route)
    pg.goto('file://'+HERE+'/hook.html'); pg.evaluate("localStorage.clear()"); pg.reload(); pg.wait_for_timeout(1500)
    pg.click('#tf button[data-tf="4h"]'); pg.wait_for_timeout(800)
    pg.click('#simToggle'); pg.click('#simMode button[data-m="replay"]'); pg.click('#rpPick')
    box=pg.locator('#chart').bounding_box(); X,Y,W,H=box['x'],box['y'],box['width'],box['height']
    pg.mouse.click(X+W*0.4,Y+H*0.3); pg.wait_for_timeout(500)
    L=lambda: pg.evaluate("(b=>[b.time,b.open,b.high,b.low,b.close].map(x=>Math.round(x)))(__s.bars[__s.bars.length-1])")
    n0=pg.evaluate("__s.bars.length"); last0=L()
    print('options', pg.evaluate("[...document.querySelectorAll('#rpStepTf option')].map(o=>o.textContent)"))
    pg.select_option('#rpStepTf','1h'); pg.wait_for_timeout(500)
    for i in range(4):
        pg.click('#rpNext'); pg.wait_for_timeout(80)
        print(i, pg.evaluate("__s.bars.length")-n0, L(), pg.inner_text('#rpDate'))
    full4h=[k for k in DATA['4h'] if k[0]//1000+pg.evaluate("-new Date().getTimezoneOffset()*60")==L()[0]][0]
    print('real 4h bar', [round(float(x)) for x in full4h[1:5]])
    # trade on sub-steps
    pg.click('#simSide button[data-s="1"]'); pg.click('#simPlace')
    for i in range(40):
        pg.click('#rpNext')
        if not json.loads(pg.evaluate("localStorage.getItem('smc.replay')"))['trades']: break
    print('closed after sub steps', i+1, json.loads(pg.evaluate("localStorage.getItem('smc.replay')"))['hist'][:1][0]['reason'] if json.loads(pg.evaluate("localStorage.getItem('smc.replay')"))['hist'] else None)
    # half candle then switch back to whole candles
    pg.click('#rpNext'); pg.click('#rpNext')
    partial=L(); pg.select_option('#rpStepTf',''); pg.wait_for_timeout(300)
    print('finish partial', partial, '->', L())
    pg.click('#rpNext'); print('whole step', L())
    # switch TF to 1h and back while sub mode
    pg.select_option('#rpStepTf','1h'); pg.wait_for_timeout(400); pg.click('#rpNext'); pg.click('#rpNext'); p2=L()
    pg.click('#tf button[data-tf="1d"]'); pg.wait_for_timeout(900); print('1d opts', pg.evaluate("[...document.querySelectorAll('#rpStepTf option')].map(o=>o.value)"), 'sel', pg.evaluate("document.getElementById('rpStepTf').value"))
    pg.click('#tf button[data-tf="4h"]'); pg.wait_for_timeout(900); print('back 4h partial', p2, '->', L())
    pg.click('#rpMarks'); print('marks', pg.evaluate("document.getElementById('simMarks').checked"))
    pg.screenshot(path='substep.png')
    b.close()
