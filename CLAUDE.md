# SMC Chart

Vlad's own trading chart: Binance USDT-M perpetual futures (BTC/ETH/SOL presets, any symbol typed) with SMC tools.
Live at https://vladbazze.github.io/smc-chart/ — GitHub Pages serves `main` as is (no build step).
Vlad writes in Russian; the whole UI is Russian. He mostly uses it on an Android phone (installed as a PWA),
often in the «Серый» look, and also on a Windows laptop.

## Files

- `index.html` — the whole app: CSS, markup and one big script (an IIFE). ~6k lines.
- `manifest.webmanifest`, `sw.js` (network-first cache), `icon-192.png`, `icon-512.png` — the installable app.
  The manifest's `theme_color` paints Android's bottom navigation bar in the installed app (Chrome reads only the manifest there,
  so it can't follow the look; now black `#000000`). The status bar follows `<meta name=theme-color>` live (`applyTheme`).
- `tests/` — Playwright smoke tests on mocked data, see `tests/README.md`.

## How it is built

- Chart: lightweight-charts 4.1.3 (UMD from unpkg). Everything else is drawn by hand on canvases:
  - `#overlay` (`mainCtx`) above the chart: drawings, labels, positions' tags, bottom-panel grips, crosshair helpers.
  - `#underlay` (`uctx`, hidden): zones that must sit under the candles (FVG, zone/position fills). It is copied into the
    chart's own canvas by `underPrim`, a primitive on an empty series created before the candle series, so the order is
    background → grid → zones → candles. `uctx` calls are fingerprinted (`uHash`); when it changes, `underPrim.req()` repaints.
  - `let ctx` is swapped to `uctx` while under-candle things are drawn; `underFill(paint)` paints fills there.
- `render()` runs every animation frame and redraws the overlay.
- Future dates on the time axis: whitespace `futureSeries` (`FUTURE_BARS`).
- A drawing's time that falls inside a candle (drawn on a smaller TF) is placed on that candle (`xOfTime` floors the logical
  index, like TradingView): a level from a 15m wick starts at the 4H candle's wick, not between candles. Test: test127.
- Dates carry the weekday (Vlad): `tickFmt` on the time axis («Пн 15», month «дек», year), `crossTimeFmt` under the crosshair
  («Ср 16 дек ’26 14:00», no time from 1D). Bar times are shifted to local time (`TZ`), so both read them as UTC.
- Trading sessions (indicator `sess` in `INDS`, group SMC, off by default, `sessCfg` = `smc.sess`, synced): `SESS.sess` = Азия
  09–18 Tokyo, Лондон 08–17 London, Нью-Йорк 08–17 New York, each in its own zone with summer time (`zonedUtc` / `zoneOffset` via
  Intl); `SESS.kz` = ICT kill zones in New York time (Азия 20–00, Лондон 02–05, NY AM 07–10, NY PM 13:30–16). `sessDay` caches a
  day's windows in chart time; `drawSessions` (under the candles) draws a dashed box from the session high to its low, or a stripe
  of full height (`box` 'bg'); hidden from 1D (`#sessNote` says so) and on dominance charts. Captions «Лондон · 1,86%» go above the box
  (`drawSessLabels`, overlay): % only when it fits the box, short names (Аз / Лон / NY / AM / PM) on narrow boxes, a caption that
  would hit another goes a line up. Settings: вид, хай – лой / на всю высоту, Азия / Лондон / Нью-Йорк, подписи. Screens: tests/shot124.py.
- Bottom panels (volume, delta, RSI, VZ oscillator) share the pane; heights in `bandH` (`smc.bandh`).
  The candles never run over them: `maskPrim`, a primitive on an empty series created right after the candles and before
  the panels' series, paints the chart background (`pageBg()` when the chart's own is transparent) over the panels' area.
- Divergences: a checkbox «дивергенции» in the RSI settings (`rdOn` → `rsiCfg.div`, «зона» `divZone`, «свинг» `divLb`; `divCfg` =
  `smc.div` {zone, lb}, synced). Vlad wants only regular (reversal) RSI divergences, like TradingView's built-in «RSI divergence
  indicator» (he sent its Pine code): `computeDivs` finds pivots on the RSI itself (`lb` candles each side, 2 by default so lows
  3–4 candles apart count — his BTC 4H 5 Dec example; 5 = TV), neighbouring RSI pivots lb–60 apart; bullish = RSI higher low
  while the candle low at the second pivot is lower, bearish the mirror. The line joins the RSI pivots (not RSI at a price
  swing: that looked random). Only near overbought / oversold (zone 0 / 5 default / 10 / 'all'). No hidden ones, no volume
  divergences, no captions or BUY / SELL (all tried, dropped). `drawDivs` draws only the line + its two dots (#16c784 / #ff3b5c);
  the lit OB / OS zone between the pivots was dropped too. Test: test110.
- Indicators like TradingView (`INDS`): ⚙ «Индикаторы» opens `#indPop`, a searchable list by group; a tap adds / removes
  (`indAdd` / `indRemove`, added list `smc.ind`, synced). Added ones are listed top left under the OHLC legend (`#indLeg`), a bottom
  panel's at its panel top (`#bandLegs`, `placeBandLegs`; RSI's live value goes there instead of the canvas label): eye hides,
  ⚙ / double tap on the row, the panel or an FVG zone (`indAt`) opens `openIndSet(id)` = the old `#settings` panel showing only
  that indicator's `.group[data-ind]`. Shown/hidden is still the old checkbox (`fvgOn`, `rsiOn`…, now hidden), toggled with a
  `change` event so every compute path stays the same. Tests open a settings page with `__ind('rsi')`.
- Binance REST goes through `getJson`: after a 429/418 (IP ban, shared with Vlad's trading bots on the same network) every
  chart stops REST calls until Binance's time (`restHold`, shared in `smc.restHold`), shows «Пауза Binance» and reloads itself.
  Footprint history (`aggTrades`, weight 20) is paced by `fpTurn`: one call per `FP_GAP` = 2.5 s for the whole device (all panes
  and tabs share `smc.fpNext`); budget is 2400 weight/min per IP. Four panes each asking every 0.7 s got the IP banned.
- Settings live in localStorage under `smc.*` (`store.get/set`). Account sync = a private GitHub gist (`SYNC_KEYS`,
  `syncHook`, `syncNow`); drawings `smc.draw.<SYMBOL>` are merged by id.
- Looks: `data-theme` std / black / grey / graphite (CSS variables); background and grid in `bgCfg` (`smc.bg`). Dark (std in a dark
  system, and «Чёрный» = `black`, dark always) is true black `#000` with exchange-bright candles `#0ecb81` / `#f6465d` (Vlad: like
  BingX); volume bars are more opaque on a black canvas (`volAlpha`). The manifest's colours are `#000000`.
- Trainer (◄ replay + paper trading): `rp` (replay), `accs.live` (`smc.paper`) / `accs.replay`, fills `simSeg`.
- Position tool (long/short): `posTrack` opens the trade when the price touches the entry, then draws the tracking from
  the left edge; the entry handle moves both entry price and start candle. Calc card on double tap.
  Labels (selected only) are `fitTag` pills that fit the position's width (≥ 84px): «Тейк % · $» → two lines → % only, 11/10/9 px;
  take above / stop below the zone; size + R:R in a framed pill between the entry handles, or left of the position when it is
  narrow (never on the dashed price guides at the right). Screens: tests/shot120.py.
- Several charts (⊞ «Графики»): the page becomes a host of iframes `index.html?pane=N&s=…&tf=…` (script before the
  chart library; `smc.layout`). `PANE`/`MAIN` in the main script: sync and trainer run only in pane 0; shared crosshair
  and linked coin go through `postMessage`.
- Coin list (☰ «Монеты» next to the symbol): tab «Крипто» = market indices + every Binance USDT-M crypto perpetual
  (`allCrypto` from `/exchangeInfo`, ~500; sorts Секторы / Объём (24h turnover) / Рост / Падение / Общий список). «Общий список»
  (`coinSort` 'all') = crypto only, A–Z (1000PEPE under P), no indices, no sector or flag headings. The old «Боты» tab and its editor
  are gone; `coins` (`BOT_COINS` / `smc.coins`) still heads the other sorts. Prices and 24h change from one `/ticker/24hr` call.
  Several charts: a pane's list opens in the middle of the whole screen (`.mid`, moved to body, `#coinShade` dims and closes):
  the pane posts `{smc:'lift'}` and the host makes that iframe `position: fixed; inset: 0` until the list closes; a lifted pane
  never docks (`dockable`). Test: test104.
  Colour flags like TradingView (`FLAGS`, `smc.flags` = [[coin, colour]…] in set order, names `smc.flagNames`, both synced; the
  row's flag opens `#flagPop`): flagged coins head every list in a group per colour (✎ names it, e.g. «Шорты»); tab ⚑ shows
  only flagged coins, filter chips per colour (`renderFlagFilter`). Old ★ favourites (`smc.fav`) became red flags.
  Grouped by sector (`SECTORS`, else Binance's `underlyingSubType`), sectors fold (`smc.coinFold`),
  logos from Binance's CDN (`coinIcon`, letter fallback). On screens ≥760px the list docks right of the chart (`.dock`, moved into
  `.stage`, remembered in `smc.coinDock`): stays open on pick, ↑/↓ step through the rows (`markCoinRows`), prices refresh every 30 s;
  narrow screens keep the floating popup that closes on pick. Second tab: Binance TradFi perpetuals (metals, oil, stocks, index funds) found in `/exchangeInfo`, names in `TRADFI_NAMES`.
- Quick access (Vlad: not only BTC / ETH / SOL — gold, a metal, an index, in his order): up to 5 assets (`PRESET_MAX`) as buttons
  `#symSeg`, from `smc.presets` (synced; default `PRESET_DEF` BTC, ETH, SOL), any symbol the chart opens: coins, Binance TradFi
  (gold, silver, oil, stocks, index funds), BTC.D / USDT.D / TOTAL / DXY. Captions (`presetLabel`): the ticker (PEPE, not 1000PEPE),
  or a TradFi name of ≤ 9 letters («Золото», «Нефть WTI»); the title has the full name. ⋮ at the end (not ✎: that one is the drawing tools) opens
  `#presetPop`: rows with ↑ ↓ (order in the header) and ✕; a tap on a row picks it to be replaced (`presetSel`); the search
  (`#presetFind`: tickers and Russian names, «зол» → XAU, «доминация btc» → BTC.D, from `presetCands` = indices + `tradfi` +
  `allCrypto`, `loadTradfi` on open) or the chips (the chart on screen first, then gold, silver, oil, S&P, DXY, BTC.D, USDT.D, TOTAL,
  big coins) add or replace; one already there swaps places with the picked row; a sixth is refused with a note (`presetMsg`).
  In a pane it opens in the middle of the whole screen (lift + `#coinShade`, like the coin list); another pane redraws on the
  `storage` event. `placePresets`: in the header when it fits, else (desktop) at the right end of `#sheetBar`; re-checked on
  resize, fonts and when the price's width changes (a ResizeObserver on `.quote`, the ticking countdown ignored). Test: test129.
- BOS / CHoCH (`computeStructure`, `drawStructure`): besides the breaks, `state.msNext` = where the next one is confirmed —
  a close beyond the last unbroken swing high / low (BOS with the trend, CHoCH against it); if that swing is already broken,
  the extreme since the last break stands in (≈). Faint dotted line from the swing to the scale, caption right of the last
  candle, also in the legend text (`#msTrend`).
- Price tags on the scale (levels, orders, selected position) are collected in `axisTags` and stacked by `drawAxisTags`
  so they never cover the current price + countdown (`drawCountdown`) or each other; the crosshair price (`drawCrossLabel`) goes over all;
  on a phone it shows only while a finger is down (`fingersDown`), so a lifted finger leaves no stray price tag (test105).
  Tag text is black or white by the tag colour's brightness (`inkOn`), so white/yellow levels stay readable.
- High / low of the screen (Vlad: like the exchanges' apps, faint, by the wick, not on the price scale): `drawHiLo` finds the highest
  high and the lowest low among the candles whose middle is on screen and draws a short leader from the wick's tip with the price
  over it (the high) or under it (the low): nothing is above the highest high, so the caption never sits on candles. It turns away
  from the price scale when it would not fit; over / under flips near the edge of the price area. Ink `cross.hl` / `cross.hlLine`
  (black or white at 50 % / 30 % by the background, `setCross`). Switch «Макс / мин» in «Оформление» (`#hiloMode`, `bgCfg.hl` in
  `smc.bg`, synced, on by default). In replay it sees only the revealed candles (`state.bars`). `state.hilo` = what was drawn. Test: test130.
- Crosshair colour follows how light the chart's background really is (`setCross` in `applyTheme`: the look, a dark system,
  or Vlad's own background `bgCfg`): black lines and black scale labels on light charts, light (white 75 %) lines and light-grey
  labels on dark ones (`cross` {line, tag, ink}, also used by `drawCrossLabel` and other panes' `drawRemoteCross`). Screens: tests/shot122.py.
- A tap selects a drawing (handles, drag); a double tap opens its settings: `state.calcFor` (position calculator) or
  `state.editFor` (style bar for any other drawing; its ✕ `#swClose` closes the card and keeps the drawing selected).
  A position is the exception: a single tap on it is left to the chart (`flashHint` says so), a double tap picks it, and
  a double tap on the picked one opens the calculator. 🔒 (`#swLock` in the style bar, `#calcLock` in the calculator,
  `toggleLock`) sets `d.locked`: `findGrab` gives nothing for it (the chart pans), a padlock (`drawLockMark`) replaces
  the handles; typed prices and «Удалить» still work. Test: test106.
  A level (h) or horizontal ray (hray) has a «цена» field there (`#swPrice`) to type its exact price. A caption's colour:
  «A» next to the caption (`#swTextCol`, `d.textColor`; «Авто» = line colour / black in the grey looks).
  Fibonacci: «← влево / вправо →» extend the levels; level captions left / right / hidden (`#fibLab`, style `fibLab`).
  Fibonacci colours: a level may carry its own `c` (🎨 `#fibColBtn` → `#fibPal`: tap a level chip or «Все», then a colour;
  «Авто» = standard `fibColor`; `fibLvColor`). «П / Д» (`pd`, colours `pdUp` / `pdDn`): the half above 0.5 red «Премиум», below
  green «Дискаунт», whichever way the move went, instead of the level fills. ★ templates (`#fibTplBtn` → `#fibTpl`,
  `smc.fibTpl` = {def, list:[{name, s}]}, synced; `FIB_TPL_KEYS`): tap = apply, «+ сохранить текущие» names one, ☆/★ makes it the
  start of every new Fibonacci (`newStyle`); seeded with «OTE 0.618–0.705», «Премиум / Дискаунт», «Стандарт». New fib style keys
  must be in `TYPE_OPTS.fib`, as `styleOf` passes only the keys listed there. Test: test107.
- The style bar (`#stylebar`) is a compact 340px card like TradingView's: a header (`#sbTitle` from `SB_TITLES` / the pattern's
  name, then ★ шаблон, 🔔, 🔒, 🗑 `#swDel`, ✕) and labelled rows (`.sb-row`: Линия / Цена / Текст / Место / Заливка / Продлить,
  then the Fibonacci block); `renderStyleBar` hides a row whose controls are all hidden. Test: test113.
- Channel handles (six, like TradingView): base ends p1 / p2, the second line's ends `q1` / `q2` (tilt that end of both lines,
  width kept), middle of the second line `off` (width), middle of the base `bmid` (moves only the base). Test: test113.
- A selected zone (rect) or circle is dragged whole from anywhere inside (`findGrab` → 'body', 'move' cursor); a circle's centre handle
  moves the whole circle too. Another drawing's line inside the zone still wins, so it stays pickable.
- Touch and big areas (`isArea`: position, zone, circle, volume profile): a finger inside a selected area pans / zooms the chart;
  holding it still 380 ms picks the area up (`startHold`, vibrates; moves then go through a capture `touchmove` so the chart,
  which saw the finger go down, does not pan). A second finger cancels any drag and puts the drawing back (`cancelDrag`).
  Price scale (`priceScaleTap`): a tap first drops the selection; else on a finger it opens `#pxMenu` after 300 ms;
  a double tap = `resetView` (price scale back to auto + `scrollToRealTime`), like TradingView. Test: test103.
- Shell like TradingView (Vlad chose it): laptop/desktop (`min-width 561px and min-height 541px`, not panes) = body grid: one
  header row (coin, price, timeframes, quick access; `.hdr-btns` sticky at the right, icons only but «Индикаторы» / «Алёрты»; the
  alerts caption goes below 1280px; ≤1440px the header is a little tighter: gaps 6px, no «· 24ч» `.chg-24`, narrower timeframe and
  quick-access buttons; quick access moves to the right end of `#sheetBar` when the header has no room, `placePresets`), the
  drawing tools as a column on the left (`.tools-bar`, flyouts open to the right), the
  drawing tabs in `#sheetBar` under the chart (`placeSheets` moves `#sheetSeg` there; on phones and in panes it sits in `#hdrMid`).
  Phone portrait (≤560px): header = coin + price, then a scrolling row `#hdrMid` (timeframes, presets, tabs); `.hdr-btns` becomes a
  bottom tab bar (`.tab-main`: Рисование / Индикаторы / Алёрты / «Ещё» `#moreBtn`); «Ещё» (`html.more-open`) shows the `.more-item`
  buttons as rows of that bar; the tools strip sits at the bottom above it (flyouts open upward). Landscape phones keep their own
  layout: one header row with `.hdr-btns` sticky at the right (Рисование / Индикаторы / Алёрты / «Ещё»; the rest opens from
  «Ещё» as a small 3-column sheet at the top right), presets hidden; the tools column shows Удалить / Очистить / Фрактал as icons.
  On small screens (`smallScreen`: ≤560px or a phone on its side) the indicator legend folds into one line «▸ Индикаторы · N»
  (`.ind-fold`, `smc.legFold`, this device). The coin list's sort tabs (`#coinSort`) scroll by themselves.
  Phone audit: tests/audit118.py opens every popup and panel on 390×820 and 860×390 and checks it fits or scrolls to its end.
  The ruler is a button of its own (not in a group). Магнит / Удалить / Очистить всё / Фрактал are icons (`.btn-t` text on
  wide strips); «Очистить всё» asks twice via `#clearT` + `aria-pressed`. Screens: tests/shot115.py.
- Toolbar groups like TradingView (`TOOL_GROUPS`): Линии / Фибоначчи и фигуры / Зоны и рисование / Позиции и профиль (+ the ruler on its own). Each group is one
  button (`.tg-main`) showing its last tool (`smc.toolGroups`); a tap takes that tool, a tap on the active one (or its corner,
  right-click) opens the list (`.tg-fly`, fixed so the scrolling row does not clip it). The real tool buttons live in the lists.
  Tests: `build_hook.sh` shows the lists inline unless a test adds `html.tg-real`.
- Patterns (`PATTERNS`, type `pattern`, `d.kind`, `d.pts` like a path): `hs` head and shoulders (7 clicks, neckline, fill),
  `tri` triangle (4 clicks, sides to the apex, fill), `ew` Elliott impulse 0–5, `abc` correction; captions above tops / below
  bottoms (`strokePattern`), vertices dragged like a path's.
- Picking: areas (position, volume profile) are picked only when no line is near (`hitTest` → `area`), and a selected position
  lets a tap on another drawing's line go through (`findGrab`), so lines drawn over a position stay selectable.
- Path tool (`path`, key W): polyline with an arrow; `pts`, handles `v0…vN`; finished by a click on the last point,
  double click, Enter/Esc, tapping the tool again or a right click (`finishPath`).
- Right click on the chart never opens the browser menu (`contextmenu` handler): it finishes a path (≥ 2 points), else drops
  what is half-placed and goes back to the cursor. Only the left button drags drawings (`tryStartDrag`). Bottom-panel grips
  (`bandHit`) and trainer handles (`simHit`) take a press only on `#chart` itself, so a card lying over a panel edge keeps its taps.
- Style templates for every drawing (TradingView «Шаблон»): «★ шаблон» in the style bar (`#swTplBtn` → `#swTpl`; Fibonacci keeps
  its own `#fibTplBtn` / `smc.fibTpl`). `smc.drawTpl` = {type: {def, list: [{name, s, x}]}} (synced; patterns share 'pattern'):
  `s` = style keys (`tplKeys`), `x` = caption / its colour / place (`TPL_X`, put on in `finishDrawing`). Saved templates show
  under their tool in the tool lists (`renderFlyTpls`, `.tg-tpl`, `data-ttool`): a tap takes the tool with that look for the next
  drawing (`state.useTpl`, one shot, cleared by `setTool`); ☆ makes one the start of every new drawing of that kind (`startTpl`). Test: test111.
- Ctrl+click or Ctrl+drag a box (`boxSel`, `drawingBox`) picks several drawings (`state.multi`); Delete / «Удалить» removes them in one undo step.
- Drawing tabs «График 1…N» + «+» (`#sheetSeg`, `sheet` = number, `smc.sheets` {n, names}, synced): `keyOfSheet()` →
  `smc.draw.SYM` (1), `@intra` (2, the former intraday tab), `@g3`, `@g4`…; tapping the open tab opens `#sheetPop` (rename,
  delete with two presses; later tabs shift down on every coin). Single chart remembers the tab in `smc.sheet`, panes in the URL
  (`&d=N`). Layout preset `tf2` = 4H on tab 1 + 15m on tab 2.
- Dominance charts `BTC.D` / `USDT.D` (like TradingView CRYPTOCAP; `DOM_SYMS`, `isDom`): history = coin cap / sum of 20 big caps
  from CoinCodex `get_coin_history` (≤600 points a request, `DOM_SPAN` per TF, no 1m; credit CoinCodex), scaled so the last value
  equals `domNow()` = share among CoinGecko's top 60 `/coins/markets` minus tokenized funds/wrapped (`DOM_SKIP`, matches TV now);
  live: `startDomPoll` every minute. No volume, no trainer trades, no footprint/fractal. USDT.D tracks TV closely; BTC.D can be
  1–3 points off TV in some past periods. `BTCDOM` (Binance index) stays in «Индексы рынка» too.
- `TOTAL` / `TOTAL2` / `TOTAL3` (market cap, ex BTC, ex BTC+ETH, in $ billions, header suffix « B») and `BTC.D` come from
  CoinMarketCap chart data through the alert server's `/cmc` proxy (`cmcBars`, `CMC_PLAN`: finer points than the candle for
  wicks; 1D back to 2013), scaled to `domNow()` at the end; CoinCodex `domBars` is the fallback. No 1m.
- `DXY` (US dollar index) = an `ext` entry of `DOM_SYMS`: candles from Yahoo Finance through the alert server's `/mkt` proxy
  (whitelisted tickers, short cache), `EXT_TF` per timeframe (4H built from 1H), `startExtPoll` every 30 s, list price `extQuote`.
- Volume profile of a stretch (tool «Профиль», `vprof`, key P; `drawRangeProfile`): Vlad saw different zones on 4H and 15m (each
  timeframe spread its own candles' volume over their whole high–low, the rows followed the pixels, and a 15m chart lacked the older
  part of a long stretch). Now the stretch [first moment, last moment] is counted from the same small Binance candles on every
  timeframe: `vpBase` = the finest of `VP_TFS` with ≤ `VP_MAX` 3000 candles for its length (10 days → 5m; two requests at most),
  fetched by `vpLoad` (startTime / endTime of the stretch, bar times minus `TZ`), kept in `vpData` (symbol|tf|start|end, most recent
  last, 60 at most); asked for only after the stretch stood still 300 ms (a dragged profile changes every frame) and never for one
  being placed or dragged; a stretch reaching the forming candle gets its newest candles once a minute; an error retries after 30 s.
  `VP_ROWS` = 50 rows whatever the zoom; value area 70 %. Until the candles come (or when Binance does not answer) the chart's own
  candles are drawn faded with «считаю…» / «≈ по свечам графика»; picked: «по свечам 5m · одинаково на всех ТФ». Index and
  dominance charts use their own candles. `vpGeom` keeps the box and the result (poc / vah / val, tf, n, exact). The screen
  profile (`drawProfile`, indicator `vp`) still counts what is on screen, so it differs by timeframe by nature. Test: test131.
- Circle tool (`circle`, key O): centre `p1`, rim through `p2`, round on screen; fill/border like a zone.
- Fill of a zone, circle, channel and the hs / tri patterns: amount `fill` (slider `#swFill`) and its own colour `fillColor`
  (`#swFillCol` → `#swFillPal`, «Как линия» = '' = the stroke colour of the moment), drawn by `shapeFill`; remembered per tool
  in `styleCfg.byType`. `patFill(d)`: Elliott / ABC patterns have no area, so no fill controls. Test: test100.
- Fractal search (⊞ «Фрактал», `findFractals`; Vlad: the same picture, its left part too, and the same height — «у них был боковик,
  а у нас V»), compared the way it is shown: every candle's high, low and close measured from its stretch's last close in units of
  that stretch's height (highest high − lowest low), candle by candle (`shape` = 1 − 3 × weighted RMS; weights 0.8 → 1.2 left to
  right, closes 1, wicks 0.7). Box against box (lowest low = 0) matched the shape too, but laid on the chart from the last close the
  analog sat a few % off ours, so the comparison is anchored at the last close, like the drawing. The height in % must be within
  ×0.75–1.34 of ours (`amp`, score × exp(−1.2·|ln amp|)); the analog may have run at another pace
  (`FR_SPEEDS` ×0.67–1.5: its M candles resampled into our N, score × exp(−0.2·|ln pace|)). Below 20 % nothing is shown («Такой же
  картины… не нашлось»); one place in history once (≤ half overlap, any pace). The list says «высота тогда ×a · время ×p» (`.fr-fit`).
  Real BTC 4H, 120 candles (19 Dec 2026): best 64 % = 5 May 2022, height ×0.98, pace ×1.25, lies on our candles (the old search's
  best needed ×1.4 stretching). Node checks: a hidden 0.9-high ×1.12-slow copy is found at 83 %; a flat range of the same height
  (one spike) is not found; the same V with another end scores 74 % against 96 % for the exact one.
  The chosen analog is shown as its own candles stretched to our time (`fr.ghost`: `a` = M − 1, `step` = `step0` = TF × N / M; drawn
  by `strokeBarPat`, faded hollow over the matched stretch, filled after it; `barPatGeom` uses `xOfTimeExact`, its candles fall
  between ours), «в % как тогда» by default (`frCfg.scale` 'pct'; «подогнать» = `k` 1 / amp, our height, `scaleSet`). Test: test128.
  «Закрепить» makes it a drawing `type 'barpat'`: `bars` [[o,h,l,c]] as
  log(price / anchor close), anchor candle `a`, `p1` = anchor time + price, `step` = seconds per candle, `k` = move scale
  (< 0 mirrored). Four handles like a box (`barPatGeom` → `hs`, chips just outside the edges; `tx` / `ty` = the real edge, set as the
  drag offset): ↔ `bpStart` / `bpEnd` stretch `step` with the other edge kept, ↕ `bpTop` / `bpBot` scale `k` with the other extreme
  kept (past it = mirrored). It is picked and moved only by its own candles (`barPatDist`), never by the empty box (Vlad);
  a finger still holds 380 ms on a candle to pick it up (`isArea`). Old `proj` line drawings still draw.
  «Свой фрактал» (tool `barcopy` in «Фибоначчи и фигуры», or `#frOwn` in the panel): two clicks pick candles, `copyBars` makes a
  `barpat` with `manual: true` (`a` = 0, values from the first open, `p1` = next candle after the last at its close; no faded part).
  Test: test109.
  Candle look (Vlad: a pinned fractal hid the real candles): `style.op` (density, default 0.4; the matched stretch is an outline at
  op × 0.45) and `style.hollow` (bodies as outlines), in `TYPE_OPTS.barpat`. Style card row «Свечи» (`#swBpOp`, `#swBpHollow`)
  for a pinned one; the panel's «свечи» (`#frOp`, `#frHollow`, `frLook`) sets the preview and every later pin (`bpLook` =
  `styleCfg.byType.barpat`). Screens: tests/shot121.py.
  Time / size by buttons (Vlad: fit the found one himself, not only move it): «Время − ×n +» and «Размах − ×n + ⇅ сброс»
  (`bpAdjust` ×1.15 a press, `bpShow`; factors against `bpBase` = `step0` / the TF and `k0` = the found scale) in the style card
  (`#sbBpTime`, `#sbBpAmp`) and in the panel for the found one before pinning (`#frSize` on `fr.ghost`, `renderFrSize`; the pin keeps
  it). Test: tests/shot123.py.
  The panel (`#fr`): a compact head (‹ `#frPrev` n / N `#frPos` › `#frNext` to step through variants, «Найти», «▁» `#frMin`, ✕);
  everything under it (`.fr-body`: окно / вперёд / scale, Участок / Свой фрактал / Закрепить, «Как это работает» folded, the
  summary, the list) scrolls as one, so it works in a phone held sideways in fullscreen. Folded (`#fr.min`) = just the head
  floating over the chart's top right, the chart gets the whole screen. Test: test114.
- Placed points of a drawing in progress (path points, first corners) stay visible after a finger lifts (`drawPreview`).
- «Разбор участка» copies a text summary of a chart range for Vlad to paste to Claude for analysis.

- Alerts: new ones by typing a price in `#alertPop` (`#alertNew`, prefilled with the price, steps ±0,5/1 %; easiest on a phone), from the «+» by the price scale (mouse hover, `drawPricePlus`; on a phone a tap on the price scale) →
  `#pxMenu` «🔔 Алёрт на X» / «— Горизонтальный уровень X», the 🔔 tool / Alt+A, or «🔔 Алёрт» in the style bar of a level or
  horizontal ray only (`ALERT_UI`); older alerts on other shapes still work and can be switched off. List in `#alertPop`. `d.alert = {on, at, geo, legs}`
  on a drawing (h, hray, trend/ray as an extended line, rect zone, position entry/stop/take legs). A leg fires once when the
  price crosses it after arming (`side`); moving the drawing re-arms it (`alertOnSave`, new `at` = new id `drawingId|leg|at`).
  The open chart checks its coin on every tick (`alertTick` from `applyBar`, all tabs of that coin; `smc.af.<id>` stops
  double rings from two panes): toast + beep + notification if hidden. Server: `alerts-server/` (Cloudflare Worker + Durable
  Object `Hub`, `https://smc-alerts.pigul-vlad.workers.dev`, deployed by `.github/workflows/alerts.yml` with the repo secret
  `CLOUDFLARE_API_TOKEN`): the app claims it with a random key (`smc.alertKey`, synced), posts all armed legs (`alertCollect`
  → `/alerts`), the hub (`idFromName('eu')`, locationHint weur) checks 1m candles every 15 s — Binance answers 403 to Cloudflare,
  so prices come from the same perpetual on Gate, then MEXC (`candles`, 1000PEPE-style names scaled); `/diag` shows sources — (whole minutes after arming), sends an empty Web Push (VAPID keys made
  and kept in the hub), `sw.js` fetches `/recent` and shows it. `alertPull` marks legs the server fired. Dominance alerts: app only.
  Every new alert calls `alertAskPushOnce` → `alertEnablePush` (the tap is the permission gesture), so notifications get
  switched on without hunting for the button; `alertResubscribe` re-registers this device with the server at start.
  Alerts that rang while the app was hidden, and server events pulled later, stay in `#alertMissedBar` («Пока вас не было»,
  `smc.alertMissed`) until «Понятно». Server `/pub` shows counts (subs, devices, alerts, last check) without the key.
  A fired alert leaves the chart (`alertRetire`, from `alertTick`, `alertPull` and `alertSweep` at start): a level made only for
  the alert (`d.alert.only`, set by the 🔔 tool, `#alertNew` and `#pxMenu`; a legacy `h` without a caption counts too) is deleted,
  any other drawing keeps itself and loses `d.alert`. The alert goes to `smc.alertLog` (synced, last 50), shown in `#alertPop`
  under «Сработавшие» (↗ open, ⟳ set again for levels, ✕, «Очистить»). `.backup` draw keys are skipped (`drawKeySym`). Test: test108.
  In-app sound: `ALERT_SOUNDS` (WebAudio notes; default «Звонкий» `ring` = bell partials, `bellHit`), choice in `#alertSound`
  (`smc.alertSound`, this device), loudness `#alertLoud` (`smc.alertLoud`, `ALERT_LOUD` ×1 / 2.2 / 3.5 through a compressor
  so it does not crackle). Push sound = phone settings.
- «Стены» (indicator `walls` in `INDS`, group «Стакан», off by default, `wallCfg` = `smc.walls`, synced): big limit orders from the public books of
  Binance futures (`getJson`, limit 500, every 10 s) and spot (limit 5000, 30 s), Bybit linear (500), OKX swap books-full
  (contracts × `ctVal` from `/public/instruments`), Coinbase spot full book (60 s, megabytes) and Hyperliquid `l2Book`
  (nSigFigs 3). All answer a page directly (CORS), no keys. Names per exchange in `wallNames` (1000PEPE → PEPE spot ×1000,
  `kPEPE` on HL). `wallBuild`: per exchange, a level ≥ k × that exchange's average level in ±range % is a wall; walls are
  bucketed by ~0.1 % of the price (`wallStep`); a bucket counts only if its $ across all exchanges ≥ `wallMinUsd()`
  (`#wallMin`: 'auto' = 0.05 % of the 24h futures turnover, `wallTurnover`, ≥ $100K; or a fixed $) and it has stood
  `hold` minutes (`#wallHold`, default 2, against spoofing); ranked by that sum, top n per side; ≥ 3× the floor = bold line.
  A bucket also needs one big single order ≥ `WALL_SINGLE` (½) × the floor (HL's grouped levels never count as one), so summed
  near-price levels of the shallow Binance-futures / Bybit books (they reach only ±0.15 %) are not walls. Age survives a missing
  snapshot for `WALL_GRACE` = 90 s and a stay in the background (`walls.built`). Settings card: a 3-column grid (2 on phones). `walls.track` ages them (dashed = new, solid after 10 min); a wall that drops
  below half its size is «снята» (price never came within 0.1 %, `wallWatch` tracks closes) or «исполнена», shown faded
  3 min. `drawWalls` on the overlay: a thin light line, size bar at the right edge, a short caption (size; exchanges too on screens ≥700px)
  right of the last candle; walls closer than 15px share one caption (the biggest), gone walls are a faded stub without text;
  the ladder of walls and each exchange's state (✓ / нет пары / лимит) in the settings card (`wallShow`). Test: test99.
- Drawing on the bottom panels: a drawing whose first click lands on a panel gets `d.band` ('vol' / 'delta' / 'rsi' / 'vzo') and
  keeps that panel's values instead of prices (`BAND_TOOLS`: trend, ray, h, hray, channel, path, rect, circle, brush; other tools
  say «Этот инструмент ставится только на график цены»). `coordBand` + `withBand(b, fn)` point `yOf` / `pointFromXY` (`coordSer`)
  at that panel's series; `bandOfY`, `toolBand`; creation runs in `onToolClick` inside `withBand(state.drawBand)`; `hitTest` /
  `findGrab` / `moveDrag` / `drawingBox` switch per drawing and pick a drawing only in its own area. `drawUserBands` draws them
  clipped to their panel (hidden with it); no magnet, no scale tags, no alerts on them. Test: test112.
- Futures market data panels (Vlad; all off by default, `mdCfg` = `smc.md`, synced; bands `MD_BANDS` cvd / tk / oi / ls / fund / liq /
  book between delta and RSI; INDS groups «Объём и дельта», «Фьючерсы», «Стакан»). Many panels at once are squeezed to `BAND_MAX`
  (0.62 of the chart, `state.bandK`; `bandMove` stores heights unsqueezed). Everything from Binance's free API (Vlad's other
  chat compared it with CoinGlass):
  - CVD (`cvdData`): candle delta (2·tb − v) summed; reset none / day / week (`cvdReset`), line or wickless candles (`cvdView`).
  - Taker buy / sell (`tkData`, `tkAt`): tb ÷ (v − tb) per candle (= Binance's takerlongshortRatio, checked live), smoothing
    `tkSm` candles as a ratio of sums; a baseline series at 1.
  - Open interest and long / short: `/futures/data` (`FDATA`, `MD_EP`: openInterestHist, topLongShortPositionRatio (the «2,08»),
    topLongShortAccountRatio, globalLongShortAccountRatio = the crowd). Binance keeps 30 days only (older `startTime` = error 400),
    period per TF `MD_PERIOD` (1m → 5m). A snapshot's `timestamp` is its moment (the newest = start of the current period), so a
    candle gets the last snapshot at or before its close (`mdSnap`); the open candle's OI = `/fapi/v1/openInterest` every 15 s
    (`md.oiNow`). `mdCache` per kind|coin|period; `mdHist` pages of 500 back (6 at most, `mdOlder` after older candles),
    `mdLatest` each minute. OI as wickless candles (open = previous close) or a line, in coins or $ (`sumOpenInterestValue`).
  - Funding (`fundData`): `/fapi/v1/fundingRate` (paid rates; Binance gives 500 a request even when asked for 1000, so up to 8 pages
    back with `endTime`, `md.fundDone` once the contract's first payment is reached) + `/premiumIndex` (`lastFundingRate` =
    current estimate, `nextFundingTime`, every 30 s): a candle shows the payment it builds up to (or the average of payments
    inside it); after the last payment the estimate, faded; in % per period.
  - Liquidations (live): the `@forceOrder` stream on `/market/ws` (Binance sends the largest one per second), summed per minute in
    `md.live` (`smc.live.<SYM>`, this device, 3 days, `mdLiveSave` every 20 s); `cov` = minutes the stream was listened to, so
    candles outside them stay empty instead of a false 0. Shorts up green, longs down red.
  - Book delta (live): `/fapi/v1/depth?limit=1000` every 30 s (weight 20): (bids − asks) ÷ (bids + asks) within ±`bookRange` %
    of the mid, capped by what 1000 levels reach (BTC ≈ ±0,28%, `md.bookCov`), averaged per minute.
  Baseline series keep their base inside the panel (`withBase` autoscale), or the fill runs over the other panels; the long /
  short «1» guide is drawn only inside its panel. Legend rows show the value under the crosshair (`mdVal`, `mdShowVal`; `#bandLegs`
  rows have a translucent backing); notes in each settings card (`mdNotes`). `getJson` treats every fapi.binance.com URL as
  Binance for the IP-ban pause. Test: test125 (mocked /futures/data); shot126 = the panels on real BTCUSDT 4H data saved on
  17 Dec 2026 (`tests/fixtures/btc_4h_real.json`: closed candle 04–08 UTC → OI 113 401, top 2,08, crowd 2,66, funding 0,0070%).
- VZ: the signal dots (candle beyond the inner band, closed back inside) are drawn on the oscillator's K line (`drawVZO`),
  not on the price; their «точки» checkbox is in the oscillator's settings.
- «Магнит» checkbox is off by default and remembered per device (`smc.magnet`); Ctrl still snaps once.

## Conventions

- Keep it one self-contained `index.html`, no build tools, no new libraries unless needed.
- UI text in Russian; code comments in English, short, explaining why.
- Touch matters as much as mouse: test phone portrait (390×820), phone landscape (860×390) and desktop.
- Vlad's standing wishes: lines and labels black in the grey looks; zones under candles but above the grid; labels must not
  sit on candles; per-tool colours remembered separately; a clean chart (indicators off) for new users.
- Before pushing: `node --check` on the script (or open the page), `tests/build_hook.sh`, run the tests touching what changed.
- Deploy = commit to `main` and push; Pages updates in about a minute
  (`gh api repos/vladbazze/smc-chart/actions/runs --jq '.workflow_runs[0].conclusion'`).

## Ideas not built yet

- Fractal time-stretch, a "copy and open Claude" button; liquidation heatmap (CoinGlass's own model, no free source).
- Walls: Binance/Bybit futures books deeper than the REST snapshot via a WebSocket diff stream; walls as alert targets.
