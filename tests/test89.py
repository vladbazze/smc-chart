import os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); os.chdir(HERE); sys.path.insert(0, HERE)
src=open('test82.py').read().split("    for name,(w,h,mob)")[0].replace("with sync_playwright() as pw:","pw=sync_playwright().start()\nif True:")
src=src.replace("    def route(r):\n        u=r.request.url\n","""    def route(r):
        u=r.request.url
        if '/mkt' in u:
            q=parse_qs(urlparse(u).query); iv=q['i'][0]; rg=q['r'][0]; mk.append((iv,rg))
            step={'1m':60,'5m':300,'15m':900,'60m':3600,'1d':86400}[iv]; n=300 if rg in ('1d','5d') else 1500
            now=int(time.time())//step*step; ts=[now-step*(n-1-i) for i in range(n)]
            import math
            cl=[104+math.sin(i/40)+0.001*i for i in range(n)]
            quote={'open':[c-0.02 for c in cl],'high':[c+0.05 for c in cl],'low':[c-0.06 for c in cl],'close':cl,'volume':[0]*n}
            quote['close'][-1]=None
            return r.fulfill(body=json.dumps({'chart':{'result':[{'meta':{'regularMarketPrice':104.9},'timestamp':ts,'indicators':{'quote':[quote]}}]}}),content_type='application/json',headers={'access-control-allow-origin':'*'})
""")
mk=[]
exec(src)
ctx=b.new_context(viewport={'width':1360,'height':860}); ctx.route('**/*',route); pg=ctx.new_page(); pg.on('pageerror',lambda e:print('PAGEERR',e))
pg.goto('file://'+HERE+'/hook.html'); pg.evaluate("localStorage.clear(); localStorage.setItem('smc.tf', JSON.stringify('4h'))"); pg.reload(); pg.wait_for_timeout(1500)
pg.click('#coinBtn'); pg.wait_for_timeout(800)
print('row', pg.evaluate("document.querySelector('#coinList .coin-row[data-sym=\"DXY\"]')?.innerText.replace(/\\n/g,' ')"))
pg.click('#coinList .coin-row[data-sym="DXY"]'); pg.wait_for_timeout(1500)
bars=pg.evaluate("__s.bars"); print('4h bars', len(bars), 'step ok', all((bars[i+1]['time']-bars[i]['time'])%14400==0 for i in range(len(bars)-1)), 'last', round(bars[-1]['close'],3), '| header', pg.text_content('#px'), pg.title(), '| perp hidden', pg.is_hidden('#perpTag'))
for tf in ['1m','1h','1d']:
    pg.click(f'button[data-tf="{tf}"]'); pg.wait_for_timeout(1000); print(tf, len(pg.evaluate("__s.bars")), mk[-1])
pg.fill('#symbol','usdx'); pg.press('#symbol','Enter'); pg.wait_for_timeout(1000); print('typed', pg.evaluate("__s.symbol"))
pg.screenshot(path='dxy.png')
b.close(); pw.stop()
