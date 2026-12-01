# Memory annotation site

Flask app for the pilot. Layout and conversation rendering are adapted from the earlier
`llm-personalization/personalize-annotation` tool (task 1). No login secret: people pick their name.

Pages: `/` own queue + team progress · `/guide` guidelines · `/item/<Uxx>` annotate ·
`/compare/<Uxx>` everyone's judgments side by side · `GET /api/export` all annotations as JSON.

## Run

```bash
python -m venv env && env/bin/pip install -r requirements.txt
env/bin/python app.py --port 5546                      # local dev
ENV_DIR=$PWD/env RUN_DIR=/tmp/annot ./run.sh           # gunicorn daemon on :5546
```

`run.sh` keeps the session secret in a git-ignored `.secret` file. Use one gunicorn worker (`-w 1`):
the app serialises writes with an in-process lock.

Env vars: `ANNOT_DIR` (where annotations go, default `data/annotations`), `ANNOT_SECRET`.

## Current deployment

Cloud VM, systemd service `annot-site`: `sudo systemctl restart|stop annot-site`,
logs with `journalctl -u annot-site -f`. Annotations are written to `data/annotations/` on that VM;
copy them back here and merge with `../scripts/merge_annotations.py` before committing.
