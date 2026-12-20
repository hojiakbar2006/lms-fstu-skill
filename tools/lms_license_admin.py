"""LMS-FSTU obuna kalitlarini chiqaradi (faqat admin uchun, AES-256-GCM).

Ishlatish:
    python tools/lms_license_admin.py init
    python tools/lms_license_admin.py issue --login aziz_123 --days 30 --name "Aziz"
    python tools/lms_license_admin.py show

Maxfiy kalit ~/.lms-fstu/secret.key faylida (32 bayt, hex) turadi.
Uni hech kimga bermang va gitga qo'shmang.
"""
from __future__ import annotations

import argparse
import datetime
import os
import secrets
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))

from lms_license import DEFAULT_SECRET_KEY_HEX, encrypt_payload  # noqa: E402


def data_dir() -> Path:
    return Path(os.environ.get("LMS_FSTU_HOME") or (Path.home() / ".lms-fstu"))


def key_path() -> Path:
    return data_dir() / "secret.key"


def cmd_init(_args) -> None:
    p = key_path()
    if p.exists():
        print("Maxfiy kalit allaqachon bor:", p)
        return
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(secrets.token_bytes(32).hex(), encoding="utf-8")
    print("Maxfiy kalit yaratildi:", p)
    print("Diqqat: skriptdagi DEFAULT_SECRET_KEY_HEX va panelning LMS_SECRET_KEY ham shu kalitga teng bo'lsin.")
    print("Kalitni hech kimga berma va gitga qo'shma.")


def cmd_show(_args) -> None:
    p = key_path()
    if p.exists():
        print("Kalit fayli:", p)
        print("LMS_SECRET_KEY =", p.read_text(encoding="utf-8").strip())
    else:
        print("Kalit fayli yo'q:", p, "— standart kalit ishlatiladi.")
        print("LMS_SECRET_KEY =", DEFAULT_SECRET_KEY_HEX)


def cmd_issue(args) -> None:
    if args.days < 0:
        raise SystemExit("--days 0 yoki undan katta bo'lsin.")
    exp = (datetime.date.today() + datetime.timedelta(days=args.days)).isoformat()
    payload: dict[str, str] = {
        "u": args.login.strip().lower(),
        "exp": exp,
        "id": secrets.token_hex(3),
    }
    if args.name:
        payload["n"] = args.name.strip()
    key = encrypt_payload(payload)
    print("Login:", payload["u"])
    print("Muddat (shu kun ham kiradi):", exp)
    if payload.get("n"):
        print("Egasi:", payload["n"])
    print("Token ID:", payload["id"])
    print()
    print("KALIT (obunachiga yuboring, .env ga LMS_LICENSE_KEY=... qilib yozilsin):")
    print(key)


def main() -> None:
    ap = argparse.ArgumentParser(description="LMS-FSTU obuna kaliti (admin)")
    sub = ap.add_subparsers(dest="cmd", required=True)
    sub.add_parser("init", help="maxfiy kalit faylini yaratadi (bo'lmasa)")
    sub.add_parser("show", help="maxfiy kalitni ko'rsatadi")
    iss = sub.add_parser("issue", help="obuna kalitini chiqaradi")
    iss.add_argument("--login", required=True, help="obunachining LMS_LOGIN qiymati")
    iss.add_argument("--days", type=int, default=30, help="kun soni (standart 30)")
    iss.add_argument("--name", help="obunachi ismi (ixtiyoriy)")
    args = ap.parse_args()
    {"init": cmd_init, "show": cmd_show, "issue": cmd_issue}[args.cmd](args)


if __name__ == "__main__":
    main()
