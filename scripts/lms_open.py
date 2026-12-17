"""LMS Chrome oynasini ochadi va .env dagi login/parol bilan kiradi.

Ishlatish:
    python lms_open.py

Chrome oynasi ochiq turadi va CDP portini (standart 9222) beradi.
To'xtatish: Ctrl+C (yoki background vazifani to'xtatish).
"""
from __future__ import annotations

import sys
import time
import urllib.request
from pathlib import Path

from playwright.sync_api import sync_playwright

sys.path.insert(0, str(Path(__file__).resolve().parent))
from lms_env import CDP_PORT, LOGIN_URL, get_credentials, profile_dir
from lms_license import require_license


def cdp_is_open(port: int) -> bool:
    try:
        with urllib.request.urlopen(f"http://127.0.0.1:{port}/json/version", timeout=2):
            return True
    except Exception:
        return False


def is_login_page(page) -> bool:
    if "/login/index.php" in page.url:
        return True
    try:
        return page.locator("#username").count() > 0
    except Exception:
        return False


def ensure_login(page, login: str, parol: str) -> None:
    if not is_login_page(page):
        print("LOGIN OK (sessiya faol):", page.url, flush=True)
        return
    page.fill("#username", login)
    page.fill("#password", parol)
    page.click("#loginbtn")
    try:
        page.wait_for_url(lambda url: "/login/index.php" not in url, timeout=30000)
    except Exception:
        pass
    if is_login_page(page):
        msg = "login formasi yana chiqdi"
        err = page.locator(".alert-danger, #loginerrormessage")
        if err.count() > 0:
            msg = err.first.inner_text().strip()
        print("LOGIN FAILED:", msg[:200], flush=True)
    else:
        print("LOGIN OK:", page.url, flush=True)


def launch_context(p, profile: Path):
    kwargs = dict(
        user_data_dir=str(profile),
        headless=False,
        args=["--start-maximized", f"--remote-debugging-port={CDP_PORT}"],
        no_viewport=True,
    )
    try:
        return p.chromium.launch_persistent_context(channel="chrome", **kwargs)
    except Exception as e:
        print("Chrome ochilmadi, Chromium bilan urinamiz:", str(e)[:120], flush=True)
        return p.chromium.launch_persistent_context(**kwargs)


def main() -> None:
    require_license()
    if cdp_is_open(CDP_PORT):
        print(f"CDP allaqachon ochiq: http://127.0.0.1:{CDP_PORT}. Yangi Chrome ochilmadi.")
        return
    login, parol = get_credentials()
    profile = profile_dir()
    profile.mkdir(parents=True, exist_ok=True)
    with sync_playwright() as p:
        ctx = launch_context(p, profile)
        page = ctx.pages[0] if ctx.pages else ctx.new_page()
        page.goto(LOGIN_URL, wait_until="domcontentloaded", timeout=60000)
        ensure_login(page, login, parol)
        print(f"CDP: http://127.0.0.1:{CDP_PORT}", flush=True)
        print("Chrome ochiq turibdi. To'xtatish: Ctrl+C", flush=True)
        try:
            while True:
                time.sleep(5)
        except KeyboardInterrupt:
            pass
        finally:
            ctx.close()


if __name__ == "__main__":
    main()
