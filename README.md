# WhereDidTheyGoToCollege.com

A trivia and reference site for finding out where professional athletes went to college. Search athletes, browse by league, and test your knowledge with two quiz modes.

## Features

- **Search** — Instant search across athletes by name, league, and college era
- **Group Quiz** — Card-flip reveal for playing with friends (everyone guesses, then flip to see the answer)
- **Solo Quiz** — Type your answer and track your score
- **Filtering** — Filter by league (NBA, NFL, MLB, NHL, WNBA, MLS) and college year range
- **Transfer Support** — Players with multiple colleges are tracked with each school and year range

## Tech Stack

- **Backend**: Python / FastAPI / SQLite (via aiosqlite)
- **Frontend**: Vanilla HTML/CSS/JS — no build step, instant load
- **Deploy**: Railway (Nixpacks)

## Local Development

```bash
# Install dependencies
pip install -r requirements.txt

# Seed the database with sample data
python -m backend.seed

# Run the server
uvicorn backend.main:app --reload --port 8000
```

Then open http://localhost:8000

## Database Schema

**players** — `id`, `name`, `sport`, `league`
**player_colleges** — `player_id`, `college`, `year_start`, `year_end`

A player can have multiple college entries (e.g., transfers). Year fields are optional.

## Adding Data

Use the API to add players:

```bash
curl -X POST http://localhost:8000/api/players \
  -H "Content-Type: application/json" \
  -d '{
    "name": "Player Name",
    "sport": "Basketball",
    "league": "NBA",
    "colleges": [
      {"college": "University Name", "year_start": 2018, "year_end": 2020}
    ]
  }'
```

Or add to the seed data in `backend/seed.py` and re-run the seeder.

## Data Sources

For building out the full dataset, consider:

- **Sports Reference** (sports-reference.com) — comprehensive college info for all major sports
- **ESPN player profiles** — include college info on each player page
- **Wikipedia roster pages** — most team rosters list college/university
- **NBA/NFL/MLB/NHL official APIs** — some expose college data in player bios
- **College Football Reference / Basketball Reference** — structured data, scrapeable

The data model is simple: player name + sport + college(s). You can build a scraper that iterates current team rosters from any league and extracts the college field.

## Deploy to Railway

1. Push to GitHub
2. Connect the repo to Railway
3. Railway will auto-detect the Nixpacks config and deploy
4. The database will be created and seeded on first run
