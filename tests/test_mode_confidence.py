from __future__ import annotations

from declutter_dev_local.mode import build_mode_preview, classify_boundary_confidence


def test_classify_boundary_confidence_bands() -> None:
    assert classify_boundary_confidence(0.95)["band"] == "high"
    assert classify_boundary_confidence(0.9)["band"] == "high"
    assert classify_boundary_confidence(0.85)["band"] == "medium"
    assert classify_boundary_confidence(0.75)["band"] == "medium"
    assert classify_boundary_confidence(0.65)["band"] == "low"
    assert classify_boundary_confidence(0.6)["band"] == "low"
    assert classify_boundary_confidence(0.59)["band"] == "very_low"


def test_build_mode_preview_includes_boundary_policy_fields() -> None:
    payload = build_mode_preview("minimal", ".")
    assert payload["confidence_band"] in {"high", "medium", "low", "very_low"}
    assert payload["boundary_action"] in {"auto_accept", "accept_with_notice", "confirm_before_apply", "require_explicit_path"}
    assert isinstance(payload["requires_confirmation"], bool)
    assert isinstance(payload["boundary_message"], str)
