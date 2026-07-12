from fastapi import APIRouter, HTTPException, Query, Request

from ..models.graph import GraphData
from ..services.graph_service import (
    RELATIONS_BY_ENTITY_TYPE,
    RELATION_LABELS,
    GraphService,
)


router = APIRouter(prefix="/api")


@router.get("/graph/{entity_id}", response_model=GraphData)
def get_graph(
    entity_id: str,
    request: Request,
    relationTypes: str | None = Query(default=None),
    limit: int = Query(default=50, ge=1, le=50),
):
    relation_types = None
    if relationTypes is not None:
        relation_types = [
            value.strip()
            for value in relationTypes.split(",")
            if value.strip()
        ]

    try:
        entity_type, _ = GraphService._decode_entity_id(entity_id)
        if relation_types is not None:
            unknown = set(relation_types) - set(RELATION_LABELS)
            invalid = set(relation_types) - set(
                RELATIONS_BY_ENTITY_TYPE[entity_type]
            )
            if unknown or invalid:
                raise ValueError("Unknown or invalid relation type")

        return request.app.state.graph_service.get_neighborhood(
            entity_id,
            relation_types,
            limit,
        )
    except ValueError as error:
        raise HTTPException(status_code=400, detail=str(error)) from error