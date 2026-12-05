#!/bin/sh
# Builds tests/hook.html: index.html with the chart objects exposed to the tests
# (window.__s = state, window.__c = chart, window.__ser = candle series, window.__ui() = updateSelUI).
cd "$(dirname "$0")"
sed -e 's/^  const state = {/  const state = window.__s = {/' \
    -e 's/^  const series = chart.addCandlestickSeries({ borderVisible: false });/  window.__c = chart; const series = window.__ser = chart.addCandlestickSeries({ borderVisible: false });/' \
    -e 's/^  function updateSelUI() {/  window.__ui = () => updateSelUI(); function updateSelUI() {/' \
    -e 's/^  const fp = {/  const fp = window.__fp = {/' \
    -e 's/^  function applyBar(bar) {/  window.__apply = b => applyBar(b); function applyBar(bar) {/' \
    ../index.html > hook.html
