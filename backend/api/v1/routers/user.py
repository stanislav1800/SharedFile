from typing import Annotated

from fastapi import APIRouter, Query
from sqlmodel import select

from backend.database import SessionDep
from backend.models.user import UserCreate, UserPublic, UserUpdate, User
from backend.exceptions import UserNotFoundException

router = APIRouter()

@router.post("/create/", response_model=UserPublic)
async def create_user(user: UserCreate, session: SessionDep):
    db_user = User.model_validate(user)
    session.add(db_user)
    await session.commit()
    await session.refresh(db_user)
    return db_user

@router.get("/all/", response_model=list[UserPublic])
async def get_users(
    session: SessionDep,
    offset: int = 0,
    limit: Annotated[int, Query(le=100)] = 100,
):
    users = await session.exec(select(User).offset(offset).limit(limit)).all()
    return users

@router.get("/{user_id}", response_model=UserPublic)
async def get_user(user_id: int, session: SessionDep):
    user = await session.get(User, user_id)
    if not user:
        raise UserNotFoundException
    return user

@router.get("/telegram/{telegram_id}", response_model=UserPublic)
async def get_user(telegram_id: int, session: SessionDep):
    result = await session.exec(select(User).where(User.telegram_id==telegram_id))
    user = result.first()
    if not user:
        raise UserNotFoundException
    return user

@router.patch("/{user_id}", response_model=UserPublic)
async def update_user(user_id: int, user: UserUpdate, session: SessionDep):
    user_db = await session.get(User, user_id)
    if not user:
        raise UserNotFoundException
    user_data = user.model_dump(exclude_unset=True)
    user_db.sqlmodel_update(user_data)
    session.add(user_db)
    await session.commit()
    await session.refresh(user_db)
    return user_db

@router.delete("/{user_id}")
async def delete_user(user_id: int, session: SessionDep):
    hero = await session.get(User, user_id)
    if not hero:
        raise UserNotFoundException
    await session.delete(hero)
    await session.commit()
    return {"ok": True}
