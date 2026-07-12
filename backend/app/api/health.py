from fastapi import APIRouter, Request


router = APIRouter(prefix="/api")


@router.get("/health")
def health(request: Request):
    return request.app.state.health_service.status()