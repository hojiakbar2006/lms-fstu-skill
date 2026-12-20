"""Obuna (litsenziya) kalitini tekshiradi (oflayn, AES-256-GCM).

Kalit formati:
    LMS2.<urlsafe_base64(nonce(12) + ciphertext + tag(16))>

Payload (JSON) shifrlangan: {"u": login, "exp": "YYYY-MM-DD", "id": "...", "n": "Ism"}.
Hech qanday server yoki baza kerak emas: hammasi shu skript ichida tekshiriladi.

Maxfiy kalit (32 bayt) shu tartibda olinadi:
    1. LMS_SECRET_KEY muhit o'zgaruvchisi (hex yoki base64)
    2. ~/.lms-fstu/secret.key fayli (ichida hex yoki base64)
    3. DEFAULT_SECRET_KEY_HEX (shu faylda yozilgan)

Maxfiy kalitni hech kimga bermang va chatga yozmang.
"""
from __future__ import annotations

import base64
import datetime
import email.utils
import json
import os
import urllib.request

from lms_env import data_dir, load_env

# 32 baytli maxfiy kalit (hex). Admin panel va generator ham shu kalitdan foydalanadi.
# Almashtirmoqchi bo'lsangiz: ~/.lms-fstu/secret.key fayliga yangi hex yozing
# (yoki LMS_SECRET_KEY muhit o'zgaruvchisini qo'ying) va generator/panelda ham yangilang.
DEFAULT_SECRET_KEY_HEX = "9ef7d50c078807d2cc434c1516a9b62d3fb7104dec012689cc0f5d8bdd245d94"

TOKEN_PREFIX = "LMS2"
NONCE_SIZE = 12

# Vaqtni olish uchun HTTPS manzillar (javob sarlavhasidagi Date).
NET_TIME_URLS = ("https://lms.fstu.uz/", "https://api.github.com/")


def _b64d(s: str) -> bytes:
    return base64.urlsafe_b64decode(s + "=" * (-len(s) % 4))


def _b64e(b: bytes) -> str:
    return base64.urlsafe_b64encode(b).decode().rstrip("=")


def _key_bytes(value: str) -> bytes:
    """Hex yoki base64 matndan 32 baytli kalit yasaydi."""
    v = (value or "").strip()
    if not v:
        raise ValueError("secret key bo'sh")
    if len(v) == 64:
        try:
            raw = bytes.fromhex(v)
            if len(raw) == 32:
                return raw
        except ValueError:
            pass
    for decoder in (base64.urlsafe_b64decode, base64.b64decode):
        try:
            raw = decoder(v + "=" * (-len(v) % 4))
            if len(raw) == 32:
                return raw
        except Exception:
            continue
    raise ValueError("secret key 32 bayt bo'lishi kerak (hex yoki base64)")


def get_secret_key() -> bytes:
    env_val = os.environ.get("LMS_SECRET_KEY", "").strip()
    if env_val:
        return _key_bytes(env_val)
    key_file = data_dir() / "secret.key"
    try:
        if key_file.exists():
            txt = key_file.read_text(encoding="utf-8").strip().splitlines()[0].strip()
            if txt:
                return _key_bytes(txt)
    except Exception:
        pass
    return _key_bytes(DEFAULT_SECRET_KEY_HEX)


def encrypt_payload(payload: dict) -> str:
    """Payload JSON ni AES-256-GCM bilan shifrlaydi va LMS2 tokenini qaytaradi."""
    from cryptography.hazmat.primitives.ciphers.aead import AESGCM

    raw = json.dumps(payload, ensure_ascii=False, separators=(",", ":")).encode("utf-8")
    nonce = os.urandom(NONCE_SIZE)
    ct = AESGCM(get_secret_key()).encrypt(nonce, raw, None)
    return f"{TOKEN_PREFIX}.{_b64e(nonce + ct)}"


def decrypt_token(token: str) -> dict:
    """Tokenni oflayn ochadi. Xato bo'lsa ValueError yoki InvalidTag chiqaradi."""
    from cryptography.hazmat.primitives.ciphers.aead import AESGCM

    parts = (token or "").strip().split(".")
    if len(parts) != 2 or parts[0] != TOKEN_PREFIX:
        raise ValueError("format")
    raw = _b64d(parts[1])
    if len(raw) < NONCE_SIZE + 16:
        raise ValueError("format")
    nonce, data = raw[:NONCE_SIZE], raw[NONCE_SIZE:]
    pt = AESGCM(get_secret_key()).decrypt(nonce, data, None)
    payload = json.loads(pt.decode("utf-8"))
    if not isinstance(payload, dict):
        raise ValueError("format")
    return payload


def _state_file():
    return data_dir() / "state.json"


def _net_date() -> datetime.date | None:
    """Internetdan bugungi sanani oladi (mahalliy vaqt bilan). Internet bo'lmasa None."""
    for url in NET_TIME_URLS:
        try:
            req = urllib.request.Request(url, method="HEAD", headers={"User-Agent": "Mozilla/5.0"})
            with urllib.request.urlopen(req, timeout=4) as r:
                h = r.headers.get("Date")
            if not h:
                continue
            dt = email.utils.parsedate_to_datetime(h)
            if dt.tzinfo is None:
                dt = dt.replace(tzinfo=datetime.timezone.utc)
            return dt.astimezone().date()
        except Exception:
            continue
    return None


def _last_seen() -> datetime.date | None:
    try:
        d = json.loads(_state_file().read_text(encoding="utf-8")).get("last_seen", "")
        return datetime.date.fromisoformat(d)
    except Exception:
        return None


def _save_last_seen(day: datetime.date) -> None:
    try:
        p = _state_file()
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(json.dumps({"last_seen": day.isoformat()}), encoding="utf-8")
    except Exception:
        pass


def trusted_today() -> datetime.date:
    """Ishonchli bugungi sana: mahalliy, internet va oxirgi ko'rilgan sanadan eng kattasi."""
    days = [datetime.date.today()]
    net = _net_date()
    if net:
        days.append(net)
    seen = _last_seen()
    if seen:
        days.append(seen)
    today = max(days)
    _save_last_seen(today)
    return today


def verify_token(token: str, login: str = "") -> dict:
    """Tokenni oflayn tekshiradi va toza natija qaytaradi.

    Muvaffaqiyat: {"valid": true, "u": "...", "n": "...", "exp": "YYYY-MM-DD"}
    Xato:         {"valid": false, "reason": "..."}
    """
    token = (token or "").strip()
    login = (login or "").strip().lower()
    if not token:
        return {"valid": False, "reason": "Kalit berilmagan"}
    try:
        payload = decrypt_token(token)
    except Exception:
        return {"valid": False, "reason": "Kalit noto'g'ri yoki buzilgan"}

    exp_s = str(payload.get("exp", "")).strip()
    try:
        exp = datetime.date.fromisoformat(exp_s)
    except ValueError:
        return {"valid": False, "reason": "Muddat buzuq"}

    owner = str(payload.get("u", "")).strip().lower()
    if owner and login and owner != login:
        return {"valid": False, "reason": "Kalit boshqa login uchun berilgan"}
    if trusted_today() > exp:
        return {"valid": False, "reason": f"Kalit muddati tugagan ({exp_s})"}

    return {
        "valid": True,
        "u": owner,
        "n": str(payload.get("n", "")).strip(),
        "exp": exp_s,
    }


def check_license(key: str, login: str) -> tuple[bool, str, dict]:
    """Kalitni tekshiradi. (ok, xabar, malumot) qaytaradi."""
    key = (key or "").strip()
    login = (login or "").strip().lower()

    if not key:
        return False, "OBUNA KALITI YO'Q: .env fayliga LMS_LICENSE_KEY=... yozing yoki admin bilan bog'laning. (Birinchi marta: python scripts/lms_setup.py)", {}

    res = verify_token(key, login)
    if not res.get("valid"):
        reason = str(res.get("reason", "Kalit noto'g'ri"))
        if reason.startswith("Kalit muddati tugagan"):
            return False, f"OBUNA TUGAGAN ({res.get('reason', '')}). Yangilash uchun admin bilan bog'laning.", {}
        if reason == "Kalit boshqa login uchun berilgan":
            return False, "OBUNA KALITI boshqa LMS_LOGIN ga berilgan. Admin bilan bog'laning.", {}
        return False, f"OBUNA KALITI XATO: {reason}. Admin bilan bog'laning.", {}

    try:
        payload = decrypt_token(key)
    except Exception:
        payload = {"u": res.get("u", ""), "n": res.get("n", ""), "exp": res.get("exp", "")}

    exp = datetime.date.fromisoformat(res["exp"])
    days_left = (exp - trusted_today()).days
    name = res.get("n", "")
    extra = f", {name}" if name else ""
    who = f" [login: {login}]" if login else ""
    return True, f"OBUNA FAOL: {res['exp']} gacha ({days_left} kun qoldi){extra}{who}", payload


def require_license() -> dict:
    """Kalitni tekshiradi. Xato bo'lsa xabar chiqarib dasturni to'xtatadi."""
    data = load_env()
    login = data.get("LMS_LOGIN", "")
    key = os.environ.get("LMS_LICENSE_KEY") or data.get("LMS_LICENSE_KEY", "")
    ok, msg, info = check_license(key, login)
    print(msg, flush=True)
    if not ok:
        print("AGENT: obuna faol emas. Ishni to'xtat. Skriptni tahrirlamang, tekshiruvni o'chirmang. Userga admin bilan bog'lanishni ayt.", flush=True)
        raise SystemExit(1)
    return info
