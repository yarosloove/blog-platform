from fastapi import HTTPException
from app.models import ORM_CLS, ORM_OBJ
from sqlalchemy.exc import IntegrityError
from sqlalchemy.ext.asyncio import AsyncSession


async def add_item(session: AsyncSession, item: ORM_OBJ):
    session.add(item)
    try:
        await session.commit()
        await session.refresh(item)

    except IntegrityError as err:
        await session.rollback()
        raise HTTPException(409, "Элемент же существует")


async def get_item_by_id(
        session: AsyncSession, orm_cls: ORM_CLS, item_id: int
) -> ORM_OBJ:
    orm_obj = await session.get(orm_cls, item_id)
    if orm_obj is None:
        raise HTTPException(404, "Элемент не найден")
    return orm_obj


async def delete_item(session: AsyncSession, item: ORM_OBJ):
    await session.delete(item)
    await session.commit()
