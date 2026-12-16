import os, sys, json
HERE = os.path.dirname(os.path.abspath(__file__)); os.chdir(HERE); sys.path.insert(0, HERE)
# 118 (audit): every popup and panel on phones (portrait 390×820, landscape 860×390) fits the screen or scrolls to its end
src=open('test82.py').read().split("    for name,(w,h,mob)")[0].replace("with sync_playwright() as pw:","pw=sync_playwright().start()\nif True:")
exec(src)
OPEN = {
 'indPop': "document.getElementById('setToggle').click()",
 'rsiSet': "__ind('rsi')",
 'wallsSet': "__ind('walls')",
 'vzSet': "__ind('vz')",
 'alertPop': "document.getElementById('alertBtn').click()",
 'themePop': "document.getElementById('themeBtn').click()",
 'layoutPop': "document.getElementById('layoutBtn').click()",
 'coinPop': "document.getElementById('coinBtn').click()",
 'sim': "document.getElementById('simToggle').click()",
 'sheetPop': "document.querySelector('#sheetSeg button[aria-pressed=\"true\"]').click()",
}
EL = {'rsiSet':'settings','wallsSet':'settings','vzSet':'settings'}
CHECK = """(id => { const el = document.getElementById(id); if (!el || el.hidden) return {open:false};
  const r = el.getBoundingClientRect(), W = innerWidth, H = innerHeight;
  // the scrolling box: the element itself or its biggest scrolling child
  let sc = null; for (const e of [el, ...el.querySelectorAll('*')]) { const cs = getComputedStyle(e); if (/(auto|scroll)/.test(cs.overflowY) && e.scrollHeight > e.clientHeight + 2) { sc = e; break; } }
  let reach = true; if (sc) { sc.scrollTop = sc.scrollHeight; const sr = sc.getBoundingClientRect(); reach = sr.bottom <= H + 1; }
  const cut = r.bottom > H + 1 || r.right > W + 1 || r.left < -1 || r.top < -1;
  return {open:true, box:[Math.round(r.left),Math.round(r.top),Math.round(r.right),Math.round(r.bottom)], cut, scrolls: !!sc, reach,
          hscroll: el.scrollWidth > el.clientWidth + 2};
})"""
bad = []
for name,(w,h,mob) in {'phone':(390,820,True),'land':(860,390,True)}.items():
    ctx=b.new_context(viewport={'width':w,'height':h},is_mobile=mob,has_touch=mob,device_scale_factor=2); ctx.route('**/*',route); pg=ctx.new_page(); pg.on('pageerror',lambda e:print('PAGEERR',e))
    pg.goto('file://'+HERE+'/hook.html'); pg.evaluate("localStorage.clear(); localStorage.setItem('smc.theme', JSON.stringify('black')); localStorage.setItem('smc.ind', JSON.stringify(['vol','rsi','walls','vz']))"); pg.reload(); pg.wait_for_timeout(1500)
    pg.evaluate("document.documentElement.classList.add('tg-real')")
    for k, js in OPEN.items():
        pg.evaluate("document.documentElement.classList.remove('more-open')")
        try: pg.evaluate(js)
        except Exception as e: print(name,k,'open failed',str(e)[:80]); continue
        pg.wait_for_timeout(400)
        res = pg.evaluate(CHECK + f"('{EL.get(k,k)}')")
        flag = res.get('open') and (res['cut'] and not res['scrolls'] or not res['reach'] or res['hscroll'])
        print(name, k, res, 'BAD' if flag else '')
        if flag: bad.append((name,k))
        pg.screenshot(path=f'aud_{name}_{k}.png')
        pg.keyboard.press('Escape'); pg.wait_for_timeout(150)
        pg.evaluate("for (const id of ['indPop','settings','alertPop','themePop','layoutPop','coinPop','sheetPop']) { const e=document.getElementById(id); if (e) e.hidden=true; } const s=document.getElementById('sim'); if (s && !s.hidden) document.getElementById('simToggle').click();")
    ctx.close()
print('BAD', bad)
b.close(); pw.stop()
