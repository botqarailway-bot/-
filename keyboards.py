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


def age_kb(lang: str = "kz") -> InlineKeyboardMarkup:
    texts = {
        "kz": ("✅ 18 жастамын", "❌ 18-ге толмадым"),
        "ru": ("✅ Мне есть 18", "❌ Мне нет 18"),
        "en": ("✅ I am 18+", "❌ I am under 18"),
        "emoji": ("✅ 18+", "❌ <18")
    }
    yes, no = texts.get(lang, texts["kz"])

    builder = InlineKeyboardBuilder()
    builder.row(
        InlineKeyboardButton(text=yes, callback_data="age_yes"),
        InlineKeyboardButton(text=no, callback_data="age_no")
    )
    return builder.as_markup()


def main_menu_kb(lang: str = "kz") -> InlineKeyboardMarkup:
    texts = {
        "kz": ("📷 Фото көру", "🎬 Видео көру", "🔗 Дос шақыру"),
        "ru": ("📷 Смотреть фото", "🎬 Смотреть видео", "🔗 Пригласить друга"),
        "en": ("📷 View photos", "🎬 View videos", "🔗 Invite a friend"),
        "emoji": ("📷 Фото", "🎬 Видео", "🔗 Дос шақыру")
    }
    photo, video, referral = texts.get(lang, texts["kz"])

    builder = InlineKeyboardBuilder()
    builder.row(InlineKeyboardButton(text=photo, callback_data="menu_photo"))
    builder.row(InlineKeyboardButton(text=video, callback_data="menu_video"))
    builder.row(InlineKeyboardButton(text=referral, callback_data="menu_referral"))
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


def after_media_kb(balance: float, lang: str = "kz") -> InlineKeyboardMarkup:
    texts = {
        "kz": ("💰 Баланс: {:.1f}", "⬅️ Артқа"),
        "ru": ("💰 Баланс: {:.1f}", "⬅️ Назад"),
        "en": ("💰 Balance: {:.1f}", "⬅️ Back"),
        "emoji": ("💰 {:.1f}", "⬅️")
    }
    balance_text, back_text = texts.get(lang, texts["kz"])

    builder = InlineKeyboardBuilder()
    builder.row(
        InlineKeyboardButton(
            text=balance_text.format(balance),
            callback_data="noop"
        )
    )
    builder.row(
        InlineKeyboardButton(text=back_text, callback_data="back_to_menu")
    )
    return builder.as_markup()


def referral_kb(link: str, lang: str = "kz") -> InlineKeyboardMarkup:
    labels = {
        "kz": ("🔗 Сілтемені ашу", "⬅️ Артқа"),
        "ru": ("🔗 Открыть ссылку", "⬅️ Назад"),
        "en": ("🔗 Open link", "⬅️ Back"),
        "emoji": ("🔗 Ссылка", "⬅️")
    }
    link_text, back_text = labels.get(lang, labels["kz"])

    builder = InlineKeyboardBuilder()
    builder.row(
        InlineKeyboardButton(text=link_text, url=link)
    )
    builder.row(
        InlineKeyboardButton(text=back_text, callback_data="back_to_menu")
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
