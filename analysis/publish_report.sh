#!/bin/bash
# Copy analysis/report.html into a standalone page and (re)start a static server for it.
# Only the report is served; nothing else from the repo. URL: http://lilab-srv-01.cs.illinois.edu:5547/
set -e
OUT=/scratch/lechenz3/nlp-proj/report_site; PORT=5547
mkdir -p $OUT
{ echo '<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">'
  echo '<style>:root{color-scheme:light}body{margin:0}img{max-width:100%}[hidden]{display:none!important}</style></head><body>'
  cat "$(dirname "$0")/report.html"; echo '</body></html>'; } > $OUT/index.html.tmp && mv $OUT/index.html.tmp $OUT/index.html
if ! ss -ltn | grep -q ":$PORT\b"; then
  nohup python3 -m http.server $PORT --bind 0.0.0.0 --directory $OUT > /scratch/lechenz3/nlp-proj/logs/report_site.log 2>&1 &
  sleep 1
fi
echo "serving $OUT on :$PORT"
