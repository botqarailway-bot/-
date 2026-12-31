
from aiogram.types import InlineKeyboardMarkup, InlineKeyboardButton


def language_keyboard():
    return InlineKeyboardMarkup(inline_keyboard=[
        [
            InlineKeyboardButton(
                text="🇰🇿 Қазақша",
                callback_data="lang_kk"
            )
        ],
        [
            InlineKeyboardButton(
                text="🇷🇺 Русский",
                callback_data="lang_ru"
            )
        ],
        [
            InlineKeyboardButton(
                text="🇬🇧 English",
                callback_data="lang_en"
            )
        ]
    ])


def age_keyboard(lang="kk"):
    texts = {
        "kk": ["18-ге толдым", "18-ге толмадым"],
        "ru": ["Мне есть 18 лет", "Мне нет 18 лет"],
        "en": ["I am 18 or older", "I am under 18"]
    }

    yes, no = texts.get(lang, texts["kk"])

    return InlineKeyboardMarkup(inline_keyboard=[
        [
            InlineKeyboardButton(
                text="✅ " + yes,
                callback_data="age_yes"
            )
        ],
        [
            InlineKeyboardButton(
                text="👶 " + no,
                callback_data="age_no"
            )
        ]
    ])


def main_menu_keyboard(lang="kk"):
    texts = {
        "kk": [
            "👥 Реферал",
            "📸 Фото жіберу",
            "🎬 Видео жіберу"
        ],
        "ru": [
            "👥 Реферал",
            "📸 Смотреть фото",
            "🎬 Смотреть видео"
        ],
        "en": [
            "👥 Referral",
            "📸 View photos",
            "🎬 View videos"
        ]
    }

    buttons = texts.get(lang, texts["kk"])

    return InlineKeyboardMarkup(inline_keyboard=[
        [
            InlineKeyboardButton(
                text="🇰🇿 Қазақша",
                callback_data="change_kk"
            ),
            InlineKeyboardButton(
                text="🇷🇺 Русский",
                callback_data="change_ru"
            ),
            InlineKeyboardButton(
                text="🇬🇧 English",
                callback_data="change_en"
            )
        ],
        [
            InlineKeyboardButton(
                text="👶 🍭",
                callback_data="adult_info"
            )
        ],
        [
            InlineKeyboardButton(
                text=buttons[0],
                callback_data="referral"
            )
        ],
        [
            InlineKeyboardButton(
                text=buttons[1],
                callback_data="open_photo"
            )
        ],
        [
            InlineKeyboardButton(
                text=buttons[2],
                callback_data="open_video"
            )
        ]
    ])


def media_menu_keyboard(lang="kk"):
    texts = {
        "kk": ["📸 Фото", "🎬 Видео", "⬅️ Артқа"],
        "ru": ["📸 Фото", "🎬 Видео", "⬅️ Назад"],
        "en": ["📸 Photos", "🎬 Videos", "⬅️ Back"]
    }

    photo, video, back = texts.get(lang, texts["kk"])

    return InlineKeyboardMarkup(inline_keyboard=[
        [
            InlineKeyboardButton(
                text=photo,
                callback_data="open_photo"
            )
        ],
        [
            InlineKeyboardButton(
                text=video,
                callback_data="open_video"
            )
        ],
        [
            InlineKeyboardButton(
                text=back,
                callback_data="back_menu"
            )
        ]
    ])


def back_keyboard(lang="kk"):
    texts = {
        "kk": "⬅️ Артқа",
        "ru": "⬅️ Назад",
        "en": "⬅️ Back"
    }

    return InlineKeyboardMarkup(inline_keyboard=[
        [
            InlineKeyboardButton(
                text=texts.get(lang, texts["kk"]),
                callback_data="back_menu"
            )
        ]
    ])


def referral_keyboard(lang="kk"):
    texts = {
        "kk": "⬅️ Артқа",
        "ru": "⬅️ Назад",
        "en": "⬅️ Back"
    }

    return InlineKeyboardMarkup(inline_keyboard=[
        [
            InlineKeyboardButton(
                text=texts.get(lang, texts["kk"]),
                callback_data="back_menu"
            )
        ]
    ])
