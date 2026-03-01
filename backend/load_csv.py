"""
Load player data from a CSV file.
Expected CSV columns: name, sport, league, college, year_start (optional), year_end (optional)

Players with multiple colleges should have multiple rows.

Usage:
    python3 -m backend.load_csv data/players.csv
"""

import asyncio
import csv
import os
import sys
from collections import defaultdict

sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))

from backend.database import init_db, get_db


async def load_csv(filepath: str):
    await init_db()
    db = await get_db()

    players: dict[str, dict] = {}

    with open(filepath, newline='', encoding='utf-8') as f:
        reader = csv.DictReader(f)
        for row in reader:
            name = row['name'].strip()
            sport = row['sport'].strip()
            league = row.get('league', '').strip() or None
            college = row['college'].strip()
            year_start = int(row['year_start']) if row.get('year_start', '').strip() else None
            year_end = int(row['year_end']) if row.get('year_end', '').strip() else None

            key = f"{name}|{sport}|{league}"
            if key not in players:
                players[key] = {
                    'name': name,
                    'sport': sport,
                    'league': league,
                    'colleges': [],
                }
            players[key]['colleges'].append((college, year_start, year_end))

    count = 0
    try:
        for player in players.values():
            existing = await db.execute(
                "SELECT id FROM players WHERE name = ? AND sport = ? AND (league = ? OR (league IS NULL AND ? IS NULL))",
                [player['name'], player['sport'], player['league'], player['league']],
            )
            if await existing.fetchone():
                continue

            cursor = await db.execute(
                "INSERT INTO players (name, sport, league) VALUES (?, ?, ?)",
                [player['name'], player['sport'], player['league']],
            )
            player_id = cursor.lastrowid

            for college, ys, ye in player['colleges']:
                await db.execute(
                    "INSERT INTO player_colleges (player_id, college, year_start, year_end) VALUES (?, ?, ?, ?)",
                    [player_id, college, ys, ye],
                )

            await db.execute(
                "INSERT INTO players_fts(rowid, name) VALUES (?, ?)",
                [player_id, player['name']],
            )
            count += 1

        await db.commit()
        print(f"Loaded {count} new players from {filepath}")
    finally:
        await db.close()


if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Usage: python3 -m backend.load_csv <csv_file>")
        sys.exit(1)
    asyncio.run(load_csv(sys.argv[1]))
