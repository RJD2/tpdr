# Telegram бот с deep link (aiogram)

Минимальная реализация:
1. Пользователь пишет `/start`.
2. Бот отправляет заранее подготовленный текст + кнопку **Поделиться**.
3. Кнопка ведёт на `t.me/share/url?...` с deep link на бота (`?start=payload`).
4. Друг открывает ссылку, нажимает **Start**, бот получает `/start <payload>` и отправляет ему тот же подготовленный текст.

## 1) Подготовка

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
```

Заполните `.env`:
- `BOT_TOKEN` — токен от `@BotFather`
- `BOT_USERNAME` — username бота без `@`
- `PREPARED_MESSAGE` — текст, который бот должен отправлять
- `START_PAYLOAD` — payload для deep link (например `invite`)
- `START_STICKER_FILE_ID` — `file_id` анимированного стикера (опционально)

## 2) Запуск

```bash
python bot.py
```

## Запуск в Docker

1) Соберите образ (без секретов):

```bash
docker build -t tpdr-bot .
```

2) Создайте `.env` и заполните переменные:

```bash
cp .env.example .env
```

3) Запустите контейнер и передайте переменные во время запуска:

```bash
docker run --rm --name tpdr-bot --env-file .env tpdr-bot
```

`docker-compose` в этом варианте не используется.

Альтернатива без `.env`:

```bash
docker run --rm --name tpdr-bot \
  -e BOT_TOKEN="1234567890:YOUR_TOKEN" \
  -e BOT_USERNAME="your_bot_username_without_at" \
  -e PREPARED_MESSAGE="Привет! Это заранее подготовленное сообщение от бота." \
  -e START_PAYLOAD="invite" \
  tpdr-bot
```

## Как это работает

- При `/start` бот отправляет `PREPARED_MESSAGE` и инлайн-кнопку **Поделиться**.
- Если указан `START_STICKER_FILE_ID`, бот сначала отправляет анимированный стикер.
- Кнопка открывает Telegram share URL:
  - `https://t.me/share/url?url=https://t.me/<bot>?start=<payload>&text=...`
- Если новый пользователь переходит по ссылке и запускает бота, приходит `/start <payload>`, и бот снова отправляет `PREPARED_MESSAGE`.

## Как получить `file_id` анимированного стикера

1. Отправьте нужный стикер своему боту в личный чат.
2. Временно добавьте хендлер, который печатает `message.sticker.file_id`, либо посмотрите входящий `update` через логирование.
3. Скопируйте `file_id` в `.env` как `START_STICKER_FILE_ID`.
