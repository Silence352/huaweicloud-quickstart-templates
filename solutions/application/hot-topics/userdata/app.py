#!/usr/bin/env python3
"""Small, dependency-free Hacker News top stories dashboard."""

import json
import logging
import threading
import time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.request import urlopen

HOST = "0.0.0.0"
PORT = 80
REFRESH_SECONDS = 300
API = "https://hacker-news.firebaseio.com/v0"
cache = {"updated": 0, "stories": [], "error": "Feed has not loaded yet."}
lock = threading.Lock()


def refresh():
    try:
        with urlopen(f"{API}/topstories.json", timeout=10) as response:
            ids = json.load(response)[:30]
        stories = []
        for story_id in ids:
            try:
                with urlopen(f"{API}/item/{story_id}.json", timeout=5) as response:
                    story = json.load(response)
                if story and story.get("type") == "story" and not story.get("deleted"):
                    stories.append({key: story.get(key) for key in ("id", "title", "url", "by", "score", "time", "descendants")})
            except Exception as exc:
                logging.warning("Skipped story %s: %s", story_id, exc)
        if not stories:
            raise RuntimeError("The feed returned no stories")
        with lock:
            cache.update(updated=int(time.time()), stories=stories, error="")
    except Exception as exc:
        logging.exception("Unable to refresh Hacker News feed")
        with lock:
            cache["error"] = str(exc)


def refresh_loop():
    while True:
        refresh()
        time.sleep(REFRESH_SECONDS)


class Handler(BaseHTTPRequestHandler):
    def do_GET(self):
        if self.path == "/healthz":
            self.send_response(200)
            self.end_headers()
            self.wfile.write(b"ok\n")
            return
        if self.path == "/api/stories":
            with lock:
                payload = json.dumps(cache, ensure_ascii=False).encode()
            self.send_response(200)
            self.send_header("Content-Type", "application/json; charset=utf-8")
            self.send_header("Cache-Control", "no-store")
            self.end_headers()
            self.wfile.write(payload)
            return
        if self.path != "/":
            self.send_error(404)
            return
        body = """<!doctype html><html lang="zh"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Hot Topics</title><style>body{font:16px system-ui;max-width:900px;margin:2rem auto;padding:0 1rem;color:#172033;background:#f5f7fb}h1{color:#213c78}li{background:white;margin:1rem 0;padding:1rem;border-radius:10px;box-shadow:0 1px 5px #ccd}a{color:#2455a5}small{color:#657085}</style><h1>热点趋势 · Top Stories</h1><p id="status">Loading...</p><ol id="stories"></ol><script>async function load(){let r=await fetch('/api/stories');let d=await r.json();document.querySelector('#status').textContent=d.updated?'Updated '+new Date(d.updated*1000).toLocaleString()+(d.error?' — '+d.error:''):(d.error||'Loading');document.querySelector('#stories').replaceChildren(...d.stories.map(s=>{let li=document.createElement('li'),a=document.createElement('a'),meta=document.createElement('small');a.href=s.url||'https://news.ycombinator.com/item?id='+s.id;a.textContent=s.title||'Untitled';a.rel='noopener noreferrer';meta.textContent=' — '+s.score+' points · '+s.by;li.append(a,meta);return li}))}load();setInterval(load,60000)</script></html>""".encode()
        self.send_response(200)
        self.send_header("Content-Type", "text/html; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def log_message(self, fmt, *args):
        logging.info("%s - %s", self.address_string(), fmt % args)


if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s")
    threading.Thread(target=refresh_loop, daemon=True).start()
    ThreadingHTTPServer((HOST, PORT), Handler).serve_forever()
