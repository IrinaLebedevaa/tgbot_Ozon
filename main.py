import telebot
import psycopg2
from telebot import types

bot = telebot.TeleBot('')

# Подключение к PostgreSQL
conn = psycopg2.connect(
    dbname="ozon",
    user="postgres",
    password=r"",
    host="localhost",
    port="5432",
    options="-c client_encoding=UTF8"
)
cursor = conn.cursor()

# Словарь для хранения состояния {chat_id: {"url": str}}
user_data = {}

@bot.message_handler(commands=['start'])
def start(message):
    markup = types.InlineKeyboardMarkup()
    markup.add(types.InlineKeyboardButton('Добавить товар', callback_data='main_menu'))
    markup.add(types.InlineKeyboardButton('Посмотреть мои товары', callback_data='all_menu'))
    markup.add(types.InlineKeyboardButton('Удалить товар', callback_data='delete_item'))
    markup.add(types.InlineKeyboardButton('Удалить все товары', callback_data='delete_all'))
    markup.add(types.InlineKeyboardButton('Пошлый Водолей', callback_data='vodoley'))
    bot.send_message(
        message.chat.id,
        'Привет! Я слежу за ценами на выбранными тобой товаров и сообщаю, когда цена такая же, как ты приказал. Отправь мне ссылку на товар с Озона, а после цену, за которую ты хочешь купить его. Или выбери доступные функции',
        reply_markup=markup

    )


@bot.message_handler(func=lambda msg: True)
def info(message):
    chat_id = message.chat.id
    text = message.text.strip()

    markup = types.InlineKeyboardMarkup()
    markup.add(types.InlineKeyboardButton('Удалить этот товар', callback_data='delete_item'))
    markup.add(types.InlineKeyboardButton('Вернуться на главную', callback_data='starts'))
    markup.add(types.InlineKeyboardButton('Вернуться на главную', callback_data='change_price'))

    if text.lower().startswith("https://ozon.ru/") or text.lower().startswith("https://www.ozon.ru/"):
        user_data[chat_id] = {"url": text}
        bot.send_message(chat_id, "Ссылка сохранена ✅ Теперь введи сумму, за которую хочешь купить товар")

    elif text.isdigit() and chat_id in user_data:
        price = int(text)
        url = user_data[chat_id]["url"]

        cursor.execute(
            "INSERT INTO ozon_requests (chat_id, url, price) VALUES (%s, %s, %s)",
            (chat_id, url, price)
        )
        conn.commit()

        bot.send_message(chat_id, f"Принял! Буду следить за товаром {url} и сообщу, когда цена станет {price} ₽", reply_markup=markup)

        del user_data[chat_id]


@bot.callback_query_handler(func=lambda call: True)
def callback_inline(call):
    chat_id = call.message.chat.id

    if call.data == 'main_menu':
        bot.send_message(chat_id, "Отправь мне ссылку на товар с Озона")
        bot.answer_callback_query(call.id)

    elif call.data == 'vodoley':
        with open("photo_2025-08-03_23-57-13.jpg", "rb") as photo:
            bot.send_photo(
                chat_id,
                photo,
                caption="Купить Водолея со скидкой"
            )
        bot.answer_callback_query(call.id)

    elif call.data == 'change_price':
        #
        bot.answer_callback_query(call.id)

    elif call.data == 'starts':
        start(call.message)
        bot.answer_callback_query(call.id)

    elif call.data == 'delete_item':
        cursor.execute("DELETE FROM ozon_requests WHERE chat_id = %s", (chat_id,))
        conn.commit()

        bot.send_message(chat_id, "Товар удалён из списка ❌")
        start(call.message)
        bot.answer_callback_query(call.id)

    elif call.data == 'all_menu':

        cursor.execute("SELECT url, price FROM ozon_requests WHERE chat_id = %s", (chat_id,))
        rows = cursor.fetchall()

        if rows:
            text = "📋 Твои товары:\n\n"
            for url, price in rows:
                text += f"🔹 {url} — {price} ₽\n"
        else:
            text = "У тебя пока нет сохранённых товаров(("

        bot.send_message(chat_id, text)

        bot.answer_callback_query(call.id)

    elif call.data == 'delete_all':
        bot.send_message(chat_id, "Дропнул все братан")
        cursor.execute("DELETE FROM ozon_requests WHERE chat_id = %s", (chat_id,))
        conn.commit()

        bot.send_message(chat_id, "Все твои товары удалёны из списка ❌")
        start(call.message)
        bot.answer_callback_query(call.id)

"""
@bot.message_handler(func=lambda msg: msg.text == "Старт")
def callback_inline(message):
    bot.send_message(
        message.chat.id,
        "Привет! Отправь мне ссылку на товар с Озона, а после цену, за которую ты хочешь купить его"
    )
"""


bot.polling(none_stop=True)