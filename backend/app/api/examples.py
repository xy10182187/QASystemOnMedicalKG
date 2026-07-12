from fastapi import APIRouter

from ..services.examples import examples_response


router = APIRouter(prefix="/api")


@router.get("/examples")
def get_examples():
    return {"items": examples_response()}