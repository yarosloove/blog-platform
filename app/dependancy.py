from typing import Annotated
import uuid
import datetime
from fastapi import Depends, HTTPException, Header
from sqlalchemy import select
from app.db import Session
from app.models import Token, User
from sqlalchemy.ext.asyncio import AsyncSession
from app.config import TOKEN_TTL_SEC


async def get_session() -> AsyncSession:
    async with Session() as session:
        yield session


SessionDependency = Annotated[AsyncSession, Depends(get_session, use_cache=True)]


async def get_token(
        x_token: Annotated[uuid.UUID, Header()], session: SessionDependency
) -> Token:
    query = select(Token).where(
        Token.token == x_token,
        Token.creation_time
        >= (datetime.datetime.now() - datetime.timedelta(seconds=TOKEN_TTL_SEC)),
    )
    token = await session.scalar(query)
    if token is None:
        raise HTTPException(401, "Токен не найден")
    return token

TokenDependency = Annotated[Token, Depends(get_token)]


async def get_current_user(
        token: TokenDependency,
        session: SessionDependency
) -> User:
    user = await session.get(User, token.user_id)

    if not user:
        raise HTTPException(401, "Пользователь не найден")

    if not user.is_active:
        raise HTTPException(403, "Пользователь неактивен")

    return user


UserDependency = Annotated[User, Depends(get_current_user)]

