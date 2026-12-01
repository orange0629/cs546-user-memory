#!/bin/bash
# Start (or restart) the annotation site as a gunicorn daemon on port 5546.
# Paths can be overridden with env vars; defaults are the lab server's (lilab-srv-01).
#   ENV_DIR  python env with flask + gunicorn   RUN_DIR  pid + logs
#   ANNOT_DIR  where annotations are written (default: data/annotations next to app.py)
set -e
cd "$(dirname "$0")"
ENV_DIR="${ENV_DIR:-/scratch/lechenz3/nlp-proj/envs/annot}"
RUN_DIR="${RUN_DIR:-/scratch/lechenz3/nlp-proj/run}"
PORT="${PORT:-5546}"
mkdir -p "$RUN_DIR"
PIDF="$RUN_DIR/annot_site.pid"
[ -f "$PIDF" ] && kill "$(cat "$PIDF")" 2>/dev/null && sleep 1
# Session secret: kept in a git-ignored file, created on first run.
[ -f .secret ] || (python3 -c "import secrets; print(secrets.token_hex(16))" > .secret && chmod 600 .secret)
export ANNOT_SECRET="${ANNOT_SECRET:-$(cat .secret)}"
"$ENV_DIR/bin/gunicorn" -w 1 --threads 8 -b "0.0.0.0:$PORT" app:app \
  --daemon --pid "$PIDF" \
  --access-logfile "$RUN_DIR/annot_access.log" \
  --error-logfile "$RUN_DIR/annot_error.log"
echo "started on :$PORT (pid file $PIDF)"
