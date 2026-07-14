from aiogram.types import InlineKeyboardMarkup, InlineKeyboardButton, ReplyKeyboardMarkup, KeyboardButton
from config import CONTACT_USERNAME

def reply_main_menu() -> ReplyKeyboardMarkup:
    kb = ReplyKeyboardMarkup(keyboard=[
        [KeyboardButton(text="📞 Buyurtma berish")],
        [KeyboardButton(text="🤖 Bot turlari"), KeyboardButton(text="💰 Narxlar")],
        [KeyboardButton(text="📂 Namunalar"), KeyboardButton(text="ℹ️ Batafsil ma'lumot")],
        [KeyboardButton(text="👨‍💻 Biz bilan aloqa")]
    ], resize_keyboard=True)
    return kb

def main_menu_kb() -> InlineKeyboardMarkup:
    kb = InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="🤖 Bot turlari", callback_data="btn_bot_types"),
         InlineKeyboardButton(text="💰 Narxlar", callback_data="btn_prices")],
        [InlineKeyboardButton(text="📂 Namunalar", callback_data="btn_examples"),
         InlineKeyboardButton(text="ℹ️ Batafsil ma'lumot", callback_data="btn_details")],
        [InlineKeyboardButton(text="📞 Buyurtma berish", callback_data="btn_order")],
        [InlineKeyboardButton(text="👤 Men bilan bog'lanish", url=f"https://t.me/{CONTACT_USERNAME}")]
    ])
    return kb

def cancel_order_kb() -> InlineKeyboardMarkup:
    kb = InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="❌ Bekor qilish", callback_data="btn_cancel")]
    ])
    return kb

def skip_budget_kb() -> InlineKeyboardMarkup:
    kb = InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="➡️ O'tkazib yuborish", callback_data="btn_skip_budget")],
        [InlineKeyboardButton(text="❌ Bekor qilish", callback_data="btn_cancel")]
    ])
    return kb
    
def admin_panel_kb() -> InlineKeyboardMarkup:
    kb = InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="💸 Narxlarni boshqarish", callback_data="admin_prices")],
        [InlineKeyboardButton(text="📁 Namunalarni boshqarish", callback_data="admin_examples")],
        [InlineKeyboardButton(text="📋 Buyurtmalar tarixi", callback_data="admin_orders")]
    ])
    return kb

def admin_prices_kb() -> InlineKeyboardMarkup:
    kb = InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="➕ Yangi narx qo'shish", callback_data="admin_add_price")],
        [InlineKeyboardButton(text="🗑 Narxni o'chirish", callback_data="admin_del_price")],
        [InlineKeyboardButton(text="⬅️ Orqaga", callback_data="admin_back")]
    ])
    return kb

def admin_examples_kb() -> InlineKeyboardMarkup:
    kb = InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="➕ Yangi namuna qo'shish", callback_data="admin_add_example")],
        [InlineKeyboardButton(text="🗑 Namunani o'chirish", callback_data="admin_del_example")],
        [InlineKeyboardButton(text="⬅️ Orqaga", callback_data="admin_back")]
    ])
    return kb
