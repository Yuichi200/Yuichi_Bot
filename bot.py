import telebot
from telebot.types import InlineKeyboardMarkup, InlineKeyboardButton
import logging
import re
import os
import subprocess

TOKEN = "8921071373:AAG8naZ6N3iadek0880cLIL0lQnY9kjoNYs"
bot = telebot.TeleBot(TOKEN)
logging.basicConfig(level=logging.INFO)

# Homiy kanal username yoki ID si (Masalan: "@kanal_nomi")
CHANNEL_USERNAME = "@sizin_kanal" 

# Foydalanuvchi tillarini saqlash uchun oddiy lug'at
user_languages = {}

# Matnlar lug'ati (O'zbek, Rus, Ingliz, Xitoy)
LANGUAGES = {
    'uz': {
        'welcome': "👋 Salom, {name}!\n\n🔥 **Yuichi Video Download** Tizimi Butunlay Yangilandi!\n📸 Link tashlang:",
        'sub_required': "⚠️ Botdan foydalanish uchun quyidagi kanalimizga obuna bo'ling:",
        'sub_button': "📢 Kanalga Obuna Bo'lish",
        'check_sub': "✅ Obunani tekshirish",
        'not_subscribed': "❌ Kechirasiz, avval kanalimizga obuna bo'lishingiz kerak!",
        'downloading': "⚡️ Yuichi ichki tizimi yuklashni boshladi... Biroz kuting...",
        'success': "🚀 Yuichi Ichki Tizimi Orqali Muvaffaqiyatli Yuklandi!\n\n🤖 @Yuichi_Video_Bot",
        'error': "❌ Xatolik yuz berdi yoki video topilmadi!"
    },
    'ru': {
        'welcome': "👋 Привет, {name}!\n\n🔥 **Yuichi Video Download** система полностью обновлена!\n📸 Отправьте ссылку:",
        'sub_required': "⚠️ Чтобы использовать бота, подпишитесь на наш канал:",
        'sub_button': "📢 Подписаться на канал",
        'check_sub': "✅ Проверить подписку",
        'not_subscribed': "❌ Извините, сначала вы должны подписаться на канал!",
        'downloading': "⚡️ Система Yuichi начала загрузку... Подождите...",
        'success': "🚀 Успешно загружено через систему Yuichi!\n\n🤖 @Yuichi_Video_Bot",
        'error': "❌ Произошла ошибка или видео не найдено!"
    },
    'en': {
        'welcome': "👋 Hello, {name}!\n\n🔥 **Yuichi Video Download** System Completely Updated!\n📸 Send a link:",
        'sub_required': "⚠️ To use the bot, please subscribe to our channel:",
        'sub_button': "📢 Subscribe to Channel",
        'check_sub': "✅ Check Subscription",
        'not_subscribed': "❌ Sorry, you must subscribe to the channel first!",
        'downloading': "⚡️ Yuichi system started downloading... Please wait...",
        'success': "🚀 Successfully downloaded via Yuichi System!\n\n🤖 @Yuichi_Video_Bot",
        'error': "❌ An error occurred or video not found!"
    },
    'zh': {
        'welcome': "👋 你好，{name}！\n\n🔥 **Yuichi Video Download** 系统已全面更新！\n📸 请发送链接：",
        'sub_required': "⚠️ 要使用机器人，请订阅我们的频道：",
        'sub_button': "📢 订阅频道",
        'check_sub': "✅ 检查订阅",
        'not_subscribed': "❌ 抱歉，您必须先订阅频道！",
        'downloading': "⚡️ Yuichi系统开始下载... 请稍候...",
        'success': "🚀 通过 Yuichi 系统成功下载！\n\n🤖 @Yuichi_Video_Bot",
        'error': "❌ 发生错误或未找到视频！"
    }
}

def get_text(user_id, key, **kwargs):
    lang = user_languages.get(user_id, 'uz')
    text = LANGUAGES.get(lang, LANGUAGES['uz']).get(key, '')
    return text.format(**kwargs)

# Obunani tekshirish funksiyasi
def check_subscription(user_id):
    try:
        member = bot.get_chat_member(CHANNEL_USERNAME, user_id)
        if member.status in ['member', 'creator', 'administrator']:
            return True
    except Exception:
        pass
    return False

@bot.message_handler(commands=['start'])
def cmd_start(message):
    markup = InlineKeyboardMarkup(row_width=2)
    markup.add(
        InlineKeyboardButton("🇺🇿 O'zbekcha", callback_data='lang_uz'),
        InlineKeyboardButton("🇷🇺 Русский", callback_data='lang_ru'),
        InlineKeyboardButton("🇬🇧 English", callback_data='lang_en'),
        InlineKeyboardButton("🇨🇳 中文", callback_data='lang_zh')
    )
    bot.send_message(
        message.chat.id,
        "🌍 Tilni tanlang / Выберите язык / Choose language / 选择语言:",
        reply_markup=markup
    )

@bot.callback_query_handler(func=lambda call: call.data.startswith('lang_'))
def set_language(call):
    lang = call.data.split('_')[1]
    user_languages[call.from_user.id] = lang
    
    bot.answer_callback_query(call.id, "Til saqlandi! / Language saved!")
    
    welcome_text = get_text(call.from_user.id, 'welcome', name=call.from_user.first_name)
    bot.edit_message_text(welcome_text, call.message.chat.id, call.message.message_id)

def extract_url(text):
    urls = re.findall(r'(https?://[^\s]+)', text)
    return urls[0] if urls else None

@bot.message_handler(func=lambda msg: "instagram.com" in msg.text or "tiktok.com" in msg.text or "http" in msg.text)
def handle_links(message):
    user_id = message.from_user.id
    
    # 1. Obunani tekshirish
    if not check_subscription(user_id):
        markup = InlineKeyboardMarkup()
        markup.add(InlineKeyboardButton(get_text(user_id, 'sub_button'), url=f"https://t.me/{CHANNEL_USERNAME.replace('@','')}"))
        markup.add(InlineKeyboardButton(get_text(user_id, 'check_sub'), callback_data='check_sub'))
        
        bot.reply_to(message, get_text(user_id, 'sub_required'), reply_markup=markup)
        return

    link = extract_url(message.text)
    if not link:
        bot.reply_to(message, "❌ Link topilmadi!")
        return

    status_msg = bot.reply_to(message, get_text(user_id, 'downloading'))
    output_filename = "downloaded_video.mp4"

    try:
        if os.path.exists(output_filename):
            os.remove(output_filename)

        command = ["yt-dlp", "-o", output_filename, "--max-filesize", "50m", link]
        subprocess.run(command, check=True)

        if os.path.exists(output_filename) and os.path.getsize(output_filename) > 0:
            with open(output_filename, 'rb') as video_file:
                bot.send_video(message.chat.id, video=video_file, caption=get_text(user_id, 'success'))
            bot.delete_message(message.chat.id, status_msg.message_id)
            os.remove(output_filename)
        else:
            bot.edit_message_text(get_text(user_id, 'error'), message.chat.id, status_msg.message_id)

    except Exception as e:
        logging.error(f"Xato: {e}")
        bot.edit_message_text(get_text(user_id, 'error'), message.chat.id, status_msg.message_id)

@bot.callback_query_handler(func=lambda call: call.data == 'check_sub')
def verify_sub(call):
    user_id = call.from_user.id
    if check_subscription(user_id):
        bot.answer_callback_query(call.id, "✅ Obuna tasdiqlandi! Endi link yuborishingiz mumkin.")
        bot.send_message(call.id, get_text(user_id, 'welcome', name=call.from_user.first_name))
    else:
        bot.answer_callback_query(call.id, "❌ Siz hali kanalga obuna bo'lmadingiz!", show_alert=True)

print("🚀 Yuichi Bot ko'p tilli va obuna tizimi bilan ishga tushdi...")
bot.infinity_polling()
