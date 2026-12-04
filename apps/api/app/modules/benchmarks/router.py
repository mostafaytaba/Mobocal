from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.session import get_session
from app.modules.benchmarks import service
from app.modules.benchmarks.models import BenchmarkTest
from app.modules.benchmarks.schemas import RankingOut, TestOut

router = APIRouter(tags=["benchmarks"])


@router.get("/tests", response_model=list[TestOut])
async def list_tests(session: AsyncSession = Depends(get_session)):
    rows = await session.scalars(select(BenchmarkTest).order_by(BenchmarkTest.id))
    return [service.to_test_out(test) for test in rows]


@router.get("/rankings/{test_slug}", response_model=RankingOut)
async def get_ranking(
    test_slug: str,
    category: str | None = Query(None),
    limit: int = Query(50, ge=1, le=200),
    session: AsyncSession = Depends(get_session),
):
    payload = await service.rankings(session, test_slug, category, limit)
    if payload is None:
        raise HTTPException(status_code=404, detail="test not found")
    test, items = payload
    return RankingOut(test=service.to_test_out(test), category=category, items=items)
