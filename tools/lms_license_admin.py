"""LMS-FSTU obuna kalitlarini chiqaradi (faqat admin uchun).

Ishlatish:
    python lms_license_admin.py init
    python lms_license_admin.py issue --login aziz_123 --days 30 --name "Aziz"

Maxfiy kalit ~/.lms-fstu/license_private.pem faylida turadi.
Uni hech kimga bermang va gitga qo'shmang.
"""
from __future__ import annotations

import argparse
import base64
import datetime
import json
import os
import secrets
from pathlib import Path

from cryptography.hazmat.primitives import serialization
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey


def data_dir() -> Path:
    return Path(os.environ.get("LMS_FSTU_HOME") or (Path.home() / ".lms-fstu"))


def key_path() -> Path:
    return data_dir() / "license_private.pem"


def b64e(b: bytes) -> str:
    return base64.urlsafe_b64encode(b).decode().rstrip("=")


def load_private() -> Ed25519PrivateKey:
    p = key_path()
    if not p.exists():
        raise SystemExit(f"Maxfiy kalit yo'q: {p}. Avval `init` qiling.")
    return serialization.load_pem_private_key(p.read_bytes(), password=None)


def public_raw_b64(priv) -> str:
    raw = priv.public_key().public_bytes(
        serialization.Encoding.Raw, serialization.PublicFormat.Raw
    )
    return b64e(raw)


def cmd_init(_args) -> None:
    p = key_path()
    if p.exists():
        priv = load_private()
        print("Maxfiy kalit allaqachon bor:", p)
        print("PUBLIC_KEY_B64 =", public_raw_b64(priv))
        return
    p.parent.mkdir(parents=True, exist_ok=True)
    priv = Ed25519PrivateKey.generate()
    pem = priv.private_bytes(
        serialization.Encoding.PEM,
        serialization.PrivateFormat.PKCS8,
        serialization.NoEncryption(),
    )
    p.write_bytes(pem)
    print("Maxfiy kalit yaratildi:", p)
    print("Bu faylni hech kimga berma va gitga qo'shma.")
    print("PUBLIC_KEY_B64 =", public_raw_b64(priv))


def cmd_show(_args) -> None:
    print("PUBLIC_KEY_B64 =", public_raw_b64(load_private()))


def cmd_issue(args) -> None:
    priv = load_private()
    if args.days < 1:
        raise SystemExit("--days 1 yoki undan katta bo'lsin.")
    exp = (datetime.date.today() + datetime.timedelta(days=args.days)).isoformat()
    payload: dict[str, str] = {
        "u": args.login.strip().lower(),
        "exp": exp,
        # Tasodifiy ID: har token unikal bo'lsin (eski skill bu maydonni o'qimaydi).
        "id": secrets.token_hex(3),
    }
    if args.name:
        payload["n"] = args.name.strip()
    raw = json.dumps(payload, ensure_ascii=False, separators=(",", ":")).encode("utf-8")
    sig = priv.sign(raw)
    if args.legacy:
        key = f"LMS1.{b64e(raw)}.{b64e(sig)}"
    else:
        key = f"LMS2.{raw.hex()}.{sig.hex()}"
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
    sub.add_parser("init", help="yangi kalit juftligini yaratadi")
    sub.add_parser("show", help="ochiq kalitni ko'rsatadi")
    iss = sub.add_parser("issue", help="obuna kalitini chiqaradi")
    iss.add_argument("--login", required=True, help="obunachining LMS_LOGIN qiymati")
    iss.add_argument("--days", type=int, default=30, help="kun soni (standart 30)")
    iss.add_argument("--name", help="obunachi ismi (ixtiyoriy)")
    iss.add_argument("--legacy", action="store_true", help="eski LMS1 (base64url) formatida chiqarish")
    args = ap.parse_args()
    {"init": cmd_init, "show": cmd_show, "issue": cmd_issue}[args.cmd](args)


if __name__ == "__main__":
    main()
