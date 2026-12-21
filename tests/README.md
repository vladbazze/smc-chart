# Tests

Browser smoke tests: each `testNN.py` opens the chart in headless Chromium (Playwright) on mocked Binance data
(`mkdata.py`), drives the UI and prints what it checked; some also save screenshots (`*.png`, not committed).
A test has failed when it raises an exception or prints `PAGEERR`.

Setup (once):

    cd tests
    npm install                  # lightweight-charts 4.1.3, served to the page instead of unpkg
    pip install playwright && python -m playwright install chromium

Run:

    ./build_hook.sh              # after every change to index.html: makes hook.html (exposes state/chart/series)
    python test65.py             # one test
    for f in test*.py; do python $f; done

Set `CHROME=/path/to/chrome` to use an installed Chrome instead of Playwright's Chromium.

Most tests load `hook.html` from disk; `test65`/`test66` (several charts) serve the folder on 127.0.0.1:8765.
What each test covers: 35 account sync · 39/40 trainer · 42 replay sub-steps · 43 size modes · 44 FVG ·
45 number spinners · 46/49/50 zones under candles · 47/48 VZ per timeframe · 52 horizontal ray and icons ·
53/54 position look and tracking · 55 clean chart for new users · 56 position double tap · 57 touch aim ·
58 panel grips · 59 calc modes · 60/61 position edges and price tags · 62 landscape · 63 crosshair clear ·
64 install prompt · 65/66 several charts · 67/68 position start and tracking · 69 background and grid · 70 header price · 71 coin list and sectors · 72 path tool · 73 price tags stacking · 74 long coin list on a phone · 75 zone side handles and smoothed brush · 76 settings open on double tap · 77 path and circle by touch · 78 Ctrl+click and Ctrl+box group delete · 79 drawing tabs (add, rename, delete) · 80 layout 4H + intraday · 81 moving a zone or circle whole · 82 BTC.D / USDT.D dominance · 83 docked coin list with ↑/↓ · 84 Binance IP ban pause · 85 footprint pace with 4 charts · 86 alerts in the app (level, zone, position, list, server sync) · 87 typed price of a level / horizontal ray · 88 magnet off by default, alert sound choice · 89 DXY via the server · 90 ~500 coins and colour flags · 91 «+» by the price scale, caption colour · 92 readable tag text on white/yellow levels · 93 fib captions right / hidden · 94 alert by typed price on a phone · 95 missed-alerts strip, auto notification prompt · 96 tool groups and patterns · 97 lines over a position stay pickable. · 98 indicators: add dialog, legend rows, eye, settings by double tap · 99 «Стены»: big limit orders from mocked books of six exchanges · 100 fill amount and colour of patterns, zones, circles · 101 many walls stay readable (screenshots) · 102 ✕ closes a drawing's settings card · 103 phone: a selected position does not block panning, hold to move, second finger cancels, price scale tap / double tap · 104 several charts: coin list in the middle of the screen, «Общий список» · 105 no stray crosshair price tag after a finger lifts · 106 a position is picked by a double tap; 🔒 lock; alert sound and loudness · 107 Fibonacci level colours, premium / discount, templates · 108 fired alerts leave the chart for «Сработавшие» · 109 fractal analog as candles: pin, stretch, scale, move; «Свой фрактал» copies picked candles. · 110 divergences as RSI / volume checkboxes, only near overbought / oversold, on the panels; candles kept out of the bottom panels. · 111 right click ends / drops a drawing (no browser menu); ★ templates for any drawing, picked from the tool list.  · 112 drawing on indicator panels (RSI level, line, zone), picking and moving there, positions refused. · 113 compact drawing settings card; six channel handles. · 114 fractal panel on phones (‹ › variants, fold, scrolls). · 125 futures market data panels (CVD, takers, open interest, long / short, funding, liquidations, book delta) on mocked Binance /futures/data. · shot126.py: the same panels on real BTCUSDT 4H data (fixtures/btc_4h_real.json). · 127 a level drawn on 1H starts at its 4H candle. · 128 fractal search: same picture in the box, height ±25 %, pace ×0.67–1.5 shown stretched, «подогнать» = our height. · 129 quick access: up to 5 header buttons (any coin, gold, an index), ⋮ editor: add by search or chips, replace, ↑ ↓, ✕, reset; in a pane in the middle of the screen. · 130 high / low of the screen: a faint caption by the wick (over the high, under the low), follows scrolls and zooms, «Макс / мин» off / on in «Оформление». · 131 a stretch's volume profile counted from the same small candles on every TF: same POC / VAH / VAL on 1H, 4H, 1D and any zoom, fetched once, faded chart candles while loading or when Binance fails. · audit118.py: every popup fits or scrolls on phones. · shot115.py: screenshots of the TradingView-like shell (desktop, laptop, phone with tools and «Ещё», landscape).
