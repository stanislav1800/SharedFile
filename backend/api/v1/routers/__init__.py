from fastapi import APIRouter

from . import user, file

router = APIRouter()

router.include_router(file.router, prefix="/file", tags=["File"])
router.include_router(user.router, prefix="/user", tags=["User"])
