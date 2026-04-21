import os
import yt_dlp
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import (
    ApplicationBuilder,
    CommandHandler,
    MessageHandler,
    filters,
    ContextTypes
)

TOKEN = "8560564631:AAFFJzIn26ASF7VZkIqmzWq461VqYH_7NX8"
CHANNEL = "@K1KKK5"

DOWNLOAD_PATH = "downloads"
os.makedirs(DOWNLOAD_PATH, exist_ok=True)

# 🔘 زر القناة
def channel_button():
    return InlineKeyboardMarkup([
        [InlineKeyboardButton("📢 قناة البوت", url=f"https://t.me/{CHANNEL[1:]}")]
    ])

# /start
async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text("✅ البوت شغال، ارسل رابط تيك توك أو انستغرام")

# تحميل
async def handle(update: Update, context: ContextTypes.DEFAULT_TYPE):
    text = update.message.text

    urls = [u for u in text.split() if "tiktok.com" in u or "instagram.com" in u][:100]

    if not urls:
        await update.message.reply_text("❌ ارسل رابط صحيح")
        return

    for url in urls:
        msg = await update.message.reply_text("⏳ جاري التحميل...")

        try:
            ydl_opts = {
                'outtmpl': f'{DOWNLOAD_PATH}/%(id)s.%(ext)s',
                'format': 'best[ext=mp4]/best',
                'quiet': True,
                'noplaylist': True,
                'retries': 3,
                'concurrent_fragment_downloads': 5
            }

            with yt_dlp.YoutubeDL(ydl_opts) as ydl:
                info = ydl.extract_info(url, download=True)
                file_path = ydl.prepare_filename(info)

            await msg.delete()

            await update.message.reply_video(
                video=open(file_path, 'rb'),
                reply_markup=channel_button(),
                reply_to_message_id=update.message.message_id
            )

            os.remove(file_path)

        except:
            try:
                await msg.delete()
            except:
                pass

            await update.message.reply_text(
                "❌ حدث خطأ في التحميل",
                reply_to_message_id=update.message.message_id
            )

# تشغيل البوت
app = ApplicationBuilder().token(TOKEN).build()

app.add_handler(CommandHandler("start", start))
app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle))

print("🤖 البوت شغال")
app.run_polling()
