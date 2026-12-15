import os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); os.chdir(HERE); sys.path.insert(0, HERE)
# 110: divergences are a checkbox in the RSI and volume settings (no separate indicator), only near RSI 70 / 30 (zone),
# drawn on the panels only, no captions; the candles never run over the bottom panels when the price scale is dragged
src=open('test82.py').read().split("    for name,(w,h,mob)")[0].replace("with sync_playwright() as pw:","pw=sync_playwright().start()\nif True:")
exec(src)
for name,(w,h,mob,theme) in {'desk':(1360,860,False,'std'),'phone':(390,820,True,'grey')}.items():
    ctx=b.new_context(viewport={'width':w,'height':h},is_mobile=mob,has_touch=mob,device_scale_factor=2 if mob else 1); ctx.route('**/*',route); pg=ctx.new_page(); pg.on('pageerror',lambda e:print('PAGEERR',e))
    pg.goto('file://'+HERE+'/hook.html')
    pg.evaluate("t => { localStorage.clear(); localStorage.setItem('smc.fresh','true'); localStorage.setItem('smc.theme', JSON.stringify(t)); localStorage.setItem('smc.tf', JSON.stringify('1h')); localStorage.setItem('smc.ind', JSON.stringify(['div'])); }", theme)
    pg.reload(); pg.wait_for_timeout(1500)
    pg.evaluate("document.getElementById('setToggle').click()"); pg.wait_for_timeout(200)
    print(name, 'no separate indicator:', pg.evaluate("!document.querySelector('.ind-item[data-ind=\"div\"]')"), '· old list entry dropped', pg.evaluate("!JSON.parse(localStorage.getItem('smc.ind')||'[]').includes('div')"))
    for i in ['vol','rsi']: pg.evaluate(f"document.querySelector('.ind-item[data-ind=\"{i}\"]').click()")
    pg.evaluate("document.getElementById('indClose').click()"); pg.wait_for_timeout(600)
    pg.evaluate("(() => { window.__lab = []; const o = CanvasRenderingContext2D.prototype.fillText; CanvasRenderingContext2D.prototype.fillText = function (t, ...a) { if (/BUY|SELL|Bull|Bear/.test(t)) window.__lab.push(t); return o.call(this, t, ...a); }; })()")
    pg.wait_for_timeout(300); print(' no captions', not pg.evaluate("window.__lab.length"))
    pg.evaluate("__ind('rsi')"); pg.wait_for_timeout(200)
    print(' no hidden switch', pg.evaluate("!document.getElementById('divHid')"))
    print(' RSI settings', pg.evaluate("[...document.querySelectorAll('#settings .group[data-ind=\"rsi\"] label:not([hidden])')].map(l=>l.innerText.trim().split('\\n')[0])"))
    pg.evaluate("__ind('vol')"); pg.wait_for_timeout(200)
    print(' volume settings', pg.evaluate("[...document.querySelectorAll('#settings .group[data-ind=\"vol\"] label:not([hidden])')].map(l=>l.innerText.trim().split('\\n')[0])"))
    print(' volume panel: no divergence', pg.evaluate("!document.getElementById('divZoneV')"), pg.evaluate("document.getElementById('vdOn').closest('label').hidden"))
    pg.evaluate("document.getElementById('setClose').click()")
    # Vlad's case (BTC 4H, 4–5 Dec): a crash low, a bounce, a lower low 4 candles later with RSI's trough a bit higher
    got=pg.evaluate('''(() => {
      const saved = __s.bars, bars = []; let t = 1e9, c = 100;
      const add = (cl, lo) => { const o = c; c = cl; bars.push({ time: t += 14400, open: o, high: Math.max(o, cl) + 0.3, low: lo != null ? lo : Math.min(o, cl) - 0.3, close: cl, v: 1 }); };
      for (let i = 0; i < 40; i++) add(c + (i % 2 ? 0.3 : -0.8));   // a slide with small bounces: RSI ~30
      add(c - 9, c - 12);                                    // crash candle, low A
      add(c - 1.5); add(c + 2); add(c - 1.0);                // RSI trough one candle after A, small bounce
      add(c - 1.5, c - 4.5);                                 // lower low B, RSI a little higher than its trough
      for (let i = 0; i < 6; i++) add(c + 1.2);
      __s.bars = bars; const d = __divs().map(x => ({ dir: x.dir, i1: x.i1, i2: x.i2, v1: +x.v1.toFixed(1), v2: +x.v2.toFixed(1) }));
      __s.bars = saved; __divs(); return d; })()''')
    print(' close lows 4 candles apart:', got)
    pg.evaluate("__ser.priceScale().applyOptions({autoScale:false, scaleMargins:{top:0.05,bottom:0.0}})"); pg.wait_for_timeout(400)
    pg.screenshot(path=f'div_{name}.png')
    ctx.close()
b.close(); pw.stop()
