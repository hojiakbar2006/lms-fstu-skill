"""Oflayn kalit tekshiruvi (AES-256-GCM). Server yoki baza kerak emas.

Ishlatish:
    python scripts/verify_key.py "LMS2.<token>"
    python scripts/verify_key.py "LMS2.<token>" --login 392241101248

Natija (toza JSON, bitta qatorda):
    {"valid": true, "u": "392241101248", "n": "Hojiakbar", "exp": "2027-01-19"}
    {"valid": false, "reason": "Kalit noto'g'ri yoki buzilgan"}

Maxfiy kalit: LMS_SECRET_KEY muhit o'zgaruvchisi yoki ~/.lms-fstu/secret.key
(yoki scripts/lms_license.py ichidagi DEFAULT_SECRET_KEY_HEX).
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from lms_license import verify_token  # noqa: E402


def main() -> None:
    ap = argparse.ArgumentParser(description="LMS-FSTU kalitini oflayn tekshiradi")
    ap.add_argument("token", help="LMS2.... ko'rinishidagi kalit")
    ap.add_argument("--login", default="", help="kalit egasi LMS_LOGIN (ixtiyoriy)")
    args = ap.parse_args()
    print(json.dumps(verify_token(args.token, args.login), ensure_ascii=False))


if __name__ == "__main__":
    main()
