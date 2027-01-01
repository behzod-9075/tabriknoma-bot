import asyncio
import os
from io import BytesIO
from aiohttp import web
from aiogram import Bot, Dispatcher, F
from aiogram.filters import CommandStart
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup
from aiogram.types import (
    BufferedInputFile,
    KeyboardButton,
    Message,
    ReplyKeyboardMarkup,
)
from PIL import Image, ImageDraw, ImageFont

TOKEN = "9188144940:AAGKGdPCP_X7RJvlPpXk1TBhinPfJuzdX9g"

class GreetingForm(StatesGroup):
    waiting_name = State()

menu_kb = ReplyKeyboardMarkup(
    keyboard=[[KeyboardButton(text="🎂 Tabriknoma yasash")]],
    resize_keyboard=True,
)

def make_card(name: str) -> bytes:
    img = Image.new("RGB", (800, 500), color=(180, 20, 40))
    draw = ImageDraw.Draw(img)
    font = ImageFont.load_default(size=44)
    text = f"Tabriklaymiz, {name}!"
    bbox = draw.textbbox((0, 0), text, font=font)
    w, h = bbox[2] - bbox[0], bbox[3] - bbox[1]
    draw.text(((800 - w) // 2, (500 - h) // 2), text, font=font, fill=(255, 215, 0))
    buf = BytesIO()
    img.save(buf, format="JPEG", quality=92)
    return buf.getvalue()

async def handle_ping(request):
    return web.Response(text="Bot ishlayapti!")

async def start_web_server():
    app = web.Application()
    app.router.add_get("/", handle_ping)
    runner = web.AppRunner(app)
    await runner.setup()
    port = int(os.environ.get("PORT", 10000))
    site = web.TCPSite(runner, "0.0.0.0", port)
    await site.start()

async def main() -> None:
    await start_web_server()
    bot = Bot(token=TOKEN)
    dp = Dispatcher()

    @dp.message(CommandStart())
    async def cmd_start(message: Message, state: FSMContext) -> None:
        await state.clear()
        await message.answer("🎀 𝑻𝒂𝒃𝒓𝒊𝒌𝒏𝒐𝒎𝒂 botiga xush kelibsiz!\n\nTabrik yasash uchun tugmani bosing:", reply_markup=menu_kb)

    @dp.message(F.text == "🎂 Tabriknoma yasash")
    async def ask_name(message: Message, state: FSMContext) -> None:
        await state.set_state(GreetingForm.waiting_name)
        await message.answer("Tabriklanuvchi shaxsning ismini yozing:")

    @dp.message(GreetingForm.waiting_name)
    async def send_card(message: Message, state: FSMContext) -> None:
        name = (message.text or "").strip()
        if not name:
            await message.answer("Iltimos, ismni oddiy matn ko‘rinishida yozing.")
            return
        card = make_card(name[:25])
        await message.answer_photo(BufferedInputFile(card, filename="tabrik.jpg"), caption="🎁 Marhamat, tabriknomangiz tayyor!")
        await state.clear()

    await dp.start_polling(bot)

if __name__ == "__main__":
    asyncio.run(main())
    
