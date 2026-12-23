"""Pruebas de integración del repositorio SQLAlchemy (requiere sqlalchemy)."""

from __future__ import annotations

import pytest


@pytest.mark.integration
def test_sqlalchemy_repository_crud_roundtrip() -> None:
    sa = pytest.importorskip("sqlalchemy")
    orm = pytest.importorskip("sqlalchemy.orm")

    from mi_app.domain.entities import Item
    from mi_app.infrastructure.orm_models import Base
    from mi_app.repositories.sqlalchemy_repo import SqlAlchemyItemRepository

    engine = sa.create_engine("sqlite:///:memory:", future=True)
    Base.metadata.create_all(engine)
    session_local = orm.sessionmaker(bind=engine, future=True)

    with session_local() as session:
        repo = SqlAlchemyItemRepository(session)
        item = repo.create(Item(sku="db-01", name="Gateway", price_cents=9900))
        assert repo.get_by_sku("DB-01") is not None
        assert len(repo.list_all()) == 1
        assert repo.delete(item.id) is True
