import aiosqlite
from datetime import date

DB_PATH = "trading_bot.db"

async def init_db():
    async with aiosqlite.connect(DB_PATH) as db:
        await db.execute("""
            CREATE TABLE IF NOT EXISTS users (
                id INTEGER PRIMARY KEY,
                telegram_id INTEGER UNIQUE NOT NULL,
                username TEXT,
                full_name TEXT,
                joined_at DATE DEFAULT CURRENT_DATE,
                last_active DATE DEFAULT CURRENT_DATE
            )
        """)
        await db.execute("""
            CREATE TABLE IF NOT EXISTS courses (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                description TEXT,
                created_at DATE DEFAULT CURRENT_DATE
            )
        """)
        await db.execute("""
            CREATE TABLE IF NOT EXISTS lessons (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                course_id INTEGER NOT NULL,
                title TEXT,
                file_id TEXT NOT NULL,
                file_type TEXT NOT NULL,  -- 'video' yoki 'document'
                order_num INTEGER DEFAULT 0,
                created_at DATE DEFAULT CURRENT_DATE,
                FOREIGN KEY (course_id) REFERENCES courses(id)
            )
        """)
        await db.commit()

# ───────────── FOYDALANUVCHILAR ─────────────

async def add_user(telegram_id: int, username: str, full_name: str):
    async with aiosqlite.connect(DB_PATH) as db:
        await db.execute("""
            INSERT OR IGNORE INTO users (telegram_id, username, full_name)
            VALUES (?, ?, ?)
        """, (telegram_id, username, full_name))
        await db.execute("""
            UPDATE users SET last_active = CURRENT_DATE WHERE telegram_id = ?
        """, (telegram_id,))
        await db.commit()

async def get_users_count() -> int:
    async with aiosqlite.connect(DB_PATH) as db:
        cursor = await db.execute("SELECT COUNT(*) FROM users")
        row = await cursor.fetchone()
        return row[0]

async def get_daily_active_count() -> int:
    async with aiosqlite.connect(DB_PATH) as db:
        cursor = await db.execute(
            "SELECT COUNT(*) FROM users WHERE last_active = CURRENT_DATE"
        )
        row = await cursor.fetchone()
        return row[0]

async def get_all_user_ids():
    async with aiosqlite.connect(DB_PATH) as db:
        cursor = await db.execute("SELECT telegram_id FROM users")
        rows = await cursor.fetchall()
        return [r[0] for r in rows]

# ───────────── KURSLAR ─────────────

async def add_course(name: str, description: str = "") -> int:
    async with aiosqlite.connect(DB_PATH) as db:
        cursor = await db.execute(
            "INSERT INTO courses (name, description) VALUES (?, ?)",
            (name, description)
        )
        await db.commit()
        return cursor.lastrowid

async def get_all_courses():
    async with aiosqlite.connect(DB_PATH) as db:
        cursor = await db.execute("SELECT id, name, description FROM courses ORDER BY id")
        return await cursor.fetchall()

async def get_course_by_id(course_id: int):
    async with aiosqlite.connect(DB_PATH) as db:
        cursor = await db.execute("SELECT id, name, description FROM courses WHERE id = ?", (course_id,))
        return await cursor.fetchone()

async def delete_course(course_id: int):
    async with aiosqlite.connect(DB_PATH) as db:
        await db.execute("DELETE FROM lessons WHERE course_id = ?", (course_id,))
        await db.execute("DELETE FROM courses WHERE id = ?", (course_id,))
        await db.commit()

async def get_courses_count() -> int:
    async with aiosqlite.connect(DB_PATH) as db:
        cursor = await db.execute("SELECT COUNT(*) FROM courses")
        row = await cursor.fetchone()
        return row[0]

# ───────────── DARSLIKLAR ─────────────

async def add_lesson(course_id: int, file_id: str, file_type: str, title: str = "", order_num: int = 0):
    async with aiosqlite.connect(DB_PATH) as db:
        await db.execute("""
            INSERT INTO lessons (course_id, file_id, file_type, title, order_num)
            VALUES (?, ?, ?, ?, ?)
        """, (course_id, file_id, file_type, title, order_num))
        await db.commit()

async def get_lessons_by_course(course_id: int):
    async with aiosqlite.connect(DB_PATH) as db:
        cursor = await db.execute("""
            SELECT id, title, file_id, file_type, order_num
            FROM lessons WHERE course_id = ?
            ORDER BY order_num
        """, (course_id,))
        return await cursor.fetchall()

async def get_lesson_by_id(lesson_id: int):
    async with aiosqlite.connect(DB_PATH) as db:
        cursor = await db.execute(
            "SELECT id, course_id, title, file_id, file_type FROM lessons WHERE id = ?",
            (lesson_id,)
        )
        return await cursor.fetchone()

async def delete_lesson(lesson_id: int):
    async with aiosqlite.connect(DB_PATH) as db:
        await db.execute("DELETE FROM lessons WHERE id = ?", (lesson_id,))
        await db.commit()

async def get_lessons_count() -> int:
    async with aiosqlite.connect(DB_PATH) as db:
        cursor = await db.execute("SELECT COUNT(*) FROM lessons")
        row = await cursor.fetchone()
        return row[0]
