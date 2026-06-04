import yt_dlp
import os
from telegram import Update
from telegram.ext import Application, MessageHandler, filters, CommandHandler

# ===== НАСТРОЙКИ =====
# Токен берётся из переменных окружения (для безопасности)
BOT_TOKEN = os.environ.get("TELEGRAM_TOKEN")
if not BOT_TOKEN:
    raise ValueError("No TELEGRAM_TOKEN found in environment variables!")

# ID вашей группы с собеседником (можно оставить прямо в коде)
TARGET_CHAT_ID = -1002456820778

# Ваш личный Telegram ID для ограничения доступа
AUTHORIZED_USER_IDS = {931850292}

def is_authorized(update: Update) -> bool:
    user_id = update.effective_user.id
    return user_id in AUTHORIZED_USER_IDS

YDL_OPTS = {
    'format': 'best[ext=mp4]/best',
    'quiet': True,
    'no_warnings': True,
}

processed_messages = set()

async def download_tiktok(url: str):
    try:
        with yt_dlp.YoutubeDL(YDL_OPTS) as ydl:
            info = ydl.extract_info(url, download=True)
            filename = ydl.prepare_filename(info)
            return filename
    except Exception as e:
        print(f"Ошибка скачивания: {e}")
        return None

async def start(update: Update, context):
    if not is_authorized(update):
        print(f"Неавторизованный доступ от {update.effective_user.id}")
        return
    await update.message.reply_text("👋 Привет! Отправь мне ссылку на TikTok.")

async def handle_private_message(update: Update, context):
    if not is_authorized(update):
        print(f"Неавторизованный доступ от {update.effective_user.id}")
        return
    message = update.message
    message_id = message.message_id
    text = message.text

    if message_id in processed_messages:
        print(f"Дубль сообщения {message_id} — игнорирую")
        return
    processed_messages.add(message_id)
    if len(processed_messages) > 1000:
        processed_messages.clear()

    if not text or "tiktok.com" not in text:
        await message.reply_text("❌ Отправьте ссылку на видео из TikTok")
        return

    status = await message.reply_text("🎬 Скачиваю видео...")
    video_path = await download_tiktok(text)

    if video_path and os.path.exists(video_path):
        print(f"Файл найден: {video_path}")
        try:
            with open(video_path, 'rb') as video:
                await context.bot.send_video(
                    chat_id=TARGET_CHAT_ID,
                    video=video,
                    caption="✅ Видео из TikTok!",
                    supports_streaming=True
                )
            await status.delete()
            os.remove(video_path)
            print("Файл удалён")
        except Exception as e:
            await status.edit_text(f"❌ Ошибка отправки: {e}")
            print(f"Ошибка отправки: {e}")
    else:
        await status.edit_text("❌ Не удалось скачать видео.")

def run_bot():
    """Функция для запуска бота (будет вызвана из app.py)"""
    application = Application.builder().token(BOT_TOKEN).build()
    application.add_handler(CommandHandler("start", start))
    application.add_handler(MessageHandler(filters.ChatType.PRIVATE & filters.TEXT, handle_private_message))
    print("🤖 Бот запущен и слушает сообщения...")
    application.run_polling()

if __name__ == "__main__":
    # Если этот файл запущен напрямую, просто запускаем бота (для локального теста)
    run_bot()