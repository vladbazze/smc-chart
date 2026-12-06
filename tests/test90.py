import os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); os.chdir(HERE); sys.path.insert(0, HERE)
src=open('test82.py').read().split("    for name,(w,h,mob)")[0].replace("with sync_playwright() as pw:","pw=sync_playwright().start()\nif True:")
COINS=['BTC','ETH','SOL','XRP','BNB','DOGE']+['C%03d'%i for i in range(480)]+['1000PEPE']
src=src.replace("    def route(r):\n        u=r.request.url\n","""    def route(r):
        u=r.request.url
        H={'access-control-allow-origin':'*'}
        if 'exchangeInfo' in u:
            syms=[{'symbol':c+'USDT','baseAsset':c,'quoteAsset':'USDT','status':'TRADING','contractType':'PERPETUAL','underlyingType':'COIN','underlyingSubType':['Layer-1']} for c in COINS]
            syms+= [{'symbol':'XAUUSDT','baseAsset':'XAU','quoteAsset':'USDT','status':'TRADING','contractType':'TRADIFI_PERPETUAL','underlyingType':'COMMODITY','underlyingSubType':[]}]
            return r.fulfill(body=json.dumps({'symbols':syms}),content_type='application/json',headers=H)
        if 'ticker/24hr' in u and 'symbol=' not in u:
            return r.fulfill(body=json.dumps([{'symbol':c+'USDT','lastPrice':'1.5','priceChangePercent':str((i%9)-4),'quoteVolume':str(1e9/(i+1))} for i,c in enumerate(COINS+['XAU','BTCDOM'])]),content_type='application/json',headers=H)
""")
exec(src)
ctx=b.new_context(viewport={'width':1360,'height':860}); ctx.route('**/*',route); pg=ctx.new_page(); pg.on('pageerror',lambda e:print('PAGEERR',e))
pg.on('dialog', lambda d: d.accept('Лонги'))
pg.goto('file://'+HERE+'/hook.html'); pg.evaluate("localStorage.clear(); localStorage.setItem('smc.tf', JSON.stringify('1h')); localStorage.setItem('smc.fav', JSON.stringify(['SOL']))"); pg.reload(); pg.wait_for_timeout(1500)
pg.click('#coinBtn'); pg.wait_for_timeout(1500)
rows=lambda: pg.evaluate("[...document.querySelectorAll('#coinList .coin-row')].map(r=>r.dataset.sym)")
heads=lambda: pg.evaluate("[...document.querySelectorAll('#coinList .coin-head')].map(h=>h.innerText.replace(/\\n/g,' '))")
print('rows', len(rows()), 'note', pg.text_content('#coinNote'), '| first heads', heads()[:3])
pg.click('#coinSort button[data-s="list"]'); pg.wait_for_timeout(200); print('by volume first', rows()[:9])
# flag ETH green
pg.click('#coinList .coin-row[data-sym="ETHUSDT"] .coin-flag'); pg.wait_for_timeout(200)
print('palette', pg.is_visible('#flagPop'), pg.evaluate("document.querySelectorAll('#flagPop button').length"))
pg.click('#flagPop button[aria-label="Зелёный"]'); pg.wait_for_timeout(200)
print('after flag heads', heads()[:3], 'top rows', rows()[:3])
pg.click('#coinList .coin-head[data-sec="f:green"] .ren'); pg.wait_for_timeout(200); print('renamed', heads()[:2])
pg.click('#coinGroup button[data-g="fav"]'); pg.wait_for_timeout(200)
print('fav tab', rows(), 'chips', pg.evaluate("[...document.querySelectorAll('#flagFilter button')].map(b=>b.innerText)"))
pg.click('#flagFilter button:nth-child(2)'); pg.wait_for_timeout(100); print('filtered', rows())
pg.click('#coinGroup button[data-g="crypto"]'); pg.click('#coinSort button[data-s="bots"]'); pg.wait_for_timeout(200); print('bots mode rows', len(rows()), 'edit visible', pg.is_visible('#coinEditBox'))
pg.click('#coinSort button[data-s="sector"]'); pg.wait_for_timeout(200)
pg.screenshot(path='flags_desk.png')
print('stored', pg.evaluate("localStorage.getItem('smc.flags')"), pg.evaluate("localStorage.getItem('smc.flagNames')"))
b.close(); pw.stop()
