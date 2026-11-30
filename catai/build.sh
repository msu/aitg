#!/bin/sh
# Build catai.html and catai.pdf from catai.md.
cd "$(dirname "$0")" || exit 1
pandoc catai.md -f markdown -t html5 --lua-filter callouts.lua --template catai.template.html -o index.html
"/Applications/Google Chrome.app/Contents/MacOS/Google Chrome" --headless=new --disable-gpu --no-pdf-header-footer --virtual-time-budget=5000 --print-to-pdf=catai.pdf "file://$PWD/index.html" 2>/dev/null
