
import asyncio
import logging
import aiosqlite

from aiogram import Bot
from aiogram.exceptions import (
    TelegramRetryAfter,
    TelegramForbiddenError,
    TelegramBadRequest
)

from database import DB_NAME
from config import BROADCAST_DELAY

logger = logging.getLogger(__name__)


async def get_broadcast_users():
    async with aiosqlite.connect(DB_NAME) as db:
        cursor = await db.execute("""
            SELECT user_id
            FROM users
            WHERE blocked=0 AND age_verified=1
        """)

        rows = await cursor.fetchall()
        return [row[0] for row in rows]


async def send_broadcast(
    bot: Bot,
    from_chat_id: int,
    message_id: int
):
    users = await get_broadcast_users()

    success = 0
    failed = 0

    for user_id in users:
        try:
            await bot.copy_message(
                chat_id=user_id,
                from_chat_id=from_chat_id,
                message_id=message_id
            )

            success += 1

        except TelegramRetryAfter as error:
            await asyncio.sleep(error.retry_after + 1)

            try:
                await bot.copy_message(
                    chat_id=user_id,
                    from_chat_id=from_chat_id,
                    message_id=message_id
                )
                success += 1

            except Exception:
                failed += 1

        except TelegramForbiddenError:
            failed += 1

        except TelegramBadRequest:
            failed += 1

        except Exception as error:
            logger.warning(
                "Broadcast error for %s: %s",
                user_id,
                error
            )
            failed += 1

        await asyncio.sleep(BROADCAST_DELAY)

    return {
        "total": len(users),
        "success": success,
        "failed": failed
    }
