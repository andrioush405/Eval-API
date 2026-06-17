from datetime import datetime

import strawberry
from fastapi import Depends
from sqlalchemy.orm import Session
from starlette.requests import Request
from strawberry.types import Info

from . import services
from .db import get_db
from .models import Evaluation as EvaluationModel
from .models import Verdict as VerdictEnum
from .security import check_api_key

# Reuse the one Verdict definition for GraphQL too, so REST and GraphQL can't drift apart.
Verdict = strawberry.enum(VerdictEnum)


@strawberry.type
class RatingType:
    id: int
    verdict: Verdict
    note: str | None
    created_at: datetime


@strawberry.type
class EvaluationType:
    id: int
    prompt: str
    model_a: str
    response_a: str
    model_b: str
    response_b: str
    created_at: datetime
    ratings: list[RatingType]


@strawberry.type
class StatsType:
    total: int
    rated: int
    decided: int
    a_win_rate: float | None
    counts: strawberry.scalars.JSON


@strawberry.input
class CreateEvaluationInput:
    prompt: str
    model_a: str
    response_a: str
    model_b: str
    response_b: str


@strawberry.input
class AddRatingInput:
    verdict: Verdict
    note: str | None = None


def _to_type(model: EvaluationModel) -> EvaluationType:
    return EvaluationType(
        id=model.id,
        prompt=model.prompt,
        model_a=model.model_a,
        response_a=model.response_a,
        model_b=model.model_b,
        response_b=model.response_b,
        created_at=model.created_at,
        ratings=[
            RatingType(id=r.id, verdict=r.verdict, note=r.note, created_at=r.created_at)
            for r in model.ratings
        ],
    )


def _db(info: Info) -> Session:
    return info.context["db"]


@strawberry.type
class Query:
    @strawberry.field
    def evaluations(self, info: Info, limit: int = 50, offset: int = 0) -> list[EvaluationType]:
        rows = services.list_evaluations(_db(info), limit=limit, offset=offset)
        return [_to_type(r) for r in rows]

    @strawberry.field
    def evaluation(self, info: Info, id: int) -> EvaluationType:
        return _to_type(services.get_evaluation(_db(info), id))

    @strawberry.field
    def stats(self, info: Info) -> StatsType:
        s = services.compute_stats(_db(info))
        return StatsType(
            total=s.total,
            rated=s.rated,
            decided=s.decided,
            a_win_rate=s.a_win_rate,
            counts=s.counts,
        )


@strawberry.type
class Mutation:
    @strawberry.mutation
    def create_evaluation(self, info: Info, input: CreateEvaluationInput) -> EvaluationType:
        check_api_key(info.context["request"])
        model = services.create_evaluation(
            _db(info),
            prompt=input.prompt,
            model_a=input.model_a,
            response_a=input.response_a,
            model_b=input.model_b,
            response_b=input.response_b,
        )
        return _to_type(model)

    @strawberry.mutation
    def add_rating(self, info: Info, evaluation_id: int, input: AddRatingInput) -> EvaluationType:
        check_api_key(info.context["request"])
        model = services.add_rating(
            _db(info), evaluation_id, verdict=input.verdict, note=input.note
        )
        return _to_type(model)


schema = strawberry.Schema(query=Query, mutation=Mutation)


def get_context(request: Request, db: Session = Depends(get_db)) -> dict:
    return {"request": request, "db": db}
