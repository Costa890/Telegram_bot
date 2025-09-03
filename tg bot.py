from random import random
from tkinter.constants import INSERT

from telebot import types
import telebot
import confing
import sqlite3
import wikipedia
import random



bot = telebot.TeleBot(confing.token)
admin = []
chatid = []
text = ""
link = ""
clients = []

conn = sqlite3.connect("users1.db", check_same_thread=False)
cur = conn.cursor()

cur.execute("CREATE TABLE IF NOT EXISTS users1(id INT);")
conn.commit()


wikipedia.set_lang("ru")
wiki = False
num = ""
def getwiki(word):
    try:
        w = wikipedia.page(word)
        print(w.url)
        wikitext = w.summary

        return wikitext + w.url

    except Exception as e:
        return "Не найдено такое слово"





@bot.message_handler(commands= ["start"])
def start(message):
    if message.chat.id in admin:
        murkup_admin = types.ReplyKeyboardMarkup(resize_keyboard=True)
        btn_text = types.KeyboardButton("Редактировать текст")
        btn_link = types.KeyboardButton("Редактировать ссылку")
        btn_send = types.KeyboardButton("Отправить рассылку")
        btn_wiki = types.KeyboardButton("Википедия")
        btn_game = types.KeyboardButton("Угадайка")
        murkup_admin.add(btn_text,btn_link,btn_send,btn_wiki,btn_game)

        bot.send_message(message.chat.id, "Добро пожаловать админ\nДобваить текст - /edit_text\nДобавить ссылку - /edit_link",reply_markup=murkup_admin)

    else:
        users_id = message.from_user.id
        info = cur.execute("SELECT * FROM users1 WHERE id = ?",(users_id,)).fetchone()
        if not info:
            cur.execute("INSERT INTO users1 (id) VALUES (?)", (users_id,))
            conn.commit()
            bot.send_message(message.chat.id, "Вас добавили в рассылку")

@bot.message_handler(commands= ["start"])
def text(message):
    if message.chat.id in admin:
        m = bot.send_message(message.chat.id, "Введите текст сообщения")
        bot.register_next_step_handler(m, add_text)


@bot.message_handler(commands= ["send"])
def send_message(message):
    global text
    global link
    if message.from_user.id in admin:
        if text and link:
            murkup = types.InlineKeyboardMarkup()
            button = types.InlineKeyboardButton(text="Перейти", url=link)
            murkup.add(button)
            cur.execute("SELECT id FROM users1")
            massive = cur.fetchall()

            for i in massive:
                id = i[0]
                try:
                    bot.send_message(id , text, reply_markup=murkup)
                except:
                    pass

        else:
            bot.send_message(message.chat.id,f"Нет текста или линка")

    else:
        bot.send_message(message.chat.id,f"Нет прав")








def sending(clients):
    try:
        markup = types.InlineKeyboardMarkup()
        button = types.InlineKeyboardButton(text="Ссылка на ресурс", url=link)
        markup.add(button)
        bot.send_message(clients, text, reply_markup=markup)



    except:
        pass




def add_text(message):
    global text
    text = message.text
    bot.send_message(message.chat.id, "Сохранненый текст:")
    bot.send_message(message.chat.id, text)

@bot.message_handler(commands= ["edit_link"])
def link(message):
    if message.chat.id in admin:
        m = bot.send_message(message.chat.id, "Добавте ссылку на чат")
        bot.register_next_step_handler(m , add_link)

def add_link(message):
    global link
    if "https://" in message.text:
        link = message.text
        bot.send_message(message.chat.id,"Сохранненая ссылка")
        bot.send_message(message.chat.id,link)
    elif "http://" in message.text:
        link = message.text
        bot.send_message(message.chat.id, "Сохранненая ссылка")
        bot.send_message(message.chat.id, link)
    else:
        bot.send_message(message.chat.id, "Не ссылка , нужен http(s)://")

@bot.message_handler()
def command(message):
    global wiki

    if wiki:
        bot.send_message(message.chat.id, getwiki(message.text))

    if message.text == "Википедия":
        bot.send_message(message.chat.id,"Напишите интересующее вас слово")
        wiki = True
    else:
        wiki = False









    if message.text == "Редактировать текст":
        if message.from_user.id in admin:
            m = bot.send_message(message.chat.id, "Введите текст рассылки")
            bot.register_next_step_handler(m, add_text)
        else:
            bot.send_message(message.chat.id, "У тебя нет прав")

    if message.text == "Редактировать ссылку":
        if message.from_user.id in admin:
            m = bot.send_message(message.chat.id, "Добавте ссылку на сайт")
            bot.register_next_step_handler(m, add_link)
        else:
            bot.send_message(message.chat.id, "У тебя нет прав")

    if message.text == "Отправить рассылку":
        global text
        global link
        if message.from_user.id in admin:
            if text and link:
                murkup = types.InlineKeyboardMarkup()
                button = types.InlineKeyboardButton(text="Перейти", url=link)
                murkup.add(button)
                cur.execute("SELECT id FROM users1")
                massive = cur.fetchall()

                for i in massive:
                    id = i[0]
                    try:
                        bot.send_message(id, text, reply_markup=murkup)
                    except:
                        pass

            else:
                bot.send_message(message.chat.id, f"Нет текста или линка")

        else:
            bot.send_message(message.chat.id, f"Нет прав")

    global num
    if message.text == "Угадайка":
        murkup = types.ReplyKeyboardMarkup(resize_keyboard=True)
        n5= types.KeyboardButton("5")
        n4= types.KeyboardButton("4")
        n3 = types.KeyboardButton("3")
        n2 = types.KeyboardButton("2")
        n1 = types.KeyboardButton("1")
        back = types.KeyboardButton("Вернуться")
        num = str(random.randint(1,5))
        print(num)
        murkup.add(n1,n2,n3,n4,n5,back)
        bot.send_message(message.chat.id, "Угадай число от 1 до 5",reply_markup=murkup)

    if num == int(message.text):
        bot.send_message(message.chat.id, "Молодец, ты угадал")
    else:
        bot.send_message(message.chat.id, "Не угадал")

    if message.text == "Вернуться":
        if message.chat.id in admin:
            murkup_admin = types.ReplyKeyboardMarkup(resize_keyboard=True)
            btn_text = types.KeyboardButton("Редактировать текст")
            btn_link = types.KeyboardButton("Редактировать ссылку")
            btn_send = types.KeyboardButton("Отправить рассылку")
            btn_wiki = types.KeyboardButton("Википедия")
            btn_game = types.KeyboardButton("Угадайка")
            murkup_admin.add(btn_text, btn_link, btn_send, btn_wiki, btn_game)




bot.infinity_polling()