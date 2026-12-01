
import asyncio
import html
import logging

from aiogram import Bot, Dispatcher, F
from aiogram.filters import CommandStart, Command
from aiogram.types import (
    Message,
    CallbackQuery,
    InlineKeyboardMarkup,
    InlineKeyboardButton,
    BufferedInputFile,
)
from aiogram.fsm.state import State, StatesGroup
from aiogram.fsm.context import FSMContext

from nexora.config import load_config
from nexora.db import Database
from nexora.engine import investigate
from nexora.report import build_text, build_html, LABELS


logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("shadowtrace")

cfg = load_config()
bot = Bot(token=cfg.bot_token)
dp = Dispatcher()
db = Database(cfg.db_path)


FIELDS = [
    "name",
    "username",
    "email",
    "phone",
    "website",
    "keywords",
]


class Form(StatesGroup):
    name = State()
    username = State()
    email = State()
    phone = State()
    website = State()
    keywords = State()


def allowed(user_id):
    return user_id == cfg.owner_id


def main_keyboard():
    return InlineKeyboardMarkup(
        inline_keyboard=[
            [
                InlineKeyboardButton(
                    text="🔎 Новое исследование",
                    callback_data="new",
                )
            ],
            [
                InlineKeyboardButton(
                    text="🗂 История",
                    callback_data="history",
                ),
                InlineKeyboardButton(
                    text="🛡 Методология",
                    callback_data="method",
                ),
            ],
            [
                InlineKeyboardButton(
                    text="ℹ️ Возможности",
                    callback_data="about",
                )
            ],
        ]
    )


def cancel_keyboard():
    return InlineKeyboardMarkup(
        inline_keyboard=[
            [
                InlineKeyboardButton(
                    text="✖️ Отменить",
                    callback_data="cancel",
                )
            ]
        ]
    )


async def show_menu(message):
    await message.answer(
        "🛰 <b>SHADOWTRACE</b>\n"
        "<i>Digital Footprint Intelligence</i>\n\n"
        "Панель исследования общедоступных цифровых следов.",
        reply_markup=main_keyboard(),
        parse_mode="HTML",
    )


@dp.message(CommandStart())
async def start(message: Message, state: FSMContext):
    if not message.from_user or not allowed(message.from_user.id):
        return

    await state.clear()
    await show_menu(message)


@dp.message(Command("cancel"))
async def cancel_command(message: Message, state: FSMContext):
    if not message.from_user or not allowed(message.from_user.id):
        return

    await state.clear()
    await message.answer(
        "Исследование отменено.",
        reply_markup=main_keyboard(),
    )


@dp.callback_query(F.data == "cancel")
async def cancel_callback(
    callback: CallbackQuery,
    state: FSMContext,
):
    if not allowed(callback.from_user.id):
        await callback.answer()
        return

    await state.clear()
    await callback.message.answer(
        "Исследование отменено.",
        reply_markup=main_keyboard(),
    )
    await callback.answer()


@dp.callback_query(F.data == "about")
async def about(callback: CallbackQuery):
    if not allowed(callback.from_user.id):
        await callback.answer()
        return

    await callback.message.answer(
        "🔎 <b>ВОЗМОЖНОСТИ</b>\n\n"
        "• Поиск публичных упоминаний имени.\n"
        "• Поиск публичных username.\n"
        "• Поиск опубликованных email.\n"
        "• Поиск по сайтам и ключевым словам.\n"
        "• Проверка формата email и домена.\n"
        "• Формирование HTML-отчётов.\n"
        "• Сохранение истории исследований.\n\n"
        "Результаты требуют ручной проверки.",
        parse_mode="HTML",
    )
    await callback.answer()


@dp.callback_query(F.data == "method")
async def methodology(callback: CallbackQuery):
    if not allowed(callback.from_user.id):
        await callback.answer()
        return

    await callback.message.answer(
        "🛡 <b>МЕТОДОЛОГИЯ SHADOWTRACE</b>\n\n"
        "Используются общедоступные веб-страницы.\n\n"
        "Не используются:\n"
        "• Слитые и украденные базы.\n"
        "• Закрытые персональные источники.\n"
        "• Взлом аккаунтов.\n"
        "• Скрытые контакты.\n"
        "• Поиск домашних адресов частных лиц.\n\n"
        "Совпадение имени или никнейма "
        "не является доказательством личности.",
        parse_mode="HTML",
    )
    await callback.answer()


@dp.callback_query(F.data == "new")
async def new_investigation(
    callback: CallbackQuery,
    state: FSMContext,
):
    if not allowed(callback.from_user.id):
        await callback.answer()
        return

    await state.clear()
    await state.update_data(fields={})
    await state.set_state(Form.name)

    await callback.message.answer(
        "🔎 <b>НОВОЕ ИССЛЕДОВАНИЕ</b>\n\n"
        "Вводи данные по очереди.\n"
        "Чтобы пропустить поле, отправь <code>-</code>.\n\n"
        "1/6 — Имя или ФИО:",
        parse_mode="HTML",
        reply_markup=cancel_keyboard(),
    )

    await callback.answer()


async def process_field(
    message: Message,
    state: FSMContext,
    current: str,
    value: str,
):
    if not message.from_user or not allowed(message.from_user.id):
        return

    value = value.strip()

    if len(value) > 250:
        await message.answer(
            "Слишком длинное значение. Максимум 250 символов."
        )
        return

    data = await state.get_data()
    fields = data.get("fields", {})

    fields[current] = "" if value == "-" else value

    await state.update_data(fields=fields)

    index = FIELDS.index(current)

    if index + 1 < len(FIELDS):
        next_field = FIELDS[index + 1]

        await state.set_state(
            getattr(Form, next_field)
        )

        await message.answer(
            f"{index + 2}/6 — {LABELS[next_field]}:"
        )
        return

    await state.clear()

    if not any(fields.values()):
        await message.answer(
            "Не введено ни одной зацепки.",
            reply_markup=main_keyboard(),
        )
        return

    status = await message.answer(
        "⏳ <b>SHADOWTRACE выполняет исследование...</b>\n\n"
        "Собираю общедоступные упоминания.",
        parse_mode="HTML",
    )

    try:
        result = await asyncio.to_thread(
            investigate,
            fields,
        )

        results = result.get("results", [])
        checks = result.get("checks", {})

        report_text = build_text(fields, result)

        item_id = await db.save(
            str(fields),
            len(results),
            report_text,
        )

        summary = (
            "🛰 <b>SHADOWTRACE</b>\n\n"
            f"Исследование <b>#{item_id}</b>\n"
            f"Найдено страниц: <b>{len(results)}</b>\n"
            f"Технических проверок: <b>{len(checks)}</b>\n\n"
            "<i>Совпадения не подтверждают личность "
            "без дополнительной проверки.</i>"
        )

        await status.edit_text(
            summary,
            parse_mode="HTML",
        )

        report = build_html(fields, result).encode("utf-8")

        await message.answer_document(
            BufferedInputFile(
                report,
                filename=f"shadowtrace_report_{item_id}.html",
            ),
            caption="📄 Подробный HTML-отчёт SHADOWTRACE.",
        )

    except Exception:
        logger.exception("Investigation failed")

        await status.edit_text(
            "⚠️ Не удалось завершить исследование.\n"
            "Попробуй ещё раз позже."
        )

    await message.answer(
        "Панель управления:",
        reply_markup=main_keyboard(),
    )


@dp.message(Form.name)
async def field_name(message: Message, state: FSMContext):
    await process_field(message, state, "name", message.text or "")


@dp.message(Form.username)
async def field_username(message: Message, state: FSMContext):
    await process_field(message, state, "username", message.text or "")


@dp.message(Form.email)
async def field_email(message: Message, state: FSMContext):
    await process_field(message, state, "email", message.text or "")


@dp.message(Form.phone)
async def field_phone(message: Message, state: FSMContext):
    await process_field(message, state, "phone", message.text or "")


@dp.message(Form.website)
async def field_website(message: Message, state: FSMContext):
    await process_field(message, state, "website", message.text or "")


@dp.message(Form.keywords)
async def field_keywords(message: Message, state: FSMContext):
    await process_field(message, state, "keywords", message.text or "")


@dp.callback_query(F.data == "history")
async def history(callback: CallbackQuery):
    if not allowed(callback.from_user.id):
        await callback.answer()
        return

    try:
        rows = await db.recent()
    except Exception:
        logger.exception("History loading failed")
        await callback.message.answer("Не удалось загрузить историю.")
        await callback.answer()
        return

    if not rows:
        await callback.message.answer(
            "🗂 История пока пуста."
        )
    else:
        lines = ["🗂 <b>ПОСЛЕДНИЕ ИССЛЕДОВАНИЯ</b>\n"]

        for ident, created, query, count in rows:
            safe_date = html.escape(str(created)[:16])
            lines.append(
                f"#{ident} · {count} страниц · {safe_date}"
            )

        lines.append(
            "\nЧтобы получить отчёт, отправь:\n"
            "<code>/report ID</code>"
        )

        await callback.message.answer(
            "\n".join(lines),
            parse_mode="HTML",
        )

    await callback.answer()


@dp.message(Command("report"))
async def get_report(message: Message):
    if not message.from_user or not allowed(message.from_user.id):
        return

    parts = (message.text or "").split()

    if len(parts) != 2 or not parts[1].isdigit():
        await message.answer(
            "Использование: /report ID"
        )
        return

    try:
        report = await db.get(int(parts[1]))
    except Exception:
        logger.exception("Report loading failed")
        await message.answer("Ошибка загрузки отчёта.")
        return

    if not report:
        await message.answer("Отчёт не найден.")
        return

    await message.answer_document(
        BufferedInputFile(
            report.encode("utf-8"),
            filename=f"shadowtrace_{parts[1]}.txt",
        )
    )


async def main():
    await db.init()

    logger.info("SHADOWTRACE started")

    try:
        await dp.start_polling(bot)
    finally:
        await bot.session.close()


if __name__ == "__main__":
    asyncio.run(main())
