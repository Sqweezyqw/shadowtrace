# shadowtrace
SHADOWTRACE — Digital Footprint Intelligence Platform

# 🛰 SHADOWTRACE

**Digital Footprint Intelligence**

SHADOWTRACE — инструмент для исследования публичных цифровых следов с помощью Telegram-бота.

## Возможности

- Поиск публичных упоминаний имени и username.
- Поиск опубликованных email.
- Поиск по сайтам и ключевым словам.
- Проверка формата email.
- DNS-проверка доменов.
- Формирование HTML-отчётов.
- Сохранение истории исследований.
- Управление через Telegram.

## Технологии

- Python 3.11+
- Aiogram 3
- SQLite
- DuckDuckGo Search
- Python-dotenv

## Структура проекта

```text
shadowtrace/
├── bot.py
├── requirements.txt
├── .env.example
├── README.md
└── nexora/
    ├── __init__.py
    ├── config.py
    ├── db.py
    ├── sources.py
    ├── engine.py
    └── report.py
```

## Настройка

1. Установить Python.
2. Установить зависимости:

```bash
pip install -r requirements.txt
```

3. Создать файл `.env` на основе `.env.example`.
4. Указать BOT_TOKEN и OWNER_ID.
5. Запустить:

```bash
python bot.py
```

## Безопасность

SHADOWTRACE использует общедоступные веб-источники.

Проект не предназначен для:
- Использования слитых баз данных.
- Несанкционированного доступа к аккаунтам.
- Получения скрытых персональных данных.
- Установления личности только по совпадению имени.

Все найденные совпадения требуют ручной проверки.

## Статус

Проект находится в разработке. Полноценный запуск ещё не подтверждён тестированием.
