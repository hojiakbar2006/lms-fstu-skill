"""LMS Chrome oynasini ochadi va .env dagi login/parol bilan kiradi.

Ishlatish:
    python lms_open.py

Chrome oynasi ochiq turadi va 9222 portida CDP beradi.
To'xtatish: Ctrl+C (yoki background vazifani to'xtatish).
"""
from __future__ import annotations

import sys
import time
from pathlib import Path

from playwright.sync_api import sync_playwright

sys.path.insert(0, str(Path(__file__).resolve().parent))
from lms_env import get_credentials

BASE_URL = "https://lms.fstu.uz"
LOGIN_URL = BASE_URL + "/login/index.php"
PROFILE_DIR = Path.home() / "lms-auto" / ".chrome-profile"
CDP_PORT = 9222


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


def main() -> None:
    login, parol = get_credentials()
    with sync_playwright() as p:
        ctx = p.chromium.launch_persistent_context(
            user_data_dir=str(PROFILE_DIR),
            channel="chrome",
            headless=False,
            args=["--start-maximized", "--remote-debugging-port=9222"],
            no_viewport=True,
        )
        page = ctx.pages[0] if ctx.pages else ctx.new_page()
        page.goto(LOGIN_URL, wait_until="domcontentloaded", timeout=60000)
        ensure_login(page, login, parol)
        print("CDP: http://127.0.0.1:9222", flush=True)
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
