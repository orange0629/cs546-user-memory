#!/usr/bin/env python3
"""Memory-quality annotation site (CS546 pilot v0).

Layout and conversation rendering are adapted from
~/llm-personalization/personalize-annotation (task1).

Run locally:   python app.py --port 5546
Run hosted:    gunicorn -w 1 --threads 8 -b 0.0.0.0:5546 app:app
Env:           ANNOT_SECRET  session secret, ANNOT_DIR  annotation folder
"""
from __future__ import annotations

import argparse
import html
import json
import os
import threading
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Dict, List

from flask import Flask, abort, jsonify, redirect, render_template, request, session, url_for

BASE = Path(__file__).parent
ITEMS = BASE / "data" / "items.json"
ANNOT_DIR = Path(os.environ.get("ANNOT_DIR", BASE / "data" / "annotations"))
ANNOT_DIR.mkdir(parents=True, exist_ok=True)

app = Flask(__name__)
app.secret_key = os.environ.get("ANNOT_SECRET", "cs546-memory-pilot-v0")

DATA: Dict[str, Any] = json.loads(ITEMS.read_text())
USERS: Dict[str, Dict] = {u["uid"]: u for u in DATA["users"]}
ORDER: List[str] = [u["uid"] for u in DATA["users"]]
ANNOTATORS: List[str] = DATA["annotators"]
ASSIGN: Dict[str, List[str]] = DATA["assignments"]

ISSUES = [
    ("unsupported", "Unsupported"),
    ("speculative", "Speculative leap"),
    ("overgeneral", "Overgeneralized"),
    ("missing_qual", "Missing context/qualifier"),
    ("transient", "One-off / task-only"),
    ("not_user", "Not about the user"),
    ("not_useful", "Not useful later"),
    ("duplicate", "Duplicate"),
    ("conflated", "Should be split"),
    ("vague", "Vague wording"),
    ("sensitive", "Sensitive / shouldn't store"),
]
ISSUE_LABEL = dict(ISSUES)

_lock = threading.Lock()


# ─── storage ──────────────────────────────────────────────────────────────────
def _path(name: str) -> Path:
    return ANNOT_DIR / f"{name}.json"


def load_annots(name: str) -> Dict[str, Dict]:
    p = _path(name)
    if not p.exists():
        return {}
    try:
        return json.loads(p.read_text(encoding="utf-8"))
    except json.JSONDecodeError:
        return {}


def save_annot(name: str, uid: str, rec: Dict) -> None:
    # Run with one gunicorn worker (threads only), so an in-process lock is enough. No lock files on disk:
    # creating them failed on the lab server's NFS /home (Errno 93) and blocked saves.
    with _lock:
        allr = load_annots(name)
        rec["annotator"] = name
        rec["uid"] = uid
        rec["updated_at"] = datetime.now(timezone.utc).isoformat(timespec="seconds")
        allr[uid] = rec
        tmp = _path(name).with_suffix(".json.tmp")
        tmp.write_text(json.dumps(allr, ensure_ascii=False, indent=1))
        os.replace(tmp, _path(name))


def progress(rec: Dict | None, uid: str) -> Dict:
    n = len(USERS[uid]["memories"])
    if not rec:
        return {"n": n, "k": 0, "done": False}
    k = sum(1 for j in (rec.get("judgments") or {}).values() if j.get("verdict"))
    return {"n": n, "k": k, "done": bool(rec.get("done"))}


# ─── conversation html (adapted from personalize-annotation/app.py) ──────────
def build_conv_html(user: Dict, short_chars: int = 280) -> str:
    parts: List[str] = []
    for ci, conv in enumerate(user["conversations"]):
        n_user = sum(1 for m in conv["messages"] if m["role"] == "user")
        ts = f' · {conv["ts"]}' if conv.get("ts") else ""
        parts.append(
            f'<div class="conv-flat" id="conv-{ci}"><div class="conv-flat-title">'
            f'Conversation {ci + 1}<span class="conv-meta">{n_user} user turn{"s" if n_user != 1 else ""}{ts}</span></div>'
            f'<div class="conv-flat-body">'
        )
        for mi, m in enumerate(conv["messages"]):
            role = m["role"]
            text = (m.get("content") or "").strip()
            ref = f"C{ci + 1}·M{mi + 1}"
            cls = "msg-user" if role == "user" else "msg-assistant"
            label = "USER" if role == "user" else "AI"
            attrs = f'data-c="{ci}" data-m="{mi}" data-ref="{ref}"'
            head = f'<div class="msg-role"><span>{label}</span><span class="msg-ref">{ref}</span></div>'
            if not text:
                body = '<div class="msg-text muted">(empty)</div>'
                parts.append(f'<div class="msg-details" {attrs}><div class="msg {cls}">{head}{body}</div></div>')
            elif role == "user" or len(text) <= short_chars:
                parts.append(f'<div class="msg-details" {attrs}><div class="msg {cls}">{head}'
                             f'<div class="msg-text">{html.escape(text)}</div></div></div>')
            else:
                short = html.escape(text[:short_chars])
                parts.append(
                    f'<details class="msg-details" {attrs}><summary><div class="msg {cls}">{head}'
                    f'<div class="msg-text msg-short">{short}… <span class="expand-hint">show full reply</span></div>'
                    f'<div class="msg-text msg-full">{html.escape(text)}</div></div></summary></details>'
                )
        parts.append("</div></div>")
    return "".join(parts)


def snippet(user: Dict, c: int, m: int, n: int = 220) -> Dict:
    msg = user["conversations"][c]["messages"][m]
    t = (msg.get("content") or "").strip()
    return {"c": c, "m": m, "ref": f"C{c + 1}·M{m + 1}", "role": "USER" if msg["role"] == "user" else "AI",
            "text": t[:n] + ("…" if len(t) > n else "")}


# ─── auth ─────────────────────────────────────────────────────────────────────
def current() -> str | None:
    n = session.get("annotator")
    return n if n in ANNOTATORS else None


@app.before_request
def gate():
    if request.endpoint in ("login", "static") or request.path.startswith("/static"):
        return None
    if not current():
        if request.path.startswith("/api/"):
            return jsonify(ok=False, error="not logged in"), 401
        return redirect(url_for("login", next=request.path))
    return None


@app.route("/login", methods=["GET", "POST"])
def login():
    err = None
    if request.method == "POST":
        name = request.form.get("name", "")
        if name not in ANNOTATORS:
            err = "Pick your name."
        else:
            session["annotator"] = name
            session.permanent = True
            nxt = request.args.get("next") or url_for("home")
            return redirect(nxt if nxt.startswith("/") else url_for("home"))
    return render_template("login.html", annotators=ANNOTATORS, err=err)


@app.route("/logout")
def logout():
    session.clear()
    return redirect(url_for("login"))


# ─── pages ────────────────────────────────────────────────────────────────────
@app.route("/")
def home():
    me = current()
    mine = load_annots(me)
    rows = []
    for uid in ASSIGN[me]:
        u = USERS[uid]
        rows.append({"uid": uid, "shared": u["shared"], "n_conv": len(u["conversations"]),
                     "first": next((m["content"][:110] for c in u["conversations"] for m in c["messages"]
                                    if m["role"] == "user" and m["content"].strip()), ""),
                     **progress(mine.get(uid), uid)})
    team = []
    for name in ANNOTATORS:
        a = load_annots(name)
        ps = [progress(a.get(uid), uid) for uid in ASSIGN[name]]
        team.append({"name": name, "done": sum(p["done"] for p in ps), "k": sum(p["k"] for p in ps),
                     "n": sum(p["n"] for p in ps)})
    others = [uid for uid in ORDER if uid not in ASSIGN[me]]
    return render_template("home.html", me=me, rows=rows, team=team, others=others, users=USERS)


@app.route("/guide")
def guide():
    return render_template("guide.html", me=current(), issues=ISSUES)


@app.route("/item/<uid>")
def item(uid: str):
    if uid not in USERS:
        abort(404)
    me = current()
    u = USERS[uid]
    queue = ASSIGN[me] if uid in ASSIGN[me] else ORDER
    pos = queue.index(uid)
    rec = load_annots(me).get(uid) or {"judgments": {}, "added": [], "overall": "", "insight": "", "done": False}
    mems = []
    for m in u["memories"]:
        mems.append({**m, "ev": [snippet(u, e["c"], e["m"]) for e in m.get("evidence", [])]})
    return render_template(
        "annotate.html", me=me, u=u, uid=uid, mems=mems, conv_html=build_conv_html(u), rec=rec,
        issues=ISSUES, assigned=uid in ASSIGN[me], pos=pos, total=len(queue),
        prev_uid=queue[pos - 1] if pos > 0 else None, next_uid=queue[pos + 1] if pos < len(queue) - 1 else None,
    )


@app.route("/compare/<uid>")
def compare(uid: str):
    if uid not in USERS:
        abort(404)
    me = current()
    u = USERS[uid]
    recs = []
    for name in ANNOTATORS:
        r = load_annots(name).get(uid)
        if r and (r.get("judgments") or r.get("added")):
            recs.append((name, r))
    rows, n_multi, n_unan = [], 0, 0
    for m in u["memories"]:
        cells = [(n, (r.get("judgments") or {}).get(m["id"], {})) for n, r in recs]
        vs = [j.get("verdict") for _, j in cells if j.get("verdict")]
        agree = None
        if len(vs) >= 2:
            top = max(vs.count(v) for v in ("keep", "edit", "drop"))
            agree = f"{top}/{len(vs)}"
            n_multi += 1
            n_unan += top == len(vs)
        rows.append({"m": m, "cells": cells, "agree": agree, "split": agree is not None and not agree.startswith(str(len(vs)))})
    me_done = bool((load_annots(me).get(uid) or {}).get("done"))
    return render_template("compare.html", me=me, u=u, uid=uid, recs=recs, rows=rows, n_multi=n_multi,
                           n_unan=n_unan, issue_label=ISSUE_LABEL, me_done=me_done, order=ORDER,
                           snippet=lambda c, m: snippet(u, c, m))


@app.errorhandler(Exception)
def on_error(e):
    # API callers get JSON, so the page shows the real error instead of "Unexpected token '<'".
    from werkzeug.exceptions import HTTPException
    if isinstance(e, HTTPException) and not request.path.startswith("/api/"):
        return e
    code = e.code if isinstance(e, HTTPException) else 500
    if code == 500:
        app.logger.exception("error on %s", request.path)
    if request.path.startswith("/api/"):
        return jsonify(ok=False, error=f"server error: {type(e).__name__}"), code
    return "Server error. Unsaved work stays in the open tab and retries; please report this.", 500


# ─── api ──────────────────────────────────────────────────────────────────────
@app.route("/api/save/<uid>", methods=["POST"])
def api_save(uid: str):
    if uid not in USERS:
        return jsonify(ok=False, error="unknown item"), 404
    body = request.get_json(silent=True)
    if not isinstance(body, dict):
        return jsonify(ok=False, error="bad payload"), 400
    rec = {
        "judgments": body.get("judgments") or {},
        "added": body.get("added") or [],
        "overall": body.get("overall") or "",
        "insight": body.get("insight") or "",
        "done": bool(body.get("done")),
    }
    save_annot(current(), uid, rec)
    return jsonify(ok=True, **progress(rec, uid))


@app.route("/api/export")
def api_export():
    return jsonify({name: load_annots(name) for name in ANNOTATORS})


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--port", type=int, default=5546)
    ap.add_argument("--host", default="127.0.0.1")
    a = ap.parse_args()
    app.run(host=a.host, port=a.port, debug=False)
