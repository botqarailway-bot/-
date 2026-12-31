import os
from dotenv import load_dotenv

load_dotenv()

BOT_TOKEN = os.getenv("BOT_TOKEN", "")
ADMIN_ID = int(os.getenv("ADMIN_ID", "8942851703"))

# Бастапқы баланс
START_BALANCE = 10.0

# Реферал балансы
REFERRAL_REWARD_DEFAULT = 6.5
REFERRAL_REWARD_50 = 7.0
REFERRAL_REWARD_100 = 8.0

# Медиа бағасы
DEFAULT_PHOTO_PRICE = 3.0
DEFAULT_VIDEO_PRICE = 5.0

# Медиа автоматты өшірілу уақыты
MEDIA_DELETE_AFTER = 30 * 60

# Рассылка кідірісі
BROADCAST_DELAY = 0.08

# Қолдайтын тілдер
LANGUAGES = {
    "kk": "🇰🇿 Қазақша",
    "ru": "🇷🇺 Русский",
    "en": "🇬🇧 English",
}

# Қолданушы батырмалары
USER_MENU = {
    "kk": {
        "referral": "👥 Реферал",
        "photo": "📸 Фото",
        "video": "🎬 Видео",
        "back": "⬅️ Артқа",
    },
    "ru": {
        "referral": "👥 Реферал",
        "photo": "📸 Фото",
        "video": "🎬 Видео",
        "back": "⬅️ Назад",
    },
    "en": {
        "referral": "👥 Referral",
        "photo": "📸 Photos",
        "video": "🎬 Videos",
        "back": "⬅️ Back",
    },
}

# Тексеру
if not BOT_TOKEN:
    print("ЕСКЕРТУ: BOT_TOKEN енгізілмеген!")
