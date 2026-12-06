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
FULL='full' in sys.argv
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
        if 'coingecko' in u:
            return r.fulfill(body=json.dumps({'data':{'market_cap_percentage':{'btc':58.31,'usdt':6.12,'eth':10.4}}}),content_type='application/json',headers={'access-control-allow-origin':'*'})
        if 'exchangeInfo' in u:
            syms=[{'symbol':b+'USDT','baseAsset':b,'quoteAsset':'USDT','status':'TRADING','contractType':ct,'underlyingType':ut,'underlyingSubType':st} for b,ct,ut,st in [('BTC','PERPETUAL','COIN',['PoW']),('XAU','TRADIFI_PERPETUAL','COMMODITY',[]),('XAG','PERPETUAL','COIN',['TradFi']),('CL','PERPETUAL','COIN',[]),('TSLA','TRADIFI_PERPETUAL','EQUITY',[]),('QQQ','PERPETUAL','INDEX',['TradFi']),('ETH','PERPETUAL','COIN',['Layer-1'])]]
            return r.fulfill(body=json.dumps({'symbols':syms}),content_type='application/json',headers={'access-control-allow-origin':'*'})
        if 'ticker/24hr' in u and 'symbol=' not in u:
            import random
            arr=[{'symbol':c+'USDT','lastPrice':str(round(random.uniform(0.1,90000),4)),'priceChangePercent':str(round(random.uniform(-15,8),2)),'quoteVolume':'1000000'} for c in (ALLC if FULL else ['BTC','ETH','SOL','XRP','1000PEPE','DOGE','ADA','HYPE','TRUMP','S','KAS','1000SHIB','BCH','LINK','AVAX','XAU','XAG','CL','TSLA','QQQ','BTCDOM'])]
            return r.fulfill(body=json.dumps(arr),content_type='application/json',headers={'access-control-allow-origin':'*'})
        if 'klines' in u:
            iv=q['interval'][0]
            if iv not in DATA: return r.fulfill(body='[]',content_type='application/json',headers={'access-control-allow-origin':'*'})
            return r.fulfill(body=json.dumps(DATA[iv][-int(q['limit'][0]):]),content_type='application/json',headers={'access-control-allow-origin':'*'})
        return r.fulfill(body='{"openPrice":"60000","serverTime":%d}'%int(time.time()*1000),content_type='application/json',headers={'access-control-allow-origin':'*'})

    for name,(w,h,mob) in {'desk':(1360,860,False),'phone':(390,820,True)}.items():
        c=b.new_context(viewport={'width':w,'height':h},is_mobile=mob,has_touch=mob,device_scale_factor=2 if mob else 1)
        c.route('**/*',route); p=c.new_page(); p.on('pageerror',lambda e:print('PAGEERR',e))
        p.goto('file://'+HERE+'/hook.html'); p.evaluate("localStorage.clear(); localStorage.setItem('smc.theme', JSON.stringify('grey'))"); p.reload(); p.wait_for_timeout(1500)
        (p.is_hidden('#coinPop') and p.click('#coinBtn')); p.wait_for_timeout(700)
        print(' dom', p.evaluate("document.getElementById('domNote').textContent"), '| first', p.evaluate("(document.querySelector('#coinList .coin-row b')||{}).textContent"))
        print(name, p.evaluate("document.querySelectorAll('#coinList .coin-row').length"), p.evaluate("document.getElementById('coinNote').textContent")[:120])
        p.screenshot(path=f'coins_{name}.png')
        p.click('#coinSort button[data-s="up"]'); p.wait_for_timeout(100)
        print(' top up', p.evaluate("[...document.querySelectorAll('#coinList .coin-row b')].slice(0,3).map(b=>b.textContent).join(',')"))
        p.fill('#coinFind','pep'); p.wait_for_timeout(100)
        print(' find pep', p.evaluate("[...document.querySelectorAll('#coinList .coin-row b')].map(b=>b.textContent).join(',')"))
        p.click('#coinList .coin-row'); p.wait_for_timeout(800)
        print(' symbol', p.evaluate("__s.symbol"), p.evaluate("document.getElementById('coinPop').hidden"))
        (p.is_hidden('#coinPop') and p.click('#coinBtn')); p.fill('#coinFind',''); p.click('#coinSort button[data-s="sector"]'); p.wait_for_timeout(100)
        heads=p.evaluate("[...document.querySelectorAll('#coinList .coin-head')].map(h=>h.textContent)"); print(' heads', heads[:6])
        n0=p.evaluate("document.querySelectorAll('#coinList .coin-row').length"); p.click('#coinList .coin-head'); p.wait_for_timeout(100)
        n1=p.evaluate("document.querySelectorAll('#coinList .coin-row').length"); print(' fold', n0, '->', n1); p.click('#coinList .coin-head')
        p.click('#coinList .coin-row:nth-of-type(2) .coin-flag'); p.wait_for_timeout(100); p.click('#flagPop button[aria-label="Красный"]'); p.wait_for_timeout(100); print(' flags', p.evaluate("localStorage.getItem('smc.flags')"))
        p.click('#coinGroup button[data-g="fav"]'); p.wait_for_timeout(300); print(' fav tab', p.evaluate("[...document.querySelectorAll('#coinList .coin-row b')].map(b=>b.textContent)"))
        sc=p.evaluate("(()=>{const l=document.getElementById('coinList'); l.scrollTop=1e6; const r=l.lastElementChild&&l.lastElementChild.getBoundingClientRect(), pr=document.getElementById('coinPop').getBoundingClientRect(); return r? [Math.round(r.bottom), Math.round(pr.bottom)] : null})()"); print(' last row bottom vs popup', sc)
        p.click('#coinGroup button[data-g="crypto"]'); p.click('#coinSort button[data-s="list"]'); p.click('#coinGroup button[data-g="tradfi"]'); p.wait_for_timeout(600)
        print(' tradfi', p.evaluate("[...document.querySelectorAll('#coinList .coin-row b')].map(b=>b.textContent).join(' | ')"), '/', p.evaluate("document.getElementById('coinNote').textContent"))
        p.screenshot(path=f'tradfi_{name}.png')
        p.click('#coinList .coin-row'); p.wait_for_timeout(800); print(' opened', p.evaluate("__s.symbol"))
        (p.is_hidden('#coinPop') and p.click('#coinBtn')); p.click('#coinGroup button[data-g="crypto"]'); p.click('#coinSort button[data-s="bots"]'); p.click('.coin-edit summary'); p.fill('#coinText','BTC/USDT:USDT, ETH/USDT:USDT\nSHIB1000/USDT:USDT PEPEUSDT'); p.click('#coinSave'); p.wait_for_timeout(200)
        print(' saved', p.evaluate("localStorage.getItem('smc.coins')"))
        c.close()
    b.close()
