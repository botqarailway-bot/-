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
    media_menu_keyboard,
    back_keyboard,
)
from utils.texts import t
from utils.balance import get_user_balance

router = Router()
logger = logging.getLogger(__name__)


@router.message(CommandStart())
async def start_handler(message: Message, state: FSMContext):
    await state.clear()

    user_id = message.from_user.id
    user = await db.get_user(user_id)

    if user and (user["blocked"] or not user["age_verified"] and user.get("age_denied", 0)):
        return

    if not user:
        await db.add_user(user_id)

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

    if user and user["blocked"]:
        await callback.answer("Қол жеткізу шектелген.", show_alert=True)
        return

    await db.verify_age(user_id)

    user = await db.get_user(user_id)
    lang = user["language"] or "kk"

    await callback.message.edit_text(
        t("welcome", lang),
        reply_markup=main_menu_keyboard(lang),
    )
    await callback.answer()


@router.callback_query(F.data == "age_no")
async def age_no_handler(callback: CallbackQuery):
    user_id = callback.from_user.id

    await db.block_user(user_id)

    user = await db.get_user(user_id)
    lang = user["language"] if user else "kk"

    await callback.message.edit_text(
        t("age_denied", lang),
    )
    await callback.answer()


@router.callback_query(F.data == "open_photo")
async def open_photo_handler(callback: CallbackQuery):
    await show_media(callback, "photo")


@router.callback_query(F.data == "open_video")
async def open_video_handler(callback: CallbackQuery):
    await show_media(callback, "video")


async def show_media(callback: CallbackQuery, media_type: str):
    user = await db.get_user(callback.from_user.id)

    if not user or user["blocked"] or not user["age_verified"]:
        await callback.answer("Қол жеткізу жоқ.", show_alert=True)
        return

    lang = user["language"] or "kk"

    media = await db.get_media(media_type, lang)

    if not media:
        await callback.message.edit_text(
            t("no_media", lang),
            reply_markup=back_keyboard(lang),
        )
        await callback.answer()
        return

    balance = await get_user_balance(callback.from_user.id)
    price = await db.get_price(media_type)

    for item in media:
        try:
            caption = t(
                "media_caption",
                lang,
                balance=balance,
                price=price,
            )

            if media_type == "photo":
                sent = await callback.message.answer_photo(
                    item["file_id"],
                    caption=caption,
                    reply_markup=back_keyboard(lang),
                )
            else:
                sent = await callback.message.answer_video(
                    item["file_id"],
                    caption=caption,
                    reply_markup=back_keyboard(lang),
                )

        except Exception:
            logger.exception("Медиа жіберу қатесі: %s", item["id"])

    await callback.answer()


@router.callback_query(F.data == "back_menu")
async def back_menu_handler(callback: CallbackQuery):
    user = await db.get_user(callback.from_user.id)

    if not user or user["blocked"] or not user["age_verified"]:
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

    if not user or user["blocked"] or not user["age_verified"]:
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

    if not user or user["blocked"] or not user["age_verified"]:
        return

    lang = user["language"] or "kk"

    await message.answer(
        t("choose_media", lang),
        reply_markup=main_menu_keyboard(lang),
    )
