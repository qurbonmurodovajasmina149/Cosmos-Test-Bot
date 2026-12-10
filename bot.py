import telebot
import json
import os
import re

TOKEN = '9195946330:AAGLsJhTlVjmOpqLba3TNpGs_dL7sH-I0D4'
ADMIN_ID = 5648543527  # O'z Telegram ID raqamingizni yozing

bot = telebot.TeleBot(TOKEN)
DB_FILE = 'barcha_testlar.json'


def load_all_tests():
    if os.path.exists(DB_FILE):
        with open(DB_FILE, 'r', encoding='utf-8') as f:
            return json.load(f)
    return {}


def save_all_tests(tests):
    with open(DB_FILE, 'w', encoding='utf-8') as f:
        json.dump(tests, f, ensure_ascii=False, indent=4)


def parse_answers(text):
    text = text.lower().strip()
    parsed = {}

    pairs = re.findall(r'(\d+)\s*[-.):]?\s*([a-z])', text)
    if pairs:
        for num, ans in pairs:
            parsed[str(int(num))] = ans
        return parsed

    letters = re.findall(r'[a-z]', text)
    if letters:
        for i, ans in enumerate(letters, 1):
            parsed[str(i)] = ans
        return parsed

    return {}


@bot.message_handler(commands=['start'])
def send_welcome(message):
    if message.from_user.id == ADMIN_ID:
        bot.reply_to(
            message,
            "👋 Assalomu alaykum, Admin!\n\n"
            "Test qo'shish uchun:\n`/set test1 abcd`",
            parse_mode="Markdown"
        )
    else:
        bot.reply_to(
            message,
            "👋 Assalomu alaykum!\n\n"
            "Javob yuborish uchun:\n`test1 abcd`",
            parse_mode="Markdown"
        )


@bot.channel_post_handler(func=lambda message: True)
def handle_channel_post(message):
    pass


@bot.message_handler(commands=['set'])
def set_test_answers(message):
    if message.from_user.id != ADMIN_ID:
        bot.reply_to(message, "❌ Bu buyruq faqat admin uchun!")
        return

    parts = message.text.replace('/set', '').strip().split(maxsplit=1)
    if len(parts) < 2:
        bot.reply_to(message, "⚠️ Xato format! Namuna: `/set test1 abcd`", parse_mode="Markdown")
        return

    test_code = parts[0].lower().strip()
    answers = parse_answers(parts[1])

    if not answers:
        bot.reply_to(message, "⚠️ Javoblarni o'qiy olmadim.", parse_mode="Markdown")
        return

    tests = load_all_tests()
    tests[test_code] = answers
    save_all_tests(tests)

    preview = ", ".join([f"{k}-{v.upper()}" for k, v in answers.items()])
    bot.reply_to(message, f"✅ '{test_code}' saqlandi!\nKalitlar: `{preview}`", parse_mode="Markdown")


@bot.message_handler(func=lambda message: message.chat.type == 'private')
def check_user_answers(message):
    text = message.text.strip()
    if text.startswith('/'):
        text = text[1:]

    parts = text.split(maxsplit=1)
    if len(parts) < 2:
        bot.reply_to(message, "⚠️ Xato format! Namuna: `test1 abcd`", parse_mode="Markdown")
        return

    test_code = parts[0].lower().strip()
    user_answers = parse_answers(parts[1])

    tests = load_all_tests()
    if test_code not in tests:
        bot.reply_to(message, f"⚠️ '{test_code}' kodli test topilmadi.", parse_mode="Markdown")
        return

    correct_answers = tests[test_code]
    if not user_answers:
        bot.reply_to(message, "⚠️ Javoblar o'qilmadi.", parse_mode="Markdown")
        return

    correct_count = 0
    wrong_count = 0
    details = []

    for q_num, c_ans in correct_answers.items():
        u_ans = user_answers.get(q_num)
        if u_ans == c_ans:
            correct_count += 1
            details.append(f"✅ {q_num}-savol: {u_ans.upper()}")
        else:
            wrong_count += 1
            given = u_ans.upper() if u_ans else "Belgilanmagan"
            details.append(f"❌ {q_num}-savol: {given}")

    total = len(correct_answers)
    percent = round((correct_count / total) * 100, 1)

    report = (
            f"📊 **Test natijasi ({test_code}):**\n\n"
            f"✅ To'g'ri: **{correct_count} ta**\n"
            f"❌ Xato: **{wrong_count} ta**\n"
            f"📈 Natija: **{percent}%**\n\n"
            f"📝 **Tahlil:**\n" + "\n".join(details)
    )

    bot.reply_to(message, report, parse_mode="Markdown")


print("Bot muvaffaqiyatli ishga tushdi va ishlamoqda...")
bot.infinity_polling()