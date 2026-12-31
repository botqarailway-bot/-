
TEXTS = {
    "kk": {
        "choose_language": "🌐 Қош келдіңіз! Тілді таңдаңыз:",
        "age_question": "🔞 Сіз 18 жасқа толдыңыз ба?",
        "age_denied": (
            "Өкінішке орай, бұл ботты тек 18 жасқа "
            "толған адамдар ғана пайдалана алады."
        ),
        "welcome": "Қош келдіңіз! 👋\n\nБіздің ботқа қош келдіңіз.",
        "balance": "💰 Сіздің балансыңыз: {balance}",
        "choose_media": "Қандай контент көргіңіз келеді?",
        "no_media": "⏳ Бұл бөлімге контент жақында қосылады.",
        "not_enough": (
            "❌ Балансыңыз жеткіліксіз.\n"
            "👥 Баланс жинау үшін достарыңызды шақырыңыз."
        ),
        "referral": (
            "👥 Сіздің жеке реферал сілтемеңіз:\n"
            "{link}\n\n"
            "Әр жаңа қолданушы үшін бонус аласыз."
        ),
        "referral_reward": (
            "🎉 Досыңызды шақырдыңыз!\n"
            "💰 Қосылған баланс: {reward}\n"
            "💳 Қазіргі баланс: {balance}"
        ),
        "media_caption": (
            "💰 Қалған баланс: {balance}"
        ),
        "back": "⬅️ Артқа",
        "admin_only": "⛔ Бұл бөлім тек әкімшіге арналған.",
        "admin_panel": "👑 Әкімшілік басқару панелі",
        "media_added": "✅ Контент базаға қосылды.",
        "blocked": "🚫 Сіз бұл ботты пайдалана алмайсыз.",
    },

    "ru": {
        "choose_language": "🌐 Добро пожаловать! Выберите язык:",
        "age_question": "🔞 Вам уже исполнилось 18 лет?",
        "age_denied": (
            "К сожалению, этот бот доступен "
            "только пользователям старше 18 лет."
        ),
        "welcome": "Добро пожаловать! 👋",
        "balance": "💰 Ваш баланс: {balance}",
        "choose_media": "Какой контент вы хотите посмотреть?",
        "no_media": "⏳ Этот раздел скоро пополнится контентом.",
        "not_enough": (
            "❌ Недостаточно баланса.\n"
            "👥 Приглашайте друзей, чтобы получить бонус."
        ),
        "referral": (
            "👥 Ваша реферальная ссылка:\n"
            "{link}\n\n"
            "Получайте бонус за каждого нового пользователя."
        ),
        "referral_reward": (
            "🎉 Вы пригласили друга!\n"
            "💰 Начислено: {reward}\n"
            "💳 Текущий баланс: {balance}"
        ),
        "media_caption": "💰 Остаток баланса: {balance}",
        "back": "⬅️ Назад",
        "admin_only": "⛔ Только для администратора.",
        "admin_panel": "👑 Панель администратора",
        "media_added": "✅ Контент добавлен в базу.",
        "blocked": "🚫 Вы не можете пользоваться этим ботом.",
    },

    "en": {
        "choose_language": "🌐 Welcome! Please choose your language:",
        "age_question": "🔞 Are you 18 years old or older?",
        "age_denied": (
            "Sorry, this bot is available only "
            "to users aged 18 and above."
        ),
        "welcome": "Welcome! 👋",
        "balance": "💰 Your balance: {balance}",
        "choose_media": "What content would you like to view?",
        "no_media": "⏳ Content will be added here soon.",
        "not_enough": (
            "❌ Insufficient balance.\n"
            "👥 Invite friends to earn more balance."
        ),
        "referral": (
            "👥 Your personal referral link:\n"
            "{link}\n\n"
            "Earn bonuses for every new user."
        ),
        "referral_reward": (
            "🎉 You invited a friend!\n"
            "💰 Reward: {reward}\n"
            "💳 Current balance: {balance}"
        ),
        "media_caption": "💰 Remaining balance: {balance}",
        "back": "⬅️ Back",
        "admin_only": "⛔ Administrators only.",
        "admin_panel": "👑 Administrator panel",
        "media_added": "✅ Content added to the database.",
        "blocked": "🚫 You cannot use this bot.",
    }
}


def t(key: str, lang: str = "kk", **kwargs):
    language = TEXTS.get(lang, TEXTS["kk"])
    text = language.get(key, TEXTS["kk"].get(key, key))

    return text.format(**kwargs) if kwargs else text
