import telebot
import psycopg2
from telebot import types

bot = telebot.TeleBot('8157506206:AAHcE_GdEtqrKffVe_9KDxst9WGXGGV_Ar4')


# Подключение к PostgreSQL
conn = psycopg2.connect(
    dbname="ozon",
    user="postgres",
    password=r"1256Music", #password,
    host="localhost",
    port="5432",
    options="-c client_encoding=UTF8"
)
cursor = conn.cursor()

# Словарь для хранения состояния {chat_id: {"url": str}}
user_data = {}

conn.commit()


@bot.message_handler(commands=['start'])
def start(message):
    bot.send_message(message.chat.id, 'Привет! Отправь мне ссылку на товар с Озона, а после цену, за которую ты хочешь купить его. Я сообщу тебе, когда товар будет столько стоить)')

@bot.message_handler(commands=['help'])
def help(message):
    bot.send_message(message.chat.id, '<b>Help</b>', parse_mode='html')

"""
@bot.message_handler()
def info(message):
    if 'https://ozon.ru/' in message.text.lower():
        bot.send_message(message.chat.id, 'Введи сумму')
        #
    else:
        bot.send_message(message.chat.id, 'Это не ссылка((')
"""

@bot.message_handler(func=lambda msg: True)
def info(message):
    chat_id = message.chat.id
    text = message.text.strip()
    markup = types.InlineKeyboardMarkup()
    #markup_delete = types.InlineKeyboardMarkup()
    markup.add(types.InlineKeyboardButton('Удалить этот товар', callback_data='delete_item'))
    markup.add(types.InlineKeyboardButton('Вернуться на главную', callback_data='start'))

    # Если сообщение похоже на ссылку Ozon
    if text.lower().startswith("https://ozon.ru/"):
        user_data[chat_id] = {"url": text}
        bot.send_message(chat_id, "Ссылка сохранена ✅ Теперь введи сумму, за которую хочешь купить товар", reply_markup=markup)


    # Если это число и мы уже ждём цену
    elif text.isdigit() and chat_id in user_data:
        price = int(text)
        url = user_data[chat_id]["url"]

        # Сохраняем в БД
        cursor.execute(
            "INSERT INTO ozon_requests (chat_id, url, price) VALUES (%s, %s, %s)",
            (chat_id, url, price)
        )
        conn.commit()

        bot.send_message(chat_id, f"Принял! Буду следить за товаром {url} и сообщу, когда цена станет {price} ₽", reply_markup=markup)

        # очищаем состояние
        del user_data[chat_id]

    else:
        bot.send_message(chat_id, "Это не ссылка((", reply_markup=markup)


@bot.callback_query_handler(func=lambda call: True)
def callback_inline(call):
    chat_id = call.message.chat.id

    if call.data == 'start':
        start(call.message)  # вызываем функцию /start
        bot.answer_callback_query(call.id)

    elif call.data == 'delete_item':
        # Удаляем все записи пользователя (или можно по URL, если нужно)
        cursor.execute("DELETE FROM ozon_requests WHERE chat_id = %s", (chat_id,))
        conn.commit()

        bot.send_message(chat_id, "Товар удалён из списка ❌")
        start(call.message)
        bot.answer_callback_query(call.id)



bot.polling(none_stop=True)