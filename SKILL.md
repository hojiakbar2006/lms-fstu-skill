---
name: lms-fstu
description: >-
  LMS-FSTU (lms.fstu.uz) darslarini avtomatik o'qish. Chrome oynasini .env
  faylidagi login va parol bilan ochadi, qolib ketgan fsturead hujjatlarini
  o'qib chiqadi va "Sanoq to'xtadi" xatosini tekshiradi. User LMS, dars,
  hujjat yoki "Sanoq to'xtadi" haqida gapirsa ishlatiladi.
---

# LMS-FSTU skill

## Qachon ishlatiladi
- User "qolib ketgan darslarni o'qib chiq", "LMS darslarni bajar" desa.
- "Sanoq to'xtadi — davom etish uchun hujjat ochiq tursin" xatosi haqida so'rasa.

## Login va parol
- Login va parol `C:\Users\hojia\lms-auto\.env` faylida turadi:

  ```
  LMS_LOGIN=...
  LMS_PAROL=...
  ```

- Parolni chatga yozma va gitga qo'shma. `.env` fayli bo'lmasa, userdan uni to'ldirishni so'ra.
- Skriptlar `LMS_ENV_FILE` muhit o'zgaruvchisi bilan boshqa `.env` faylini ham ko'rsatishi mumkin.
- Shu `.env` faylini `C:\Users\hojia\lms-auto\bot.py` ham o'qiydi.

## Python
`C:\Users\hojia\lms-auto\.venv\Scripts\python.exe` da playwright va websockets bor.

Skill fayllari diskda emas: skriptni ishlatishdan oldin uni ishchi papkaga nusxala.

## Qadamlar

1. CDP 9222 ochiqligini tekshir: `http://127.0.0.1:9222/json/version`.
   - Ochiq bo'lmasa: `scripts\lms_open.py` ni BACKGROUND rejimida ishga tushir. Chrome oynasi ochiladi va `.env` dagi login bilan kiradi. Logda `LOGIN OK` yoki `LOGIN FAILED` chiqadi.
   - Ochiq bo'lsa, qayta ochma: Chrome profili band bo'lgani uchun xato beradi.
2. Hujjatlarni o'qish: `scripts\lms_read.py 16171 20432 18755`.
   - Oxirgi ma'lum ro'yxat: 16171, 20432, 18755, 16174, 14902. Ro'yxat eskirishi mumkin — LMS dan tekshir.
   - `--stop-at HH:MM` bilan to'xtash vaqtini berish mumkin.
3. Skript har 20 soniyada holatni yozadi: status, pageclock, bet raqami.
   - `DONE doc <id>` chiqsa, hujjat o'qib bo'lingan.
   - `LOGIN REQUIRED` chiqsa, sessiya tugagan: `lms_open.py` ishlab tursa, Chrome oynasida sahifani yangilash kifoya.
4. Hujjat tugagach, LMS dagi natijani (bajarildi belgisi) tekshir va user ga hisobot ber.

## "Sanoq to'xtadi" xatosi
- Bu xabar `reader.mjs` da `mayRun()` false bo'lganda chiqadi. Sabablar: PDF hali render bo'lmagan, tab ko'rinmayotgan, internet yo'q, yoki hisoblagich tugagan.
- Sahifa faol tab bo'lishi va hujjat to'liq render bo'lishi kerak. Tab ko'rinmasa hisoblagich to'xtaydi.
- 2026-12-17 dagi holat: `reader.mjs` vendor pdf.js bilan PDF yuklashda qotib qolgan (canvas 300x150, vaqt o'zgarmaydi). Sabab topilmagan. Hujjat render bo'lmasa, uni bajarilgan deb hisoblama va user ga ayt.

## Fayllar
- `scripts/lms_env.py` — `.env` faylini o'qiydi.
- `scripts/lms_open.py` — Chrome oynasini ochadi va `.env` dagi login bilan kiradi.
- `scripts/lms_read.py` — ochiq Chrome orqali hujjatlarni o'qib chiqadi.
- `.env.example` — `.env` fayli uchun namuna.
