import aiosqlite
import os

DB_PATH = os.environ.get("DATABASE_PATH", "data/athletes.db")


async def get_db() -> aiosqlite.Connection:
    db = await aiosqlite.connect(DB_PATH)
    db.row_factory = aiosqlite.Row
    await db.execute("PRAGMA journal_mode=WAL")
    await db.execute("PRAGMA foreign_keys=ON")
    return db


async def init_db():
    os.makedirs(os.path.dirname(DB_PATH) or ".", exist_ok=True)
    db = await get_db()
    try:
        await db.executescript("""
            CREATE TABLE IF NOT EXISTS players (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                sport TEXT NOT NULL,
                league TEXT,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            );

            CREATE TABLE IF NOT EXISTS player_colleges (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                player_id INTEGER NOT NULL,
                college TEXT NOT NULL,
                year_start INTEGER,
                year_end INTEGER,
                FOREIGN KEY (player_id) REFERENCES players(id) ON DELETE CASCADE
            );

            CREATE INDEX IF NOT EXISTS idx_players_name ON players(name COLLATE NOCASE);
            CREATE INDEX IF NOT EXISTS idx_players_sport ON players(sport);
            CREATE INDEX IF NOT EXISTS idx_players_league ON players(league);
            CREATE INDEX IF NOT EXISTS idx_player_colleges_player_id ON player_colleges(player_id);
            CREATE INDEX IF NOT EXISTS idx_player_colleges_years ON player_colleges(year_start, year_end);

            CREATE VIRTUAL TABLE IF NOT EXISTS players_fts USING fts5(
                name,
                content='players',
                content_rowid='id',
                tokenize='trigram'
            );
        """)
        await db.commit()
    finally:
        await db.close()
