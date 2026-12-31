
import asyncio
from aiogram import Router, F, Bot
from aiogram.types import Message, CallbackQuery
from aiogram.filters import CommandStart, CommandObject
from aiogram.fsm.context import FSMContext
from aiogram.exceptions import TelegramBadRequest

import database as db
from keyboards import (
    language_kb, age_kb, main_menu_kb,
    after_media_kb, referral_kb
)
from handlers.utils.texts import t
from config import START_BALANCE, MEDIA_DELETE_AFTER, ADMIN_ID

router = Router()


async def safe_delete(bot: Bot, chat_id: int, message_id: int):
    try:
        await bot.delete_message(chat_id, message_id)
    except Exception:
        pass


async def clear_user_history(bot: Bot, user_id: int):
    ids = await db.get_message_ids(user_id)
    for mid in ids:
        await safe_delete(bot, user_id, mid)
    await db.clear_message_ids(user_id)


async def send_and_track(bot: Bot, user_id: int, text: str = None, reply_markup=None, **kwargs):
    msg = await bot.send_message(
        user_id, text, reply_markup=reply_markup, **kwargs
    )
    await db.save_message_id(user_id, msg.message_id)
    return msg


async def delete_previous_and_send(bot: Bot, user_id: int, text: str = None, reply_markup=None, **kwargs):
    await clear_user_history(bot, user_id)
    return await send_and_track(
        bot, user_id, text=text, reply_markup=reply_markup, **kwargs
    )


async def show_main_menu(bot: Bot, user_id: int):
    user = await db.get_user(user_id)

    if not user or not user.get("is_18") or await db.is_user_blocked(user_id):
        return

    lang = user.get("language") or "kz"
    balance = user.get("balance") or 0
    text = t(lang, "main_menu", balance=balance)

    banner = await db.get_banner()
    await clear_user_history(bot, user_id)

    if banner and banner.get("file_id"):
        try:
            if banner["media_type"] == "photo":
                msg = await bot.send_photo(
                    user_id,
                    banner["file_id"],
                    caption=banner.get("text") or text,
                    reply_markup=main_menu_kb(lang)
                )
            else:
                msg = await bot.send_video(
                    user_id,
                    banner["file_id"],
                    caption=banner.get("text") or text,
                    reply_markup=main_menu_kb(lang)
                )

            await db.save_message_id(user_id, msg.message_id)
            return
        except Exception:
            pass

    await send_and_track(
        bot, user_id, text=text,
        reply_markup=main_menu_kb(lang)
    )


@router.message(CommandStart())
async def cmd_start(
    message: Message,
    bot: Bot,
    command: CommandObject,
    state: FSMContext
):
    await state.clear()

    user_id = message.from_user.id
    username = message.from_user.username

    if await db.is_user_blocked(user_id):
        await clear_user_history(bot, user_id)
        return

    user = await db.get_user(user_id)

    referrer_id = None
    if command.args and command.args.startswith("ref_"):
        try:
            referrer_id = int(command.args.split("_")[1])
            if referrer_id == user_id:
                referrer_id = None
        except Exception:
            referrer_id = None

    if not user:
        await db.create_user(user_id, username, referrer_id)
        user = await db.get_user(user_id)

    if user.get("is_underage"):
        await clear_user_history(bot, user_id)
        return

    lang = user.get("language")

    # Тілді тек бірінші рет таңдатады
    if not lang:
        await delete_previous_and_send(
            bot, user_id,
            text=t("kz", "choose_lang"),
            reply_markup=language_kb()
        )
        return

    # Жасы әлі расталмаса, тек жасын сұрайды
    if not user.get("is_18"):
        await delete_previous_and_send(
            bot, user_id,
            text=t(lang, "ask_age"),
            reply_markup=age_kb(lang)
        )
        return

    await show_main_menu(bot, user_id)


@router.callback_query(F.data.startswith("lang_"))
async def on_language(callback: CallbackQuery, bot: Bot):
    await callback.answer()

    user_id = callback.from_user.id

    if await db.is_user_blocked(user_id):
        return

    lang_code = callback.data.split("_", 1)[1]

    if lang_code not in ("kz", "ru", "en", "emoji"):
        return

    await db.update_user(user_id, language=lang_code)

    text = t(lang_code, "ask_age")

    try:
        await callback.message.edit_text(
            text,
            reply_markup=age_kb(lang_code)
        )
    except TelegramBadRequest:
        await delete_previous_and_send(
            bot, user_id,
            text=text,
            reply_markup=age_kb(lang_code)
        )


@router.callback_query(F.data == "age_yes")
async def on_age_yes(callback: CallbackQuery, bot: Bot):
    await callback.answer()

    user_id = callback.from_user.id
    user = await db.get_user(user_id)

    if not user or await db.is_user_blocked(user_id):
        return

    if not user.get("language"):
        await callback.answer(
            "Алдымен тілді таңдаңыз",
            show_alert=True
        )
        return

    await db.update_user(
        user_id,
        is_18=1,
        is_underage=0
    )

    current_balance = user.get("balance") or 0

    if current_balance < START_BALANCE:
        await db.update_user(user_id, balance=START_BALANCE)

    # Реферал сыйақысы
    referrer_id = user.get("referrer_id")

    if referrer_id:
        referrer = await db.get_user(referrer_id)

        if (
            referrer
            and referrer.get("is_18")
            and not await db.is_user_blocked(referrer_id)
        ):
            reward = await db.get_referral_reward(
                referrer.get("referrals_count", 0)
            )

            await db.add_balance(referrer_id, reward)
            await db.increment_referrals(referrer_id)

            try:
                name = callback.from_user.first_name or "User"
                ref_lang = referrer.get("language") or "kz"
                new_bal = (referrer.get("balance") or 0) + reward

                await bot.send_message(
                    referrer_id,
                    t(
                        ref_lang,
                        "referral_success",
                        name=name,
                        amount=reward,
                        balance=new_bal
                    )
                )
            except Exception:
                pass

    await show_main_menu(bot, user_id)


@router.callback_query(F.data == "age_no")
async def on_age_no(callback: CallbackQuery, bot: Bot):
    await callback.answer()

    user_id = callback.from_user.id
    user = await db.get_user(user_id)
    lang = (user.get("language") if user else "kz") or "kz"

    await db.update_user(
        user_id,
        is_underage=1,
        is_18=0
    )

    text = t(lang, "underage")

    try:
        await callback.message.edit_text(text, reply_markup=None)
    except Exception:
        await bot.send_message(user_id, text)

    await asyncio.sleep(1)
    await clear_user_history(bot, user_id)


async def process_media(
    callback: CallbackQuery,
    bot: Bot,
    media_type: str
):
    user_id = callback.from_user.id

    if await db.is_user_blocked(user_id):
        await callback.answer()
        return

    user = await db.get_user(user_id)

    if not user or not user.get("is_18"):
        await callback.answer("Алдымен /start басыңыз", show_alert=True)
        return

    lang = user.get("language") or "kz"
    balance = user.get("balance") or 0

    if media_type == "photo":
        cost = await db.get_photo_cost()
    else:
        cost = await db.get_video_cost()

    if balance < cost:
        await callback.answer()

        photo_cost = await db.get_photo_cost()
        video_cost = await db.get_video_cost()

        me = await bot.get_me()
        link = f"https://t.me/{me.username}?start=ref_{user_id}"

        text = t(
            lang,
            "not_enough_balance",
            photo_cost=photo_cost,
            video_cost=video_cost
        )

        text += f"\n\n🔗 {link}"

        await delete_previous_and_send(
            bot, user_id,
            text=text,
            reply_markup=referral_kb(link, lang)
        )
        return

    # Контент тілге және түрге сәйкес алынады
    content = await db.get_random_content(lang, media_type)

    if not content:
        await callback.answer()

        await delete_previous_and_send(
            bot, user_id,
            text=t(lang, "no_content"),
            reply_markup=main_menu_kb(lang)
        )
        return

    success = await db.deduct_balance(user_id, cost)

    if not success:
        await callback.answer(
            "Баланс жеткіліксіз",
            show_alert=True
        )
        return

    await callback.answer()

    new_balance = balance - cost

    await clear_user_history(bot, user_id)

    caption = (
        content.get("caption")
        or t(lang, "balance_after", balance=new_balance)
    )

    markup = after_media_kb(new_balance, lang)

    try:
        if media_type == "photo":
            msg = await bot.send_photo(
                user_id,
                content["file_id"],
                caption=caption,
                reply_markup=markup
            )
        else:
            msg = await bot.send_video(
                user_id,
                content["file_id"],
                caption=caption,
                reply_markup=markup
            )

        await db.save_message_id(user_id, msg.message_id)

        async def auto_delete():
            await asyncio.sleep(MEDIA_DELETE_AFTER)
            await safe_delete(bot, user_id, msg.message_id)

        asyncio.create_task(auto_delete())

    except Exception:
        await db.add_balance(user_id, cost)

        await send_and_track(
            bot, user_id,
            text=t(lang, "coming_soon"),
            reply_markup=main_menu_kb(lang)
        )


@router.callback_query(F.data == "menu_photo")
async def on_menu_photo(callback: CallbackQuery, bot: Bot):
    await process_media(callback, bot, "photo")


@router.callback_query(F.data == "menu_video")
async def on_menu_video(callback: CallbackQuery, bot: Bot):
    await process_media(callback, bot, "video")


@router.callback_query(F.data == "menu_referral")
async def on_referral(callback: CallbackQuery, bot: Bot):
    await callback.answer()

    user_id = callback.from_user.id

    if await db.is_user_blocked(user_id):
        return

    user = await db.get_user(user_id)

    if not user:
        return

    lang = user.get("language") or "kz"

    me = await bot.get_me()
    link = f"https://t.me/{me.username}?start=ref_{user_id}"

    reward = await db.get_referral_reward(
        user.get("referrals_count", 0)
    )

    count = user.get("referrals_count", 0)

    text = t(
        lang,
        "referral_text",
        link=link,
        reward=reward,
        count=count
    )

    await delete_previous_and_send(
        bot, user_id,
        text=text,
        reply_markup=referral_kb(link, lang)
    )


@router.callback_query(F.data == "back_to_menu")
async def on_back_to_menu(callback: CallbackQuery, bot: Bot):
    await callback.answer()

    user_id = callback.from_user.id

    if await db.is_user_blocked(user_id):
        return

    await show_main_menu(bot, user_id)


@router.callback_query(F.data == "noop")
async def on_noop(callback: CallbackQuery):
    await callback.answer()


@router.message(F.text)
async def ignore_text(message: Message, bot: Bot):
    user_id = message.from_user.id

    if await db.is_user_blocked(user_id):
        await clear_user_history(bot, user_id)
        return

    if user_id != ADMIN_ID:
        return
