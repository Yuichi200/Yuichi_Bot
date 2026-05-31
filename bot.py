import telebot
import logging
import re
import os
import subprocess

TOKEN = "8921071373:AAG8naZ6N3iadek0880cLIL0lQnY9kjoNYs"
bot = telebot.TeleBot(TOKEN)
logging.basicConfig(level=logging.INFO)

def extract_url(text):
    urls = re.findall(r'(https?://[^\s]+)', text)
    return urls[0] if urls else None

@bot.message_handler(commands=['start'])
def cmd_start(message):
    bot.reply_to(
        message,
        f"👋 Salom, {message.from_user.first_name}!\n\n"
        f"🔥 **Yuichi Video Download** Tizimi Butunlay Yangilandi!\n"
        f"📸 Endi hech qanday xatoliksiz, to'g'ridan-to'g'ri Termux orqali daxshatli tez yuklaymiz! Link tashlang:"
    )

@bot.message_handler(func=lambda msg: "instagram.com" in msg.text or "tiktok.com" in msg.text)
def handle_links(message):
    link = extract_url(message.text)
    if not link:
        bot.reply_to(message, "❌ Link topilmadi!")
        return

    status_msg = bot.reply_to(message, "⚡️ Yuichi ichki tizimi yuklashni boshladi... Biroz kuting...")
    output_filename = "downloaded_video.mp4"

    try:
        # Agar eski fayl qolib ketgan bo'lsa o'chiramiz
        if os.path.exists(output_filename):
            os.remove(output_filename)

        # yt-dlp yordamida videoni to'g'ridan-to'g'ri Termux xotirasiga yuklab olamiz
        command = [
            "yt-dlp",
            "-o", output_filename,
            "--max-filesize", "50m",  # Telegram uchun limit
            link
        ]
        
        # Jarayonni ishga tushiramiz
        subprocess.run(command, check=True)

        if os.path.exists(output_filename) and os.path.getsize(output_filename) > 0:
            with open(output_filename, 'rb') as video_file:
                bot.send_video(
                    message.chat.id, 
                    video=video_file, 
                    caption="🚀 Yuichi Ichki Tizimi Orqali Muvaffaqiyatli Yuklandi!\n\n🤖 @Yuichi_Video_Bot"
                )
            bot.delete_message(message.chat.id, status_msg.message_id)
            os.remove(output_filename) # Joy egallamasligi uchun o'chiramiz
        else:
            bot.edit_message_text("⚠️ Video yuklandi, lekin fayl topilmadi yoki bo'sh!", message.chat.id, status_msg.message_id)

    except Exception as e:
        logging.error(f"Xato: {e}")
        bot.edit_message_text(f"❌ Kechirasiz, ushbu video xavfsizlik tizimi tomonidan to'sildi!", message.chat.id, status_msg.message_id)

print("🚀 Yuichi Bot IT-DLP rejimida daxshatli kuch bilan yoqildi...")
bot.infinity_polling()
