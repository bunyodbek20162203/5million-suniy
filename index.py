import datetime
import os
import random
import string
import telebot
from telebot import types
from PIL import Image, ImageDraw, ImageFont

BOT_TOKEN = os.getenv("BOT_TOKEN", "BOT_TOKENINGIZNI_SHU_YERGA_QOYING")
bot = telebot.TeleBot(BOT_TOKEN)

# 5 ta yo'nalish va har biridan test savollari
DIRECTIONS = {
    "prompt": {
        "title": "Prompt Engineering",
        "questions": [
            ("Few-shot prompting nima?", ["Modelga bir nechta namuna berish", "Rasmni o'chirish", "Parolni tiklash"], 0),
            ("Aniq va kontekstli prompt yozish nimani yaxshilaydi?", ["Javob aniqligini", "Internet tezligini", "Ekran hajmini"], 0),
            ("System role (tizim roli) qanday vazifani bajaradi?", ["AI uslubi va qoidalarini belgilaydi", "Faylni arxivlaydi", "Batareyani tejaydi"], 0),
        ],
    },
    "python_ai": {
        "title": "Python & AI Asoslari",
        "questions": [
            ("Python'da sonli massivlar bilan ishlashda qaysi kutubxona keng qo'llaniladi?", ["NumPy", "Paint", "WinRAR"], 0),
            ("Funksiya qaysi kalit so'z bilan e'lon qilinadi?", ["def", "var", "loop"], 0),
            ("JSON formatidagi ma'lumotni o'qish uchun qaysi modul ishlatiladi?", ["json", "math", "turtle"], 0),
        ],
    },
    "neural_nets": {
        "title": "Neyron Tarmoqlar",
        "questions": [
            ("Neyron tarmoqda 'epoch' nimani bildiradi?", ["Butun o'quv ma'lumotidan 1 marta o'tish", "Bitta rasm pikseli", "Xotira kartasi"], 0),
            ("Overfitting (ortiqcha moslashish) qanday holat?", ["Model faqat o'quv ma'lumotini yodlab olishi", "Kompyuterning o'chib qolishi", "Kodda sintaksis xatosi"], 0),
            ("Transformer arxitekturasi asosan nimada juda kuchli?", ["Matn va ketma-ketliklarni tahlil qilishda", "Printer ulashda", "Formatlashda"], 0),
        ],
    },
    "data_science": {
        "title": "Data Science & Tahlil",
        "questions": [
            ("Jadval (DataFrame) ko'rinishidagi ma'lumotlar bilan ishlash kutubxonasi qaysi?", ["pandas", "pygame", "tkinter"], 0),
            ("Tozalanmagan ma'lumotlarda ko'p uchraydigan muammo qaysi?", ["Bo'sh (missing) qiymatlar", "Klaviatura qotishi", "USB uzilishi"], 0),
            ("Grafik va diagrammalar chizish uchun qaysi kutubxona ishlatiladi?", ["Matplotlib", "Zipfile", "Sqlite3"], 0),
        ],
    },
    "ai_ethics": {
        "title": "SI Etikasi va Xavfsizligi",
        "questions": [
            ("AI javoblaridagi 'bias' (og'ish / tarafkashlik) nimani anglatadi?", ["Ma'lumotlardagi nomutanosiblik tufayli bir tomonlama natija", "Monitor yorug'ligi", "Kabel uzunligi"], 0),
            ("Shaxsiy ma'lumotlarni (parol, karta, pasport) AI'ga yuborish mumkinmi?", ["Yo'q, xavfsizlik uchun taqiqlanadi", "Ha, har doim shart", "Faqat dam olish kunlari"], 0),
            ("Hallucination (gallyutsinatsiya) deganda nima tushuniladi?", ["Model ishonch bilan noto'g'ri ma'lumot uydirishi", "Ekran miltillashi", "Fayl hajmining kattaligi"], 0),
        ],
    },
}

# Foydalanuvchi holati: {chat_id: {...}}
user_sessions = {}


def generate_cert_id() -> str:
    rand = "".join(random.choices(string.ascii_uppercase + string.digits, k=8))
    return f"AIL-{rand}"


def get_font(size: int):
    candidates = [
        "arial.ttf",
        "DejaVuSans-Bold.ttf",
        "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
        "C:/Windows/Fonts/arial.ttf",
    ]
    for path in candidates:
        if os.path.exists(path):
            try:
                return ImageFont.truetype(path, size)
            except Exception:
                pass
    return ImageFont.load_default()


def create_certificate_image(full_name: str, direction_title: str, score: int, total: int, cert_id: str, out_path: str):
    w, h = 1200, 800
    img = Image.new("RGB", (w, h), "#0f172a")
    draw = ImageDraw.Draw(img)

    # Ramka
    draw.rectangle([30, 30, w - 30, h - 30], outline="#22c55e", width=6)
    draw.rectangle([48, 48, w - 48, h - 48], outline="#38bdf8", width=2)

    font_top = get_font(26)
    font_title = get_font(54)
    font_name = get_font(46)
    font_dir = get_font(34)
    font_meta = get_font(24)

    def draw_centered(y, text, font, fill):
        bbox = draw.textbbox((0, 0), text, font=font)
        tw = bbox[2] - bbox[0]
        draw.text(((w - tw) // 2, y), text, font=font, fill=fill)

    date_str = datetime.date.today().strftime("%Y-%m-%d")

    draw_centered(110, "5 MILLION SUN'IY INTELLEKT YETAKCHILARI — AMALIY SINOV", font_top, "#94a3b8")
    draw_centered(185, "SERTIFIKAT", font_title, "#22c55e")
    draw_centered(285, "Ushbu sertifikat quyidagi ishtirokchiga beriladi:", font_meta, "#e2e8f0")
    draw_centered(345, full_name, font_name, "#ffffff")
    draw_centered(435, f"Yo'nalish: {direction_title}", font_dir, "#38bdf8")
    draw_centered(510, f"Natija: {score}/{total} to'g'ri javob", font_meta, "#cbd5e1")
    draw_centered(620, f"Sana: {date_str}   |   ID: {cert_id}", font_meta, "#94a3b8")

    img.save(out_path, "PNG")


def send_directions_menu(chat_id: int):
    kb = types.InlineKeyboardMarkup(row_width=1)
    for key, info in DIRECTIONS.items():
        kb.add(types.InlineKeyboardButton(f"🎯 {info['title']}", callback_data=f"dir:{key}"))
    bot.send_message(
        chat_id,
        "Avval OneID orqali tizimga kirish bosqichini eslang, endi esa **5 ta yo'nalish**dan birini tanlang:",
        reply_markup=kb,
        parse_mode="Markdown",
    )


def send_question(chat_id: int):
    sess = user_sessions.get(chat_id)
    if not sess:
        return

    d_info = DIRECTIONS[sess["dir_key"]]
    q_idx = sess["q_idx"]
    q_text, options, _ = d_info["questions"][q_idx]

    kb = types.InlineKeyboardMarkup(row_width=1)
    for idx, opt in enumerate(options):
        kb.add(types.InlineKeyboardButton(opt, callback_data=f"ans:{idx}"))

    bot.send_message(
        chat_id,
        f"📌 *{d_info['title']}* — Savol {q_idx + 1}/{len(d_info['questions'])}\n\n*{q_text}*",
        reply_markup=kb,
        parse_mode="Markdown",
    )


@bot.message_handler(commands=["start"])
def cmd_start(message):
    chat_id = message.chat.id
    user_sessions[chat_id] = {"step": "waiting_name"}
    bot.send_message(
        chat_id,
        "Salom! 👋\n\n"
        "Eslatma: avval **OneID** orqali kirish bosqichini bajarasiz, so'ng shu bot orqali **5 ta yo'nalish** bo'yicha sinovdan o'tib sertifikat olasiz.\n\n"
        "Iltimos, **Ism va Familiyangizni** kiriting (masalan: *Bunyodbek Karimov*):",
        parse_mode="Markdown",
    )


@bot.message_handler(func=lambda m: user_sessions.get(m.chat.id, {}).get("step") == "waiting_name")
def handle_name(message):
    chat_id = message.chat.id
    full_name = (message.text or "").strip()
    if len(full_name) < 3:
        bot.send_message(chat_id, "Iltimos, to'liqroq ism-familiya kiriting.")
        return

    user_sessions[chat_id] = {
        "step": "choosing_dir",
        "full_name": full_name,
    }
    send_directions_menu(chat_id)


@bot.callback_query_handler(func=lambda call: call.data.startswith("dir:"))
def handle_direction(call):
    chat_id = call.message.chat.id
    dir_key = call.data.split(":", 1)[1]
    if dir_key not in DIRECTIONS or chat_id not in user_sessions:
        return

    bot.answer_callback_query(call.id)
    user_sessions[chat_id].update({
        "step": "testing",
        "dir_key": dir_key,
        "q_idx": 0,
        "score": 0,
    })
    send_question(chat_id)


@bot.callback_query_handler(func=lambda call: call.data.startswith("ans:"))
def handle_answer(call):
    chat_id = call.message.chat.id
    sess = user_sessions.get(chat_id)
    if not sess or sess.get("step") != "testing":
        return

    bot.answer_callback_query(call.id)
    chosen = int(call.data.split(":", 1)[1])
    d_info = DIRECTIONS[sess["dir_key"]]
    questions = d_info["questions"]
    _, _, correct_idx = questions[sess["q_idx"]]

    if chosen == correct_idx:
        sess["score"] += 1

    sess["q_idx"] += 1
    if sess["q_idx"] < len(questions):
        send_question(chat_id)
    else:
        score = sess["score"]
        total = len(questions)
        full_name = sess["full_name"]
        dir_title = d_info["title"]

        # Kamida 2/3 (yoki barcha savollarning kamida 66%) to'g'ri bo'lsa sertifikat beriladi
        if score >= (total + 1) // 2:
            cert_id = generate_cert_id()
            os.makedirs("certs", exist_ok=True)
            out_path = os.path.join("certs", f"{cert_id}.png")
            create_certificate_image(full_name, dir_title, score, total, cert_id, out_path)

            with open(out_path, "rb") as f:
                bot.send_photo(
                    chat_id,
                    f,
                    caption=(
                        f"🎉 Tabriklaymiz, *{full_name}*!\n"
                        f"Yo'nalish: *{dir_title}*\n"
                        f"Natija: *{score}/{total}*\n"
                        f"Sertifikat ID: `{cert_id}`"
                    ),
                    parse_mode="Markdown",
                )
        else:
            bot.send_message(
                chat_id,
                f"Natija: *{score}/{total}*. Sertifikat olish uchun kamida *{(total + 1) // 2}* ta to'g'ri javob kerak.\n"
                "Qaytadan urinib ko'rishingiz mumkin!",
                parse_mode="Markdown",
            )

        sess["step"] = "choosing_dir"
        send_directions_menu(chat_id)


if __name__ == "__main__":
    print("Bot ishga tushdi...")
    bot.infinity_polling(skip_pending=True)
