import os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); os.chdir(HERE); sys.path.insert(0, HERE)
# 114: the fractal panel on phones: compact head with ‹ n / N › and a fold button, everything below scrolls; folded = a small
# floating bar over a full-size chart; works in landscape (fullscreen-like 860×390) and portrait
src=open('test82.py').read().split("    for name,(w,h,mob)")[0].replace("with sync_playwright() as pw:","pw=sync_playwright().start()\nif True:")
exec(src)
for name,(w,h,mob) in {'land':(860,390,True),'phone':(390,820,True),'desk':(1360,860,False)}.items():
    ctx=b.new_context(viewport={'width':w,'height':h},is_mobile=mob,has_touch=mob,device_scale_factor=2 if mob else 1); ctx.route('**/*',route); pg=ctx.new_page(); pg.on('pageerror',lambda e:print('PAGEERR',e))
    pg.goto('file://'+HERE+'/hook.html'); pg.evaluate("localStorage.clear(); localStorage.setItem('smc.fresh','true'); localStorage.setItem('smc.theme', JSON.stringify('black'))"); pg.reload(); pg.wait_for_timeout(1500)
    pg.evaluate("document.documentElement.classList.add('tg-real')")
    pg.evaluate("document.getElementById('frToggle').click()"); pg.wait_for_timeout(200)
    pg.evaluate("document.getElementById('frN').value=60; document.getElementById('frH').value=40; document.getElementById('frRun').click()")
    pg.wait_for_function("document.querySelectorAll('#frList .fr-item').length>0", timeout=60000)
    pg.wait_for_timeout(500)
    n=pg.evaluate("document.querySelectorAll('#frList .fr-item').length")
    info=pg.evaluate("""(()=>{const b=document.querySelector('#fr .fr-body'), r=document.getElementById('fr').getBoundingClientRect();
      return {panel:[Math.round(r.width),Math.round(r.height)], scrolls:b.scrollHeight>b.clientHeight, pos:document.getElementById('frPos').textContent}})()""")
    print(name,'variants',n,info)
    pg.screenshot(path=f'fr_{name}.png')
    pg.evaluate("document.getElementById('frNext').click()"); pg.wait_for_timeout(200)
    print(' next ->', pg.evaluate("document.getElementById('frPos').textContent"))
    # the list can be scrolled to its end
    end=pg.evaluate("(()=>{const b=document.querySelector('#fr .fr-body'); b.scrollTop=b.scrollHeight; const last=[...document.querySelectorAll('#frList .fr-item')].pop().getBoundingClientRect(), br=b.getBoundingClientRect(); return last.bottom<=br.bottom+1})()")
    print(' last variant reachable:', end)
    pg.evaluate("document.getElementById('frMin').click()"); pg.wait_for_timeout(300)
    r=pg.evaluate("(r=>[Math.round(r.width),Math.round(r.height)])(document.getElementById('fr').getBoundingClientRect())")
    cw=pg.evaluate("Math.round(document.getElementById('chart').getBoundingClientRect().width)")
    print(' folded bar', r, 'chart width', cw)
    pg.evaluate("document.getElementById('frNext').click()"); pg.wait_for_timeout(200)
    print(' folded next ->', pg.evaluate("document.getElementById('frPos').textContent"))
    pg.screenshot(path=f'fr_{name}_min.png')
    ctx.close()
b.close(); pw.stop()
