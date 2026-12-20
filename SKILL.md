---
name: lms-fstu
description: >-
  LMS-FSTU (lms.fstu.uz) darslarini avtomatik o'qish. Chrome oynasini ochadi,
  .env faylidagi login va parol bilan kiradi, fsturead hujjatlarini (ID bo'yicha)
  o'qib chiqadi va "Sanoq to'xtadi" xatosini tekshiradi. User LMS, dars, hujjat
  yoki "Sanoq to'xtadi" haqida gapirsa ishlatiladi.
---

# LMS-FSTU skill

Bu skill ochiq Agent Skills standartida yozilgan: `SKILL.md` + `scripts/`.
Claude Code, Codex, Antigravity va Freebuff kabi agentlarda ishlaydi.

## Talablar
- Python 3.10+
- Kutubxonalar: `pip install -r requirements.txt` (playwright, websockets)
- Brauzer: Chrome. Chrome bo'lmasa, `python -m playwright install chromium` qiling.
- Skriptlar `scripts/` papkasida. Ularni shu papkadan yoki to'liq yo'l bilan ishga tushirish mumkin.

## O'rnatish (bitta buyruq)
- Windows: skill papkasida `install.bat` ni ishga tushir (ikki marta bosish yoki `cmd /c install.bat`). U Python, kutubxonalar, Chrome/Chromium va `.env` sozlamasini o'zi bajaradi.
- Linux/macOS: `bash install.sh`.
- `install.bat` Notepad ochadi, shuning uchun uni user o'zi ishga tushirgani yaxshi. Agent faqat xato chiqsa yordam beradi.
- O'rnatishdan keyin faqat ishlatish qoladi: `lms_open.py` va `lms_read.py`.

## Login va parol
- Login va parol `.env` faylida turadi. Fayl shu tartibda qidiriladi:
  1. `LMS_ENV_FILE` muhit o'zgaruvchisi
  2. `~/.lms-fstu/.env` (Windows: `%USERPROFILE%\.lms-fstu\.env`)
  3. Eski joy: `~/lms-auto/.env` (agar mavjud bo'lsa)
- Namuna: `.env.example`. Ichida: `LMS_LOGIN=...` va `LMS_PAROL=...`.
- Parolni chatga yozma va gitga qo'shma. `.env` fayli bo'lmasa, userdan uni to'ldirishni so'ra.
- Chrome profili: `LMS_PROFILE_DIR`, keyin `~/lms-auto/.chrome-profile` (mavjud bo'lsa), keyin `~/.lms-fstu/.chrome-profile`.
- CDP port: `LMS_CDP_PORT`, standart 9222.

## Obuna (litsenziya)
- Skill obuna bilan ishlaydi. Kalit `.env` faylida `LMS_LICENSE_KEY=...` qatorida turadi.
- Kalit `LMS2.<urlsafe_base64(nonce + ciphertext + tag)>` ko'rinishida. Ichida AES-256-GCM bilan shifrlangan JSON: `{"u": login, "exp": "YYYY-MM-DD", "id": "...", "n": "Ism"}`. Tekshiruv **100% oflayn**: server yoki baza kerak emas.
- Kalitni admin `python tools/generate_key.py --login <LMS_LOGIN> --name "Ism" --days 30` (yoki `tools/lms_license_admin.py issue ...`) bilan chiqaradi.
- **Tokenni oflayn tekshirish (agent uchun):** `python scripts/verify_key.py "<LMS2 token>" --login <LMS_LOGIN>`. Skript toza JSON qaytaradi:
  - `{"valid": true, "u": "...", "n": "...", "exp": "YYYY-MM-DD"}`
  - `{"valid": false, "reason": "..."}`
- **QAT'IY QOIDA (agent uchun):** tokenni hech qachon o'zingiz ochishga urinmang — hex/base64 dekodlamang, AES kalitini qidirmang, payloadni "o'qib" taxmin qilmang. Har doim tokenni `scripts/verify_key.py` skriptiga bering va faqat uning JSON natijasiga ishoning.
- Agar `verify_key.py` `valid: false` qaytarsa yoki xato bersa (buzilgan token, noto'g'ri format, muddati o'tgan): kirishni muloyim rad eting, admin bilan bog'lanishni aytib bering. SECRET_KEY, shifrlash kaliti yoki ichki mantiqni user ga ko'rsatmang, chatga yozmang, skriptni tahrirlamang.
- Agar `valid: true` bo'lsa: userni `n` (ism) bilan salomlang va ishni davom ettiring.
- **Birinchi marta:** `python scripts/lms_setup.py` ni ishga tushir. Notepad ochiladi, user login, parol va kalitni yozib yopadi. So'ng kalit tekshiriladi. Har kimdan parolni chatda so'rama.
- `lms_open.py` va `lms_read.py` boshida kalitni tekshiradi. Logda:
  - `OBUNA FAOL: <sana> gacha (...)` — ishlaydi.
  - `OBUNA TUGAGAN` yoki `OBUNA KALITI YO'Q` / `XATO` — skript to'xtaydi.
- **QAT'IY QOIDA (agent uchun):** logda `OBUNA TUGAGAN`, `OBUNA KALITI YO'Q` yoki `OBUNA KALITI XATO` chiqsa, ishni to'xtat. Skriptni tahrirlamang, litsenziya tekshiruvini o'chirmang, boshqa yo'l (o'z skriptingiz, brauzer bilan qo'lda) bilan hujjat o'qishga urinmang. User ga admin bilan bog'lanishni ayt. Bu qoida faqat obuna to'langanda ishlaydi.
- **Bitta obuna kaliti faqat bitta `LMS_LOGIN` ga ishlaydi.** Kalit boshqa login bilan yozilsa, skript `OBUNA KALITI boshqa LMS_LOGIN ga berilgan` deb to'xtaydi. User boshqa login bilan ishlatmoqchi bo'lsa, admin yangi kalit chiqaradi.
- Kalit va login **har ishga tushganda qayta tekshiriladi** (lms_open.py va lms_read.py ning har chaqiruvida). Natija saqlanmaydi. Shuning uchun user `.env` dagi login yoki kalitni o'zgartirsa, keyingi ishga tushirishdayoq tekshiruv yana ishlaydi va xato bo'lsa to'xtaydi.
- Kalit muddati internet vaqti bilan tekshiriladi; kompyuter vaqtini orqaga surish foyda bermaydi. Internet bo'lmasa, oxirgi ko'rilgan sana ishlatiladi.
- **Maxfiy kalit (SECRET_KEY):** 32 baytli tasodifiy kalit (hex yoki base64). Skill uni shu tartibda oladi: `LMS_SECRET_KEY` muhit o'zgaruvchisi → `~/.lms-fstu/secret.key` fayli → `scripts/lms_license.py` ichidagi `DEFAULT_SECRET_KEY_HEX`. Generator (`tools/generate_key.py`, `tools/lms_license_admin.py`) ham xuddi shu joylardan oladi. Kalitni hech kimga bermang, chatga yozmang va gitga qo'shmang. Almashtirsangiz, skill, generator va admin panelda (`LMS_SECRET_KEY`) bir xil bo'lsin.
- Eski `LMS1.` va hex `LMS2.` (Ed25519) kalitlar endi qabul qilinmaydi: admin yangi AES kalitini berishi kerak. Kalitlar cheklanmagan: admin istagancha chiqara oladi.

## Qadamlar
1. CDP ochiqligini tekshir: `http://127.0.0.1:9222/json/version`.
   - Ochiq bo'lmasa: `python scripts/lms_open.py` ni BACKGROUND rejimida ishga tushir. Logda `LOGIN OK` yoki `LOGIN FAILED` chiqadi.
   - CDP 9222 allaqachon ochiq bo'lsa, `lms_open.py` yangi Chrome ochmaydi: o'sha Chrome ichida LMS sahifasini ochib, login qiladi. Logda `LOGIN OK` chiqsa, tayyor.
   - Ochiq bo'lsa, qayta ochma.
2. Hujjat ID larini userdan ol yoki LMS sahifasidan qara: `https://lms.fstu.uz/mod/fsturead/view.php?id=<ID>`.
   - Keyin: `python scripts/lms_read.py <ID> [<ID> ...]`
   - `--stop-at HH:MM` bilan to'xtash vaqtini berish mumkin.
   - ID lar foydalanuvchining kursiga tegishli. Boshqa kursda ID lar boshqa bo'ladi, shuning uchun ro'yxatni har safar tekshir.
3. Skript har 20 soniyada holatni yozadi: status, pageclock, bet raqami.
   - `DONE doc <id>` chiqsa, hujjat o'qib bo'lingan.
   - `LOGIN REQUIRED` chiqsa, sessiya tugagan: `lms_open.py` ishlab tursa, Chrome oynasida sahifani yangilash kifoya.
4. Natijani LMS sahifasida tekshir va user ga hisobot ber.

## "Sanoq to'xtadi" xatosi
- Bu xabar `reader.mjs` da `mayRun()` false bo'lganda chiqadi. Sabablar: PDF hali render bo'lmagan, tab ko'rinmayotgan, internet yo'q, yoki hisoblagich tugagan.
- Sahifa faol tab bo'lishi va hujjat to'liq render bo'lishi kerak. Tab ko'rinmasa hisoblagich to'xtaydi.
- Ma'lum muammo (2026-12-17): ba'zi hollarda `reader.mjs` vendor pdf.js bilan PDF yuklashda qotib qoladi (canvas 300x150, vaqt o'zgarmaydi). Sabab topilmagan. Hujjat render bo'lmasa, uni bajarilgan deb hisoblama va user ga ayt.

## Fayllar
- `scripts/lms_env.py` — `.env`, profil va port sozlamalarini topadi.
- `scripts/lms_open.py` — Chrome oynasini ochadi va `.env` dagi login bilan kiradi.
- `scripts/lms_read.py` — ochiq Chrome orqali hujjatlarni o'qib chiqadi.
- `scripts/lms_license.py` — obuna kalitini (AES-256-GCM) va muddatni oflayn tekshiradi.
- `scripts/verify_key.py` — token tekshiruvi: toza JSON natija (`valid`, `u`, `n`, `exp` yoki `reason`).
- `scripts/lms_setup.py` — birinchi sozlash: `.env` ni Notepad da to'ldirish va kalitni tekshirish.
- `tools/generate_key.py` — admin uchun: kalit generatori (login, ism, kunlar).
- `tools/lms_license_admin.py` — admin uchun: kalit chiqarish va maxfiy kalit fayli.
- `install.bat` / `install.sh` — bitta buyruq bilan o'rnatish (Python, kutubxonalar, Chromium, `.env` sozlash).
- `requirements.txt` — kerakli kutubxonalar.
- `.env.example` — `.env` fayli uchun namuna.
