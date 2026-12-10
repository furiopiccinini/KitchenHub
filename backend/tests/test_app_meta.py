from sqlalchemy.orm import Session

from app.models import AppMeta


def test_app_meta_persist(db_session: Session) -> None:
    row = AppMeta(key="schema_marker", value="0.1.0")
    db_session.add(row)
    db_session.commit()

    loaded = db_session.get(AppMeta, "schema_marker")
    assert loaded is not None
    assert loaded.value == "0.1.0"
