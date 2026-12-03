import os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); os.chdir(HERE); sys.path.insert(0, HERE)
import json, time, sys
from urllib.parse import urlparse, parse_qs
from playwright.sync_api import sync_playwright
sys.path.insert(0,'.')
from mkdata import consistent
DATA=consistent()
lib=open('node_modules/lightweight-charts/dist/lightweight-charts.standalone.production.js').read()
import re as _re
FULL=True
ALLC=_re.findall(r"'([0-9A-Z]+)'", open('../index.html').read().split('const BOT_COINS = [')[1].split('];')[0])+['XAU','XAG','CL','TSLA','QQQ']
with sync_playwright() as pw:
    b=pw.chromium.launch(executable_path=os.environ.get('CHROME') or None,args=['--no-sandbox'])
    pg=b.new_page(viewport={'width':1360,'height':860})
    pg.on('pageerror',lambda e:print('PAGEERR',e))
    def route(r):
        u=r.request.url
        if u.startswith('file'): return r.continue_()
        if 'unpkg' in u: return r.fulfill(body=lib,content_type='application/javascript')
        q=parse_qs(urlparse(u).query)
        if 'exchangeInfo' in u:
            syms=[{'symbol':b+'USDT','baseAsset':b,'quoteAsset':'USDT','status':'TRADING','contractType':ct,'underlyingType':ut,'underlyingSubType':st} for b,ct,ut,st in [('BTC','PERPETUAL','COIN',['PoW']),('XAU','TRADIFI_PERPETUAL','COMMODITY',[]),('XAG','PERPETUAL','COIN',['TradFi']),('CL','PERPETUAL','COIN',[]),('TSLA','TRADIFI_PERPETUAL','EQUITY',[]),('QQQ','PERPETUAL','INDEX',['TradFi']),('ETH','PERPETUAL','COIN',['Layer-1'])]]
            return r.fulfill(body=json.dumps({'symbols':syms}),content_type='application/json',headers={'access-control-allow-origin':'*'})
        if 'ticker/24hr' in u and 'symbol=' not in u:
            import random
            arr=[{'symbol':c+'USDT','lastPrice':str(round(random.uniform(0.1,90000),4)),'priceChangePercent':str(round(random.uniform(-15,8),2)),'quoteVolume':'1000000'} for c in (ALLC if FULL else ['BTC','ETH','SOL','XRP','1000PEPE','DOGE','ADA','HYPE','TRUMP','S','KAS','1000SHIB','BCH','LINK','AVAX','XAU','XAG','CL','TSLA','QQQ'])]
            return r.fulfill(body=json.dumps(arr),content_type='application/json',headers={'access-control-allow-origin':'*'})
        if 'klines' in u:
            iv=q['interval'][0]
            if iv not in DATA: return r.fulfill(body='[]',content_type='application/json',headers={'access-control-allow-origin':'*'})
            return r.fulfill(body=json.dumps(DATA[iv][-int(q['limit'][0]):]),content_type='application/json',headers={'access-control-allow-origin':'*'})
        return r.fulfill(body='{"openPrice":"60000","serverTime":%d}'%int(time.time()*1000),content_type='application/json',headers={'access-control-allow-origin':'*'})

    c=b.new_context(viewport={'width':390,'height':820},is_mobile=True,has_touch=True,device_scale_factor=2)
    c.route('**/*',route); p=c.new_page(); p.on('pageerror',lambda e:print('PAGEERR',e))
    p.goto('file://'+HERE+'/hook.html'); p.evaluate("localStorage.clear(); localStorage.setItem('smc.theme', JSON.stringify('grey'))"); p.reload(); p.wait_for_timeout(1500)
    p.click('#coinBtn'); p.wait_for_timeout(800)
    print('rows', p.evaluate("document.querySelectorAll('#coinList .coin-row').length"))
    p.screenshot(path='coins_full_top.png')
    p.evaluate("document.getElementById('coinList').scrollTop=1e6"); p.wait_for_timeout(200)
    print('last vs list bottom', p.evaluate("(()=>{const l=document.getElementById('coinList'); return [Math.round(l.lastElementChild.getBoundingClientRect().bottom), Math.round(l.getBoundingClientRect().bottom), Math.round(document.getElementById('coinPop').getBoundingClientRect().bottom), innerHeight]})()"))
    p.screenshot(path='coins_full_bottom.png')
    b.close()
