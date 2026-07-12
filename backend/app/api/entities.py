from fastapi import APIRouter, HTTPException, Query, Request


router = APIRouter(prefix="/api/entities")


@router.get("/search")
def search_entities(
    request: Request,
    q: str = Query(min_length=1, max_length=20),
    limit: int = Query(default=10, ge=1, le=20),
):
    query = q.strip()
    if not query:
        raise HTTPException(
            status_code=422,
            detail="q must contain at least one non-space character",
        )

    return {"items": request.app.state.graph_service.search_entities(query, limit)}