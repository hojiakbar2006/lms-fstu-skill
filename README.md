# lms-fstu-skill

LMS-FSTU (lms.fstu.uz) uchun agent skill: Chrome oynasini ochish, `.env` dagi login va parol bilan kirish, `fsturead` hujjatlarini o'qib chiqish.

Skill ochiq [Agent Skills](https://agentskills.io/home) standartida: `SKILL.md` fayli va yonida skriptlar. Shuning uchun uni Claude Code, Codex, Antigravity va Freebuff kabi agentlarda ishlatish mumkin.

## O'rnatish (bitta buyruq bilan)

1. Reponi klonlang (pastda).
2. Skill papkasida o'rnatishni ishga tushiring:
   - **Windows:** `install.bat` ni ikki marta bosing (yoki terminalda `install.bat`).
   - **Linux/macOS:** `bash install.sh`.

   Skript Python yo'q bo'lsa o'rnatadi, kutubxonalarni o'rnatadi, Chrome bo'lmasa Chromium o'rnatadi va Notepad ochib login/parol/kalitni so'raydi. Oxirida `TAYYOR` chiqsa, hammasi tayyor.

3. Ishga tushirish:

   ```bash
   python scripts/lms_open.py
   python scripts/lms_read.py 16171 20432
   ```

### Qo'lda o'rnatish (agar skript ishlamasa)

1. Reponi agentning skill papkasiga klonlang yoki nusxalab `lms-fstu` deb nomlang:

   - **Claude Code**: `~/.claude/skills/lms-fstu/`
   - **Codex**: `~/.agents/skills/lms-fstu/`
   - **Antigravity**: `~/.agents/skills/lms-fstu/` (yoki `~/.gemini/config/skills/lms-fstu/`)
   - **Freebuff**: skill fayllarini ishchi papkaga nusxalang

   ```bash
   git clone https://github.com/hojiakbar2006/lms-fstu-skill.git ~/.claude/skills/lms-fstu
   ```

2. Kerakli kutubxonalarni o'rnating:

   ```bash
   pip install -r ~/.claude/skills/lms-fstu/requirements.txt
   ```

   Chrome o'rnatilmagan bo'lsa: `python -m playwright install chromium`

3. Birinchi sozlash: admin bergan obuna kaliti bilan:

   ```bash
   python scripts/lms_setup.py
   ```

   Notepad ochiladi. `LMS_LOGIN`, `LMS_PAROL` va `LMS_LICENSE_KEY` ni yozib, saqlab yoping. Skript kalitni tekshiradi va `OBUNA FAOL` desa, tayyor. `.env` fayli `C:\Users\<siz>\.lms-fstu\.env` (Linux/macOS: `~/.lms-fstu/.env`) da turadi.

   Boshqa joyni xohlasangiz, `LMS_ENV_FILE` muhit o'zgaruvchisini qo'ying.

## Obuna (litsenziya kaliti)

Skill obuna bilan ishlaydi. Kalitni admin chiqaradi (1 oy — 50 000 so'm).

1. Admin sizga `LMS2.` bilan boshlanadigan kalit yuboradi (foydalanish videosi va repo manzili bilan).
2. `python scripts/lms_setup.py` ni ishga tushirib, kalitni Notepad orqali kiritasiz.
3. Skill ishga tushganda kalitni tekshiradi:
   - `OBUNA FAOL: 2027-01-16 gacha (30 kun qoldi)` — ishlaydi.
   - `OBUNA TUGAGAN` yoki `OBUNA KALITI XATO` — ishlamaydi, admin bilan bog'lanasiz.

Kalit `LMS_LOGIN` ga bog'langan va muddati bor. **Bitta kalit faqat bitta login uchun** — boshqa login yozilsa, skript ishlamaydi. Kalit va login har ishga tushganda qayta tekshiriladi. Muddat internet vaqti bilan tekshiriladi; kompyuter vaqtini orqaga surish foyda bermaydi. Internet bo'lmasa, oxirgi ko'rilgan sana ishlatiladi.

Skill logda `OBUNA TUGAGAN` yoki `OBUNA KALITI XATO` chiqsa, agent ishni to'xtatadi va sizga admin bilan bog'lanishni aytadi. Skriptni tahrirlamang — bu qoida SKILL.md da yozilgan.

### Admin uchun

```bash
# 1. Kalit juftligini yaratish (bir marta). Maxfiy kalit ~/.lms-fstu/license_private.pem da turadi.
python tools/lms_license_admin.py init

# 2. Obunachi uchun kalit chiqarish (30 kun)
python tools/lms_license_admin.py issue --login aziz_123 --days 30 --name "Aziz"
```

- `--login` — obunachining `LMS_LOGIN` qiymati (katta-kichik harf farqi yo'q).
- Kalitlar soni cheklanmagan: har to'lovda `issue` ni yana ishlatasiz. Eski kalitlar yangi kalit chiqarilganda ham ishlayveradi.
- Har kalitda tasodifiy `id` bor, shuning uchun bir kunda chiqarilgan kalitlar ham bir xil bo'lmaydi.
- Yangi kalitlar `LMS2.` bilan boshlanadi va hex ko'rinishida chiqadi (oddiy AI o'qib tushuna olmaydi). Skill eski `LMS1.` kalitlarni ham qabul qiladi.
- Eski skill versiyasi faqat `LMS1.` ni o'qiydi. Shu versiya kerak bo'lsa: `--legacy` qo'shing.
- `license_private.pem` faylini hech kimga bermang va gitga qo'shmang.

## Ishlatish

```bash
# 1. Chrome + login (background)
python scripts/lms_open.py

# 2. Hujjatlarni o'qish (ID larni LMS sahifasidan oling)
python scripts/lms_read.py 16171 20432 18755
```

- `lms_open.py` logida `LOGIN OK` chiqsa, login muvaffaqiyatli. Login va parol harfma-harf (sekin) yoziladi, shuning uchun login 5–15 soniya oladi.
- `lms_read.py` logida `DONE doc <id>` chiqsa, hujjat tugagan.
- CDP portini o'zgartirish: `LMS_CDP_PORT` yoki `--port`.
- Chrome profili joyi: `LMS_PROFILE_DIR`, standart `~/.lms-fstu/.chrome-profile`.

## "Sanoq to'xtadi" xatosi haqida

Xabar reader ichida sahifa hali tayyor bo'lmaganda (PDF render bo'lmagan, tab ko'rinmayotgan, internet yo'q yoki hisoblagich tugagan) chiqadi. Hujjat render bo'lmasa, u bajarilgan hisoblanmaydi.

## Eslatma

- Login va parol faqat sizning kompyuteringizdagi `.env` faylida saqlanadi. Skill ichida parol yo'q, `.env` gitga tushmaydi.
- Hujjat ID lari har bir kursda boshqacha. Ularni LMS sahifasidan oling.
- Skriptlar hozircha haqiqiy login bilan sinovdan o'tkazilmagan.
