from fastapi import APIRouter, HTTPException, Request

from py2neo.errors import (
    ConnectionBroken,
    ConnectionLimit,
    ConnectionUnavailable,
    Neo4jError,
    ProtocolError,
    ServiceUnavailable,
)

from ..models.qa import QuestionRequest, QuestionResponse


router = APIRouter(prefix="/api")
NEO4J_ERRORS = (
    ConnectionBroken,
    ConnectionLimit,
    ConnectionUnavailable,
    Neo4jError,
    OSError,
    ProtocolError,
    ServiceUnavailable,
)


@router.post("/qa", response_model=QuestionResponse)
def ask_question(request: Request, payload: QuestionRequest):
    try:
        return request.app.state.qa_service.ask(payload.question)
    except NEO4J_ERRORS as error:
        raise HTTPException(
            status_code=503,
            detail={
                "code": "neo4j_unavailable",
                "message": "知识图谱服务暂不可用",
            },
        ) from error