import enum
from datetime import datetime, timezone

from sqlalchemy import Enum, ForeignKey, Index, String, Text, func
from sqlalchemy.orm import Mapped, mapped_column, relationship

from .db import Base


class Verdict(str, enum.Enum):
    A = "a"
    B = "b"
    TIE = "tie"
    BOTH_WEAK = "both_weak"


def _now() -> datetime:
    return datetime.now(timezone.utc)


class Evaluation(Base):
    __tablename__ = "evaluations"

    id: Mapped[int] = mapped_column(primary_key=True)
    prompt: Mapped[str] = mapped_column(Text)
    model_a: Mapped[str] = mapped_column(String(120))
    response_a: Mapped[str] = mapped_column(Text)
    model_b: Mapped[str] = mapped_column(String(120))
    response_b: Mapped[str] = mapped_column(Text)
    created_at: Mapped[datetime] = mapped_column(default=_now, server_default=func.now())

    ratings: Mapped[list["Rating"]] = relationship(
        back_populates="evaluation",
        cascade="all, delete-orphan",
        order_by="Rating.id",
    )


class Rating(Base):
    __tablename__ = "ratings"

    id: Mapped[int] = mapped_column(primary_key=True)
    evaluation_id: Mapped[int] = mapped_column(
        ForeignKey("evaluations.id", ondelete="CASCADE"),
    )
    # native_enum=False keeps this a portable VARCHAR + check across SQLite and Postgres.
    # values_callable stores the value ("a"), not the member name ("A").
    verdict: Mapped[Verdict] = mapped_column(
        Enum(Verdict, native_enum=False, length=16, values_callable=lambda e: [m.value for m in e]),
    )
    note: Mapped[str | None] = mapped_column(Text, nullable=True)
    created_at: Mapped[datetime] = mapped_column(default=_now, server_default=func.now())

    evaluation: Mapped[Evaluation] = relationship(back_populates="ratings")


# Index the foreign key so listing ratings for an evaluation stays fast as the table grows.
Index("ix_ratings_evaluation_id", Rating.evaluation_id)
