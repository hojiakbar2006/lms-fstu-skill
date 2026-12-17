"""LMS-FSTU sozlamalari: .env fayli, Chrome profili va CDP portini topadi."""
from __future__ import annotations

import os
from pathlib import Path

BASE_URL = "https://lms.fstu.uz"
LOGIN_URL = BASE_URL + "/login/index.php"
CDP_PORT = int(os.environ.get("LMS_CDP_PORT", "9222"))

# Eski joylashuv (moslik uchun): ~/lms-auto
LEGACY_DIR = Path.home() / "lms-auto"


def data_dir() -> Path:
    return Path(os.environ.get("LMS_FSTU_HOME") or (Path.home() / ".lms-fstu"))


def env_file() -> Path:
    if os.environ.get("LMS_ENV_FILE"):
        return Path(os.environ["LMS_ENV_FILE"])
    main = data_dir() / ".env"
    if main.exists():
        return main
    legacy = LEGACY_DIR / ".env"
    if legacy.exists():
        return legacy
    return main


def profile_dir() -> Path:
    if os.environ.get("LMS_PROFILE_DIR"):
        return Path(os.environ["LMS_PROFILE_DIR"])
    legacy = LEGACY_DIR / ".chrome-profile"
    if legacy.exists():
        return legacy
    return data_dir() / ".chrome-profile"


def load_env(path: str | Path | None = None) -> dict[str, str]:
    p = Path(path) if path else env_file()
    data: dict[str, str] = {}
    if p.exists():
        for raw in p.read_text(encoding="utf-8-sig").splitlines():
            line = raw.strip()
            if not line or line.startswith("#") or "=" not in line:
                continue
            k, v = line.split("=", 1)
            data[k.strip()] = v.strip().strip('"').strip("'")
    for key in ("LMS_LOGIN", "LMS_PAROL"):
        if os.environ.get(key):
            data[key] = os.environ[key]
    return data


def get_credentials(path: str | Path | None = None) -> tuple[str, str]:
    data = load_env(path)
    login = data.get("LMS_LOGIN", "").strip()
    parol = data.get("LMS_PAROL", "").strip()
    if not login or not parol:
        p = Path(path) if path else env_file()
        raise SystemExit(f"LMS_LOGIN yoki LMS_PAROL topilmadi. {p} fayliga yozing yoki `python scripts/lms_setup.py` ni ishga tushiring.")
    return login, parol
