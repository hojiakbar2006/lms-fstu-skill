# lms-fstu-skill

LMS-FSTU (lms.fstu.uz) uchun Freebuff skill: Chrome oynasini ochish, `.env` dagi login va parol bilan kirish, qolib ketgan `fsturead` hujjatlarini o'qib chiqish.

## Papka tuzilishi

- `SKILL.md` — skill ko'rsatmalari
- `scripts/lms_env.py` — `.env` faylini o'qiydi
- `scripts/lms_open.py` — Chrome oynasini ochadi, `.env` dagi login bilan kiradi, CDP 9222 beradi
- `scripts/lms_read.py` — CDP orqali hujjatlarni o'qib chiqadi
- `.env.example` — `.env` uchun namuna

## Sozlash

1. `.env.example` dan nusxa olib `C:\Users\hojia\lms-auto\.env` yarating.
2. Ichiga `LMS_LOGIN` va `LMS_PAROL` qiymatlarini yozing.
3. `.env` faylini hech qayerga yubormang va gitga qo'shmang.

## Ishlatish

```bash
# 1. Chrome + login (background)
C:\Users\hojia\lms-auto\.venv\Scripts\python.exe scripts\lms_open.py

# 2. Hujjatlarni o'qish
C:\Users\hojia\lms-auto\.venv\Scripts\python.exe scripts\lms_read.py 16171 20432 18755
```

`lms_open.py` logida `LOGIN OK` chiqsa login muvaffaqiyatli. `lms_read.py` logida `DONE doc <id>` chiqsa hujjat tugagan.

## "Sanoq to'xtadi" xatosi haqida

Xabar reader ichida sahifa hali tayyor bo'lmaganda (PDF render bo'lmagan, tab ko'rinmayotgan, internet yo'q yoki hisoblagich tugagan) chiqadi. Hujjat render bo'lmasa, u bajarilgan hisoblanmaydi.

## Eslatma

- Login va parol faqat kompyuterdagi `.env` faylida saqlanadi. Skill ichida parol yo'q.
- Skriptlar hozircha haqiqiy login bilan sinovdan o'tkazilmagan.
