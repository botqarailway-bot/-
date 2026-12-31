
import asyncio
from aiogram import Router, F, Bot
from aiogram.types import Message, CallbackQuery
from aiogram.filters import Command
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup
from aiogram.exceptions import TelegramBadRequest, TelegramRetryAfter, TelegramForbiddenError

import database as db
from keyboards import (
    admin_kb, admin_genre_kb, admin_media_type_kb,
    admin_cost_type_kb, back_admin_kb, confirm_kb
)
from config import ADMIN_ID

router = Router()


class AdminStates(StatesGroup):
    waiting_ban_id = State()
    waiting_cost_value = State()
    waiting_content = State()
    waiting_broadcast = State()
    waiting_banner_media = State()
    waiting_banner_text = State()


def is_admin(user_id: int) -> bool:
    return user_id == ADMIN_ID


@router.message(Command("admin"))
async def cmd_admin(message: Message, state: FSMContext):
    if not is_admin(message.from_user.id):
        return
    await state.clear()
    await message.answer("🛠 Админ панелі:", reply_markup=admin_kb())


@router.callback_query(F.data == "admin_back")
async def admin_back(callback: CallbackQuery, state: FSMContext):
    if not is_admin(callback.from_user.id):
        return
    await callback.answer()
    await state.clear()
    try:
        await callback.message.edit_text(
            "🛠 Админ панелі:",
            reply_markup=admin_kb()
        )
    except Exception:
        await callback.message.answer(
            "🛠 Админ панелі:",
            reply_markup=admin_kb()
        )


@router.callback_query(F.data == "admin_close")
async def admin_close(callback: CallbackQuery, state: FSMContext):
    if not is_admin(callback.from_user.id):
        return
    await callback.answer()
    await state.clear()
    try:
        await callback.message.delete()
    except Exception:
        await callback.message.edit_text("Жабылды.")


@router.callback_query(F.data == "admin_stats")
async def admin_stats(callback: CallbackQuery):
    if not is_admin(callback.from_user.id):
        return
    await callback.answer()

    stats = await db.get_stats()
    text = (
        f"📊 Статистика\n\n"
        f"👥 Барлық қолданушылар: {stats['total']}\n"
        f"🚫 Бұғатталған / underage: {stats['blocked']}\n"
        f"✅ Белсенді (18+): {stats['active']}\n"
        f"📁 Контент саны: {stats['content']}"
    )

    try:
        await callback.message.edit_text(
            text,
            reply_markup=back_admin_kb()
        )
    except Exception:
        await callback.message.answer(
            text,
            reply_markup=back_admin_kb()
        )


# Бұғаттау
@router.callback_query(F.data == "admin_ban")
async def admin_ban_start(callback: CallbackQuery, state: FSMContext):
    if not is_admin(callback.from_user.id):
        return

    await callback.answer()
    await state.set_state(AdminStates.waiting_ban_id)

    try:
        await callback.message.edit_text(
            "🚫 Бұғаттау үшін қолданушы ID-сын жіберіңіз:",
            reply_markup=back_admin_kb()
        )
    except Exception:
        await callback.message.answer(
            "🚫 Бұғаттау үшін қолданушы ID-сын жіберіңіз:",
            reply_markup=back_admin_kb()
        )


@router.message(AdminStates.waiting_ban_id)
async def admin_ban_process(message: Message, bot: Bot, state: FSMContext):
    if not is_admin(message.from_user.id):
        return

    try:
        target_id = int(message.text.strip())
    except (ValueError, AttributeError):
        await message.answer("Қате ID. Сан жіберіңіз.")
        return

    await db.ban_user(target_id)

    ids = await db.get_message_ids(target_id)
    for mid in ids:
        try:
            await bot.delete_message(target_id, mid)
        except Exception:
            pass

    await db.clear_message_ids(target_id)
    await state.clear()

    await message.answer(
        f"✅ Қолданушы {target_id} бұғатталды. Тарих өшірілді.",
        reply_markup=admin_kb()
    )


# Баға орнату
@router.callback_query(F.data == "admin_set_cost")
async def admin_set_cost(callback: CallbackQuery, state: FSMContext):
    if not is_admin(callback.from_user.id):
        return

    await callback.answer()
    await state.clear()

    photo_c = await db.get_photo_cost()
    video_c = await db.get_video_cost()

    text = (
        f"💰 Қазіргі бағалар:\n"
        f"📷 Фото: {photo_c}\n"
        f"🎬 Видео: {video_c}\n\n"
        f"Не өзгертеміз?"
    )

    try:
        await callback.message.edit_text(
            text,
            reply_markup=admin_cost_type_kb()
        )
    except Exception:
        await callback.message.answer(
            text,
            reply_markup=admin_cost_type_kb()
        )


@router.callback_query(F.data.in_({"admin_cost_photo", "admin_cost_video"}))
async def admin_cost_choose(callback: CallbackQuery, state: FSMContext):
    if not is_admin(callback.from_user.id):
        return

    await callback.answer()

    cost_type = "photo" if "photo" in callback.data else "video"

    await state.update_data(cost_type=cost_type)
    await state.set_state(AdminStates.waiting_cost_value)

    text = (
        f"{'📷 Фото' if cost_type == 'photo' else '🎬 Видео'} "
        f"үшін жаңа бағаны енгізіңіз (мысалы: 3 немесе 5.5):"
    )

    try:
        await callback.message.edit_text(
            text,
            reply_markup=back_admin_kb()
        )
    except Exception:
        await callback.message.answer(
            text,
            reply_markup=back_admin_kb()
        )


@router.message(AdminStates.waiting_cost_value)
async def admin_cost_set(message: Message, state: FSMContext):
    if not is_admin(message.from_user.id):
        return

    try:
        value = float(message.text.strip().replace(",", "."))
        if value < 0:
            raise ValueError
    except (ValueError, AttributeError):
        await message.answer("Қате сан. Қайта енгізіңіз.")
        return

    data = await state.get_data()
    cost_type = data.get("cost_type", "photo")

    key = "photo_cost" if cost_type == "photo" else "video_cost"

    await db.set_setting(key, str(value))
    await state.clear()

    await message.answer(
        f"✅ {cost_type} бағасы {value} болып орнатылды.",
        reply_markup=admin_kb()
    )


# Контент қосу
@router.callback_query(F.data == "admin_add_content")
async def admin_add_content(callback: CallbackQuery, state: FSMContext):
    if not is_admin(callback.from_user.id):
        return

    await callback.answer()
    await state.clear()

    try:
        await callback.message.edit_text(
            "📁 Қай тілге контент қосамыз?",
            reply_markup=admin_genre_kb()
        )
    except Exception:
        await callback.message.answer(
            "📁 Қай тілге контент қосамыз?",
            reply_markup=admin_genre_kb()
        )


@router.callback_query(F.data.startswith("admin_genre_"))
async def admin_genre_choose(callback: CallbackQuery, state: FSMContext):
    if not is_admin(callback.from_user.id):
        return

    await callback.answer()

    genre = callback.data.split("_")[-1]

    await state.update_data(genre=genre)

    try:
        await callback.message.edit_text(
            f"Тіл: {genre}\n\nМедиа түрін таңдаңыз:",
            reply_markup=admin_media_type_kb(genre)
        )
    except Exception:
        await callback.message.answer(
            f"Медиа түрін таңдаңыз ({genre}):",
            reply_markup=admin_media_type_kb(genre)
        )


@router.callback_query(F.data.startswith("admin_type_"))
async def admin_type_choose(callback: CallbackQuery, state: FSMContext):
    if not is_admin(callback.from_user.id):
        return

    await callback.answer()

    parts = callback.data.split("_")

    if len(parts) < 4:
        await callback.answer("Қате таңдау.", show_alert=True)
        return

    media_type = parts[2]
    genre = parts[3]

    if media_type not in ("photo", "video"):
        await callback.answer("Медиа түрі қате.", show_alert=True)
        return

    if genre not in ("kz", "ru", "en", "emoji"):
        await callback.answer("Тіл қате.", show_alert=True)
        return

    await state.update_data(
        genre=genre,
        media_type=media_type
    )

    await state.set_state(AdminStates.waiting_content)

    media_name = "📷 Фото" if media_type == "photo" else "🎬 Видео"

    text = (
        f"✅ Тіл: {genre} | Түрі: {media_name}\n\n"
        f"Енді тек {media_name.lower()} жіберіңіз.\n"
        f"Бірнешеуін жіберуге болады.\n\n"
        f"Аяқтаған соң /done деп жазыңыз."
    )

    try:
        await callback.message.edit_text(
            text,
            reply_markup=back_admin_kb()
        )
    except Exception:
        await callback.message.answer(
            text,
            reply_markup=back_admin_kb()
        )


@router.message(AdminStates.waiting_content, F.photo | F.video)
async def admin_receive_content(message: Message, state: FSMContext):
    if not is_admin(message.from_user.id):
        return

    data = await state.get_data()

    genre = data.get("genre", "kz")
    selected_type = data.get("media_type", "photo")

    if message.photo:
        actual_type = "photo"
        file_id = message.photo[-1].file_id
        file_unique = message.photo[-1].file_unique_id

    elif message.video:
        actual_type = "video"
        file_id = message.video.file_id
        file_unique = message.video.file_unique_id

    else:
        return

    # Таңдалған түр мен жіберілген түр сәйкес болуы керек
    if actual_type != selected_type:
        expected = "фото 📷" if selected_type == "photo" else "видео 🎬"

        await message.answer(
            f"⚠️ Сіз {expected} таңдадыңыз.\n"
            f"Тек {expected} жіберіңіз. Бұл файл сақталмады."
        )
        return

    await db.add_content(
        genre=genre,
        media_type=selected_type,
        file_id=file_id,
        file_unique_id=file_unique,
        caption=message.caption or "",
        added_by=message.from_user.id
    )

    count = await db.get_content_count(genre, selected_type)

    await message.answer(
        f"✅ Сақталды!\n"
        f"Тіл: {genre}\n"
        f"Түрі: {selected_type}\n"
        f"Барлығы: {count}\n\n"
        f"Тағы жіберіңіз немесе /done жазыңыз."
    )


@router.message(AdminStates.waiting_content, Command("done"))
async def admin_content_done(message: Message, state: FSMContext):
    if not is_admin(message.from_user.id):
        return

    await state.clear()

    await message.answer(
        "✅ Контент қосу аяқталды.",
        reply_markup=admin_kb()
    )


# Рассылка
@router.callback_query(F.data == "admin_broadcast")
async def admin_broadcast_start(callback: CallbackQuery, state: FSMContext):
    if not is_admin(callback.from_user.id):
        return

    await callback.answer()
    await state.set_state(AdminStates.waiting_broadcast)

    text = (
        "📢 Рассылка үшін хабарлама жіберіңіз "
        "(текст / фото+текст / видео+текст).\n"
        "Бот баяу жібереді."
    )

    try:
        await callback.message.edit_text(
            text,
            reply_markup=back_admin_kb()
        )
    except Exception:
        await callback.message.answer(
            text,
            reply_markup=back_admin_kb()
        )


@router.message(AdminStates.waiting_broadcast)
async def admin_broadcast_process(message: Message, bot: Bot, state: FSMContext):
    if not is_admin(message.from_user.id):
        return

    await state.clear()

    await message.answer("⏳ Рассылка басталды... Күте тұрыңыз.")

    import aiosqlite
    from config import DB_PATH

    async with aiosqlite.connect(DB_PATH) as conn:
        conn.row_factory = aiosqlite.Row

        async with conn.execute(
            "SELECT user_id FROM users "
            "WHERE is_18 = 1 AND is_banned = 0 AND is_underage = 0"
        ) as cursor:
            users = await cursor.fetchall()

    success = 0
    fail = 0

    for row in users:
        uid = row["user_id"]

        try:
            if message.photo:
                await bot.send_photo(
                    uid,
                    message.photo[-1].file_id,
                    caption=message.caption
                )
            elif message.video:
                await bot.send_video(
                    uid,
                    message.video.file_id,
                    caption=message.caption
                )
            else:
                await bot.send_message(
                    uid,
                    message.text or message.caption or " "
                )

            success += 1
            await asyncio.sleep(0.05)

        except TelegramRetryAfter as e:
            await asyncio.sleep(e.retry_after)
            fail += 1

        except (TelegramForbiddenError, TelegramBadRequest):
            fail += 1

        except Exception:
            fail += 1

    await message.answer(
        f"✅ Рассылка аяқталды.\n"
        f"Жіберілді: {success}\n"
        f"Қате: {fail}",
        reply_markup=admin_kb()
    )


# Баннер
@router.callback_query(F.data == "admin_banner")
async def admin_banner_start(callback: CallbackQuery, state: FSMContext):
    if not is_admin(callback.from_user.id):
        return

    await callback.answer()
    await state.set_state(AdminStates.waiting_banner_media)

    try:
        await callback.message.edit_text(
            "🖼 Баннер үшін фото немесе видео жіберіңіз:",
            reply_markup=back_admin_kb()
        )
    except Exception:
        await callback.message.answer(
            "🖼 Фото/видео жіберіңіз:",
            reply_markup=back_admin_kb()
        )


@router.message(AdminStates.waiting_banner_media, F.photo | F.video)
async def admin_banner_media(message: Message, state: FSMContext):
    if not is_admin(message.from_user.id):
        return

    if message.photo:
        file_id = message.photo[-1].file_id
        mtype = "photo"
    else:
        file_id = message.video.file_id
        mtype = "video"

    await state.update_data(
        banner_file_id=file_id,
        banner_type=mtype
    )

    await state.set_state(AdminStates.waiting_banner_text)

    await message.answer(
        "📝 Енді баннерге мәтін жазыңыз "
        "(немесе - деп бос қалдырыңыз):"
    )


@router.message(AdminStates.waiting_banner_text)
async def admin_banner_text(message: Message, state: FSMContext):
    if not is_admin(message.from_user.id):
        return

    data = await state.get_data()

    file_id = data.get("banner_file_id")
    mtype = data.get("banner_type")

    text = message.text if message.text != "-" else ""

    await db.set_banner(mtype, file_id, text)

    await state.clear()

    await message.answer(
        "✅ Баннер сақталды! Жаңа мәзірде көрінеді.",
        reply_markup=admin_kb()
    )
