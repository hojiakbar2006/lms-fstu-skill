"""LMS-FSTU obuna kaliti generatori (AES-256-GCM, oflayn).

Ishlatish:
    python tools/generate_key.py --login 392241101248 --name "Hojiakbar" --days 30

Natija: bitta LMS2.<urlsafe_base64(nonce + ciphertext + tag)> token.

Maxfiy kalit (32 bayt) shu tartibda olinadi:
    1. LMS_SECRET_KEY muhit o'zgaruvchisi (hex yoki base64)
    2. ~/.lms-fstu/secret.key fayli (hex yoki base64)
    3. scripts/lms_license.py ichidagi DEFAULT_SECRET_KEY_HEX

Skill tekshiruvchisi (scripts/verify_key.py) ham xuddi shu kalitni ishlatadi.
Kalitni hech kimga bermang va gitga qo'shmang.
"""
from __future__ import annotations

import argparse
import datetime
import json
import secrets
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))

from lms_license import encrypt_payload  # noqa: E402


def build_key(login: str, name: str, days: int) -> tuple[str, dict]:
    if days < 0:
        raise SystemExit("--days 0 yoki undan katta bo'lsin.")
    exp = (datetime.date.today() + datetime.timedelta(days=days)).isoformat()
    payload: dict[str, str] = {
        "u": login.strip().lower(),
        "exp": exp,
        "id": secrets.token_hex(3),
    }
    if name.strip():
        payload["n"] = name.strip()
    return encrypt_payload(payload), payload


def main() -> None:
    ap = argparse.ArgumentParser(description="LMS-FSTU obuna kaliti generatori (AES-256-GCM)")
    ap.add_argument("--login", required=True, help="obunachining LMS_LOGIN qiymati")
    ap.add_argument("--name", default="", help="obunachi ismi (ixtiyoriy)")
    ap.add_argument("--days", type=int, default=30, help="amal qilish kunlari (standart 30)")
    ap.add_argument("--token-only", action="store_true", help="faqat tokenni chiqaradi")
    args = ap.parse_args()

    token, payload = build_key(args.login, args.name, args.days)
    if args.token_only:
        print(token)
        return
    print("Login:", payload["u"])
    print("Muddat:", payload["exp"])
    if payload.get("n"):
        print("Egasi:", payload["n"])
    print("Token ID:", payload["id"])
    print()
    print("KALIT (obunachiga yuboring, .env ga LMS_LICENSE_KEY=... qilib yozilsin):")
    print(token)


if __name__ == "__main__":
    main()
