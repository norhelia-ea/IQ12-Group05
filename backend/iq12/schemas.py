from pydantic import BaseModel, Field
from uuid import UUID

class SessionInput(BaseModel):
    profile: str = Field(pattern=r"^(coordinator|WH-O01-T\d{2})$")

class StatusInput(BaseModel):
    addressed: bool
    feedback: str | None = Field(default=None, max_length=4000)

class FeedbackInput(BaseModel):
    feedback: str = Field(max_length=4000)

class NoteInput(BaseModel):
    note_id: UUID
    text: str = Field(min_length=1, max_length=4000)

class GrantInput(BaseModel):
    enabled: bool

class AIInput(BaseModel):
    refresh: bool = False

class ChatInput(BaseModel):
    message: str = Field(min_length=1, max_length=4000)
    question: str | None = Field(default=None, pattern=r"^Q(?:0[0-9]|1[0-2])$")
    snapshot_id: UUID | None = None
