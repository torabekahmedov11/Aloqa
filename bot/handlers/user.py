import html
from aiogram import Router, F, Bot
from aiogram.types import Message, CallbackQuery
from aiogram.filters import CommandStart
from aiogram.fsm.context import FSMContext

from bot.keyboards import main_menu_kb, cancel_order_kb, skip_budget_kb, reply_main_menu
from bot.states import OrderFSM
from bot.utils import BOT_TYPES_TEXT, DETAILS_TEXT
from db.crud import get_all_prices, get_all_examples, add_order
from config import ADMIN_ID, CONTACT_USERNAME

router = Router()

@router.message(CommandStart())
async def cmd_start(message: Message, state: FSMContext):
    await state.clear()
    text = f"Assalomu alaykum, <b>{html.escape(message.from_user.full_name)}</b>!\n\n" \
           f"Bu yerda siz o'zingizga kerakli Telegram bot yoki Web-sayt xizmatlari bilan tanishishingiz va buyurtma berishingiz mumkin."
    await message.answer(text, reply_markup=reply_main_menu(), parse_mode="HTML")
    await message.answer("👇 Kerakli bo'limni pastdagi menyu orqali tanlashingiz mumkin.", parse_mode="HTML")

@router.message(F.text == "🏠 Asosiy menyu")
async def process_main_menu_text(message: Message, state: FSMContext):
    await cmd_start(message, state)

@router.message(F.text == "👨‍💻 Biz bilan aloqa")
async def process_contact_text(message: Message):
    text = f"Biz bilan bog'lanish uchun quyidagi profilga yozishingiz mumkin: @{CONTACT_USERNAME}"
    await message.answer(text)

@router.message(F.text == "🤖 Bot turlari")
async def msg_bot_types(message: Message):
    await message.answer(BOT_TYPES_TEXT, parse_mode="HTML")

@router.message(F.text == "ℹ️ Batafsil ma'lumot")
async def msg_details(message: Message):
    await message.answer(DETAILS_TEXT, parse_mode="HTML")

@router.callback_query(F.data == "btn_bot_types")
async def process_bot_types(callback: CallbackQuery):
    await callback.message.answer(BOT_TYPES_TEXT, parse_mode="HTML")
    await callback.answer()

@router.callback_query(F.data == "btn_details")
async def process_details(callback: CallbackQuery):
    await callback.message.answer(DETAILS_TEXT, parse_mode="HTML")
    await callback.answer()

@router.message(F.text == "💰 Narxlar")
async def msg_prices(message: Message):
    prices = await get_all_prices()
    if not prices:
        await message.answer("Hozircha narxlar ro'yxati shakllantirilmoqda. Tez orada ma'lumotlar qo'shiladi.")
    else:
        text = "💰 <b>Xizmat narxlari (taxminiy):</b>\n\n"
        for p in prices:
            text += f"▪️ <b>{html.escape(p.title)}</b>"
            if p.description:
                text += f" — <i>{html.escape(p.description)}</i>"
            text += "\n"
        await message.answer(text, parse_mode="HTML")

@router.callback_query(F.data == "btn_prices")
async def process_prices(callback: CallbackQuery):
    await msg_prices(callback.message)
    await callback.answer()

@router.message(F.text == "📂 Namunalar")
async def msg_examples(message: Message):
    examples = await get_all_examples()
    if not examples:
        await message.answer("Hozircha namunalar ro'yxati shakllantirilmoqda.")
    else:
        text = "📂 <b>Bizning ishlarimiz (Namunalar):</b>\n\n"
        for idx, e in enumerate(examples, 1):
            text += f"{idx}. <b>{html.escape(e.title)}</b>\n"
            if e.description:
                text += f"   📝 <i>{html.escape(e.description)}</i>\n"
            if e.link:
                text += f"   🔗 <a href='{e.link}'>Havola orqali ko'rish</a>\n"
            text += "\n"
        await message.answer(text, parse_mode="HTML", disable_web_page_preview=True)

@router.callback_query(F.data == "btn_examples")
async def process_examples(callback: CallbackQuery):
    await msg_examples(callback.message)
    await callback.answer()

# --- Order FSM ---
@router.message(F.text == "📞 Buyurtma berish")
async def msg_order_start(message: Message, state: FSMContext):
    await state.clear()
    await message.answer("📝 Iltimos, ismingizni kiriting:", reply_markup=cancel_order_kb())
    await state.set_state(OrderFSM.name)

@router.callback_query(F.data == "btn_order")
async def process_order_start(callback: CallbackQuery, state: FSMContext):
    await msg_order_start(callback.message, state)
    await callback.answer()

@router.callback_query(F.data == "btn_cancel")
async def process_cancel_order(callback: CallbackQuery, state: FSMContext):
    await state.clear()
    await callback.message.delete()
    await callback.message.answer("❌ Harakat bekor qilindi.", reply_markup=reply_main_menu())
    await callback.answer()

@router.message(OrderFSM.name)
async def process_order_name(message: Message, state: FSMContext):
    await state.update_data(name=message.text)
    await message.answer("Qanday loyiha kerak? (Qisqacha ta'riflab bering):", reply_markup=cancel_order_kb())
    await state.set_state(OrderFSM.description)

@router.message(OrderFSM.description)
async def process_order_desc(message: Message, state: FSMContext):
    await state.update_data(description=message.text)
    await message.answer("Sizning byudjet oraliqingiz qanday? (Agar sir bo'lmasa, yoki xohlasangiz o'tkazib yuboring)", reply_markup=skip_budget_kb())
    await state.set_state(OrderFSM.budget)

@router.callback_query(F.data == "btn_skip_budget", OrderFSM.budget)
async def process_skip_budget(callback: CallbackQuery, state: FSMContext):
    await state.update_data(budget="Aytilmadi")
    await callback.message.answer("📞 Telefon raqamingiz yoki Telegram profilingizni kiriting:", reply_markup=cancel_order_kb())
    await state.set_state(OrderFSM.contact)
    await callback.answer()

@router.message(OrderFSM.budget)
async def process_order_budget(message: Message, state: FSMContext):
    await state.update_data(budget=message.text)
    await message.answer("📞 Telefon raqamingiz yoki Telegram profilingizni kiriting:", reply_markup=cancel_order_kb())
    await state.set_state(OrderFSM.contact)

@router.message(OrderFSM.contact)
async def process_order_contact(message: Message, state: FSMContext):
    await state.update_data(contact=message.text)
    await message.answer("💬 Loyiha bo'yicha qo'shimcha izohlaringiz bormi? (Yo'q bo'lsa 'Yoq' deb yuboring):", reply_markup=cancel_order_kb())
    await state.set_state(OrderFSM.comment)

@router.message(OrderFSM.comment)
async def process_order_comment(message: Message, state: FSMContext, bot: Bot):
    await _finish_order(message, message.text, state, bot, from_user=message.from_user)

async def _finish_order(message: Message, comment: str, state: FSMContext, bot: Bot, from_user):
    data = await state.get_data()
    name = data.get("name")
    original_description = data.get("description")
    budget = data.get("budget")
    contact = data.get("contact")
    
    # Baza sxemasini o'zgartirmaslik uchun hamma malumotlarni bitta string-ga yig'amiz
    full_desc = f"Loyiha: {original_description}\n📞 Aloqa: {contact}\n💬 Izoh: {comment}"
    
    username_str = f"@{from_user.username}" if from_user.username else str(from_user.id)
    
    # Save to db
    await add_order(user_id=from_user.id, username=username_str, name=name, description=full_desc, budget=budget)
    
    # Send to admin
    admin_msg = f"🆕 <b>YANGI BUYURTMA</b>\n\n" \
                f"👤 <b>Mijoz:</b> {html.escape(name)}\n" \
                f"🆔 <b>ID:</b> {from_user.id}\n" \
                f"🔗 <b>Username:</b> {username_str}\n" \
                f"📞 <b>Aloqa uchun:</b> {html.escape(contact)}\n" \
                f"📝 <b>Loyiha:</b> {html.escape(original_description)}\n" \
                f"💬 <b>Izoh:</b> {html.escape(comment)}\n" \
                f"💰 <b>Byudjet:</b> {html.escape(budget)}\n\n" \
                f"<i>Ushbu xabarga 'Reply' (Javob berish) orqali yozsangiz, xabaringiz to'g'ridan to'g'ri mijozga boradi!</i>"
                
    try:
        await bot.send_message(ADMIN_ID, admin_msg, parse_mode="HTML")
    except Exception as e:
        print(f"Failed to send to admin: {e}")
        
    await message.answer("✅ Rahmat! So'rovingiz qabul qilindi. Tez orada siz bilan bog'lanamiz.", reply_markup=reply_main_menu())
    await state.clear()
