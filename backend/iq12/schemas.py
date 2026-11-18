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


from enum import Enum
from pydantic import ConfigDict, model_validator
from typing import Literal


class ReportAudience(str, Enum):
    myself = 'myself'
    leadership = 'senior_leadership'
    employees = 'employees'


class ReportContent(str, Enum):
    descriptive = 'descriptive'
    relationships = 'relationships'
    details = 'details'
    questions = 'questions'
    feedback = 'feedback'


class ReportInput(BaseModel):
    model_config = ConfigDict(extra='forbid')
    pages: int = Field(default=2, ge=1, le=10, strict=True)
    audience: ReportAudience = ReportAudience.myself
    content: list[ReportContent] = Field(min_length=1, max_length=5)
    layout: Literal['legacy','analyst'] = 'legacy'

    @model_validator(mode='after')
    def unique_categories(self):
        if len(set(self.content)) != len(self.content):
            raise ValueError('Select each report content category only once')
        if self.layout=='analyst' and set(self.content)!={item for item in ReportContent}:
            raise ValueError('The analyst report requires the fixed complete content structure')
        return self


class ReportDownloadInput(BaseModel):
    report_id: str = Field(pattern=r'^[a-f0-9]{64}$')
