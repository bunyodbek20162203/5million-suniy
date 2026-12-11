import datetime
import os
import re
import telebot
from telebot import types
from openpyxl import Workbook, load_workbook

BOT_TOKEN = os.getenv("BOT_TOKEN", "BOT_TOKENINGIZNI_SHU_YERGA_QOYING")
# O'zingizning Telegram raqamli ID ingizni yozsangiz, faqat siz /export bilan jadvalni yuklab olasiz (0 bo'lsa hamma yuklay oladi)
ADMIN_ID = int(os.getenv("ADMIN_ID", "0"))
EXCEL_FILE = "sertifikatlar.xlsx"

bot = telebot.TeleBot(BOT_TOKEN)

# 5 ta yo'nalish
DIRECTIONS = [
    "Introduction to Generative AI",
    "Accelerate Your Job Search with AI",
    "Build AI Apps with ChatGPT, DALL·E, and GPT-4",
    "Code Yourself: An Introduction to Programming",
    "Foundations of Project Management",
]

user_sessions = {}


def init_excel():
    if not os.path.exists(EXCEL_FILE):
        wb = Workbook()
        ws = wb.active
        ws.title = "Ўқувчи рўйхати"
        ws.append([
            "№",
            "Sana va vaqt",
            "Telegram ID",
            "O'quvchining FISh",
            "Sinfi",
            "Yo'nalishi",
            "Sertifikat havolasi",
        ])
        wb.save(EXCEL_FILE)


def append_certificate_row(tg_id: int, full_name: str, grade: str, direction: str, cert_link: str) -> int:
    init_excel()
    wb = load_workbook(EXCEL_FILE)
    ws = wb["Ўқувчи рўйхати"]
    row_num = ws.max_row  # 1-qator sarlavha bo'lgani uchun keyingi tartib raqami
    now_str = datetime.datetime.now().strftime("%Y-%m-%d %H:%M")
    ws.append([row_num, now_str, tg_id, full_name, grade, direction, cert_link])
    wb.save(EXCEL_FILE)
    return row_num


def main_menu_keyboard():
    kb = types.InlineKeyboardMarkup(row_width=1)
    kb.add(
        types.InlineKeyboardButton("🌐 Rasmiy saytga o'tish (aileaders.uz)", url="https://aileaders.uz"),
        types.InlineKeyboardButton("📋 5 ta yo'nalish ro'yxati", callback_data="show_dirs"),
        types.InlineKeyboardButton("📎 Sertifikat havolasini topshirish", callback_data="submit_cert"),
    )
    return kb


@bot.message_handler(commands=["start"])
def cmd_start(message):
    user_sessions.pop(message.chat.id, None)
    bot.send_message(
        message.chat.id,
        "Assalomu alaykum! 👋\n\n"
        "Bu bot orqali:\n"
        "1️⃣ **aileaders.uz** rasmiy saytiga o'tib (OneID/email orqali) **5 ta yo'nalish** bo'yicha o'qiysiz;\n"
        "2️⃣ Sertifikat olgach, havolasini shu yerga topshirasiz va ro'yxatga avtomatik kiritilasiz.",
        reply_markup=main_menu_keyboard(),
        parse_mode="Markdown",
    )


@bot.callback_query_handler(func=lambda call: call.data == "show_dirs")
def handle_show_dirs(call):
    bot.answer_callback_query(call.id)
    lines = "\n".join(f"{i}. *{title}*" for i, title in enumerate(DIRECTIONS, 1))
    bot.send_message(
        call.message.chat.id,
        f"🎯 **5 ta yo'nalish ro'yxati:**\n\n{lines}\n\n"
        "Har bir yo'nalishni rasmiy platformada tugatib, sertifikat havolasini topshirishingiz mumkin.",
        reply_markup=main_menu_keyboard(),
        parse_mode="Markdown",
    )


@bot.callback_query_handler(func=lambda call: call.data == "submit_cert")
def handle_submit_start(call):
    bot.answer_callback_query(call.id)
    chat_id = call.message.chat.id
    user_sessions[chat_id] = {"step": "waiting_name"}
    bot.send_message(
        chat_id,
        "1/4. O'quvchining **Familiya, Ism, Sharifini** to'liq kiriting:\n"
        "*(Masalan: Kenjayeva Xusniya Xursand qizi)*",
        parse_mode="Markdown",
    )


@bot.message_handler(func=lambda m: user_sessions.get(m.chat.id, {}).get("step") == "waiting_name")
def handle_name(message):
    chat_id = message.chat.id
    full_name = (message.text or "").strip()
    if len(full_name) < 5:
        bot.send_message(chat_id, "Iltimos, to'liq FISh kiriting.")
        return

    user_sessions[chat_id]["full_name"] = full_name
    user_sessions[chat_id]["step"] = "waiting_grade"
    bot.send_message(
        chat_id,
        "2/4. **Sinfingizni** kiriting (masalan: `7`, `8`, `9`, `10` yoki `11`):",
        parse_mode="Markdown",
    )


@bot.message_handler(func=lambda m: user_sessions.get(m.chat.id, {}).get("step") == "waiting_grade")
def handle_grade(message):
    chat_id = message.chat.id
    grade = (message.text or "").strip()
    if not grade:
        bot.send_message(chat_id, "Iltimos, sinfni kiriting.")
        return

    user_sessions[chat_id]["grade"] = grade
    user_sessions[chat_id]["step"] = "choosing_dir"

    kb = types.InlineKeyboardMarkup(row_width=1)
    for idx, title in enumerate(DIRECTIONS):
        kb.add(types.InlineKeyboardButton(f"{idx + 1}. {title}", callback_data=f"pick_dir:{idx}"))

    bot.send_message(
        chat_id,
        "3/4. Qaysi **yo'nalish** bo'yicha sertifikat oldingiz? Tanlang:",
        reply_markup=kb,
        parse_mode="Markdown",
    )


@bot.callback_query_handler(func=lambda call: call.data.startswith("pick_dir:"))
def handle_pick_dir(call):
    chat_id = call.message.chat.id
    sess = user_sessions.get(chat_id)
    if not sess or sess.get("step") != "choosing_dir":
        return

    bot.answer_callback_query(call.id)
    idx = int(call.data.split(":", 1)[1])
    sess["direction"] = DIRECTIONS[idx]
    sess["step"] = "waiting_link"

    bot.send_message(
        chat_id,
        "4/4. Sertifikat havolasini yuboring:\n"
        "*(Masalan: `https://coursera.org/share/...`)*",
        parse_mode="Markdown",
    )


@bot.message_handler(func=lambda m: user_sessions.get(m.chat.id, {}).get("step") == "waiting_link")
def handle_link(message):
    chat_id = message.chat.id
    sess = user_sessions.get(chat_id)
    link = (message.text or "").strip()

    if not re.match(r"^https?://", link, re.IGNORECASE):
        bot.send_message(
            chat_id,
            "❌ Noto'g'ri havola. Iltimos, `https://` bilan boshlanadigan to'liq sertifikat havolasini yuboring:",
            parse_mode="Markdown",
        )
        return

    row_num = append_certificate_row(
        tg_id=message.from_user.id,
        full_name=sess["full_name"],
        grade=sess["grade"],
        direction=sess["direction"],
        cert_link=link,
    )
    user_sessions.pop(chat_id, None)

    bot.send_message(
        chat_id,
        f"✅ **Sertifikatingiz qabul qilindi va jadvalga saqlandi!**\n\n"
        f"🔢 Tartib raqami: *{row_num}*\n"
        f"👤 FISh: *{sess['full_name']}*\n"
        f"🏫 Sinf: *{sess['grade']}*\n"
        f"🎯 Yo'nalish: *{sess['direction']}*\n"
        f"🔗 Havola: {link}",
        reply_markup=main_menu_keyboard(),
        parse_mode="Markdown",
    )


@bot.message_handler(commands=["export"])
def cmd_export(message):
    chat_id = message.chat.id
    if ADMIN_ID != 0 and message.from_user.id != ADMIN_ID:
        bot.send_message(chat_id, "⛔ Bu buyruq faqat admin uchun.")
        return

    init_excel()
    with open(EXCEL_FILE, "rb") as f:
        bot.send_document(chat_id, f, caption="📊 Barcha topshirilgan sertifikatlar ro'yxati (`sertifikatlar.xlsx`)")


if __name__ == "__main__":
    init_excel()
    print("Bot ishga tushdi...")
    bot.infinity_polling(skip_pending=True)
