from pydantic import BaseModel, Field

class SessionInput(BaseModel):
    profile: str = Field(pattern=r"^(coordinator|WH-O01-T\d{2})$")

class StatusInput(BaseModel):
    addressed: bool
    feedback: str = Field(default="", max_length=4000)

class GrantInput(BaseModel):
    enabled: bool

class AIInput(BaseModel):
    refresh: bool = False

class ChatInput(BaseModel):
    message: str = Field(min_length=1, max_length=4000)
    question: str | None = Field(default=None, pattern=r"^Q(?:0[0-9]|1[0-2])$")
