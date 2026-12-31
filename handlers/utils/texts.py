# utils/texts.py
# Көптілді мәтіндер

TEXTS = {
    "kz": {
        "choose_lang": "🌐 Тілді таңдаңыз:",
        "ask_age": "🔞 Сіз 18 жасқа толдыңыз ба?",
        "underage": "Өкінішке орай, бұл ботты тек 18 жасқа толғандарға ғана қолдануға рұқсат етілген.",
        "welcome": "🎉 Қош келдіңіз! Сізге 10 тегін баланс берілді.\n\nТөмендегі мәзірден таңдаңыз:",
        "main_menu": "📋 Негізгі мәзір\n\n💰 Сіздің балансыңыз: {balance:.1f}",
        "no_content": "⏳ Жақында шығады... Күте тұрыңыз!",
        "not_enough_balance": "❌ Балансыңыз жеткіліксіз!\n\nФото: {photo_cost} баланс\nВидео: {video_cost} баланс\n\nДостарыңызды шақырып баланс жинаңыз 👇",
        "referral_text": "🔗 Сіздің реферал сілтемеңіз:\n{link}\n\nӘр шақырған досыңыз үшін {reward} баланс аласыз!\n(50+ шақыру → 7, 100+ → 8)\n\nҚазіргі шақырулар: {count}",
        "balance_after": "💰 Қалған баланс: {balance:.1f}",
        "referral_success": "✅ Сіз {name} қолданушысын шақырдыңыз! +{amount} баланс қосылды.\nЖаңа баланс: {balance:.1f}",
        "coming_soon": "⏳ Жақында шығады!",
        "banned": "Сіз бұғатталдыңыз.",
    },
    "ru": {
        "choose_lang": "🌐 Выберите язык:",
        "ask_age": "🔞 Вам уже исполнилось 18 лет?",
        "underage": "К сожалению, этот бот разрешён только лицам старше 18 лет.",
        "welcome": "🎉 Добро пожаловать! Вам начислено 10 бесплатных балансов.\n\nВыберите в меню ниже:",
        "main_menu": "📋 Главное меню\n\n💰 Ваш баланс: {balance:.1f}",
        "no_content": "⏳ Скоро будет... Подождите!",
        "not_enough_balance": "❌ Недостаточно баланса!\n\nФото: {photo_cost} баланс\nВидео: {video_cost} баланс\n\nПриглашайте друзей и зарабатывайте 👇",
        "referral_text": "🔗 Ваша реферальная ссылка:\n{link}\n\nЗа каждого друга вы получаете {reward} баланса!\n(50+ приглашений → 7, 100+ → 8)\n\nСейчас приглашено: {count}",
        "balance_after": "💰 Остаток баланса: {balance:.1f}",
        "referral_success": "✅ Вы пригласили пользователя {name}! +{amount} баланса.\nНовый баланс: {balance:.1f}",
        "coming_soon": "⏳ Скоро будет!",
        "banned": "Вы заблокированы.",
    },
    "en": {
        "choose_lang": "🌐 Choose language:",
        "ask_age": "🔞 Are you 18 years or older?",
        "underage": "Sorry, this bot is only available for users 18+.",
        "welcome": "🎉 Welcome! You received 10 free balance.\n\nChoose from the menu below:",
        "main_menu": "📋 Main menu\n\n💰 Your balance: {balance:.1f}",
        "no_content": "⏳ Coming soon... Please wait!",
        "not_enough_balance": "❌ Not enough balance!\n\nPhoto: {photo_cost} balance\nVideo: {video_cost} balance\n\nInvite friends to earn 👇",
        "referral_text": "🔗 Your referral link:\n{link}\n\nYou get {reward} balance per friend!\n(50+ invites → 7, 100+ → 8)\n\nCurrent invites: {count}",
        "balance_after": "💰 Remaining balance: {balance:.1f}",
        "referral_success": "✅ You invited {name}! +{amount} balance.\nNew balance: {balance:.1f}",
        "coming_soon": "⏳ Coming soon!",
        "banned": "You are banned.",
    },
    "emoji": {
        "choose_lang": "🌐 Тілді таңдаңыз / Choose language:",
        "ask_age": "🔞 18+ ?",
        "underage": "18+ only.",
        "welcome": "🎉 Welcome! +10 balance\n\nMenu:",
        "main_menu": "📋 Menu\n\n💰 Balance: {balance:.1f}",
        "no_content": "⏳ Soon...",
        "not_enough_balance": "❌ Not enough balance\n\nPhoto: {photo_cost}\nVideo: {video_cost}\n\nInvite friends 👇",
        "referral_text": "🔗 Referral:\n{link}\n\nReward: {reward}\nInvites: {count}",
        "balance_after": "💰 Balance: {balance:.1f}",
        "referral_success": "✅ Invited {name}! +{amount}\nBalance: {balance:.1f}",
        "coming_soon": "⏳ Soon!",
        "banned": "Banned.",
    }
}

def t(lang: str, key: str, **kwargs) -> str:
    lang = lang if lang in TEXTS else "kz"
    text = TEXTS.get(lang, TEXTS["kz"]).get(key, TEXTS["kz"].get(key, key))
    try:
        return text.format(**kwargs)
    except Exception:
        return text
