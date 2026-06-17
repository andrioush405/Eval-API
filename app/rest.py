from fastapi import APIRouter, Depends, Query, status
from sqlalchemy.orm import Session

from . import services
from .db import get_db
from .schemas import EvaluationCreate, EvaluationOut, RatingCreate, StatsOut
from .security import require_api_key

router = APIRouter()


@router.post(
    "/evaluations",
    response_model=EvaluationOut,
    status_code=status.HTTP_201_CREATED,
    dependencies=[Depends(require_api_key)],
)
def create_evaluation(body: EvaluationCreate, db: Session = Depends(get_db)) -> EvaluationOut:
    evaluation = services.create_evaluation(db, **body.model_dump())
    return EvaluationOut.model_validate(evaluation)


@router.get("/evaluations", response_model=list[EvaluationOut])
def list_evaluations(
    db: Session = Depends(get_db),
    limit: int = Query(default=50, ge=1, le=200),
    offset: int = Query(default=0, ge=0),
) -> list[EvaluationOut]:
    rows = services.list_evaluations(db, limit=limit, offset=offset)
    return [EvaluationOut.model_validate(r) for r in rows]


@router.get("/evaluations/{evaluation_id}", response_model=EvaluationOut)
def get_evaluation(evaluation_id: int, db: Session = Depends(get_db)) -> EvaluationOut:
    evaluation = services.get_evaluation(db, evaluation_id)
    return EvaluationOut.model_validate(evaluation)


@router.post(
    "/evaluations/{evaluation_id}/ratings",
    response_model=EvaluationOut,
    dependencies=[Depends(require_api_key)],
)
def add_rating(
    evaluation_id: int,
    body: RatingCreate,
    db: Session = Depends(get_db),
) -> EvaluationOut:
    evaluation = services.add_rating(db, evaluation_id, verdict=body.verdict, note=body.note)
    return EvaluationOut.model_validate(evaluation)


@router.get("/stats", response_model=StatsOut)
def stats(db: Session = Depends(get_db)) -> StatsOut:
    result = services.compute_stats(db)
    return StatsOut(**result.__dict__)
