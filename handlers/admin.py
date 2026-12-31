
from aiogram.types import InlineKeyboardMarkup, InlineKeyboardButton


def admin_keyboard():
    return InlineKeyboardMarkup(inline_keyboard=[
        [
            InlineKeyboardButton(
                text="📤 Медиа қосу",
                callback_data="admin_add_media"
            )
        ],
        [
            InlineKeyboardButton(
                text="💰 Баланс бағасын өзгерту",
                callback_data="admin_prices"
            )
        ],
        [
            InlineKeyboardButton(
                text="📊 Статистика",
                callback_data="admin_stats"
            )
        ],
        [
            InlineKeyboardButton(
                text="🚫 Қолданушыны бұғаттау",
                callback_data="admin_block"
            )
        ],
        [
            InlineKeyboardButton(
                text="📢 Рассылка",
                callback_data="admin_broadcast"
            )
        ],
        [
            InlineKeyboardButton(
                text="🖼 Баннерді өзгерту",
                callback_data="admin_banner"
            )
        ],
        [
            InlineKeyboardButton(
                text="⬅️ Қолданушы мәзірі",
                callback_data="back_menu"
            )
        ]
    ])


def admin_media_type_keyboard():
    return InlineKeyboardMarkup(inline_keyboard=[
        [
            InlineKeyboardButton(
                text="📸 Фото",
                callback_data="admin_type_photo"
            ),
            InlineKeyboardButton(
                text="🎬 Видео",
                callback_data="admin_type_video"
            )
        ],
        [
            InlineKeyboardButton(
                text="⬅️ Артқа",
                callback_data="admin_home"
            )
        ]
    ])


def admin_language_keyboard():
    return InlineKeyboardMarkup(inline_keyboard=[
        [
            InlineKeyboardButton(
                text="🇰🇿 Қазақша",
                callback_data="admin_lang_kk"
            )
        ],
        [
            InlineKeyboardButton(
                text="🇷🇺 Русский",
                callback_data="admin_lang_ru"
            )
        ],
        [
            InlineKeyboardButton(
                text="🇬🇧 English",
                callback_data="admin_lang_en"
            )
        ]
    ])


def admin_price_keyboard():
    return InlineKeyboardMarkup(inline_keyboard=[
        [
            InlineKeyboardButton(
                text="📸 Фото бағасы",
                callback_data="admin_price_photo"
            )
        ],
        [
            InlineKeyboardButton(
                text="🎬 Видео бағасы",
                callback_data="admin_price_video"
            )
        ],
        [
            InlineKeyboardButton(
                text="⬅️ Артқа",
                callback_data="admin_home"
            )
        ]
    ])


def admin_confirm_keyboard():
    return InlineKeyboardMarkup(inline_keyboard=[
        [
            InlineKeyboardButton(
                text="✅ Растау",
                callback_data="admin_confirm"
            ),
            InlineKeyboardButton(
                text="❌ Бас тарту",
                callback_data="admin_cancel"
            )
        ]
    ])
