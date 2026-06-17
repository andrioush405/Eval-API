from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field

from .models import Verdict


class EvaluationCreate(BaseModel):
    prompt: str = Field(min_length=1, max_length=8000)
    model_a: str = Field(min_length=1, max_length=120)
    response_a: str = Field(min_length=1)
    model_b: str = Field(min_length=1, max_length=120)
    response_b: str = Field(min_length=1)


class RatingCreate(BaseModel):
    verdict: Verdict
    note: str | None = Field(default=None, max_length=2000)


class RatingOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    verdict: Verdict
    note: str | None
    created_at: datetime


class EvaluationOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    prompt: str
    model_a: str
    response_a: str
    model_b: str
    response_b: str
    created_at: datetime
    ratings: list[RatingOut]


class StatsOut(BaseModel):
    total: int
    rated: int
    decided: int
    a_win_rate: float | None
    counts: dict[str, int]
