from pydantic import BaseModel, validator
import re

class DiagramRequest(BaseModel):
    description: str

    @validator("description")
    def validate_description(cls, v):
        if not v.strip():
            raise ValueError("Description cannot be empty")
        if len(v) > 1000:
            raise ValueError("Description too long")
        if not re.match(r"^[\w\s.,;:!?'\-\n]+$", v):
            raise ValueError("Description contains invalid characters")
        return v

class AssistantRequest(BaseModel):
    query: str

    @validator("query")
    def validate_query(cls, v):
        if not v.strip():
            raise ValueError("Query cannot be empty")
        if len(v) > 1000:
            raise ValueError("Query too long")
        if not re.match(r'^[\w\s.,;:!?\'-]+$', v):
            raise ValueError("Query contains invalid characters")
        return v