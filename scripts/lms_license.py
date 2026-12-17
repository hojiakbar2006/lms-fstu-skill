"""Obuna (litsenziya) kalitini tekshiradi.

Kalitni admin `tools/lms_license_admin.py issue` bilan chiqaradi.
Kalit LMS_LOGIN ga bog'langan va muddati bor. Tekshiruv internetsiz, shu kompyuterda bo'ladi.
"""
from __future__ import annotations

import base64
import datetime
import json
import os

from lms_env import load_env

# Admin kaliti ochiq qismi. Maxfiy kalit faqat admin kompyuterida turadi.
PUBLIC_KEY_B64 = "gcvVyTdCV4vCFSpGAgAh-7GWZuU1gq9V3eM7N9Zj9iE"
KEY_PREFIX = "LMS1"


def _b64d(s: str) -> bytes:
    return base64.urlsafe_b64decode(s + "=" * (-len(s) % 4))


def check_license(key: str, login: str) -> tuple[bool, str, dict]:
    """Kalitni tekshiradi. (ok, xabar, malumot) qaytaradi."""
    key = (key or "").strip()
    login = (login or "").strip().lower()

    if not key:
        return False, "OBUNA KALITI YO'Q: .env fayliga LMS_LICENSE_KEY=... yozing yoki admin bilan bog'laning.", {}
    parts = key.split(".")
    if len(parts) != 3 or parts[0] != KEY_PREFIX:
        return False, "OBUNA KALITI XATO: format noto'g'ri. Admin bilan bog'laning.", {}

    try:
        raw = _b64d(parts[1])
        sig = _b64d(parts[2])
        from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PublicKey

        pub = Ed25519PublicKey.from_public_bytes(_b64d(PUBLIC_KEY_B64))
        pub.verify(sig, raw)
        payload = json.loads(raw.decode("utf-8"))
    except Exception:
        return False, "OBUNA KALITI XATO: imzo to'g'ri emas. Admin bilan bog'laning.", {}

    owner = str(payload.get("u", "")).strip().lower()
    exp_s = str(payload.get("exp", ""))
    try:
        exp = datetime.date.fromisoformat(exp_s)
    except ValueError:
        return False, "OBUNA KALITI XATO: muddat buzuq. Admin bilan bog'laning.", {}

    if owner and login and owner != login:
        return False, "OBUNA KALITI boshqa LMS_LOGIN ga berilgan. Admin bilan bog'laning.", {}
    today = datetime.date.today()
    if today > exp:
        return False, f"OBUNA TUGAGAN ({exp_s}). Yangilash uchun admin bilan bog'laning.", {}

    name = str(payload.get("n", "")).strip()
    days_left = (exp - today).days
    extra = f", {name}" if name else ""
    return True, f"OBUNA FAOL: {exp_s} gacha ({days_left} kun qoldi){extra}", payload


def require_license() -> dict:
    """Kalitni tekshiradi. Xato bo'lsa xabar chiqarib dasturni to'xtatadi."""
    data = load_env()
    login = data.get("LMS_LOGIN", "")
    key = os.environ.get("LMS_LICENSE_KEY") or data.get("LMS_LICENSE_KEY", "")
    ok, msg, info = check_license(key, login)
    print(msg, flush=True)
    if not ok:
        raise SystemExit(1)
    return info
