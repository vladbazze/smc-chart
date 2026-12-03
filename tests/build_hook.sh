#!/bin/sh
# Builds tests/hook.html: index.html with the chart objects exposed to the tests
# (window.__s = state, window.__c = chart, window.__ser = candle series).
cd "$(dirname "$0")"
sed -e 's/^  const state = {/  const state = window.__s = {/' \
    -e 's/^  const series = chart.addCandlestickSeries({ borderVisible: false });/  window.__c = chart; const series = window.__ser = chart.addCandlestickSeries({ borderVisible: false });/' \
    ../index.html > hook.html
