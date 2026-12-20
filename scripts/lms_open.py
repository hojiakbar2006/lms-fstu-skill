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


def type_slowly(page, selector: str, text: str, delay_ms: int = 120) -> None:
    """Matnni harfma-harf, kichik tanaffus bilan yozadi."""
    page.click(selector)
    # Maydonda oldin yozilgan narsa bo'lsa, hammasini tozalaymiz.
    page.fill(selector, "")
    page.press(selector, "Control+A")
    page.press(selector, "Backspace")
    time.sleep(0.3)
    page.type(selector, text, delay=delay_ms)


def ensure_login(page, login: str, parol: str) -> None:
    if not is_login_page(page):
        print("LOGIN OK (sessiya faol):", page.url, flush=True)
        return
    # Forma to'liq yuklanishini kutamiz.
    try:
        page.wait_for_selector("#username", state="visible", timeout=15000)
        page.wait_for_selector("#password", state="visible", timeout=15000)
    except Exception:
        pass
    time.sleep(1)
    # Login va parolni harfma-harf yozamiz: sahifa erta yuborilmasin.
    type_slowly(page, "#username", login)
    time.sleep(0.6)
    type_slowly(page, "#password", parol)
    time.sleep(1)
    page.click("#loginbtn")
    try:
        page.wait_for_url(lambda url: "/login/index.php" not in url, timeout=30000)
    except Exception:
        pass
    # Xato xabari chiqishi uchun biroz kutamiz.
    time.sleep(1.5)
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


def reuse_existing(p, login: str, parol: str) -> None:
    """CDP allaqachon ochiq bo'lsa: o'sha Chrome ichida LMS sahifasini ochib, login qiladi."""
    try:
        browser = p.chromium.connect_over_cdp(f"http://127.0.0.1:{CDP_PORT}")
    except Exception as e:
        print(f"CDP {CDP_PORT} ochiq, lekin ulanib bo'lmadi: {str(e)[:160]}", flush=True)
        print("9222 portini egallagan Chrome ni yopib, qayta urinib ko'ring.", flush=True)
        return
    ctx = browser.contexts[0] if browser.contexts else browser.new_context()
    page = None
    for pg in ctx.pages:
        if "lms.fstu.uz" in (pg.url or ""):
            page = pg
            break
    if page is None:
        page = ctx.new_page()
    page.goto(LOGIN_URL, wait_until="domcontentloaded", timeout=60000)
    ensure_login(page, login, parol)
    print(f"CDP: http://127.0.0.1:{CDP_PORT} (mavjud Chrome ishlatildi)", flush=True)


def main() -> None:
    require_license()
    login, parol = get_credentials()
    if cdp_is_open(CDP_PORT):
        print(f"CDP allaqachon ochiq: http://127.0.0.1:{CDP_PORT}. Mavjud Chrome ichida davom etamiz.", flush=True)
        with sync_playwright() as p:
            reuse_existing(p, login, parol)
        return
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
