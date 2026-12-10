import os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); os.chdir(HERE); sys.path.insert(0, HERE)
# 103: a selected position does not hold the screen on a phone: a swipe inside pans the chart, holding the finger moves it,
# a second finger cancels the drag; a tap on the price scale drops the selection, a double tap resets the view.
src=open('test82.py').read().split("    for name,(w,h,mob)")[0].replace("with sync_playwright() as pw:","pw=sync_playwright().start()\nif True:")
exec(src)
ctx=b.new_context(viewport={'width':390,'height':820},is_mobile=True,has_touch=True,device_scale_factor=2); ctx.route('**/*',route); pg=ctx.new_page(); pg.on('pageerror',lambda e:print('PAGEERR',e))
pg.goto('file://'+HERE+'/hook.html'); pg.evaluate("localStorage.clear(); localStorage.setItem('smc.tf', JSON.stringify('1h'))"); pg.reload(); pg.wait_for_timeout(1500)
bars=pg.evaluate("__s.bars"); c=bars[-1]['close']; t=bars[-1]['time']
pg.evaluate(f"__s.drawings.push({{id:'pos',type:'long',t1:{bars[-60]['time']},t2:{t}+36000,entry:{c},stop:{c}*0.95,target:{c}*1.06}}); __s.selected='pos'; __ui()")
pg.wait_for_timeout(300)
cdp=ctx.new_cdp_session(pg)
box=pg.locator('#chart').bounding_box(); X,Y=box['x'],box['y']
cy=Y+pg.evaluate(f"__ser.priceToCoordinate({c}*1.02)"); cx=X+pg.evaluate(f"__c.timeScale().timeToCoordinate({bars[-30]['time']})")
def touch(kind, pts): cdp.send('Input.dispatchTouchEvent', {'type':kind,'touchPoints':[{'x':x,'y':y,'id':i} for i,(x,y) in enumerate(pts)]})
pos=lambda: pg.evaluate("(d=>[d.t1,d.entry,d.stop])(__s.drawings.find(d=>d.id==='pos'))")
rng=lambda: pg.evaluate("__c.timeScale().getVisibleLogicalRange().from")
p0, r0 = pos(), rng()
# quick swipe inside the position: the chart pans, the position stays
touch('touchStart',[(cx,cy)])
for i in range(1,9): touch('touchMove',[(cx+i*15,cy)]); pg.wait_for_timeout(16)
touch('touchEnd',[]); pg.wait_for_timeout(300)
print('swipe: position same', pos()==p0, '· chart panned', round(r0-rng(),1))
# hold, then move: the position moves
cx=X+pg.evaluate(f"__c.timeScale().timeToCoordinate({bars[-30]['time']})")
touch('touchStart',[(cx,cy)]); pg.wait_for_timeout(550)
for i in range(1,9): touch('touchMove',[(cx,cy+i*8)]); pg.wait_for_timeout(16)
touch('touchEnd',[]); pg.wait_for_timeout(300)
p1=pos(); print('hold+move: position moved', p1!=p0, 'entry', round(p0[1]), '->', round(p1[1]))
# hold, move, then a second finger: the move is undone
touch('touchStart',[(cx,cy)]); pg.wait_for_timeout(550)
for i in range(1,6): touch('touchMove',[(cx,cy-i*10)]); pg.wait_for_timeout(16)
touch('touchStart',[(cx,cy-50),(cx+80,cy+40)]); pg.wait_for_timeout(50)
touch('touchMove',[(cx,cy-60),(cx+100,cy+60)]); touch('touchEnd',[]); pg.wait_for_timeout(300)
print('second finger: move undone', pos()==p1, 'drag off', not pg.evaluate("__s.selected===null"))
print(' state: drag', pg.evaluate("__s.selected"), )
# tap on the price scale: selection dropped, no menu
sx=X+box['width']-20
pg.touchscreen.tap(sx, cy); pg.wait_for_timeout(600)
print('scale tap: selected', pg.evaluate("__s.selected"), 'menu', pg.is_visible('#pxMenu'))
# drag the price scale and scroll away, then double tap the scale
pg.evaluate("__ser.priceScale().applyOptions({autoScale:false}); __c.timeScale().scrollToPosition(-80,false)"); pg.wait_for_timeout(200)
pg.touchscreen.tap(sx, cy); pg.wait_for_timeout(120); pg.touchscreen.tap(sx, cy); pg.wait_for_timeout(700)
print('double tap: autoScale', pg.evaluate("__ser.priceScale().options().autoScale"), 'scroll', round(pg.evaluate("__c.timeScale().scrollPosition()")), 'menu', pg.is_visible('#pxMenu'))
# single tap with nothing selected still opens the menu
pg.touchscreen.tap(sx, cy); pg.wait_for_timeout(700); print('single tap: menu', pg.is_visible('#pxMenu'))
ctx.close(); b.close(); pw.stop()
