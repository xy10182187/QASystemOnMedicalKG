from pydantic import BaseModel, Field

from .common import EntityRef
from .graph import GraphData


class QuestionRequest(BaseModel):
    question: str = Field(min_length=1, max_length=200)


class EvidencePath(BaseModel):
    nodeIds: list[str]
    edgeIds: list[str]
    label: str


class QuestionResponse(BaseModel):
    resultStatus: str
    answer: str
    questionType: str | None
    questionTypeLabel: str | None
    entities: list[EntityRef]
    graph: GraphData
    evidencePaths: list[EvidencePath]
    suggestedQuestions: list[str]