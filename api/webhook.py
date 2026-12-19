import asyncio
import json
import os
from https.server import BaseHTTPRequestHandler

from aiogram import Bot, Dispatcher, types
from aiogram.filters import Command, commandObject, commandStart
from aiogram.types import Message, update

dp = Dispatcher()

@dp.message(commandStart())
async def start(message: Message,command: commandObject)-> None:
    if command.args == "course":
        await message.answer(
            "рады вашему интересу к курсу python \n"
            "курс рассчитан для начинающих.\n"
            "Напишите /course чтобы получить информацию о курсе"
        )
        return
    await message.answer(
        "Привет! Я бот, который поможет вам узнать о курсе Python с нуля.\n"
        "Напишите /course чтобы получить информацию о курсе"
    )

@dp.message(Command("course"))
async def course(message: Message) -> None:
    await message.answer(
        "Курс Python с нуля предназначен для начинающих.\n"
        "•Вы научитесь основам языка Python и создадите свой первый проект.\n"
        "•Практические задания помогут закрепить полученные знания.\n"
        "•Учебный проект\n"
        "•Для записи на курс, пожалуйста, свяжитесь с нами через наш бот."
    )

async def process_update(token: str, update_data: dict) -> None:
    bot = Bot(token=token)
    try:
        update = Update.model_validate(update_data, context={"bot": bot})
        await dp.feed_update(bot,update)
    finally:
        await bot.session.close()

class handler(BaseHTTPRequestHandler):
    def do_POST(self):
        token = os.environ.get("BOT_TOKEN")
        webhook_secret = os.environ.get("WEBHOOK_SECRET")
        if not token or not webhook_secret:
            self.send_response(code=500, message="конфигурация не найдена")
            return

        received_secret = self.headers.get(
            "X-Telegram-Bot-Api-Secret-Token"
        )         
        if received_secret != webhook_secret:
            self.send_response(code=403, message="неверный секретный токен")
            return 

        try:
            content_length = int(self.headers.get(name="Content-Length", default=0))
            update_data = json.loads(self.rfile.read(content_length))

            asyncio.run(process_update(token, update_data))

            self.send_response(code=200, message="обновление обработано")
            self.end_headers()
            self.wfile.write(b"OK")


        except (ValueError, json.JSONDecodeError):
            self.send_error(code=400, message="неверный формат данных")
        except Exception:
            self.send_error(code=500, message="внутренняя ошибка сервера")
            
                
            