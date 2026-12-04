from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.config import get_settings
from app.db.session import get_session
from app.modules.compare import service
from app.modules.compare.schemas import CompareOut

router = APIRouter(tags=["compare"])


@router.get("/compare", response_model=CompareOut)
async def compare(
    ids: str = Query(..., description="شناسه دستگاه‌ها با کاما، حداکثر ۴ عدد"),
    session: AsyncSession = Depends(get_session),
):
    settings = get_settings()
    try:
        parsed = [int(part) for part in ids.split(",") if part.strip()]
    except ValueError:
        raise HTTPException(status_code=422, detail="ids must be a comma separated list of integers")

    if not parsed:
        raise HTTPException(status_code=422, detail="at least one id is required")
    if len(parsed) > settings.compare_max_items:
        raise HTTPException(
            status_code=422,
            detail=f"at most {settings.compare_max_items} devices can be compared",
        )

    payload = await service.compare(session, parsed)
    if not payload.products:
        raise HTTPException(status_code=404, detail="no products found for given ids")
    return payload
