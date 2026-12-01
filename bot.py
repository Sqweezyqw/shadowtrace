import asyncio, os, tempfile
from aiogram import Bot, Dispatcher, F
from aiogram.filters import CommandStart, Command
from aiogram.types import Message, CallbackQuery, InlineKeyboardMarkup, InlineKeyboardButton, BufferedInputFile
from aiogram.fsm.state import State, StatesGroup
from aiogram.fsm.context import FSMContext
from nexora.config import load_config
from nexora.db import Database
from nexora.engine import investigate, LABELS
from nexora.report import build_text, build_html

cfg = load_config()
bot = Bot(cfg.bot_token)
dp = Dispatcher()
db = Database(cfg.db_path)

class Form(StatesGroup):
    name = State()
    username = State()
    email = State()
    phone = State()
    website = State()
    keywords = State()

FIELDS = ["name","username","email","phone","website","keywords"]

def kb():
    return InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="🔎 Новое исследование", callback_data="new")],
        [InlineKeyboardButton(text="🗂 История", callback_data="history"),
         InlineKeyboardButton(text="🛡 Методология", callback_data="method")],
        [InlineKeyboardButton(text="ℹ️ Возможности", callback_data="about")]
    ])

def allowed(user_id): return user_id == cfg.owner_id

@dp.message(CommandStart())
async def start(m: Message):
    if not allowed(m.from_user.id): return
    await m.answer("🛰 <b>NEXORA DEEPTRACE</b>\n\nПанель исследования публичных цифровых следов.", reply_markup=kb(), parse_mode="HTML")

@dp.message(Command("cancel"))
async def cancel(m: Message, state: FSMContext):
    if not allowed(m.from_user.id): return
    await state.clear()
    await m.answer("Действие отменено.", reply_markup=kb())

@dp.callback_query(F.data == "about")
async def about(c: CallbackQuery):
    if not allowed(c.from_user.id): return await c.answer()
    await c.message.answer("🔎 Поиск по ФИО, username, email, телефону, сайту и ключевым словам.\n🧩 Сопоставление публичных упоминаний.\n🌐 Проверка DNS домена и формата email.\n📄 HTML-отчёт с источниками.")
    await c.answer()

@dp.callback_query(F.data == "method")
async def method(c: CallbackQuery):
    if not allowed(c.from_user.id): return await c.answer()
    await c.message.answer("🛡 Используются общедоступные веб-страницы и базовые технические проверки. Не подключаются слитые базы, закрытые источники, взломанные аккаунты или скрытые контакты. Результаты — зацепки, а не подтверждение личности.")
    await c.answer()

@dp.callback_query(F.data == "new")
async def new(c: CallbackQuery, state: FSMContext):
    if not allowed(c.from_user.id): return await c.answer()
    await state.clear()
    await state.update_data(fields={})
    await state.set_state(Form.name)
    await c.message.answer("Начинаем исследование. Вводи значение или отправь «-», чтобы пропустить.\n\n1/6 — ФИО / имя:")
    await c.answer()

async def ask_next(message, state, current, value):
    data = await state.get_data()
    fields = data.get("fields", {})
    fields[current] = "" if value.strip() == "-" else value.strip()
    await state.update_data(fields=fields)
    idx = FIELDS.index(current)
    if idx + 1 < len(FIELDS):
        nxt = FIELDS[idx+1]
        await state.set_state(getattr(Form, nxt))
        await message.answer(f"{idx+2}/6 — {LABELS[nxt]} (или «-»):")
        return
    await state.clear()
    if not any(fields.values()):
        await message.answer("Не введено ни одной зацепки.", reply_markup=kb()); return
    status = await message.answer("⏳ Ищу публичные упоминания и проверяю технические признаки…")
    data = await asyncio.to_thread(investigate, fields, cfg.max_search_results)
    report = build_text(fields, data)
    item_id = await db.save(str(fields), len(data["results"]), report)
    summary = (f"🛰 <b>NEXORA DEEPTRACE</b>\n"
               f"Исследование #{item_id}\n"
               f"Найдено страниц: <b>{len(data['results'])}</b>\n"
               f"{'Есть технические результаты.' if data['checks'] else 'Технических проверок нет.'}\n\n"
               f"<i>Совпадения требуют ручной проверки и не доказывают личность.</i>")
    await status.edit_text(summary, parse_mode="HTML")
    html = build_html(fields, data).encode("utf-8")
    await message.answer_document(BufferedInputFile(html, filename=f"nexora_report_{item_id}.html"),
                                  caption="📄 Подробный отчёт: источники, совпадения, проверки и методология.")
    await message.answer("Панель управления:", reply_markup=kb())

@dp.message(Form.name)
async def f_name(m: Message, s: FSMContext):
    if allowed(m.from_user.id): await ask_next(m,s,"name",m.text or "")
@dp.message(Form.username)
async def f_username(m: Message, s: FSMContext):
    if allowed(m.from_user.id): await ask_next(m,s,"username",m.text or "")
@dp.message(Form.email)
async def f_email(m: Message, s: FSMContext):
    if allowed(m.from_user.id): await ask_next(m,s,"email",m.text or "")
@dp.message(Form.phone)
async def f_phone(m: Message, s: FSMContext):
    if allowed(m.from_user.id): await ask_next(m,s,"phone",m.text or "")
@dp.message(Form.website)
async def f_website(m: Message, s: FSMContext):
    if allowed(m.from_user.id): await ask_next(m,s,"website",m.text or "")
@dp.message(Form.keywords)
async def f_keywords(m: Message, s: FSMContext):
    if allowed(m.from_user.id): await ask_next(m,s,"keywords",m.text or "")

@dp.callback_query(F.data == "history")
async def history(c: CallbackQuery):
    if not allowed(c.from_user.id): return await c.answer()
    rows = await db.recent()
    if not rows: await c.message.answer("История пока пуста.")
    else:
        text = "🗂 <b>Последние исследования</b>\n"
        for ident, created, query, count in rows:
            text += f"\n#{ident} · {count} страниц · {created[:16]}"
        await c.message.answer(text, parse_mode="HTML")
    await c.answer()

@dp.message(Command("report"))
async def get_report(m: Message):
    if not allowed(m.from_user.id): return
    parts = (m.text or "").split()
    if len(parts) != 2 or not parts[1].isdigit():
        return await m.answer("Использование: /report ID")
    report = await db.get(int(parts[1]))
    if not report: return await m.answer("Отчёт не найден.")
    await m.answer_document(BufferedInputFile(report.encode(), filename=f"nexora_{parts[1]}.txt"))

async def main():
    await db.init()
    await dp.start_polling(bot)

if __name__ == "__main__":
    asyncio.run(main())
