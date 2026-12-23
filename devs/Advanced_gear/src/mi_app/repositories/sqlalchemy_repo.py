"""Repositorio PostgreSQL sobre SQLAlchemy 2.0 mapeando hacia entidades puras."""

from __future__ import annotations

from typing import TYPE_CHECKING

from mi_app.domain.entities import Item

if TYPE_CHECKING:  # pragma: no cover
    from sqlalchemy.orm import Session

    from mi_app.infrastructure.orm_models import OrmItem


class SqlAlchemyItemRepository:
    """Implementación SQLAlchemy de ItemRepository sin filtrar ORM al dominio."""

    def __init__(self, session: Session) -> None:
        self._session = session

    @staticmethod
    def _to_domain(row: OrmItem) -> Item:
        return Item(
            id=row.id,
            sku=row.sku,
            name=row.name,
            price_cents=row.price_cents,
            active=row.active,
            created_at=row.created_at,
        )

    def create(self, item: Item) -> Item:
        from mi_app.infrastructure.orm_models import OrmItem

        row = OrmItem(
            id=item.id,
            sku=item.sku,
            name=item.name,
            price_cents=item.price_cents,
            active=item.active,
            created_at=item.created_at,
        )
        self._session.add(row)
        self._session.flush()
        return self._to_domain(row)

    def get_by_id(self, item_id: str) -> Item | None:
        from mi_app.infrastructure.orm_models import OrmItem

        row = self._session.get(OrmItem, item_id)
        return self._to_domain(row) if row is not None else None

    def get_by_sku(self, sku: str) -> Item | None:
        from sqlalchemy import select

        from mi_app.infrastructure.orm_models import OrmItem

        stmt = select(OrmItem).where(OrmItem.sku == sku.strip().upper())
        row = self._session.scalar(stmt)
        return self._to_domain(row) if row is not None else None

    def list_all(self, *, limit: int = 50, offset: int = 0) -> list[Item]:
        from sqlalchemy import select

        from mi_app.infrastructure.orm_models import OrmItem

        stmt = select(OrmItem).order_by(OrmItem.created_at).offset(offset).limit(limit)
        return [self._to_domain(row) for row in self._session.scalars(stmt).all()]

    def update(self, item: Item) -> Item:
        from mi_app.infrastructure.orm_models import OrmItem

        row = self._session.get(OrmItem, item.id)
        if row is not None:
            row.name = item.name
            row.price_cents = item.price_cents
            row.active = item.active
            self._session.flush()
            return self._to_domain(row)
        return item

    def delete(self, item_id: str) -> bool:
        from mi_app.infrastructure.orm_models import OrmItem

        row = self._session.get(OrmItem, item_id)
        if row is None:
            return False
        self._session.delete(row)
        self._session.flush()
        return True
