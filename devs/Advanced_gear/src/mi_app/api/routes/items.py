"""Endpoints REST de Items delegando la lógica al servicio."""

from __future__ import annotations

from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, Query, status

from mi_app.api.dependencies import get_item_service, require_api_token
from mi_app.api.schemas.item import ItemCreate, ItemOut, ItemUpdate
from mi_app.domain.exceptions import DuplicateSkuError, ItemNotFoundError
from mi_app.services.item_service import ItemService

router = APIRouter(
    prefix="/api/v1/items",
    tags=["items"],
    dependencies=[Depends(require_api_token)],
)

_SVC_DEP = Depends(get_item_service)


@router.post("", response_model=ItemOut, status_code=status.HTTP_201_CREATED)
def create_item(
    payload: ItemCreate,
    service: Annotated[ItemService, _SVC_DEP],
) -> ItemOut:
    """Crea un Item validando unicidad de SKU en el servicio."""
    try:
        item = service.create_item(
            sku=payload.sku,
            name=payload.name,
            price_cents=payload.price_cents,
            active=payload.active,
        )
    except DuplicateSkuError as err:
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail=str(err)) from err
    return ItemOut.model_validate(item)


@router.get("", response_model=list[ItemOut])
def list_items(
    service: Annotated[ItemService, _SVC_DEP],
    limit: Annotated[int, Query(ge=1, le=200)] = 50,
    offset: Annotated[int, Query(ge=0)] = 0,
) -> list[ItemOut]:
    """Lista Items paginados."""
    return [ItemOut.model_validate(it) for it in service.list_items(limit=limit, offset=offset)]


@router.get("/{item_id}", response_model=ItemOut)
def get_item(
    item_id: str,
    service: Annotated[ItemService, _SVC_DEP],
) -> ItemOut:
    """Obtiene un Item por identificador."""
    try:
        return ItemOut.model_validate(service.get_item(item_id))
    except ItemNotFoundError as err:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(err)) from err


@router.patch("/{item_id}", response_model=ItemOut)
def update_item(
    item_id: str,
    payload: ItemUpdate,
    service: Annotated[ItemService, _SVC_DEP],
) -> ItemOut:
    """Actualiza parcialmente un Item existente."""
    try:
        updated = service.update_item(
            item_id,
            name=payload.name,
            price_cents=payload.price_cents,
            active=payload.active,
        )
    except ItemNotFoundError as err:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(err)) from err
    except ValueError as err:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY, detail=str(err)
        ) from err
    return ItemOut.model_validate(updated)


@router.delete("/{item_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_item(
    item_id: str,
    service: Annotated[ItemService, _SVC_DEP],
) -> None:
    """Elimina un Item existente."""
    try:
        service.delete_item(item_id)
    except ItemNotFoundError as err:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(err)) from err
