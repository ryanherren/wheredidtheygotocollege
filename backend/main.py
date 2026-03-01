import os
from contextlib import asynccontextmanager

from fastapi import FastAPI, Query, HTTPException
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse

from backend.database import init_db, get_db
from backend.models import (
    PlayerCreate,
    PlayerResponse,
    CollegeEntry,
    QuizQuestion,
    QuizAnswer,
    GuessRequest,
    GuessResult,
    StatsResponse,
)


@asynccontextmanager
async def lifespan(app: FastAPI):
    await init_db()
    yield


app = FastAPI(title="WhereDidTheyGoToCollege", lifespan=lifespan)


# --------------- API ROUTES ---------------

@app.get("/api/stats", response_model=StatsResponse)
async def get_stats():
    db = await get_db()
    try:
        cursor = await db.execute("SELECT COUNT(*) FROM players")
        row = await cursor.fetchone()
        total = row[0]

        cursor = await db.execute("SELECT DISTINCT sport FROM players ORDER BY sport")
        sports = [r[0] for r in await cursor.fetchall()]

        cursor = await db.execute(
            "SELECT DISTINCT league FROM players WHERE league IS NOT NULL ORDER BY league"
        )
        leagues = [r[0] for r in await cursor.fetchall()]

        return StatsResponse(total_players=total, sports=sports, leagues=leagues)
    finally:
        await db.close()


@app.get("/api/search", response_model=list[PlayerResponse])
async def search_players(
    q: str = Query(default="", min_length=0),
    sport: str | None = Query(default=None),
    league: str | None = Query(default=None),
    year_start: int | None = Query(default=None),
    year_end: int | None = Query(default=None),
    limit: int = Query(default=50, le=200),
    offset: int = Query(default=0, ge=0),
):
    db = await get_db()
    try:
        conditions = []
        params: list = []

        if q:
            conditions.append("p.name LIKE ?")
            params.append(f"%{q}%")

        if sport:
            conditions.append("p.sport = ?")
            params.append(sport)

        if league:
            conditions.append("p.league = ?")
            params.append(league)

        if year_start is not None or year_end is not None:
            conditions.append("""
                EXISTS (
                    SELECT 1 FROM player_colleges pc2
                    WHERE pc2.player_id = p.id
                    AND (? IS NULL OR pc2.year_start >= ?)
                    AND (? IS NULL OR pc2.year_end <= ?)
                )
            """)
            params.extend([year_start, year_start, year_end, year_end])

        where = "WHERE " + " AND ".join(conditions) if conditions else ""

        query = f"""
            SELECT p.id, p.name, p.sport, p.league
            FROM players p
            {where}
            ORDER BY p.name COLLATE NOCASE
            LIMIT ? OFFSET ?
        """
        params.extend([limit, offset])

        cursor = await db.execute(query, params)
        rows = await cursor.fetchall()

        players = []
        for row in rows:
            cursor2 = await db.execute(
                "SELECT college, year_start, year_end FROM player_colleges WHERE player_id = ? ORDER BY year_start",
                [row[0]],
            )
            colleges = [
                CollegeEntry(college=c[0], year_start=c[1], year_end=c[2])
                for c in await cursor2.fetchall()
            ]
            players.append(
                PlayerResponse(
                    id=row[0], name=row[1], sport=row[2], league=row[3], colleges=colleges
                )
            )

        return players
    finally:
        await db.close()


@app.get("/api/quiz/question", response_model=list[QuizQuestion])
async def get_quiz_questions(
    sport: str | None = Query(default=None),
    league: str | None = Query(default=None),
    year_start: int | None = Query(default=None),
    year_end: int | None = Query(default=None),
    count: int = Query(default=1, ge=1, le=50),
):
    db = await get_db()
    try:
        conditions = []
        params: list = []

        if sport:
            conditions.append("p.sport = ?")
            params.append(sport)

        if league:
            conditions.append("p.league = ?")
            params.append(league)

        if year_start is not None or year_end is not None:
            conditions.append("""
                EXISTS (
                    SELECT 1 FROM player_colleges pc2
                    WHERE pc2.player_id = p.id
                    AND (? IS NULL OR pc2.year_start >= ?)
                    AND (? IS NULL OR pc2.year_end <= ?)
                )
            """)
            params.extend([year_start, year_start, year_end, year_end])

        where = "WHERE " + " AND ".join(conditions) if conditions else ""

        query = f"""
            SELECT p.id, p.name, p.sport, p.league
            FROM players p
            {where}
            ORDER BY RANDOM()
            LIMIT ?
        """
        params.append(count)

        cursor = await db.execute(query, params)
        rows = await cursor.fetchall()

        return [
            QuizQuestion(id=r[0], name=r[1], sport=r[2], league=r[3])
            for r in rows
        ]
    finally:
        await db.close()


@app.get("/api/quiz/answer/{player_id}", response_model=QuizAnswer)
async def get_quiz_answer(player_id: int):
    db = await get_db()
    try:
        cursor = await db.execute(
            "SELECT id, name, sport, league FROM players WHERE id = ?", [player_id]
        )
        row = await cursor.fetchone()
        if not row:
            raise HTTPException(status_code=404, detail="Player not found")

        cursor2 = await db.execute(
            "SELECT college, year_start, year_end FROM player_colleges WHERE player_id = ? ORDER BY year_start",
            [player_id],
        )
        colleges = [
            CollegeEntry(college=c[0], year_start=c[1], year_end=c[2])
            for c in await cursor2.fetchall()
        ]

        return QuizAnswer(
            id=row[0], name=row[1], sport=row[2], league=row[3], colleges=colleges
        )
    finally:
        await db.close()


@app.post("/api/quiz/guess", response_model=GuessResult)
async def check_guess(req: GuessRequest):
    db = await get_db()
    try:
        cursor = await db.execute(
            "SELECT id, name FROM players WHERE id = ?", [req.player_id]
        )
        player = await cursor.fetchone()
        if not player:
            raise HTTPException(status_code=404, detail="Player not found")

        cursor2 = await db.execute(
            "SELECT college, year_start, year_end FROM player_colleges WHERE player_id = ?",
            [req.player_id],
        )
        colleges = [
            CollegeEntry(college=c[0], year_start=c[1], year_end=c[2])
            for c in await cursor2.fetchall()
        ]

        guess_lower = req.guess.strip().lower()
        correct = any(
            guess_lower == c.college.lower()
            or guess_lower in c.college.lower()
            or c.college.lower() in guess_lower
            for c in colleges
        )

        return GuessResult(
            correct=correct,
            player_name=player[1],
            guessed=req.guess,
            actual_colleges=colleges,
        )
    finally:
        await db.close()


@app.post("/api/players", response_model=PlayerResponse)
async def create_player(player: PlayerCreate):
    db = await get_db()
    try:
        cursor = await db.execute(
            "INSERT INTO players (name, sport, league) VALUES (?, ?, ?)",
            [player.name, player.sport, player.league],
        )
        player_id = cursor.lastrowid

        for college in player.colleges:
            await db.execute(
                "INSERT INTO player_colleges (player_id, college, year_start, year_end) VALUES (?, ?, ?, ?)",
                [player_id, college.college, college.year_start, college.year_end],
            )

        await db.execute(
            "INSERT INTO players_fts(rowid, name) VALUES (?, ?)",
            [player_id, player.name],
        )

        await db.commit()

        return PlayerResponse(
            id=player_id,
            name=player.name,
            sport=player.sport,
            league=player.league,
            colleges=player.colleges,
        )
    finally:
        await db.close()


# --------------- STATIC FILES ---------------

frontend_dir = os.path.join(os.path.dirname(os.path.dirname(__file__)), "frontend")
app.mount("/static", StaticFiles(directory=frontend_dir), name="static")


@app.get("/{full_path:path}")
async def serve_frontend(full_path: str):
    file_path = os.path.join(frontend_dir, full_path)
    if os.path.isfile(file_path):
        return FileResponse(file_path)
    return FileResponse(os.path.join(frontend_dir, "index.html"))
