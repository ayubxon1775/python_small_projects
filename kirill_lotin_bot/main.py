# from transliterate import to_cyrillic, to_latin
# import telebot


# TOKEN = '8321953758:AAHe2-H263n_FZdUgGHRHFtYbyFxQP5N57M'
# bot = telebot.TeleBot( TOKEN, parse_mode=None) 

# @bot.message_handler(commands=['start'])
# def send_welcome(message):
#     javob = "Assalomu Aleykum, Hush kelibsiz!"
#     javob += "\nMatn kitiring:"
#     bot.reply_to(message,javob)
    
# @bot.message_handler(func=lambda message: True)
# def echo_all(message):
#     msg = message.text
#     javob = lambda msg: to_cyrillic(msg) if msg.isascii() else to_latin(msg) 
#     bot.reply_to(message, javob(msg))

# bot.infinity_polling()


from transliterate import to_cyrillic, to_latin
import telebot
from telebot.types import InlineKeyboardMarkup, InlineKeyboardButton

TOKEN = '8321953758:AAHe2-H263n_FZdUgGHRHFtYbyFxQP5N57M'
bot = telebot.TeleBot(TOKEN)

# vaqtincha xotira
user_texts = {}
counter = 0


# smart apostroflarni oddiy apostrofga aylantirish
def normalize_apostrophe(text):
    return text.replace("’", "'").replace("‘", "'")


# O‘zbekcha LOTIN → KIRILL (to‘liq tuzatilgan)
def uz_latin_to_cyrillic(text):
    text = normalize_apostrophe(text)

    replacements = {
        "o'": "ў",
        "g'": "ғ",
        "ng": "нг",
        "sh": "ш",
        "ch": "ч",
        "ya": "я",
        "yu": "ю",
        "yo": "ё",
        "ye": "е"
    }

    # Katta-kichik harfni saqlash
    for k, v in replacements.items():
        text = text.replace(k, v)
        text = text.replace(k.upper(), v.upper())

    return to_cyrillic(text)


@bot.message_handler(commands=['start'])
def start(message):
    bot.reply_to(
        message,
        "Assalomu alaykum!\n"
        "Lotin ↔ Kirill tarjimon bot.\n\n"
        "Matn yuboring 👇"
    )


@bot.message_handler(func=lambda message: True)
def get_text(message):
    global counter
    counter += 1

    text = message.text
    user_texts[str(counter)] = text

    keyboard = InlineKeyboardMarkup()
    keyboard.add(
        InlineKeyboardButton("🔤 Lotin → Кирилл", callback_data=f"c{counter}"),
        InlineKeyboardButton("🔠 Кирилл → Lotin", callback_data=f"l{counter}")
    )

    bot.send_message(
        message.chat.id,
        "Tarjima yo‘nalishini tanlang:",
        reply_markup=keyboard
    )


@bot.callback_query_handler(func=lambda call: True)
def callback(call):
    action = call.data[0]
    key = call.data[1:]

    text = user_texts.get(key)
    if not text:
        bot.answer_callback_query(call.id, "Matn topilmadi ❌")
        return

    if action == "c":
        result = uz_latin_to_cyrillic(text)
    else:
        result = to_latin(text)

    bot.edit_message_text(
        result,
        chat_id=call.message.chat.id,
        message_id=call.message.message_id
    )

    del user_texts[key]


bot.infinity_polling()
