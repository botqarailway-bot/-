
# database.py
import aiosqlite

from config import (
    START_BALANCE,
    DEFAULT_PHOTO_PRICE,
    DEFAULT_VIDEO_PRICE,
)

DB_NAME = "bot.db"


async def connect():
    db = await aiosqlite.connect(DB_NAME)
    db.row_factory = aiosqlite.Row
    return db


async def init_db():
    async with aiosqlite.connect(DB_NAME) as db:
        await db.execute("""
            CREATE TABLE IF NOT EXISTS users (
                user_id INTEGER PRIMARY KEY,
                language TEXT DEFAULT 'kk',
                age_verified INTEGER DEFAULT 0,
                age_denied INTEGER DEFAULT 0,
                blocked INTEGER DEFAULT 0,
                balance REAL DEFAULT 0,
                referred_by INTEGER,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)

        await db.execute("""
            CREATE TABLE IF NOT EXISTS media (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                file_id TEXT NOT NULL,
                media_type TEXT NOT NULL,
                language TEXT NOT NULL,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)

        await db.execute("""
            CREATE TABLE IF NOT EXISTS settings (
                name TEXT PRIMARY KEY,
                value TEXT NOT NULL
            )
        """)

        await db.execute("""
            CREATE TABLE IF NOT EXISTS referrals (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                inviter_id INTEGER NOT NULL,
                invited_id INTEGER NOT NULL UNIQUE,
                reward REAL NOT NULL,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)

        await db.execute("""
            CREATE TABLE IF NOT EXISTS user_messages (
                user_id INTEGER NOT NULL,
                chat_id INTEGER NOT NULL,
                message_id INTEGER NOT NULL,
                PRIMARY KEY (chat_id, message_id)
            )
        """)

        # Ескі базаға жетіспейтін бағандарды қосу
        cursor = await db.execute("PRAGMA table_info(users)")
        columns = [row[1] for row in await cursor.fetchall()]

        if "age_denied" not in columns:
            await db.execute(
                "ALTER TABLE users ADD COLUMN age_denied INTEGER DEFAULT 0"
            )

        if "telegram_blocked" not in columns:
            await db.execute(
                "ALTER TABLE users ADD COLUMN telegram_blocked INTEGER DEFAULT 0"
            )

        await db.execute(
            "INSERT OR IGNORE INTO settings (name, value) VALUES (?, ?)",
            ("photo_price", str(DEFAULT_PHOTO_PRICE)),
        )
        await db.execute(
            "INSERT OR IGNORE INTO settings (name, value) VALUES (?, ?)",
            ("video_price", str(DEFAULT_VIDEO_PRICE)),
        )

        await db.commit()


async def add_user(user_id: int, referred_by: int = None):
    async with aiosqlite.connect(DB_NAME) as db:
        await db.execute("""
            INSERT OR IGNORE INTO users
            (user_id, balance, referred_by)
            VALUES (?, ?, ?)
        """, (user_id, START_BALANCE, referred_by))
        await db.commit()


async def get_user(user_id: int):
    async with aiosqlite.connect(DB_NAME) as db:
        db.row_factory = aiosqlite.Row
        cursor = await db.execute(
            "SELECT * FROM users WHERE user_id = ?",
            (user_id,),
        )
        row = await cursor.fetchone()
        return dict(row) if row else None


async def set_language(user_id: int, language: str):
    if language not in ("kk", "ru", "en"):
        return

    async with aiosqlite.connect(DB_NAME) as db:
        await db.execute(
            "UPDATE users SET language = ? WHERE user_id = ?",
            (language, user_id),
        )
        await db.commit()


async def verify_age(user_id: int):
    async with aiosqlite.connect(DB_NAME) as db:
        await db.execute("""
            UPDATE users
            SET age_verified = 1
            WHERE user_id = ?
              AND blocked = 0
              AND age_denied = 0
        """, (user_id,))
        await db.commit()


async def deny_age(user_id: int):
    async with aiosqlite.connect(DB_NAME) as db:
        await db.execute("""
            UPDATE users
            SET age_denied = 1,
                blocked = 1,
                age_verified = 0
            WHERE user_id = ?
        """, (user_id,))
        await db.commit()


async def block_user(user_id: int):
    async with aiosqlite.connect(DB_NAME) as db:
        await db.execute(
            "UPDATE users SET blocked = 1 WHERE user_id = ?",
            (user_id,),
        )
        await db.commit()


async def unblock_user(user_id: int):
    async with aiosqlite.connect(DB_NAME) as db:
        await db.execute("""
            UPDATE users
            SET blocked = 0
            WHERE user_id = ? AND age_denied = 0
        """, (user_id,))
        await db.commit()


async def add_balance(user_id: int, amount: float):
    if amount <= 0:
        return False

    async with aiosqlite.connect(DB_NAME) as db:
        cursor = await db.execute("""
            UPDATE users
            SET balance = balance + ?
            WHERE user_id = ?
        """, (amount, user_id))
        await db.commit()
        return cursor.rowcount > 0


async def get_balance(user_id: int) -> float:
    async with aiosqlite.connect(DB_NAME) as db:
        cursor = await db.execute(
            "SELECT balance FROM users WHERE user_id = ?",
            (user_id,),
        )
        row = await cursor.fetchone()
        return float(row[0]) if row else 0.0


async def charge_balance(user_id: int, amount: float) -> bool:
    if amount <= 0:
        return False

    async with aiosqlite.connect(DB_NAME) as db:
        cursor = await db.execute("""
            UPDATE users
            SET balance = balance - ?
            WHERE user_id = ?
              AND balance >= ?
              AND age_verified = 1
              AND blocked = 0
              AND age_denied = 0
        """, (amount, user_id, amount))
        await db.commit()
        return cursor.rowcount == 1


async def get_price(media_type: str) -> float:
    if media_type not in ("photo", "video"):
        return 0.0

    setting_name = f"{media_type}_price"

    async with aiosqlite.connect(DB_NAME) as db:
        cursor = await db.execute(
            "SELECT value FROM settings WHERE name = ?",
            (setting_name,),
        )
        row = await cursor.fetchone()

        if row:
            try:
                return float(row[0])
            except (TypeError, ValueError):
                pass

    return (
        float(DEFAULT_PHOTO_PRICE)
        if media_type == "photo"
        else float(DEFAULT_VIDEO_PRICE)
    )


async def set_price(media_type: str, price: float):
    if media_type not in ("photo", "video") or price < 0:
        return False

    async with aiosqlite.connect(DB_NAME) as db:
        await db.execute("""
            INSERT INTO settings (name, value)
            VALUES (?, ?)
            ON CONFLICT(name) DO UPDATE SET value = excluded.value
        """, (f"{media_type}_price", str(price)))
        await db.commit()

    return True


async def add_media(file_id: str, media_type: str, language: str):
    if media_type not in ("photo", "video"):
        return False

    if language not in ("kk", "ru", "en"):
        return False

    async with aiosqlite.connect(DB_NAME) as db:
        await db.execute("""
            INSERT INTO media (file_id, media_type, language)
            VALUES (?, ?, ?)
        """, (file_id, media_type, language))
        await db.commit()

    return True


async def get_media(media_type: str, language: str):
    if media_type not in ("photo", "video"):
        return []

    async with aiosqlite.connect(DB_NAME) as db:
        db.row_factory = aiosqlite.Row
        cursor = await db.execute("""
            SELECT * FROM media
            WHERE media_type = ? AND language = ?
            ORDER BY id DESC
        """, (media_type, language))

        rows = await cursor.fetchall()
        return [dict(row) for row in rows]


async def delete_media(media_id: int):
    async with aiosqlite.connect(DB_NAME) as db:
        cursor = await db.execute(
            "DELETE FROM media WHERE id = ?",
            (media_id,),
        )
        await db.commit()
        return cursor.rowcount > 0


async def count_users() -> int:
    async with aiosqlite.connect(DB_NAME) as db:
        cursor = await db.execute("SELECT COUNT(*) FROM users")
        return (await cursor.fetchone())[0]


async def count_blocked() -> int:
    async with aiosqlite.connect(DB_NAME) as db:
        cursor = await db.execute(
            "SELECT COUNT(*) FROM users WHERE blocked = 1"
        )
        return (await cursor.fetchone())[0]


async def count_referrals(inviter_id: int = None) -> int:
    async with aiosqlite.connect(DB_NAME) as db:
        if inviter_id is None:
            cursor = await db.execute(
                "SELECT COUNT(*) FROM referrals"
            )
        else:
            cursor = await db.execute(
                "SELECT COUNT(*) FROM referrals WHERE inviter_id = ?",
                (inviter_id,),
            )

        return (await cursor.fetchone())[0]


async def register_referral(
    inviter_id: int,
    invited_id: int,
    reward: float,
) -> bool:
    if inviter_id == invited_id or reward <= 0:
        return False

    async with aiosqlite.connect(DB_NAME) as db:
        try:
            await db.execute("BEGIN IMMEDIATE")

            cursor = await db.execute("""
                SELECT user_id FROM users
                WHERE user_id = ?
                  AND blocked = 0
                  AND age_verified = 1
                  AND age_denied = 0
            """, (inviter_id,))
            inviter = await cursor.fetchone()

            cursor = await db.execute("""
                SELECT user_id FROM users
                WHERE user_id = ?
                  AND blocked = 0
                  AND age_verified = 1
                  AND age_denied = 0
            """, (invited_id,))
            invited = await cursor.fetchone()

            if not inviter or not invited:
                await db.rollback()
                return False

            cursor = await db.execute("""
                INSERT OR IGNORE INTO referrals
                (inviter_id, invited_id, reward)
                VALUES (?, ?, ?)
            """, (inviter_id, invited_id, reward))

            if cursor.rowcount != 1:
                await db.rollback()
                return False

            await db.execute("""
                UPDATE users
                SET balance = balance + ?
                WHERE user_id = ?
            """, (reward, inviter_id))

            await db.commit()
            return True

        except Exception:
            await db.rollback()
            raise


async def save_message(user_id: int, chat_id: int, message_id: int):
    async with aiosqlite.connect(DB_NAME) as db:
        await db.execute("""
            INSERT OR IGNORE INTO user_messages
            (user_id, chat_id, message_id)
            VALUES (?, ?, ?)
        """, (user_id, chat_id, message_id))
        await db.commit()


async def get_saved_messages(user_id: int):
    async with aiosqlite.connect(DB_NAME) as db:
        cursor = await db.execute("""
            SELECT chat_id, message_id
            FROM user_messages
            WHERE user_id = ?
        """, (user_id,))
        rows = await cursor.fetchall()
        return rows


async def clear_saved_messages(user_id: int):
    async with aiosqlite.connect(DB_NAME) as db:
        await db.execute(
            "DELETE FROM user_messages WHERE user_id = ?",
            (user_id,),
        )
        await db.commit()


async def get_all_users():
    async with aiosqlite.connect(DB_NAME) as db:
        cursor = await db.execute("""
            SELECT user_id
            FROM users
            WHERE blocked = 0
              AND age_verified = 1
              AND age_denied = 0
              AND telegram_blocked = 0
        """)
        rows = await cursor.fetchall()
        return [row[0] for row in rows]


async def mark_telegram_blocked(user_id: int):
    async with aiosqlite.connect(DB_NAME) as db:
        await db.execute("""
            UPDATE users
            SET telegram_blocked = 1
            WHERE user_id = ?
        """, (user_id,))
        await db.commit()

