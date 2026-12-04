from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.session import get_session
from app.modules.auth.models import AdminUser
from app.modules.auth.schemas import AdminOut, TokenIn, TokenOut
from app.modules.auth.security import (
    create_access_token,
    require_admin,
    verify_password,
)

router = APIRouter(prefix="/auth", tags=["auth"])


@router.post("/token", response_model=TokenOut)
async def login(payload: TokenIn, session: AsyncSession = Depends(get_session)):
    user = await session.scalar(select(AdminUser).where(AdminUser.email == payload.email))
    if user is None or not user.is_active or not verify_password(
        payload.password, user.password_hash
    ):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED, detail="invalid email or password"
        )
    token, expires_in = create_access_token(user.email, user.role)
    return TokenOut(access_token=token, expires_in=expires_in)


@router.get("/me", response_model=AdminOut)
async def me(user: AdminUser = Depends(require_admin)):
    return AdminOut(id=user.id, email=user.email, role=user.role)
