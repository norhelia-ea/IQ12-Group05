"""V2 contracts. Qualification and presentation are active through Phase 3.

Finding identity is intentionally independent of qualification policy, display,
progress grouping, selected question, notes, and AI output.
"""
import json
from typing import Literal, Self
from uuid import UUID

from pydantic import AwareDatetime, BaseModel, ConfigDict, Field, computed_field, field_validator, model_validator
from .config import LOCAL_V2

DetectionType = Literal[
    "Score Difference", "Connected Strength", "Connected Weakness", "Unique Relationship"
]
IDENTITY_FORMAT_VERSION = "1"
V2_POLICY_VERSION = "iq12-local-v2-bh05-r070-1" if LOCAL_V2 else "iq12-v2"


class FrozenContract(BaseModel):
    model_config = ConfigDict(frozen=True, extra="forbid")


class DetectionIdentity(FrozenContract):
    team_id: str = Field(pattern=r"^[A-Za-z0-9_-]+$")
    year: int = Field(ge=1900, le=9999)
    type: DetectionType
    questions: tuple[str, ...] = Field(min_length=1, max_length=3)

    @field_validator("questions")
    @classmethod
    def canonical_questions(cls, value):
        allowed = {f"Q{i:02d}" for i in range(13)}
        if len(set(value)) != len(value) or any(q not in allowed for q in value):
            raise ValueError("Use distinct question IDs from Q00 through Q12")
        return tuple(sorted(value))

    @model_validator(mode="after")
    def pattern_size(self) -> Self:
        expected = {"Score Difference": {1}, "Unique Relationship": {2, 3}}
        if len(self.questions) not in expected.get(self.type, {2, 3}):
            raise ValueError("Question count does not match the detection type")
        return self

    @property
    def finding_id(self) -> str:
        return f"{self.team_id}:{self.year}:{self.type}:{'-'.join(self.questions)}"

    @classmethod
    def parse(cls, finding_id: str) -> Self:
        """Reject noncanonical identifiers rather than reinterpret legacy records."""
        team, year, kind, questions = finding_id.split(":")
        result = cls(team_id=team, year=int(year), type=kind, questions=questions.split("-"))
        if result.finding_id != finding_id:
            raise ValueError("Noncanonical detection ID")
        return result


def detection_id(team_id, year, kind, questions) -> str:
    """The existing ID format, now centrally validated and question-order stable."""
    return DetectionIdentity(team_id=team_id, year=year, type=kind, questions=questions).finding_id


class V2QualificationPolicy(FrozenContract):
    """Approved statistical policy, active from Phase 2."""
    version: Literal["iq12-v2"] = "iq12-v2"
    alpha: Literal[0.05] = 0.05
    connected_r_min_exclusive: Literal[0.75] = 0.75
    connected_requires_every_item_welch: Literal[True] = True
    automatic_alpha_relaxation: Literal[False] = False


class LocalV2QualificationPolicy(FrozenContract):
    """Approved V2 configuration shared by local and hosted startup."""
    version: Literal["iq12-local-v2-bh05-r070-1"] = "iq12-local-v2-bh05-r070-1"
    alpha: Literal[0.05] = 0.05
    connected_r_min_exclusive: Literal[0.70] = 0.70
    connected_requires_every_item_welch: Literal[True] = True
    automatic_alpha_relaxation: Literal[False] = False
    unique_adjustment: Literal["BH"] = "BH"
    unique_q: Literal[0.05] = 0.05
    bh_family_size: Literal[78] = 78


def active_qualification_policy():
    return LocalV2QualificationPolicy() if LOCAL_V2 else V2QualificationPolicy()


class DetectionPresentationContract(FrozenContract):
    """Presentation metadata. It never selects or qualifies a finding.

    There is deliberately no writable progress-parent field. Every displayed
    relationship owns its progress ID; a covered score has none.
    """
    identity: DetectionIdentity
    displayed: bool
    suppression_reason: Literal["contained_connected_pair", "contained_unique_pair", "connected_precedence"] | None = None
    represented_by_ids: tuple[str, ...] = ()
    covered_by_displayed_relationship_ids: tuple[str, ...] = ()

    @model_validator(mode="after")
    def validate_links(self) -> Self:
        if self.displayed == (self.suppression_reason is not None):
            raise ValueError("Only suppressed findings have a suppression reason")
        if self.identity.type == "Score Difference" and not self.displayed:
            raise ValueError("A qualifying score remains visible")
        if self.displayed and self.represented_by_ids:
            raise ValueError("Displayed findings cannot inherit a representative's progress")
        if not self.displayed and not self.represented_by_ids:
            raise ValueError("A suppressed finding must retain its visible representatives")
        if self.covered_by_displayed_relationship_ids and self.identity.type != "Score Difference":
            raise ValueError("Coverage links are for scores, not relationship progress parents")
        if self.suppression_reason == "contained_connected_pair" and (
            self.identity.type not in {"Connected Strength", "Connected Weakness"}
            or len(self.identity.questions) != 2
        ):
            raise ValueError("Contained-pair suppression applies only to Connected pairs")
        if self.suppression_reason == "connected_precedence" and self.identity.type != "Unique Relationship":
            raise ValueError("Connected precedence suppresses a Unique Relationship")
        if self.suppression_reason == "contained_unique_pair" and (
            self.identity.type != "Unique Relationship" or len(self.identity.questions) != 2
        ):
            raise ValueError("Contained Unique suppression applies only to Unique pairs")
        for link in self.represented_by_ids + self.covered_by_displayed_relationship_ids:
            other = DetectionIdentity.parse(link)
            if (other.team_id, other.year) != (self.identity.team_id, self.identity.year):
                raise ValueError("Detection links must stay within the same team and year")
            if other.type == "Score Difference" or link == self.identity.finding_id:
                raise ValueError("Links must identify other relationship findings")
            partial_connected = (self.suppression_reason == "connected_precedence"
                                 and len(self.identity.questions) == 3
                                 and other.type.startswith("Connected")
                                 and len(set(self.identity.questions) & set(other.questions)) >= 2)
            if not partial_connected and not set(self.identity.questions) <= set(other.questions):
                raise ValueError("A representative must contain the finding's questions")
            if self.suppression_reason == "contained_connected_pair" and (
                other.type != self.identity.type or len(other.questions) != 3
            ):
                raise ValueError("A contained Connected pair requires a same-type trio")
            if self.suppression_reason == "connected_precedence" and not other.type.startswith("Connected"):
                raise ValueError("Unique suppression requires a Connected representative")
            if self.suppression_reason == "contained_unique_pair" and (
                other.type != "Unique Relationship" or len(other.questions) != 3
            ):
                raise ValueError("A contained Unique pair requires a Unique trio")
        return self

    @computed_field
    @property
    def counts_toward_progress(self) -> bool:
        return self.displayed and not self.covered_by_displayed_relationship_ids

    @computed_field
    @property
    def progress_id(self) -> str | None:
        return self.identity.finding_id if self.counts_toward_progress else None


class SavedNoteContract(FrozenContract):
    """Append-only detection note, independent of completion state."""
    note_id: UUID
    identity: DetectionIdentity
    saved_at: AwareDatetime
    saved_by: str = Field(min_length=1)
    text: str = Field(min_length=1, max_length=4000)


class AIGenerationSnapshotContract(FrozenContract):
    """Immutable output snapshot; restoring it requires no provider call.

    payload_json preserves the original text, questions and citation metadata.
    note_ids lists the ordered note context used for this output, not today's notes.
    """
    snapshot_id: UUID
    identity: DetectionIdentity
    created_at: AwareDatetime
    note_ids: tuple[UUID, ...] = ()
    policy_version: str = Field(min_length=1)
    prompt_version: str = Field(min_length=1)
    corpus_fingerprint: str = Field(min_length=1)
    payload_json: str

    @field_validator("payload_json")
    @classmethod
    def object_payload(cls, value):
        if not isinstance(json.loads(value), dict):
            raise ValueError("Snapshot payload must be a JSON object")
        return value

    @field_validator("note_ids")
    @classmethod
    def distinct_notes(cls, value):
        if len(set(value)) != len(value):
            raise ValueError("Snapshot note context cannot contain duplicate notes")
        return value
