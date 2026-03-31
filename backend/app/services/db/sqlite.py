import aiosqlite
import os
from app.services.db.base import DatabaseService


class SQLiteService(DatabaseService):

    def __init__(self):
        self.db_path = os.getenv("DATABASE_URL", "./osed_tutor.db")
        self._conn: aiosqlite.Connection | None = None

    async def connect(self) -> None:
        self._conn = await aiosqlite.connect(self.db_path)
        self._conn.row_factory = aiosqlite.Row
        await self._conn.execute("PRAGMA journal_mode=WAL")
        await self._conn.execute("PRAGMA foreign_keys=ON")
        await self._run_migrations()

    async def disconnect(self) -> None:
        if self._conn:
            await self._conn.close()

    async def execute(self, query: str, params: tuple = ()) -> aiosqlite.Cursor:
        cursor = await self._conn.execute(query, params)
        await self._conn.commit()
        return cursor

    async def fetchone(self, query: str, params: tuple = ()) -> dict | None:
        cursor = await self._conn.execute(query, params)
        row = await cursor.fetchone()
        return dict(row) if row else None

    async def fetchall(self, query: str, params: tuple = ()) -> list[dict]:
        cursor = await self._conn.execute(query, params)
        rows = await cursor.fetchall()
        return [dict(r) for r in rows]

    async def _run_migrations(self) -> None:
        await self._conn.executescript("""
            CREATE TABLE IF NOT EXISTS domains (
                id          INTEGER PRIMARY KEY AUTOINCREMENT,
                name        TEXT NOT NULL UNIQUE,
                description TEXT,
                sort_order  INTEGER DEFAULT 0,
                created_at  DATETIME DEFAULT CURRENT_TIMESTAMP
            );

            CREATE TABLE IF NOT EXISTS lessons (
                id          INTEGER PRIMARY KEY AUTOINCREMENT,
                domain_id   INTEGER NOT NULL REFERENCES domains(id) ON DELETE CASCADE,
                title       TEXT NOT NULL,
                content     TEXT,
                cached_at   DATETIME,
                sort_order  INTEGER DEFAULT 0,
                created_at  DATETIME DEFAULT CURRENT_TIMESTAMP
            );

            CREATE TABLE IF NOT EXISTS lesson_status (
                id              INTEGER PRIMARY KEY AUTOINCREMENT,
                lesson_id       INTEGER NOT NULL REFERENCES lessons(id) ON DELETE CASCADE,
                status          TEXT NOT NULL DEFAULT 'todo',
                due_at          DATETIME,
                interval_days   REAL DEFAULT 1,
                ease_factor     REAL DEFAULT 2.5,
                review_count    INTEGER DEFAULT 0,
                last_grade      REAL,
                last_confidence INTEGER,
                updated_at      DATETIME DEFAULT CURRENT_TIMESTAMP
            );
        """)
        await self._conn.commit()