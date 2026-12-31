from aiogram.types import InlineKeyboardMarkup, InlineKeyboardButton
from aiogram.utils.keyboard import InlineKeyboardBuilder

def language_kb() -> InlineKeyboardMarkup:
    builder = InlineKeyboardBuilder()
    builder.row(
        InlineKeyboardButton(text="Қазақша 🇰🇿", callback_data="lang_kz"),
        InlineKeyboardButton(text="Русский 🇷🇺", callback_data="lang_ru")
    )
    builder.row(
        InlineKeyboardButton(text="English 🇬🇧", callback_data="lang_en"),
        InlineKeyboardButton(text="👶🍭", callback_data="lang_emoji")
    )
    return builder.as_markup()

def age_kb() -> InlineKeyboardMarkup:
    builder = InlineKeyboardBuilder()
    builder.row(
        InlineKeyboardButton(text="✅ 18 жастамын", callback_data="age_yes"),
        InlineKeyboardButton(text="❌ 18-ге толмадым", callback_data="age_no")
    )
    return builder.as_markup()

def main_menu_kb(lang: str = "kz") -> InlineKeyboardMarkup:
    builder = InlineKeyboardBuilder()
    # Тілдер
    builder.row(
        InlineKeyboardButton(text="Қазақша 🇰🇿", callback_data="menu_lang_kz"),
        InlineKeyboardButton(text="Русский 🇷🇺", callback_data="menu_lang_ru")
    )
    builder.row(
        InlineKeyboardButton(text="English 🇬🇧", callback_data="menu_lang_en"),
        InlineKeyboardButton(text="👶🍭", callback_data="menu_lang_emoji")
    )
    # Негізгі
    builder.row(
        InlineKeyboardButton(text="🔗 Реферал", callback_data="menu_referral"),
        InlineKeyboardButton(text="📷 Фото жіберу", callback_data="menu_photo"),
        InlineKeyboardButton(text="🎬 Видео жіберу", callback_data="menu_video")
    )
    return builder.as_markup()

def content_type_kb(genre: str) -> InlineKeyboardMarkup:
    builder = InlineKeyboardBuilder()
    builder.row(
        InlineKeyboardButton(text="📷 Фото", callback_data=f"view_photo_{genre}"),
        InlineKeyboardButton(text="🎬 Видео", callback_data=f"view_video_{genre}")
    )
    builder.row(
        InlineKeyboardButton(text="⬅️ Артқа", callback_data="back_to_menu")
    )
    return builder.as_markup()

def after_media_kb(balance: float) -> InlineKeyboardMarkup:
    builder = InlineKeyboardBuilder()
    builder.row(
        InlineKeyboardButton(text=f"💰 Баланс: {balance:.1f}", callback_data="noop")
    )
    builder.row(
        InlineKeyboardButton(text="⬅️ Артқа", callback_data="back_to_menu")
    )
    return builder.as_markup()

def referral_kb(link: str) -> InlineKeyboardMarkup:
    builder = InlineKeyboardBuilder()
    builder.row(
        InlineKeyboardButton(text="🔗 Сілтемені көшіру", url=link)
    )
    builder.row(
        InlineKeyboardButton(text="⬅️ Артқа", callback_data="back_to_menu")
    )
    return builder.as_markup()

def admin_kb() -> InlineKeyboardMarkup:
    builder = InlineKeyboardBuilder()
    builder.row(
        InlineKeyboardButton(text="📊 Статистика", callback_data="admin_stats"),
        InlineKeyboardButton(text="🚫 Бұғаттау", callback_data="admin_ban")
    )
    builder.row(
        InlineKeyboardButton(text="📷/🎬 Контент қосу", callback_data="admin_add_content"),
        InlineKeyboardButton(text="💰 Баға орнату", callback_data="admin_set_cost")
    )
    builder.row(
        InlineKeyboardButton(text="📢 Рассылка", callback_data="admin_broadcast"),
        InlineKeyboardButton(text="🖼 Баннер салу", callback_data="admin_banner")
    )
    builder.row(
        InlineKeyboardButton(text="⬅️ Жабу", callback_data="admin_close")
    )
    return builder.as_markup()

def admin_genre_kb() -> InlineKeyboardMarkup:
    builder = InlineKeyboardBuilder()
    builder.row(
        InlineKeyboardButton(text="Қазақша 🇰🇿", callback_data="admin_genre_kz"),
        InlineKeyboardButton(text="Русский 🇷🇺", callback_data="admin_genre_ru")
    )
    builder.row(
        InlineKeyboardButton(text="English 🇬🇧", callback_data="admin_genre_en"),
        InlineKeyboardButton(text="👶🍭", callback_data="admin_genre_emoji")
    )
    builder.row(
        InlineKeyboardButton(text="⬅️ Артқа", callback_data="admin_back")
    )
    return builder.as_markup()

def admin_media_type_kb(genre: str) -> InlineKeyboardMarkup:
    builder = InlineKeyboardBuilder()
    builder.row(
        InlineKeyboardButton(text="📷 Фото", callback_data=f"admin_type_photo_{genre}"),
        InlineKeyboardButton(text="🎬 Видео", callback_data=f"admin_type_video_{genre}")
    )
    builder.row(
        InlineKeyboardButton(text="⬅️ Артқа", callback_data="admin_add_content")
    )
    return builder.as_markup()

def admin_cost_type_kb() -> InlineKeyboardMarkup:
    builder = InlineKeyboardBuilder()
    builder.row(
        InlineKeyboardButton(text="📷 Фото бағасы", callback_data="admin_cost_photo"),
        InlineKeyboardButton(text="🎬 Видео бағасы", callback_data="admin_cost_video")
    )
    builder.row(
        InlineKeyboardButton(text="⬅️ Артқа", callback_data="admin_back")
    )
    return builder.as_markup()

def back_admin_kb() -> InlineKeyboardMarkup:
    builder = InlineKeyboardBuilder()
    builder.row(
        InlineKeyboardButton(text="⬅️ Админ меню", callback_data="admin_back")
    )
    return builder.as_markup()

def confirm_kb(yes_data: str, no_data: str = "admin_back") -> InlineKeyboardMarkup:
    builder = InlineKeyboardBuilder()
    builder.row(
        InlineKeyboardButton(text="✅ Иә", callback_data=yes_data),
        InlineKeyboardButton(text="❌ Жоқ", callback_data=no_data)
    )
    return builder.as_markup()
