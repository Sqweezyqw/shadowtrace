
import aiosqlite
from datetime import datetime, timezone


class Database:
    def __init__(self, path: str):
        self.path = path

    async def init(self):
        async with aiosqlite.connect(self.path) as db:
            await db.execute("""
                CREATE TABLE IF NOT EXISTS investigations (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    created_at TEXT NOT NULL,
                    query TEXT NOT NULL,
                    result_count INTEGER NOT NULL,
                    report TEXT NOT NULL
                )
            """)
            await db.commit()

    async def save(self, query: str, count: int, report: str):
        async with aiosqlite.connect(self.path) as db:
            cursor = await db.execute(
                """
                INSERT INTO investigations
                (created_at, query, result_count, report)
                VALUES (?, ?, ?, ?)
                """,
                (
                    datetime.now(timezone.utc).isoformat(),
                    query,
                    count,
                    report
                )
            )
            await db.commit()
            return cursor.lastrowid

    async def recent(self, limit: int = 10):
        async with aiosqlite.connect(self.path) as db:
            cursor = await db.execute(
                """
                SELECT id, created_at, query, result_count
                FROM investigations
                ORDER BY id DESC
                LIMIT ?
                """,
                (limit,)
            )
            return await cursor.fetchall()

    async def get(self, item_id: int):
        async with aiosqlite.connect(self.path) as db:
            cursor = await db.execute(
                "SELECT report FROM investigations WHERE id = ?",
                (item_id,)
            )
            row = await cursor.fetchone()
            return row[0] if row else None

