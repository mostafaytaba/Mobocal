from fastapi import APIRouter, Depends, Query
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.session import get_session
from app.modules.catalog.schemas import ProductListItem
from app.modules.search import service
from app.modules.search.schemas import SearchOut

router = APIRouter(tags=["search"])


@router.get("/search", response_model=SearchOut)
async def search(
    q: str = Query(..., min_length=1, max_length=120),
    limit: int = Query(10, ge=1, le=50),
    session: AsyncSession = Depends(get_session),
):
    items = await service.search_products(session, q, limit)
    return SearchOut(query=q, items=[ProductListItem.model_validate(item) for item in items])
