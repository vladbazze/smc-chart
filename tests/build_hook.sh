#!/bin/sh
# Builds tests/hook.html: index.html with the chart objects exposed to the tests
# (window.__s = state, window.__c = chart, window.__ser = candle series, window.__ui() = updateSelUI).
cd "$(dirname "$0")"
sed -e 's/^  const state = {/  const state = window.__s = {/' \
    -e 's/^  const series = chart.addCandlestickSeries({ borderVisible: false });/  window.__c = chart; const series = window.__ser = chart.addCandlestickSeries({ borderVisible: false });/' \
    -e 's/^  function updateSelUI() {/  window.__ui = () => updateSelUI(); function updateSelUI() {/' \
    -e 's/^  const fp = {/  const fp = window.__fp = {/' \
    -e 's/^  function openIndSet(id) {/  window.__ind = id => openIndSet(id); function openIndSet(id) {/' \
    -e 's/^  const walls = { sym/  const walls = window.__walls = { sym/' \
    -e 's/^  function computeDivs() {/  window.__divs = () => { computeDivs(); return divs; }; function computeDivs() {/' \
    -e 's/^  function barPatGeom(d) {/  window.__bph = d => (barPatGeom(d) || {}).hs; function barPatGeom(d) {/' \
    -e 's/^  function applyBar(bar) {/  window.__apply = b => applyBar(b); function applyBar(bar) {/' \
    -e 's/^  const md = { busy/  const md = window.__md = { busy/' \
    -e 's/^  function mdRefresh() {/  window.__mdRefresh = () => mdRefresh(); function mdRefresh() {/' \
    -e 's/^  const fr = { results/  const fr = window.__fr = { results/' \
    -e 's/^  const vpGeom = new WeakMap();/  const vpGeom = window.__vpGeom = new WeakMap();/' \
    ../index.html > hook.html
# older tests click tool buttons directly: show the grouped tools inline unless a test sets html.tg-real
sed -i 's#</head>#<style>html:not(.tg-real) .tg-fly{position:static!important;display:flex!important;box-shadow:none;padding:0;min-width:0;border:0;background:none}html:not(.tg-real) .tg-fly .tg-head,html:not(.tg-real) .tg-fly .tg-lab{display:none}</style></head>#' hook.html
