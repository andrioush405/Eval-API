from dataclasses import dataclass

from sqlalchemy import func, select
from sqlalchemy.orm import Session, selectinload

from .errors import NotFoundError
from .models import Evaluation, Rating, Verdict


@dataclass
class Stats:
    total: int
    rated: int
    decided: int
    a_win_rate: float | None
    counts: dict[str, int]


def create_evaluation(
    db: Session,
    *,
    prompt: str,
    model_a: str,
    response_a: str,
    model_b: str,
    response_b: str,
) -> Evaluation:
    evaluation = Evaluation(
        prompt=prompt,
        model_a=model_a,
        response_a=response_a,
        model_b=model_b,
        response_b=response_b,
    )
    db.add(evaluation)
    db.commit()
    db.refresh(evaluation)
    return evaluation


def list_evaluations(db: Session, *, limit: int = 50, offset: int = 0) -> list[Evaluation]:
    # selectinload avoids the N+1 query when each evaluation's ratings get read.
    stmt = (
        select(Evaluation)
        .options(selectinload(Evaluation.ratings))
        .order_by(Evaluation.id.desc())
        .limit(limit)
        .offset(offset)
    )
    return list(db.scalars(stmt))


def get_evaluation(db: Session, evaluation_id: int) -> Evaluation:
    stmt = (
        select(Evaluation)
        .options(selectinload(Evaluation.ratings))
        .where(Evaluation.id == evaluation_id)
    )
    evaluation = db.scalars(stmt).first()
    if evaluation is None:
        raise NotFoundError(f"evaluation {evaluation_id} not found")
    return evaluation


def add_rating(db: Session, evaluation_id: int, *, verdict: Verdict, note: str | None) -> Evaluation:
    evaluation = get_evaluation(db, evaluation_id)
    db.add(Rating(evaluation_id=evaluation.id, verdict=verdict, note=note))
    db.commit()
    db.refresh(evaluation)
    return evaluation


def compute_stats(db: Session) -> Stats:
    total = db.scalar(select(func.count(Evaluation.id))) or 0
    rated = db.scalar(select(func.count(func.distinct(Rating.evaluation_id)))) or 0

    counts = {v.value: 0 for v in Verdict}
    rows = db.execute(select(Rating.verdict, func.count()).group_by(Rating.verdict)).all()
    for verdict, n in rows:
        # verdict comes back as the Verdict enum; .value is the stored string.
        key = verdict.value if isinstance(verdict, Verdict) else str(verdict)
        counts[key] = n

    decided = counts["a"] + counts["b"]
    a_win_rate = counts["a"] / decided if decided else None

    return Stats(total=total, rated=rated, decided=decided, a_win_rate=a_win_rate, counts=counts)
