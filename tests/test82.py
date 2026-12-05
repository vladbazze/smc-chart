import os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); os.chdir(HERE); sys.path.insert(0, HERE)
import json, time, math, random, datetime
from urllib.parse import urlparse, parse_qs
from playwright.sync_api import sync_playwright
from mkdata import consistent
DATA=consistent()
lib=open('node_modules/lightweight-charts/dist/lightweight-charts.standalone.production.js').read()
CAPS={'BTC':1.2e12,'ETH':3e11,'USDT':1.8e11,'XRP':1e11,'BNB':9e10,'SOL':7e10,'USDC':7e10,'DOGE':3e10}
calls=[]
def codex(u):
    parts=urlparse(u).path.split('/')
    syms,d1,d2,n=parts[-4].split(','),parts[-3],parts[-2],int(parts[-1])
    t1=datetime.datetime.fromisoformat(d1).replace(tzinfo=datetime.timezone.utc).timestamp()
    t2=min(time.time(),datetime.datetime.fromisoformat(d2).replace(tzinfo=datetime.timezone.utc).timestamp())
    calls.append((d1,d2))
    out={}
    for s in syms:
        if s not in CAPS: continue
        rows=[]; rnd=random.Random(s)
        for i in range(n):
            t=int(t1+(t2-t1)*(i+rnd.random()*0.6)/n)
            base=CAPS[s]*(1+0.25*math.sin(t/86400/9)) if s!='USDT' else CAPS[s]*(1+0.02*math.sin(t/86400/30))
            rows.append([t,1,1,base])
        out[s]=rows
    return out
with sync_playwright() as pw:
    b=pw.chromium.launch(executable_path=os.environ.get('CHROME') or None,args=['--no-sandbox'])
    def route(r):
        u=r.request.url
        if u.startswith('file'): return r.continue_()
        if 'unpkg' in u: return r.fulfill(body=lib,content_type='application/javascript')
        H={'access-control-allow-origin':'*'}
        if 'coincodex' in u: return r.fulfill(body=json.dumps(codex(u)),content_type='application/json',headers=H)
        if 'coins/markets' in u: return r.fulfill(body=json.dumps([{'symbol':'btc','name':'Bitcoin','market_cap':547.2},{'symbol':'usdt','name':'Tether','market_cap':108.38},{'symbol':'eth','name':'Ethereum','market_cap':100},{'symbol':'buidl','name':'BlackRock USD Institutional Digital Liquidity Fund','market_cap':500},{'symbol':'x','name':'Other','market_cap':244.42}]),content_type='application/json',headers=H)
        if 'coingecko' in u: return r.fulfill(body=json.dumps({'data':{'market_cap_percentage':{'usdt':7.123,'btc':56.789,'eth':10.1}}}),content_type='application/json',headers=H)
        q=parse_qs(urlparse(u).query)
        if 'klines' in u:
            iv=q['interval'][0]
            if iv not in DATA: return r.fulfill(body='[]',content_type='application/json',headers=H)
            return r.fulfill(body=json.dumps(DATA[iv][-int(q['limit'][0]):]),content_type='application/json',headers=H)
        if 'ticker/24hr' in u and 'symbol' not in q:
            return r.fulfill(body=json.dumps([{'symbol':c+'USDT','lastPrice':'100','priceChangePercent':'1.5','quoteVolume':'1'} for c in ['BTC','ETH','SOL','BTCDOM']]),content_type='application/json',headers=H)
        return r.fulfill(body='{"openPrice":"60000","serverTime":%d}'%int(time.time()*1000),content_type='application/json',headers=H)
    for name,(w,h,mob) in {'desk':(1360,860,False),'phone':(390,820,True)}.items():
        ctx=b.new_context(viewport={'width':w,'height':h},is_mobile=mob,has_touch=mob,device_scale_factor=2 if mob else 1)
        ctx.route('**/*',route); pg=ctx.new_page(); pg.on('pageerror',lambda e:print('PAGEERR',e))
        pg.goto('file://'+HERE+'/hook.html'); pg.evaluate("localStorage.clear(); localStorage.setItem('smc.tf', JSON.stringify('4h'))"); pg.reload(); pg.wait_for_timeout(1500)
        pg.click('#coinBtn'); pg.wait_for_timeout(600)
        print(name,'rows', pg.evaluate("[...document.querySelectorAll('#coinList .coin-row')].slice(0,4).map(r=>r.dataset.sym+' '+r.textContent)"))
        pg.click('#coinList .coin-row[data-sym="USDT.D"]'); pg.wait_for_timeout(1500)
        bars=pg.evaluate("__s.bars"); 
        print(' USDT.D 4h bars', len(bars), 'last', round(bars[-1]['close'],3), 'min/max', round(min(x['low'] for x in bars),2), round(max(x['high'] for x in bars),2), 'step ok', all(bars[i+1]['time']-bars[i]['time']==14400 for i in range(len(bars)-1)))
        print(' header', pg.text_content('#px'), pg.text_content('#chg'), pg.title(), 'msg hidden', pg.evaluate("document.getElementById('msg') ? document.getElementById('msg').hidden : 'n/a'"))
        if name=='desk':
            pg.screenshot(path='dom_usdt.png')
            pg.click('button[data-tf="1m"]'); pg.wait_for_timeout(800); print(' 1m', pg.evaluate("document.body.innerText.includes('таймфреймы от 5m')"))
            pg.click('button[data-tf="1d"]'); pg.wait_for_timeout(1200); print(' 1d bars', len(pg.evaluate("__s.bars")), 'calls', len(calls))
            pg.fill('#symbol','btc.d'); pg.press('#symbol','Enter'); pg.wait_for_timeout(1500)
            print(' typed', pg.evaluate("__s.symbol"), round(pg.evaluate("__s.bars[__s.bars.length-1].close"),3))
            pg.reload(); pg.wait_for_timeout(2000); print(' after reload', pg.evaluate("__s.symbol"), len(pg.evaluate("__s.bars")))
        else:
            pg.screenshot(path='dom_usdt_phone.png')
        ctx.close()
    b.close()
