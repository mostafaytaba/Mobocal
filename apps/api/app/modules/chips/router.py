from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.session import get_session
from app.modules.catalog.schemas import ProductListItem
from app.modules.chips import service
from app.modules.chips.schemas import ChipDetailOut, ChipOut

router = APIRouter(tags=["chips"])


@router.get("/chips/{slug}", response_model=ChipDetailOut)
async def get_chip(
    slug: str,
    limit: int = Query(50, ge=1, le=200),
    session: AsyncSession = Depends(get_session),
):
    chip = await service.get_chip_by_slug(session, slug)
    if chip is None:
        raise HTTPException(status_code=404, detail="chip not found")
    products = await service.list_products_for_chip(session, chip.id, limit)
    payload = ChipOut.model_validate(chip).model_dump()
    payload["products"] = [ProductListItem.model_validate(p) for p in products]
    return ChipDetailOut(**payload)
