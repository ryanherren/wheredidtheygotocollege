from pydantic import BaseModel
from typing import Optional


class CollegeEntry(BaseModel):
    college: str
    year_start: Optional[int] = None
    year_end: Optional[int] = None


class PlayerCreate(BaseModel):
    name: str
    sport: str
    league: Optional[str] = None
    colleges: list[CollegeEntry]


class PlayerResponse(BaseModel):
    id: int
    name: str
    sport: str
    league: Optional[str] = None
    colleges: list[CollegeEntry]


class QuizQuestion(BaseModel):
    id: int
    name: str
    sport: str
    league: Optional[str] = None


class QuizAnswer(BaseModel):
    id: int
    name: str
    sport: str
    league: Optional[str] = None
    colleges: list[CollegeEntry]


class GuessRequest(BaseModel):
    player_id: int
    guess: str


class GuessResult(BaseModel):
    correct: bool
    player_name: str
    guessed: str
    actual_colleges: list[CollegeEntry]


class StatsResponse(BaseModel):
    total_players: int
    sports: list[str]
    leagues: list[str]
