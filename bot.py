import os
import yt_dlp
import asyncio
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import (
    ApplicationBuilder,
    MessageHandler,
    CommandHandler,
    filters,
    ContextTypes
)

TOKEN = "8560564631:AAFFJzIn26ASF7VZkIqmzWq461VqYH_7NX8"
CHANNEL = "@K1KKK5"

users = set()
queue = asyncio.Queue()

# زر القناة
def button():
    return InlineKeyboardMarkup([
        [InlineKeyboardButton("📢 قناة البوت", url=f"https://t.me/{CHANNEL[1:]}")]
    ])

# تحقق اشتراك
async def check_sub(update, context):
    user_id = update.effective_user.id
    member = await context.bot.get_chat_member(CHANNEL, user_id)
    return member.status not in ["left", "kicked"]

# start
async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    users.add(update.effective_user.id)

    if not await check_sub(update, context):
        await update.message.reply_text("❌ اشترك بالقناة أولاً", reply_markup=button())
        return

    await update.message.reply_text("✅ ارسل رابط")

# تحميل فعلي
async def download_video(url, update, context):
    msg = await update.message.reply_text("⏳ جاري التحميل...")

    for attempt in range(2):  # retry
        try:
            ydl_opts = {
                'format': 'best[ext=mp4]/best',
                'outtmpl': 'video.%(ext)s',
                'quiet': True
            }

            with yt_dlp.YoutubeDL(ydl_opts) as ydl:
                ydl.download([url])

            await msg.delete()

            await update.message.reply_video(
                video=open("video.mp4", "rb"),
                reply_markup=button(),
                reply_to_message_id=update.message.message_id
            )

            os.remove("video.mp4")
            return

        except:
            if attempt == 1:
                await msg.delete()
                await update.message.reply_text("❌ فشل التحميل", reply_to_message_id=update.message.message_id)

# worker
async def worker(app):
    while True:
        url, update, context = await queue.get()
        await download_video(url, update, context)
        queue.task_done()

# استقبال
async def handle(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not await check_sub(update, context):
        await update.message.reply_text("❌ اشترك بالقناة", reply_markup=button())
        return

    urls = [u for u in update.message.text.split() if "tiktok.com" in u or "instagram.com" in u][:100]

    for url in urls:
        await queue.put((url, update, context))

    await update.message.reply_text(f"📥 تم إضافة {len(urls)} إلى الطابور")

# ادمن
ADMIN_ID = 8341714796

async def stats(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if update.effective_user.id != ADMIN_ID:
        return
    await update.message.reply_text(f"👥 المستخدمين: {len(users)}")

async def broadcast(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if update.effective_user.id != ADMIN_ID:
        return

    text = " ".join(context.args)
    for u in users:
        try:
            await context.bot.send_message(u, text)
        except:
            pass

# تشغيل
app = ApplicationBuilder().token(TOKEN).build()

app.add_handler(CommandHandler("start", start))
app.add_handler(CommandHandler("stats", stats))
app.add_handler(CommandHandler("broadcast", broadcast))
app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle))

# تشغيل workers (2 فقط حتى ما يضغط)
async def run():
    for _ in range(2):
        asyncio.create_task(worker(app))

    await app.run_polling()

asyncio.run(run())