"""Phase 1 contracts only; no provider requests, demo generation or live DB."""
import json
from datetime import datetime, timezone
from uuid import uuid4

import pytest
from pydantic import ValidationError

from iq12.contracts import (
    AIGenerationSnapshotContract, DetectionIdentity, DetectionPresentationContract,
    SavedNoteContract, V2QualificationPolicy, detection_id,
)


def identity(kind="Connected Weakness", qs=("Q01", "Q04", "Q06"), team="WH-O01-T01", year=2026):
    return DetectionIdentity(team_id=team, year=year, type=kind, questions=qs)


def test_identity_preserves_existing_format_and_ignores_question_order():
    expected = "WH-O01-T01:2026:Connected Weakness:Q01-Q04-Q06"
    assert identity().finding_id == expected
    assert detection_id("WH-O01-T01", 2026, "Connected Weakness", ["Q06", "Q01", "Q04"]) == expected
    assert DetectionIdentity.parse(expected) == identity()
    assert identity(team="WH-O01-T02").finding_id != expected
    assert identity(year=2025).finding_id != expected
    assert identity(kind="Connected Strength").finding_id != expected
    with pytest.raises(ValueError):
        DetectionIdentity.parse("WH-O01-T01:2026:Connected Weakness:Q06-Q01-Q04")


@pytest.mark.parametrize("kind,qs", [
    ("Score Difference", ["Q01", "Q02"]), ("Unique Relationship", ["Q01"]),
    ("Unique Relationship", ["Q01", "Q02", "Q03", "Q04"]),
    ("Connected Weakness", ["Q01", "Q01"]), ("Connected Strength", ["Q13", "Q02"]),
])
def test_invalid_identity_is_rejected(kind, qs):
    with pytest.raises(ValidationError):
        identity(kind, qs)


def test_v2_policy_is_fixed_and_active_from_phase2():
    policy = V2QualificationPolicy()
    assert (policy.alpha, policy.connected_r_min_exclusive) == (.05, .75)
    assert policy.connected_requires_every_item_welch and not policy.automatic_alpha_relaxation
    with pytest.raises(ValidationError):
        V2QualificationPolicy(alpha=.10)
    from iq12.analytics import TIERS, QUALIFICATION_POLICY
    assert TIERS == [.05]
    assert QUALIFICATION_POLICY == policy


def test_shared_question_does_not_share_relationship_completion():
    connected = DetectionPresentationContract(identity=identity(), displayed=True)
    unique = DetectionPresentationContract(identity=identity("Unique Relationship", ("Q01", "Q09")), displayed=True)
    other_trio = DetectionPresentationContract(identity=identity(qs=("Q01", "Q04", "Q08")), displayed=True)
    assert len({x.progress_id for x in [connected, unique, other_trio]}) == 3
    assert all(x.counts_toward_progress for x in [connected, unique, other_trio])


def test_hidden_pair_has_no_progress_parent_and_keeps_all_representatives():
    parents = (identity().finding_id, identity(qs=("Q01", "Q04", "Q08")).finding_id)
    pair = DetectionPresentationContract(
        identity=identity(qs=("Q01", "Q04")), displayed=False,
        suppression_reason="contained_connected_pair", represented_by_ids=parents,
    )
    assert pair.progress_id is None and not pair.counts_toward_progress
    assert pair.represented_by_ids == parents
    unique = DetectionPresentationContract(
        identity=identity("Unique Relationship", ("Q01", "Q04")), displayed=False,
        suppression_reason="connected_precedence", represented_by_ids=parents,
    )
    assert unique.progress_id is None


@pytest.mark.parametrize("kind,qs", [
    ("Connected Weakness", ("Q01", "Q04", "Q06")),
    ("Unique Relationship", ("Q01", "Q09")),
])
def test_score_is_visible_but_untrackable_when_covered_by_either_relationship(kind, qs):
    score = DetectionPresentationContract(
        identity=identity("Score Difference", ("Q01",)), displayed=True,
        covered_by_displayed_relationship_ids=(identity(kind, qs).finding_id,),
    )
    assert score.displayed and score.progress_id is None
    assert not score.counts_toward_progress
    standalone = DetectionPresentationContract(identity=score.identity, displayed=True)
    assert standalone.progress_id == score.identity.finding_id


@pytest.mark.parametrize("kwargs", [
    {"displayed": False},
    {"displayed": True, "represented_by_ids": ("WH-O01-T01:2026:Connected Weakness:Q01-Q04-Q08",)},
    {"displayed": True, "covered_by_displayed_relationship_ids": ("WH-O01-T01:2026:Unique Relationship:Q01-Q09",)},
    {"displayed": True, "progress_id": "arbitrary-parent"},
])
def test_invalid_progress_contract_cannot_assign_an_arbitrary_parent(kwargs):
    with pytest.raises(ValidationError):
        DetectionPresentationContract(identity=identity(), **kwargs)


@pytest.mark.parametrize("parent", [
    identity(team="WH-O01-T02").finding_id,
    identity(year=2025).finding_id,
    identity(kind="Connected Strength").finding_id,
    identity(qs=("Q01", "Q08", "Q09")).finding_id,
])
def test_hidden_pair_rejects_wrong_scope_type_or_question_representative(parent):
    with pytest.raises(ValidationError):
        DetectionPresentationContract(
            identity=identity(qs=("Q01", "Q04")), displayed=False,
            suppression_reason="contained_connected_pair", represented_by_ids=(parent,),
        )


def test_note_and_snapshot_preserve_exact_content_without_completion_fields():
    note = SavedNoteContract(
        note_id=uuid4(), identity=identity(), saved_at=datetime.now(timezone.utc),
        saved_by="coordinator", text="First observation.\nSecond line.",
    )
    payload = '{ "what_it_means": "Exact text.\\nSecond paragraph.", "questions": ["A?", "B?", "C?"], "citations": [] }'
    snapshot = AIGenerationSnapshotContract(
        snapshot_id=uuid4(), identity=note.identity, created_at=note.saved_at,
        note_ids=(note.note_id,), policy_version="iq12-v2", prompt_version="future-v2",
        corpus_fingerprint="fixture", payload_json=payload,
    )
    assert snapshot.payload_json == payload
    restored = AIGenerationSnapshotContract.model_validate_json(snapshot.model_dump_json())
    assert restored == snapshot and json.loads(restored.payload_json)["questions"] == ["A?", "B?", "C?"]
    with pytest.raises(ValidationError):
        note.text = "overwrite"
    with pytest.raises(ValidationError):
        SavedNoteContract(**note.model_dump(), addressed=True)
    with pytest.raises(ValidationError):
        AIGenerationSnapshotContract(**{**snapshot.model_dump(), "note_ids": (note.note_id, note.note_id)})
