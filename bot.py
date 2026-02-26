import asyncio
import logging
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
BOT_USERNAME = get_env("BOT_USERNAME").lstrip("@")
PREPARED_MESSAGE = get_env(
    "PREPARED_MESSAGE",
    "Привет! Это заранее подготовленное сообщение от бота.",
)
START_PAYLOAD = get_env("START_PAYLOAD", "invite")
START_STICKER_FILE_ID = os.getenv("START_STICKER_FILE_ID")
BOT_MENTION = f"@{BOT_USERNAME}".lower()
PING_COMMAND = "/ping"
PING_COMMAND_WITH_BOT = f"/ping@{BOT_USERNAME}".lower()

bot = Bot(token=BOT_TOKEN)
dp = Dispatcher()
logger = logging.getLogger(__name__)


def is_bot_mentioned(message: Message) -> bool:
    text = message.text or message.caption or ""
    mention = BOT_MENTION

    if mention in text.lower():
        return True

    entities = message.entities or message.caption_entities or []
    for entity in entities:
        if entity.type == "mention":
            value = text[entity.offset : entity.offset + entity.length].lower()
            if value == mention:
                return True

    return False


def is_ping_command(message: Message) -> bool:
    text = (message.text or message.caption or "").strip().lower()
    if not text:
        return False
    first_token = text.split(maxsplit=1)[0]
    return first_token in {PING_COMMAND, PING_COMMAND_WITH_BOT}


@dp.message(CommandStart())
async def start_handler(message: Message) -> None:
    keyboard = InlineKeyboardBuilder()
    keyboard.button(
        text="Поделиться",
        url=build_share_url(
            bot_username=BOT_USERNAME,
            payload=START_PAYLOAD,
            share_text="Нажми, чтобы узнать кто ты",
        ),
    )

    if START_STICKER_FILE_ID:
        await message.answer_sticker(sticker=START_STICKER_FILE_ID)
        await asyncio.sleep(3)

    await message.answer(PREPARED_MESSAGE)
    await message.answer(
        "Отправь другу, чтобы он узнал кто он",
        reply_markup=keyboard.as_markup(),
    )


@dp.message()
async def group_handler(message: Message) -> None:
    if message.chat.type not in {"group", "supergroup"}:
        return

    if is_ping_command(message):
        await message.answer(
            "pong ✅ Бот на связи",
            reply_to_message_id=message.message_id,
        )
        return

    if is_bot_mentioned(message):
        await message.answer(
            PREPARED_MESSAGE,
            reply_to_message_id=message.message_id,
        )


async def main() -> None:
    logging.basicConfig(level=logging.INFO)
    await bot.delete_webhook(drop_pending_updates=True)
    await dp.start_polling(bot)


if __name__ == "__main__":
    asyncio.run(main())
