
import logging

from aiogram import Router, F
from aiogram.types import CallbackQuery, Message
from aiogram.filters import CommandStart
from aiogram.fsm.context import FSMContext

import database as db
from keyboards.user import (
    language_keyboard,
    age_keyboard,
    main_menu_keyboard,
    back_keyboard,
)
from utils.texts import t
from utils.balance import (
    get_user_balance,
    get_media_price,
    purchase_media,
    reward_referrer,
)
from utils.cleanup import schedule_deletion

router = Router()
logger = logging.getLogger(__name__)


@router.message(CommandStart())
async def start_handler(message: Message, state: FSMContext):
    await state.clear()

    user_id = message.from_user.id
    args = message.text.split(maxsplit=1)
    referral_id = None

    if len(args) > 1:
        payload = args[1].strip()
        if payload.startswith("ref_"):
            try:
                referral_id = int(payload[4:])
            except ValueError:
                referral_id = None

    user = await db.get_user(user_id)

    if user and (user["blocked"] or user["age_denied"]):
        return

    if not user:
        await db.add_user(user_id, referral_id)
    elif user.get("referred_by") is None and referral_id:
        if referral_id != user_id:
            async with db.connect() as conn:
                await conn.execute(
                    "UPDATE users SET referred_by = ? WHERE user_id = ?",
                    (referral_id, user_id),
                )
                await conn.commit()

    user = await db.get_user(user_id)

    if user and user["age_verified"]:
        lang = user["language"] or "kk"
        await message.answer(
            t("welcome", lang),
            reply_markup=main_menu_keyboard(lang),
        )
        return

    await message.answer(
        t("choose_language", "kk"),
        reply_markup=language_keyboard(),
    )


@router.callback_query(F.data.startswith("lang_"))
async def language_handler(callback: CallbackQuery):
    lang = callback.data.replace("lang_", "")

    if lang not in ("kk", "ru", "en"):
        await callback.answer("Қате тіл таңдалды.", show_alert=True)
        return

    await db.set_language(callback.from_user.id, lang)

    await callback.message.edit_text(
        t("age_question", lang),
        reply_markup=age_keyboard(lang),
    )
    await callback.answer()


@router.callback_query(F.data.startswith("change_"))
async def change_language_handler(callback: CallbackQuery):
    lang = callback.data.replace("change_", "")

    if lang not in ("kk", "ru", "en"):
        await callback.answer()
        return

    await db.set_language(callback.from_user.id, lang)
    user = await db.get_user(callback.from_user.id)

    if user and user["age_verified"]:
        await callback.message.edit_text(
            t("welcome", lang),
            reply_markup=main_menu_keyboard(lang),
        )
    else:
        await callback.message.edit_text(
            t("age_question", lang),
            reply_markup=age_keyboard(lang),
        )

    await callback.answer()


@router.callback_query(F.data == "age_yes")
async def age_yes_handler(callback: CallbackQuery):
    user_id = callback.from_user.id
    user = await db.get_user(user_id)

    if not user or user["blocked"] or user["age_denied"]:
        await callback.answer("Қол жеткізу шектелген.", show_alert=True)
        return

    await db.verify_age(user_id)

    user = await db.get_user(user_id)
    lang = user["language"] or "kk"

    # Реферал сыйақысын жас растағаннан кейін ғана беру
    if user.get("referred_by"):
        await reward_referrer(user["referred_by"], user_id)

    await callback.message.edit_text(
        t("welcome", lang),
        reply_markup=main_menu_keyboard(lang),
    )
    await callback.answer()


@router.callback_query(F.data == "age_no")
async def age_no_handler(callback: CallbackQuery):
    user_id = callback.from_user.id
    await db.deny_age(user_id)

    user = await db.get_user(user_id)
    lang = user["language"] if user else "kk"

    await callback.message.edit_text(t("age_denied", lang))
    await callback.answer()


@router.callback_query(F.data == "open_photo")
async def open_photo_handler(callback: CallbackQuery):
    await show_media(callback, "photo")


@router.callback_query(F.data == "open_video")
async def open_video_handler(callback: CallbackQuery):
    await show_media(callback, "video")


async def show_media(callback: CallbackQuery, media_type: str):
    user_id = callback.from_user.id
    user = await db.get_user(user_id)

    if not user or user["blocked"] or user["age_denied"] or not user["age_verified"]:
        await callback.answer("Қол жеткізу жоқ.", show_alert=True)
        return

    lang = user["language"] or "kk"
    media = await db.get_media(media_type, lang)

    if not media:
        await callback.message.answer(
            t("no_media", lang),
        )
        await callback.answer()
        return

    price = await get_media_price(media_type)
    balance = await get_user_balance(user_id)

    if balance < price:
        await callback.answer(
            t("not_enough", lang),
            show_alert=True,
        )
        return

    sent_count = 0

    for item in media:
        # Әр медиа үшін бөлек төлем
        purchased = await purchase_media(user_id, media_type)

        if not purchased:
            break

        try:
            new_balance = await get_user_balance(user_id)
            caption = t(
                "media_caption",
                lang,
                balance=new_balance,
                price=price,
            )

            if media_type == "photo":
                sent = await callback.message.answer_photo(
                    item["file_id"],
                    caption=caption,
                )
            else:
                sent = await callback.message.answer_video(
                    item["file_id"],
                    caption=caption,
                )

            schedule_deletion(
                callback.bot,
                user_id,
                callback.message.chat.id,
                sent.message_id,
            )
            sent_count += 1

        except Exception:
            logger.exception("Медиа жіберу қатесі: %s", item["id"])

    if sent_count == 0:
        await callback.message.answer(t("no_media", lang))
    else:
        balance = await get_user_balance(user_id)
        await callback.message.answer(
            t("balance", lang, balance=balance),
        )

    await callback.answer()


@router.callback_query(F.data == "back_menu")
async def back_menu_handler(callback: CallbackQuery):
    user = await db.get_user(callback.from_user.id)

    if not user or user["blocked"] or user["age_denied"] or not user["age_verified"]:
        await callback.answer("Қол жеткізу жоқ.", show_alert=True)
        return

    lang = user["language"] or "kk"

    await callback.message.edit_text(
        t("welcome", lang),
        reply_markup=main_menu_keyboard(lang),
    )
    await callback.answer()


@router.callback_query(F.data == "referral")
async def referral_handler(callback: CallbackQuery):
    user = await db.get_user(callback.from_user.id)

    if not user or user["blocked"] or user["age_denied"] or not user["age_verified"]:
        await callback.answer("Қол жеткізу жоқ.", show_alert=True)
        return

    lang = user["language"] or "kk"

    await callback.message.edit_text(
        t("referral", lang),
        reply_markup=back_keyboard(lang),
    )
    await callback.answer()


@router.message()
async def unknown_message_handler(message: Message):
    user = await db.get_user(message.from_user.id)

    if not user or user["blocked"] or user["age_denied"] or not user["age_verified"]:
        return

    lang = user["language"] or "kk"

    await message.answer(
        t("choose_media", lang),
        reply_markup=main_menu_keyboard(lang),
    )
