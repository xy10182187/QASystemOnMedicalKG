from pydantic import BaseModel


class EntityRef(BaseModel):
    id: str
    name: str
    type: str
    typeLabel: str | None = None