import html
import re
from aiogram import Router, F, Bot
from aiogram.types import Message, CallbackQuery
from aiogram.filters import Command
from aiogram.fsm.context import FSMContext

from bot.keyboards import admin_panel_kb, admin_prices_kb, admin_examples_kb
from bot.states import PriceAdminFSM, ExampleAdminFSM
from db.crud import get_all_prices, add_price, delete_price, get_all_examples, add_example, delete_example, get_last_orders
from config import ADMIN_ID

router = Router()

def is_admin(user_id: int) -> bool:
    return user_id == ADMIN_ID

@router.message(Command("admin"))
async def cmd_admin(message: Message, state: FSMContext):
    if not is_admin(message.from_user.id):
        return
    await state.clear()
    await message.answer("👑 <b>Admin panelga xush kelibsiz!</b>\n\nBo'limni tanlang:", reply_markup=admin_panel_kb(), parse_mode="HTML")

@router.callback_query(F.data == "admin_back")
async def process_admin_back(callback: CallbackQuery, state: FSMContext):
    if not is_admin(callback.from_user.id):
        return
    await state.clear()
    await callback.message.edit_text("👑 <b>Admin panel\nBo'limni tanlang:</b>", reply_markup=admin_panel_kb(), parse_mode="HTML")
    await callback.answer()

@router.message(F.reply_to_message)
async def process_admin_reply(message: Message, bot: Bot):
    if not is_admin(message.from_user.id):
        return
    
    original_text = message.reply_to_message.text or ""
    match = re.search(r"ID:\s+(\d+)", original_text)
    
    if match:
        user_id = int(match.group(1))
        try:
            await bot.send_message(
                user_id, 
                f"👨‍💻 <b>Admin javob maktubi:</b>\n\n{message.text}", 
                parse_mode="HTML"
            )
            await message.reply("✅ Mijozga javobingiz yetkazildi!")
        except Exception as e:
            await message.reply(f"❌ Xatolik yuz berdi (Mijoz botni bloklagan, o'chirib yuborgan yoki bot orqali yoza olmaysiz): {e}")

# --- Prices Admin ---

@router.callback_query(F.data == "admin_prices")
async def process_admin_prices(callback: CallbackQuery):
    if not is_admin(callback.from_user.id): return
    prices = await get_all_prices()
    text = "📁 <b>Mavjud narxlar:</b>\n\n"
    for p in prices:
        text += f"[ID: {p.id}] {html.escape(p.title)} - {html.escape(p.description or '')}\n"
    await callback.message.edit_text(text, reply_markup=admin_prices_kb(), parse_mode="HTML")
    await callback.answer()

@router.callback_query(F.data == "admin_add_price")
async def process_add_price_start(callback: CallbackQuery, state: FSMContext):
    if not is_admin(callback.from_user.id): return
    await callback.message.answer("Narx nomini kiriting (masalan: Oddiy bot - 500 000 so'mdan):")
    await state.set_state(PriceAdminFSM.title)
    await callback.answer()

@router.message(PriceAdminFSM.title)
async def process_add_price_title(message: Message, state: FSMContext):
    if not is_admin(message.from_user.id): return
    await state.update_data(title=message.text)
    await message.answer("Batafsil tarif tavsifini kiriting (yoki - belgisini qoldiring):")
    await state.set_state(PriceAdminFSM.description)

@router.message(PriceAdminFSM.description)
async def process_add_price_desc(message: Message, state: FSMContext):
    if not is_admin(message.from_user.id): return
    desc = message.text if message.text != "-" else None
    data = await state.get_data()
    title = data.get("title")
    
    await add_price(title, desc)
    await message.answer("✅ Yangi narx qo'shildi. /admin buyrug'i orqali qaytishingiz mumkin.")
    await state.clear()

@router.callback_query(F.data == "admin_del_price")
async def process_del_price(callback: CallbackQuery):
    if not is_admin(callback.from_user.id): return
    await callback.message.answer("O'chirmoqchi bo'lgan narx ID'sini kiriting (yuqoridagi formatda): [del_price_ID]")
    await callback.answer()

@router.message(F.text.startswith("del_price_"))
async def cmd_del_price_id(message: Message):
    if not is_admin(message.from_user.id): return
    try:
        pid = int(message.text.replace("del_price_", ""))
        await delete_price(pid)
        await message.answer(f"✅ ID {pid} o'chirildi.")
    except:
        await message.answer("Xato kiritildi.")

# --- Examples Admin ---

@router.callback_query(F.data == "admin_examples")
async def process_admin_examples(callback: CallbackQuery):
    if not is_admin(callback.from_user.id): return
    examples = await get_all_examples()
    text = "📁 <b>Mavjud namunalar:</b>\n\n"
    for e in examples:
        text += f"[ID: {e.id}] {html.escape(e.title)} (Havola: {e.link})\n"
    await callback.message.edit_text(text, reply_markup=admin_examples_kb(), parse_mode="HTML")
    await callback.answer()

@router.callback_query(F.data == "admin_add_example")
async def process_add_example_start(callback: CallbackQuery, state: FSMContext):
    if not is_admin(callback.from_user.id): return
    await callback.message.answer("Namuna nomini kiriting:")
    await state.set_state(ExampleAdminFSM.title)
    await callback.answer()

@router.message(ExampleAdminFSM.title)
async def process_add_example_title(message: Message, state: FSMContext):
    if not is_admin(message.from_user.id): return
    await state.update_data(title=message.text)
    await message.answer("Qisqacha tavsif (yoki -):")
    await state.set_state(ExampleAdminFSM.description)

@router.message(ExampleAdminFSM.description)
async def process_add_example_desc(message: Message, state: FSMContext):
    if not is_admin(message.from_user.id): return
    desc = message.text if message.text != "-" else None
    await state.update_data(description=desc)
    await message.answer("URL havola (yoki -):")
    await state.set_state(ExampleAdminFSM.link)

@router.message(ExampleAdminFSM.link)
async def process_add_example_link(message: Message, state: FSMContext):
    if not is_admin(message.from_user.id): return
    link = message.text if message.text != "-" else None
    data = await state.get_data()
    title = data.get("title")
    desc = data.get("description")
    
    await add_example(title, desc, link)
    await message.answer("✅ Yangi namuna qo'shildi.")
    await state.clear()

@router.callback_query(F.data == "admin_del_example")
async def process_del_example(callback: CallbackQuery):
    if not is_admin(callback.from_user.id): return
    await callback.message.answer("O'chirmoqchi bo'lgan namuna ID'sini kiriting: [del_example_ID]")
    await callback.answer()

@router.message(F.text.startswith("del_example_"))
async def cmd_del_example_id(message: Message):
    if not is_admin(message.from_user.id): return
    try:
        eid = int(message.text.replace("del_example_", ""))
        await delete_example(eid)
        await message.answer(f"✅ ID {eid} o'chirildi.")
    except:
        await message.answer("Xato kiritildi.")

# --- Orders Admin ---

@router.callback_query(F.data == "admin_orders")
async def process_admin_orders(callback: CallbackQuery):
    if not is_admin(callback.from_user.id): return
    orders = await get_last_orders(10)
    if not orders:
        text = "Hozircha buyurtmalar yo'q."
    else:
        text = "📋 <b>Oxirgi 10 ta buyurtma:</b>\n\n"
        for o in orders:
            text += f"▪️ {o.created_at.strftime('%Y-%m-%d %H:%M:%S')}\n" \
                    f"Mijoz: {html.escape(o.name)} ({o.username})\n" \
                    f"Loyiha: {html.escape(o.description)}\n" \
                    f"Byudjet: {html.escape(o.budget)}\n\n"
    await callback.message.edit_text(text, parse_mode="HTML")
    await callback.message.answer("⬅️ Orqaga", reply_markup=admin_panel_kb())
    await callback.answer()
