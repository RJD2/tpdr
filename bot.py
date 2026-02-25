import asyncio
import os
from urllib.parse import urlencode

from aiogram import Bot, Dispatcher
from aiogram.filters import CommandStart
from aiogram.types import Message
from aiogram.utils.keyboard import InlineKeyboardBuilder
from dotenv import load_dotenv


def get_env(name: str, default: str | None = None) -> str:
    value = os.getenv(name, default)
    if value is None:
        raise RuntimeError(f"Environment variable '{name}' is required")
    return value


def build_share_url(bot_username: str, payload: str, share_text: str) -> str:
    deep_link = f"https://t.me/{bot_username}?start={payload}"
    params = urlencode({"url": deep_link, "text": share_text})
    return f"https://t.me/share/url?{params}"


load_dotenv()
BOT_TOKEN = get_env("BOT_TOKEN")
BOT_USERNAME = get_env("BOT_USERNAME")
PREPARED_MESSAGE = get_env(
    "PREPARED_MESSAGE",
    "Привет! Это заранее подготовленное сообщение от бота.",
)
START_PAYLOAD = get_env("START_PAYLOAD", "invite")
START_STICKER_FILE_ID = os.getenv("START_STICKER_FILE_ID")

bot = Bot(token=BOT_TOKEN)
dp = Dispatcher()


@dp.message(CommandStart())
async def start_handler(message: Message) -> None:
    parts = (message.text or "").split(maxsplit=1)
    payload = parts[1] if len(parts) > 1 else None

    keyboard = InlineKeyboardBuilder()
    keyboard.button(
        text="Отправь другу, чтобы он узнал кто он",
        url=build_share_url(
            bot_username=BOT_USERNAME,
            payload=START_PAYLOAD,
            share_text="Нажми, чтобы узнать кто ты",
        ),
    )

    if START_STICKER_FILE_ID:
        await message.answer_sticker(sticker=START_STICKER_FILE_ID)

    await message.answer(PREPARED_MESSAGE, reply_markup=keyboard.as_markup())


async def main() -> None:
    await dp.start_polling(bot)


if __name__ == "__main__":
    asyncio.run(main())
