import os
import threading
from flask import Flask
from bot import run_bot

# Создаём Flask-приложение для Health Check
app = Flask(__name__)

@app.route('/')
@app.route('/health')
def health_check():
    return "Bot is running!", 200

def start_flask():
    """Запускает Flask-сервер на порту, который даёт Render."""
    port = int(os.environ.get("PORT", 8080))
    app.run(host="0.0.0.0", port=port)

if __name__ == '__main__':
    # Запускаем Flask в отдельном потоке
    flask_thread = threading.Thread(target=start_flask)
    flask_thread.start()
    # Запускаем самого бота (он начнёт 'поллинг' сообщений)
    run_bot()