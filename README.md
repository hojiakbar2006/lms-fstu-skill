# lms-fstu-skill

LMS-FSTU (lms.fstu.uz) uchun agent skill: Chrome oynasini ochish, `.env` dagi login va parol bilan kirish, `fsturead` hujjatlarini o'qib chiqish.

Skill ochiq [Agent Skills](https://agentskills.io/home) standartida: `SKILL.md` fayli va yonida skriptlar. Shuning uchun uni Claude Code, Codex, Antigravity va Freebuff kabi agentlarda ishlatish mumkin.

## O'rnatish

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

3. `.env` faylini yarating:

   - Windows: `%USERPROFILE%\.lms-fstu\.env`
   - Linux/macOS: `~/.lms-fstu/.env`

   Ichiga yozing:

   ```
   LMS_LOGIN=sizning_loginingiz
   LMS_PAROL=sizning_parolingiz
   ```

   Boshqa joyni xohlasangiz, `LMS_ENV_FILE` muhit o'zgaruvchisini qo'ying.

## Ishlatish

```bash
# 1. Chrome + login (background)
python scripts/lms_open.py

# 2. Hujjatlarni o'qish (ID larni LMS sahifasidan oling)
python scripts/lms_read.py 16171 20432 18755
```

- `lms_open.py` logida `LOGIN OK` chiqsa, login muvaffaqiyatli.
- `lms_read.py` logida `DONE doc <id>` chiqsa, hujjat tugagan.
- CDP portini o'zgartirish: `LMS_CDP_PORT` yoki `--port`.
- Chrome profili joyi: `LMS_PROFILE_DIR`, standart `~/.lms-fstu/.chrome-profile`.

## "Sanoq to'xtadi" xatosi haqida

Xabar reader ichida sahifa hali tayyor bo'lmaganda (PDF render bo'lmagan, tab ko'rinmayotgan, internet yo'q yoki hisoblagich tugagan) chiqadi. Hujjat render bo'lmasa, u bajarilgan hisoblanmaydi.

## Eslatma

- Login va parol faqat sizning kompyuteringizdagi `.env` faylida saqlanadi. Skill ichida parol yo'q, `.env` gitga tushmaydi.
- Hujjat ID lari har bir kursda boshqacha. Ularni LMS sahifasidan oling.
- Skriptlar hozircha haqiqiy login bilan sinovdan o'tkazilmagan.
