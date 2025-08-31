import telebot
from telebot import types

# Вставь сюда свой токен
TOKEN = "8338725161:AAFL5arFM-6QZveyBW1Q3cPFpgwMkusueYQ"
bot = telebot.TeleBot(TOKEN)

# Администраторы (замени chat_id на свой)
ADMIN_IDS = [1220019044]  # пример: твой chat_id из Telegram

# ❓ Список вопросов
questions = [
    {"q": "Вставьте недостающие цифры в наш номер телефона +7 (988) *** 80-00?", 
     "options": ["300", "111", "888", "350"], "a": "350"},
    {"q": "Сколько у нас стоит американо?", 
     "options": ["210", "190", "200", "150"], "a": "200"},
    {"q": "Сколько арубзов в зале?", 
     "options": ["1", "2", "3", "12"], "a": "1"},
    {"q": "Муни - это...?", 
     "options": ["Шарики", "Овалики", "Квадратики", "Тетраэдеры"], "a": "Шарики"},
    {"q": "Каких роллов нет в Сгущенка и Васаби?", 
     "options": ["Беконатор", "Сладкие роллы", "Чиликен", "Унаги-Маки"], "a": "Унаги-Маки"},
    {"q": "Какой кофе готовится на сливках?", 
     "options": ["Эспрессо", "Фильтр", "Раф", "Американо"], "a": "Раф"},
    {"q": "На какой улице мы находимся?", 
     "options": ["Парковая 82", "Красных Партизан 12", "Ленина 250", "Парковая 1"], "a": "Парковая 82"},
    {"q": "Есть ли у нас доставка по всей Анапе?", 
     "options": ["Да", "Нет"], "a": "Да"},
    {"q": "Сколько стоит добавить соевый, имбирь и васаби к роллам", 
     "options": ["Это бесплатно", "30р", "60р", "12р"], "a": "Это бесплатно"},
    {"q": "Наш фирменный соус?", 
     "options": ["Терияки", "Сгущенка и Васаби", "Унаги", "Апельсиновый Чили"], "a": "Сгущенка и Васаби"}
]

# Данные игроков
user_data = {}
played_users = set()
stats = {"played": 0, "winners": 0}  # статистика

# Запуск викторины
def start_quiz(chat_id):
    user_data[chat_id] = {"score": 0, "current": 0}
    send_question(chat_id)

# Отправка вопроса
def send_question(chat_id):
    data = user_data[chat_id]
    if data["current"] >= len(questions):
        finish_quiz(chat_id)
        return

    q = questions[data["current"]]
    markup = types.InlineKeyboardMarkup()
    for opt in q["options"]:
        markup.add(types.InlineKeyboardButton(opt, callback_data=opt))

    bot.send_message(chat_id, f"Вопрос {data['current']+1}: {q['q']}", reply_markup=markup)

# Завершение викторины
def finish_quiz(chat_id):
    score = user_data[chat_id]["score"]
    stats["played"] += 1
    played_users.add(chat_id)

    if score >= 8:
        stats["winners"] += 1
        bot.send_message(chat_id, f"🎉 Отлично! {score}/10 правильных! Оставь отзыв на Яндекс. Картах, покажи его бариста и получи напиток на выбор в кофейне ☕️")
        with open("Group 2.jpg", "rb") as photo:
            bot.send_photo(chat_id, photo)
    else:
        bot.send_message(chat_id, f"Ты ответил правильно на {score}/10. Попробуй в другой раз!")

    del user_data[chat_id]

# Команда /start
@bot.message_handler(commands=["start"])
def start(message):
    if message.chat.id in played_users:
        bot.send_message(message.chat.id, "❌ Вы уже участвовали в викторине. Второй раз сыграть нельзя!")
        return

    markup = types.InlineKeyboardMarkup()
    markup.add(types.InlineKeyboardButton("🚀 Поехали!", callback_data="start_quiz"))

    bot.send_message(
        message.chat.id,
        "Привет! Добро пожаловать в Сгущенку и Васаби!"
        "☕️\n\nУсловия игры:\n"
        "Ответьте правильно на 8 или больше вопросов и получите кофейный напиток на выбор!\n\n"
        "Покажите бариста картинку победителя, оставьте отзыв на Яндекс. Картах и кофе у вас в кармане! тоесть в стаканчике...\n"
        "Готовы начать?",
        reply_markup=markup
    )

# Обработка нажатий
@bot.callback_query_handler(func=lambda call: True)
def callback(call):
    chat_id = call.message.chat.id

    if chat_id in played_users and chat_id not in user_data:
        bot.send_message(chat_id, "❌ Вы уже участвовали в викторине.")
        return

    if call.data == "start_quiz":
        bot.send_message(chat_id, "Отлично! Начинаем викторину 🎯")
        start_quiz(chat_id)
        return

    if chat_id not in user_data:
        bot.answer_callback_query(call.id, "Нажмите /start чтобы начать викторину ☕️")
        return

    data = user_data[chat_id]
    current_q = questions[data["current"]]

    if call.data == current_q["a"]:
        data["score"] += 1
        bot.send_message(chat_id, "✅ Верно!")
    else:
        bot.send_message(chat_id, f"❌ Неверно! Правильный ответ: {current_q['a']}")

    data["current"] += 1
    send_question(chat_id)

# Команда /stats
@bot.message_handler(commands=["stats"])
def show_stats(message):
    if message.chat.id not in ADMIN_IDS:
        bot.send_message(message.chat.id, "⛔ У вас нет прав для этой команды.")
        return

    bot.send_message(
        message.chat.id,
        f"📊 Статистика викторины:\n"
        f"Всего сыграло: {stats['played']}\n"
        f"Победителей: {stats['winners']}"
    )

# Команда /reset
@bot.message_handler(commands=["reset"])
def reset(message):
    if message.chat.id not in ADMIN_IDS:
        bot.send_message(message.chat.id, "⛔ У вас нет прав для этой команды.")
        return

    played_users.clear()
    stats["played"] = 0
    stats["winners"] = 0
    bot.send_message(message.chat.id, "✅ Статистика и список сыгравших сброшены!")

print("Бот запущен...")
bot.polling(none_stop=True)







