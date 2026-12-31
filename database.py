
import aiosqlite
from config import (
    START_BALANCE,
    DEFAULT_PHOTO_PRICE,
    DEFAULT_VIDEO_PRICE
)

DB_NAME = "bot.db"


async def init_db():
    async with aiosqlite.connect(DB_NAME) as db:
        await db.execute("""
            CREATE TABLE IF NOT EXISTS users (
                user_id INTEGER PRIMARY KEY,
                language TEXT DEFAULT 'kk',
                age_verified INTEGER DEFAULT 0,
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
                invited_id INTEGER UNIQUE NOT NULL,
                reward REAL NOT NULL,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)

        await db.execute("""
            CREATE TABLE IF NOT EXISTS user_messages (
                user_id INTEGER NOT NULL,
                chat_id INTEGER NOT NULL,
                message_id INTEGER NOT NULL,
                PRIMARY KEY (user_id, chat_id, message_id)
            )
        """)

        defaults = [
            ("photo_price", str(DEFAULT_PHOTO_PRICE)),
            ("video_price", str(DEFAULT_VIDEO_PRICE))
        ]

        await db.executemany("""
            INSERT OR IGNORE INTO settings (name, value)
            VALUES (?, ?)
        """, defaults)

        await db.commit()


async def add_user(user_id: int, language="kk", referrer=None):
    async with aiosqlite.connect(DB_NAME) as db:
        cursor = await db.execute(
            "SELECT user_id FROM users WHERE user_id=?",
            (user_id,)
        )
        exists = await cursor.fetchone()

        if exists:
            return False

        if referrer == user_id:
            referrer = None

        await db.execute("""
            INSERT INTO users (
                user_id, language, age_verified,
                blocked, balance, referred_by
            )
            VALUES (?, ?, 0, 0, ?, ?)
        """, (user_id, language, START_BALANCE, referrer))

        await db.commit()
        return True


async def get_user(user_id: int):
    async with aiosqlite.connect(DB_NAME) as db:
        db.row_factory = aiosqlite.Row
        cursor = await db.execute(
            "SELECT * FROM users WHERE user_id=?",
            (user_id,)
        )
        row = await cursor.fetchone()
        return dict(row) if row else None


async def set_language(user_id: int, language: str):
    async with aiosqlite.connect(DB_NAME) as db:
        await db.execute(
            "UPDATE users SET language=? WHERE user_id=?",
            (language, user_id)
        )
        await db.commit()


async def verify_age(user_id: int):
    async with aiosqlite.connect(DB_NAME) as db:
        await db.execute(
            "UPDATE users SET age_verified=1 WHERE user_id=?",
            (user_id,)
        )
        await db.commit()


async def block_user(user_id: int):
    async with aiosqlite.connect(DB_NAME) as db:
        await db.execute(
            "UPDATE users SET blocked=1 WHERE user_id=?",
            (user_id,)
        )
        await db.commit()


async def add_balance(user_id: int, amount: float):
    async with aiosqlite.connect(DB_NAME) as db:
        await db.execute(
            "UPDATE users SET balance=balance+? WHERE user_id=?",
            (amount, user_id)
        )
        await db.commit()


async def get_balance(user_id: int):
    user = await get_user(user_id)
    return float(user["balance"]) if user else 0.0


async def charge_balance(user_id: int, amount: float):
    async with aiosqlite.connect(DB_NAME) as db:
        cursor = await db.execute("""
            UPDATE users
            SET balance=balance-?
            WHERE user_id=? AND balance>=?
            AND age_verified=1 AND blocked=0
        """, (amount, user_id, amount))

        await db.commit()
        return cursor.rowcount > 0


async def get_price(media_type: str):
    key = "photo_price" if media_type == "photo" else "video_price"

    async with aiosqlite.connect(DB_NAME) as db:
        cursor = await db.execute(
            "SELECT value FROM settings WHERE name=?",
            (key,)
        )
        row = await cursor.fetchone()

        if not row:
            return 3.0 if media_type == "photo" else 5.0

        return float(row[0])


async def set_price(media_type: str, price: float):
    key = "photo_price" if media_type == "photo" else "video_price"

    async with aiosqlite.connect(DB_NAME) as db:
        await db.execute("""
            INSERT INTO settings (name, value)
            VALUES (?, ?)
            ON CONFLICT(name) DO UPDATE SET value=excluded.value
        """, (key, str(price)))

        await db.commit()


async def add_media(file_id: str, media_type: str, language: str):
    async with aiosqlite.connect(DB_NAME) as db:
        await db.execute("""
            INSERT INTO media (file_id, media_type, language)
            VALUES (?, ?, ?)
        """, (file_id, media_type, language))

        await db.commit()


async def get_media(media_type: str, language: str):
    async with aiosqlite.connect(DB_NAME) as db:
        cursor = await db.execute("""
            SELECT id, file_id
            FROM media
            WHERE media_type=? AND language=?
            ORDER BY id DESC
        """, (media_type, language))

        return await cursor.fetchall()


async def count_users():
    async with aiosqlite.connect(DB_NAME) as db:
        cursor = await db.execute("SELECT COUNT(*) FROM users")
        return (await cursor.fetchone())[0]


async def count_blocked():
    async with aiosqlite.connect(DB_NAME) as db:
        cursor = await db.execute(
            "SELECT COUNT(*) FROM users WHERE blocked=1"
        )
        return (await cursor.fetchone())[0]


async def count_referrals(user_id: int):
    async with aiosqlite.connect(DB_NAME) as db:
        cursor = await db.execute(
            "SELECT COUNT(*) FROM referrals WHERE inviter_id=?",
            (user_id,)
        )
        return (await cursor.fetchone())[0]


async def register_referral(inviter_id: int, invited_id: int, reward: float):
    async with aiosqlite.connect(DB_NAME) as db:
        try:
            await db.execute("""
                INSERT INTO referrals (inviter_id, invited_id, reward)
                VALUES (?, ?, ?)
            """, (inviter_id, invited_id, reward))

            await db.execute("""
                UPDATE users
                SET balance=balance+?
                WHERE user_id=? AND blocked=0
            """, (reward, inviter_id))

            await db.commit()
            return True

        except aiosqlite.IntegrityError:
            return False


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
            WHERE user_id=?
        """, (user_id,))

        return await cursor.fetchall()


async def clear_saved_messages(user_id: int):
    async with aiosqlite.connect(DB_NAME) as db:
        await db.execute(
            "DELETE FROM user_messages WHERE user_id=?",
            (user_id,)
        )
        await db.commit()
