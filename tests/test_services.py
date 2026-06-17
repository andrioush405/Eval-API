from app import services
from app.models import Verdict


def _seed(db, verdicts):
    ev = services.create_evaluation(
        db,
        prompt="p",
        model_a="m1",
        response_a="a",
        model_b="m2",
        response_b="b",
    )
    for v in verdicts:
        services.add_rating(db, ev.id, verdict=v, note=None)
    return ev


def test_win_rate_counts_only_decided_pairs(db_session):
    _seed(db_session, [Verdict.A, Verdict.B, Verdict.TIE])

    stats = services.compute_stats(db_session)
    assert stats.decided == 2
    assert stats.a_win_rate == 0.5
    assert stats.counts["tie"] == 1


def test_win_rate_is_none_when_nothing_decided(db_session):
    _seed(db_session, [Verdict.TIE, Verdict.BOTH_WEAK])

    stats = services.compute_stats(db_session)
    assert stats.a_win_rate is None
    assert stats.rated == 1


def test_cascade_delete_removes_ratings(db_session):
    ev = _seed(db_session, [Verdict.A, Verdict.A])
    db_session.delete(ev)
    db_session.commit()

    stats = services.compute_stats(db_session)
    assert stats.total == 0
    assert stats.counts["a"] == 0
