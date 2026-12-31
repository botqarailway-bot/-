
import asyncio
import logging
import aiosqlite

from database import DB_NAME, save_message

logger = logging.getLogger(__name__)

DELETE_AFTER = 30 * 60


async def delete_after_delay(
    bot,
    user_id: int,
    chat_id: int,
    message_id: int
):
    await save_message(user_id, chat_id, message_id)

    await asyncio.sleep(DELETE_AFTER)

    try:
        await bot.delete_message(
            chat_id=chat_id,
            message_id=message_id
        )

        logger.info(
            "Media deleted: user=%s message=%s",
            user_id,
            message_id
        )

    except Exception as error:
        logger.warning(
            "Could not delete message %s: %s",
            message_id,
            error
        )

    finally:
        async with aiosqlite.connect(DB_NAME) as db:
            await db.execute("""
                DELETE FROM user_messages
                WHERE user_id=? AND chat_id=? AND message_id=?
            """, (user_id, chat_id, message_id))

            await db.commit()


def schedule_deletion(
    bot,
    user_id: int,
    chat_id: int,
    message_id: int
):
    return asyncio.create_task(
        delete_after_delay(
            bot,
            user_id,
            chat_id,
            message_id
        )
    )
