"""LMS login ma'lumotlarini .env faylidan o'qiydi."""
from __future__ import annotations

import os
from pathlib import Path

DEFAULT_ENV = Path.home() / "lms-auto" / ".env"


def load_env(path: str | Path | None = None) -> dict[str, str]:
    p = Path(path or os.environ.get("LMS_ENV_FILE", DEFAULT_ENV))
    data: dict[str, str] = {}
    if p.exists():
        for raw in p.read_text(encoding="utf-8").splitlines():
            line = raw.strip()
            if not line or line.startswith("#") or "=" not in line:
                continue
            k, v = line.split("=", 1)
            data[k.strip()] = v.strip().strip('"').strip("'")
    for key in ("LMS_LOGIN", "LMS_PAROL", "LMS_URL"):
        if os.environ.get(key):
            data[key] = os.environ[key]
    return data


def get_credentials(path: str | Path | None = None) -> tuple[str, str]:
    data = load_env(path)
    login = data.get("LMS_LOGIN", "").strip()
    parol = data.get("LMS_PAROL", "").strip()
    if not login or not parol:
        env_path = Path(path or os.environ.get("LMS_ENV_FILE", DEFAULT_ENV))
        raise SystemExit(
            f"LMS_LOGIN yoki LMS_PAROL topilmadi. {env_path} fayliga yozing."
        )
    return login, parol
