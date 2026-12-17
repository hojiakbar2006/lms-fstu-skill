"""Birinchi ishga tushirish: .env faylini to'ldirish va obuna kalitini tekshirish.

Ishlatish:
    python lms_setup.py

Windows da Notepad ochiladi. User login, parol va obuna kalitini yozib, saqlab yopadi.
Keyin skript kalitni tekshiradi.
"""
from __future__ import annotations

import subprocess
import sys
from pathlib import Path

from lms_env import data_dir, env_file, load_env
from lms_license import check_license

TEMPLATE = """# LMS-FSTU sozlamalari. Bu faylni hech kimga bermang, gitga qo'shmang.
# Parolni chatga yozmang.

LMS_LOGIN=
LMS_PAROL=

# Admin bergan obuna kaliti (LMS1. bilan boshlanadi):
LMS_LICENSE_KEY=
"""


def open_editor(path: Path) -> None:
    if sys.platform == "win32":
        subprocess.run(["notepad.exe", str(path)])
    else:
        print("Faylni oching va to'ldiring:", path)
        input("To'ldirib, saqlagach Enter bosing...")


def main() -> None:
    path = env_file()
    data_dir().mkdir(parents=True, exist_ok=True)
    if not path.exists():
        path.write_text(TEMPLATE, encoding="utf-8")
    print("Sozlama fayli:", path, flush=True)
    print("Notepad ochiladi. LMS_LOGIN, LMS_PAROL va LMS_LICENSE_KEY ni yozing.", flush=True)
    print("Saqlab, Notepad ni yoping.", flush=True)
    open_editor(path)

    data = load_env(path)
    login = data.get("LMS_LOGIN", "").strip()
    parol = data.get("LMS_PAROL", "").strip()
    key = data.get("LMS_LICENSE_KEY", "").strip()

    if not login:
        print("XATO: LMS_LOGIN bo'sh. Faylni yana to'ldiring.", flush=True)
        sys.exit(1)
    if not parol:
        print("OGOHLANTIRISH: LMS_PAROL bo'sh. lms_open.py login qila olmaydi.", flush=True)

    ok, msg, _info = check_license(key, login)
    print(msg, flush=True)
    if not ok:
        print("Kalitni admin bilan tekshiring. Keyin: python scripts/lms_setup.py", flush=True)
        sys.exit(1)
    print("TAYYOR. Endi: python scripts/lms_open.py", flush=True)


if __name__ == "__main__":
    main()
