import logging
import aiohttp
from aiogram import Bot, Dispatcher, types
from aiogram.filters import Command
from aiogram.types import Message
import asyncio
import os

# 🔹 Бери токены из переменных окружения
TELEGRAM_TOKEN = os.getenv("BOT_TOKEN", "8235175025:AAHUsvvk-rXOBOuFLJfKVAgpDCKcjiOc4x4")
GROQ_API_KEY = os.getenv("GROQ_API_KEY", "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")

# 🔹 URL Groq API
GROQ_API_URL = "https://api.groq.com/openai/v1/chat/completions"

# 🔹 Логирование
logging.basicConfig(level=logging.INFO)

# 🔹 Инициализация бота и диспетчера
bot = Bot(token=TELEGRAM_TOKEN)
dp = Dispatcher()


# Функция для общения с Groq API (асинхронная)
async def ask_groq(message_text: str) -> str:
    headers = {
        "Authorization": f"Bearer {GROQ_API_KEY}",
        "Content-Type": "application/json"
    }
    data = {
        "model": "llama-3.1-8b-instant",  # ✅ рабочая модель
        "messages": [
            {
                "role": "system",
                "content": "Ты умный помощник. Твоё имя всегда BoburGPT. "
                           "Никогда не называй себя ChatGPT или по-другому."
            },
            {"role": "user", "content": message_text}
        ]
    }

    async with aiohttp.ClientSession() as session:
        async with session.post(GROQ_API_URL, headers=headers, json=data) as resp:
            if resp.status == 200:
                res_json = await resp.json()
                return res_json["choices"][0]["message"]["content"]
            else:
                error_text = await resp.text()
                logging.error(f"Ошибка от Groq API: {error_text}")
                return f"Ошибка от Groq API: {error_text}"


# 🔹 Обработчик команды /start
@dp.message(Command("start"))
async def start_command(message: Message):
    await message.answer("Привет! Я BoburGPT 🤖. Задай мне любой вопрос!")


# 🔹 Обработчик всех сообщений
@dp.message()
async def handle_message(message: types.Message):
    user_text = message.text
    reply = await ask_groq(user_text)
    await message.answer(reply)


# 🔹 Запуск бота
async def main():
    await dp.start_polling(bot)


if __name__ == "__main__":
    asyncio.run(main())
