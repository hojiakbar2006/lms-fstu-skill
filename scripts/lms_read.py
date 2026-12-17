"""Ochiq Chrome oynasi (CDP) orqali fsturead hujjatlarini o'qib chiqadi.

Ishlatish:
    python lms_read.py 16171 20432 18755
    python lms_read.py --stop-at 18:30 16171 20432
"""
from __future__ import annotations

import argparse
import datetime
import json
import sys
import time
import urllib.request
from pathlib import Path

from websockets.sync.client import connect

sys.path.insert(0, str(Path(__file__).resolve().parent))
from lms_env import CDP_PORT
from lms_license import require_license

BASE = "https://lms.fstu.uz/mod/fsturead/view.php?id="

STATE_JS = r"""
(() => {
  const s = document.querySelector('[data-region="status"]');
  const pc = document.querySelector('[data-region="pageclock"]');
  const next = document.querySelector('[data-action="next"]');
  const badge = document.querySelector('.completion-info');
  const sel = document.querySelector('[data-region="pages"]');
  return {
    title: document.title,
    url: location.href,
    loginForm: !!document.querySelector('#username'),
    status: s ? s.textContent.trim() : null,
    pageclock: pc ? pc.textContent.trim() : null,
    nextDisabled: next ? next.disabled : null,
    page: sel ? sel.value : null,
    options: sel ? sel.options.length : null,
    hidden: document.hidden,
    vis: document.visibilityState,
    badge: badge ? badge.innerText.replace(/\s+/g, ' ').trim().slice(0, 180) : '',
    ready: !!document.querySelector('.fsturead-shell')
  };
})()
"""


def log(*a) -> None:
    print(time.strftime("%H:%M:%S"), *a, flush=True)


def parse_args() -> argparse.Namespace:
    ap = argparse.ArgumentParser(description="fsturead hujjatlarini o'qib chiqish")
    ap.add_argument("docs", nargs="+", type=int, help="fsturead hujjat ID lari")
    ap.add_argument("--stop-at", metavar="HH:MM", help="bugungi kunda shu vaqtda to'xtash")
    ap.add_argument("--port", type=int, default=CDP_PORT, help="CDP port (standart 9222)")
    return ap.parse_args()


def get_page_ws(port: int) -> str | None:
    with urllib.request.urlopen(f"http://127.0.0.1:{port}/json/list", timeout=10) as r:
        targets = json.load(r)
    for t in targets:
        if t.get("type") == "page" and t.get("url", "").startswith("https://lms.fstu.uz"):
            return t["webSocketDebuggerUrl"]
    return None


class CDP:
    def __init__(self, ws_url: str) -> None:
        self.ws = connect(ws_url, open_timeout=15, max_size=20_000_000)
        self.msg_id = 0

    def call(self, method: str, params: dict | None = None, timeout: int = 30) -> dict:
        self.msg_id += 1
        mid = self.msg_id
        self.ws.send(json.dumps({"id": mid, "method": method, "params": params or {}}))
        deadline = time.time() + timeout
        while time.time() < deadline:
            data = json.loads(self.ws.recv(timeout=max(0.1, deadline - time.time())))
            if data.get("id") == mid:
                return data
        raise TimeoutError(method)

    def js(self, expr: str, timeout: int = 15):
        try:
            r = self.call(
                "Runtime.evaluate",
                {"expression": expr, "returnByValue": True, "awaitPromise": True},
                timeout=timeout,
            )
            return r.get("result", {}).get("result", {}).get("value")
        except Exception as e:
            return {"error": str(e)[:80]}

    def goto(self, url: str) -> None:
        self.call("Page.navigate", {"url": url}, timeout=60)


def main() -> None:
    args = parse_args()
    require_license()

    stop_at = None
    if args.stop_at:
        hh, mm = args.stop_at.split(":")
        now = datetime.datetime.now()
        stop_at = now.replace(hour=int(hh), minute=int(mm), second=0, microsecond=0)
        if stop_at <= now:
            stop_at += datetime.timedelta(days=1)

    ws_url = get_page_ws(args.port)
    if not ws_url:
        log("ERROR: LMS sahifasi topilmadi. Avval lms_open.py ni ishga tushiring.")
        sys.exit(1)

    cdp = CDP(ws_url)
    log("connect", ws_url.split("/")[-1][:12])

    for doc in args.docs:
        if stop_at and datetime.datetime.now() >= stop_at:
            log("STOP time reached before doc", doc)
            break
        log("=== opening doc", doc)
        try:
            cdp.goto(BASE + str(doc))
        except Exception as e:
            log("nav err", repr(e)[:120])
            continue
        time.sleep(6)

        st = None
        done = False
        last_log = 0.0
        while True:
            if stop_at and datetime.datetime.now() >= stop_at:
                log("STOP time reached inside doc", doc)
                break
            st = cdp.js(STATE_JS)
            if not isinstance(st, dict) or st.get("error"):
                time.sleep(1)
                continue
            if st.get("loginForm"):
                log("LOGIN REQUIRED: sessiya tugagan. lms_open.py yordamida qayta kiring.")
                break

            status = st.get("status") or ""
            badge = st.get("badge") or ""
            if "O‘qib chiqildi" in status or "O'qib chiqildi" in status or "Bajarildi" in badge:
                log("DONE doc", doc, "|", (st.get("title") or "")[:50])
                done = True
                break

            next_label = status + " " + (st.get("pageclock") or "")
            if st.get("nextDisabled") is False and "Keyingi bet" in next_label:
                cdp.js("document.querySelector('[data-action=\"next\"]').click()")
                log("doc", doc, "-> next page", st.get("page"), "/", st.get("options"))
                time.sleep(1.5)
                continue

            now = time.time()
            if now - last_log > 20:
                log(
                    "doc", doc,
                    "status:", status[:45],
                    "| clock:", (st.get("pageclock") or "")[:45],
                    "| page:", st.get("page"), "/", st.get("options"),
                    "| vis:", st.get("vis"),
                )
                last_log = now
            time.sleep(0.8)

        if st and isinstance(st, dict) and st.get("loginForm"):
            break
        if not done and not (stop_at and datetime.datetime.now() >= stop_at):
            log("doc", doc, "tugamadi (holat yuqorida)")

    log("script finished; sahifa ochiq qoldi")


if __name__ == "__main__":
    main()
