# database.py
import aiosqlite
import json
from datetime import datetime
from config import DB_PATH, DEFAULT_PHOTO_COST, DEFAULT_VIDEO_COST, START_BALANCE

async def init_db():
    async with aiosqlite.connect(DB_PATH) as db:
        await db.execute("""
            CREATE TABLE IF NOT EXISTS users (
                user_id INTEGER PRIMARY KEY,
                language TEXT DEFAULT 'kz',
                is_18 INTEGER DEFAULT 0,
                is_banned INTEGER DEFAULT 0,
                is_underage INTEGER DEFAULT 0,
                balance REAL DEFAULT 0,
                referrer_id INTEGER DEFAULT NULL,
                referrals_count INTEGER DEFAULT 0,
                joined_at TEXT,
                last_message_ids TEXT DEFAULT '[]',
                username TEXT DEFAULT NULL
            )
        """)
        await db.execute("""
            CREATE TABLE IF NOT EXISTS content (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                genre TEXT NOT NULL,
                media_type TEXT NOT NULL,
                file_id TEXT NOT NULL,
                file_unique_id TEXT,
                caption TEXT DEFAULT '',
                added_at TEXT,
                added_by INTEGER
            )
        """)
        await db.execute("""
            CREATE TABLE IF NOT EXISTS settings (
                key TEXT PRIMARY KEY,
                value TEXT
            )
        """)
        await db.execute("""
            CREATE TABLE IF NOT EXISTS banner (
                id INTEGER PRIMARY KEY CHECK (id = 1),
                media_type TEXT,
                file_id TEXT,
                text TEXT DEFAULT ''
            )
        """)
        # Әдепкі бағалар
        await db.execute(
            "INSERT OR IGNORE INTO settings (key, value) VALUES (?, ?)",
            ("photo_cost", str(DEFAULT_PHOTO_COST))
        )
        await db.execute(
            "INSERT OR IGNORE INTO settings (key, value) VALUES (?, ?)",
            ("video_cost", str(DEFAULT_VIDEO_COST))
        )
        await db.commit()

async def get_user(user_id: int):
    async with aiosqlite.connect(DB_PATH) as db:
        db.row_factory = aiosqlite.Row
        async with db.execute("SELECT * FROM users WHERE user_id = ?", (user_id,)) as cursor:
            row = await cursor.fetchone()
            return dict(row) if row else None

async def create_user(user_id: int, username: str = None, referrer_id: int = None):
    async with aiosqlite.connect(DB_PATH) as db:
        await db.execute(
            """INSERT OR IGNORE INTO users 
               (user_id, username, referrer_id, joined_at, balance, last_message_ids) 
               VALUES (?, ?, ?, ?, 0, '[]')""",
            (user_id, username, referrer_id, datetime.utcnow().isoformat())
        )
        await db.commit()

async def update_user(user_id: int, **kwargs):
    if not kwargs:
        return
    keys = ", ".join(f"{k} = ?" for k in kwargs)
    values = list(kwargs.values()) + [user_id]
    async with aiosqlite.connect(DB_PATH) as db:
        await db.execute(f"UPDATE users SET {keys} WHERE user_id = ?", values)
        await db.commit()

async def add_balance(user_id: int, amount: float):
    async with aiosqlite.connect(DB_PATH) as db:
        await db.execute(
            "UPDATE users SET balance = balance + ? WHERE user_id = ?",
            (amount, user_id)
        )
        await db.commit()

async def deduct_balance(user_id: int, amount: float) -> bool:
    async with aiosqlite.connect(DB_PATH) as db:
        async with db.execute("SELECT balance FROM users WHERE user_id = ?", (user_id,)) as cursor:
            row = await cursor.fetchone()
            if not row or row[0] < amount:
                return False
        await db.execute(
            "UPDATE users SET balance = balance - ? WHERE user_id = ?",
            (amount, user_id)
        )
        await db.commit()
        return True

async def increment_referrals(user_id: int):
    async with aiosqlite.connect(DB_PATH) as db:
        await db.execute(
            "UPDATE users SET referrals_count = referrals_count + 1 WHERE user_id = ?",
            (user_id,)
        )
        await db.commit()

async def get_referral_reward(referrals_count: int) -> float:
    if referrals_count >= 100:
        return 8.0
    elif referrals_count >= 50:
        return 7.0
    return 6.5

async def save_message_id(user_id: int, message_id: int):
    user = await get_user(user_id)
    if not user:
        return
    ids = json.loads(user.get("last_message_ids") or "[]")
    ids.append(message_id)
    # Соңғы 20-ны ғана сақтау
    ids = ids[-20:]
    await update_user(user_id, last_message_ids=json.dumps(ids))

async def get_message_ids(user_id: int) -> list:
    user = await get_user(user_id)
    if not user:
        return []
    return json.loads(user.get("last_message_ids") or "[]")

async def clear_message_ids(user_id: int):
    await update_user(user_id, last_message_ids="[]")

async def add_content(genre: str, media_type: str, file_id: str, file_unique_id: str = None, caption: str = "", added_by: int = None):
    async with aiosqlite.connect(DB_PATH) as db:
        await db.execute(
            """INSERT INTO content (genre, media_type, file_id, file_unique_id, caption, added_at, added_by)
               VALUES (?, ?, ?, ?, ?, ?, ?)""",
            (genre, media_type, file_id, file_unique_id, caption, datetime.utcnow().isoformat(), added_by)
        )
        await db.commit()

async def get_random_content(genre: str, media_type: str):
    async with aiosqlite.connect(DB_PATH) as db:
        db.row_factory = aiosqlite.Row
        async with db.execute(
            """SELECT * FROM content 
               WHERE genre = ? AND media_type = ? 
               ORDER BY RANDOM() LIMIT 1""",
            (genre, media_type)
        ) as cursor:
            row = await cursor.fetchone()
            return dict(row) if row else None

async def get_content_count(genre: str = None, media_type: str = None) -> int:
    query = "SELECT COUNT(*) FROM content WHERE 1=1"
    params = []
    if genre:
        query += " AND genre = ?"
        params.append(genre)
    if media_type:
        query += " AND media_type = ?"
        params.append(media_type)
    async with aiosqlite.connect(DB_PATH) as db:
        async with db.execute(query, params) as cursor:
            row = await cursor.fetchone()
            return row[0] if row else 0

async def get_setting(key: str, default=None):
    async with aiosqlite.connect(DB_PATH) as db:
        async with db.execute("SELECT value FROM settings WHERE key = ?", (key,)) as cursor:
            row = await cursor.fetchone()
            return row[0] if row else default

async def set_setting(key: str, value: str):
    async with aiosqlite.connect(DB_PATH) as db:
        await db.execute(
            "INSERT OR REPLACE INTO settings (key, value) VALUES (?, ?)",
            (key, value)
        )
        await db.commit()

async def get_photo_cost() -> float:
    val = await get_setting("photo_cost", str(DEFAULT_PHOTO_COST))
    return float(val)

async def get_video_cost() -> float:
    val = await get_setting("video_cost", str(DEFAULT_VIDEO_COST))
    return float(val)

async def set_banner(media_type: str, file_id: str, text: str = ""):
    async with aiosqlite.connect(DB_PATH) as db:
        await db.execute("DELETE FROM banner")
        await db.execute(
            "INSERT INTO banner (id, media_type, file_id, text) VALUES (1, ?, ?, ?)",
            (media_type, file_id, text)
        )
        await db.commit()

async def get_banner():
    async with aiosqlite.connect(DB_PATH) as db:
        db.row_factory = aiosqlite.Row
        async with db.execute("SELECT * FROM banner WHERE id = 1") as cursor:
            row = await cursor.fetchone()
            return dict(row) if row else None

async def get_stats():
    async with aiosqlite.connect(DB_PATH) as db:
        async with db.execute("SELECT COUNT(*) FROM users") as c:
            total = (await c.fetchone())[0]
        async with db.execute("SELECT COUNT(*) FROM users WHERE is_banned = 1 OR is_underage = 1") as c:
            blocked = (await c.fetchone())[0]
        async with db.execute("SELECT COUNT(*) FROM users WHERE is_18 = 1 AND is_banned = 0 AND is_underage = 0") as c:
            active = (await c.fetchone())[0]
        async with db.execute("SELECT COUNT(*) FROM content") as c:
            content_count = (await c.fetchone())[0]
        return {
            "total": total,
            "blocked": blocked,
            "active": active,
            "content": content_count
        }

async def ban_user(user_id: int):
    await update_user(user_id, is_banned=1)

async def is_user_blocked(user_id: int) -> bool:
    user = await get_user(user_id)
    if not user:
        return False
    return bool(user.get("is_banned") or user.get("is_underage"))
