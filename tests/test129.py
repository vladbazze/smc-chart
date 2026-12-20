import os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); os.chdir(HERE); sys.path.insert(0, HERE)
# 129: quick access — up to 5 assets as header buttons (any coin, gold, an index), in Vlad's order; edited in #presetPop:
# add (search by ticker or Russian name, or the chart on screen), replace (tap a row, then an asset), ↑ ↓ order, ✕, reset.
src=open('test82.py').read().split("    for name,(w,h,mob)")[0].replace("with sync_playwright() as pw:","pw=sync_playwright().start()\nif True:")
COINS=['BTC','ETH','SOL','XRP','BNB','DOGE','HYPE','1000PEPE']
TF=[('XAU','COMMODITY'),('XAG','COMMODITY'),('CL','COMMODITY'),('SPY','ETF'),('TSLA','EQUITY')]
src=src.replace("    def route(r):\n        u=r.request.url\n","""    def route(r):
        u=r.request.url
        H={'access-control-allow-origin':'*'}
        if 'exchangeInfo' in u:
            syms=[{'symbol':c+'USDT','baseAsset':c,'quoteAsset':'USDT','status':'TRADING','contractType':'PERPETUAL','underlyingType':'COIN','underlyingSubType':['Layer-1']} for c in COINS]
            syms+=[{'symbol':c+'USDT','baseAsset':c,'quoteAsset':'USDT','status':'TRADING','contractType':'TRADIFI_PERPETUAL','underlyingType':t,'underlyingSubType':[]} for c,t in TF]
            return r.fulfill(body=json.dumps({'symbols':syms}),content_type='application/json',headers=H)
""")
exec(src)
bar=lambda pg: pg.evaluate("[...document.querySelectorAll('#symSeg button')].map(b=>b.textContent+(b.getAttribute('aria-pressed')==='true'?'*':''))")
rows=lambda pg: pg.evaluate("[...document.querySelectorAll('#presetList .pre-row b')].map(b=>b.firstChild.textContent)")
chips=lambda pg: pg.evaluate("[...document.querySelectorAll('#presetSugg .pre-chip')].map(c=>c.dataset.sym)")
hint=lambda pg: pg.text_content('#presetHint')
for name,(w,h,mob) in {'desk':(1360,860,False),'phone':(390,820,True)}.items():
    ctx=b.new_context(viewport={'width':w,'height':h},is_mobile=mob,has_touch=mob,device_scale_factor=2 if mob else 1)
    ctx.route('**/*',route); pg=ctx.new_page(); pg.on('pageerror',lambda e:print('PAGEERR',e))
    pg.goto('file://'+HERE+'/hook.html'); pg.evaluate("localStorage.clear(); localStorage.setItem('smc.tf', JSON.stringify('1h'))"); pg.reload(); pg.wait_for_timeout(1500)
    print(name,'bar', bar(pg))
    pg.click('#symSeg .pre-edit'); pg.wait_for_timeout(600)
    print(' open', pg.is_visible('#presetPop'), '· rows', rows(pg), '· hint:', hint(pg))
    print(' tips', chips(pg))
    pg.fill('#presetFind','зол'); pg.wait_for_timeout(100); print(' «зол» →', chips(pg)[:3]); pg.press('#presetFind','Enter'); pg.wait_for_timeout(150)
    print(' added:', bar(pg))
    pg.click('#presetList .pre-row:nth-child(4) button[data-act="up"]'); pg.wait_for_timeout(100); print(' ↑ gold:', bar(pg))
    for q in ['dxy','доминация btc']:
        pg.fill('#presetFind',q); pg.wait_for_timeout(100); first=chips(pg)[:1]; pg.press('#presetFind','Enter'); pg.wait_for_timeout(100); print(' «%s» → %s:'%(q,first), bar(pg))
    pg.fill('#presetFind','xag'); pg.wait_for_timeout(100); pg.press('#presetFind','Enter'); pg.wait_for_timeout(100)
    print(' 6th refused:', bar(pg), '· hint:', hint(pg), '· warn', pg.evaluate("document.getElementById('presetHint').classList.contains('warn')"))
    pg.click('#presetList .pre-row:nth-child(2) .pre-pick'); pg.wait_for_timeout(100)
    print(' picked ETH:', hint(pg), '· sel', pg.evaluate("document.querySelectorAll('#presetList .pre-row.sel').length"), '· placeholder', pg.get_attribute('#presetFind','placeholder'))
    pg.fill('#presetFind','серебро'); pg.wait_for_timeout(100); pg.click('#presetSugg .pre-chip'); pg.wait_for_timeout(100)
    print(' ETH → silver:', bar(pg))
    # replace with one already there: they swap
    pg.click('#presetList .pre-row:nth-child(1) .pre-pick'); pg.wait_for_timeout(100)
    pg.fill('#presetFind','dxy'); pg.wait_for_timeout(100); pg.click('#presetSugg .pre-chip'); pg.wait_for_timeout(100)
    print(' BTC ↔ DXY swap:', bar(pg))
    pg.click('#presetList .pre-row:nth-child(5) button[data-act="del"]'); pg.wait_for_timeout(100); print(' ✕ last:', bar(pg))
    if name=='desk': pg.screenshot(path='preset_desk.png')
    else:
        box=pg.evaluate("(()=>{const r=document.getElementById('presetPop').getBoundingClientRect(); return [Math.round(r.left),Math.round(r.top),Math.round(r.right),Math.round(r.bottom)]})()")
        print(' phone popup box', box, 'fits', box[0]>=0 and box[2]<=390 and box[3]<=820)
        pg.screenshot(path='preset_phone.png')
    pg.click('#presetClose'); pg.wait_for_timeout(100)
    pg.click('#symSeg button[data-sym="XAUUSDT"]'); pg.wait_for_timeout(1200)
    print(' tap «Золото» → chart', pg.evaluate("__s.symbol"), len(pg.evaluate("__s.bars")), 'bars · bar', bar(pg))
    print(' stored', pg.evaluate("localStorage.getItem('smc.presets')"))
    pg.reload(); pg.wait_for_timeout(1500); print(' after reload', bar(pg))
    pg.click('#symSeg .pre-edit'); pg.wait_for_timeout(300); pg.click('#presetReset'); pg.wait_for_timeout(100); print(' reset:', bar(pg))
    pg.keyboard.press('Escape') if not mob else pg.click('#presetClose'); pg.wait_for_timeout(100); print(' closed', pg.is_hidden('#presetPop'))
    ctx.close()
# one of several charts: the editor goes to the middle of the screen
ctx=b.new_context(viewport={'width':700,'height':640}); ctx.route('**/*',route); pg=ctx.new_page(); pg.on('pageerror',lambda e:print('PAGEERR',e))
pg.goto('file://'+HERE+'/hook.html?pane=1&s=ETHUSDT&tf=1h'); pg.wait_for_timeout(1500)
pg.click('#symSeg .pre-edit'); pg.wait_for_timeout(300)
print('pane: mid', pg.evaluate("document.getElementById('presetPop').classList.contains('mid')"), '· in body', pg.evaluate("document.getElementById('presetPop').parentElement===document.body"), '· shade', pg.is_visible('#coinShade'))
pg.click('#coinShade', position={'x':5,'y':5}); pg.wait_for_timeout(100); print(' shade closes', pg.is_hidden('#presetPop'), pg.is_hidden('#coinShade'))
b.close(); pw.stop()
